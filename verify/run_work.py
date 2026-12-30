"""Work Atomic Gate oracle (prism.work-measurement/v1) for ttihp27a-ble-beacon.

Dispatches each of the 11 Works in the 2-wave Schematic/RTL + hash-bound Physical Layout DAG
to its real EDA measurement flow (ngspice, Icarus Verilog, Yosys, KLayout, Magic).
All PDK paths, layer numbers, and compact-model wrappers live solely in `verify/pdk_config.py`.
Every physical constant carries a comment citing its source file in the repository.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import random
import re
import secrets
import shutil
import subprocess
import sys
import tempfile

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calc  # noqa: E402
import evidence  # noqa: E402
import oracles_lib as olib  # noqa: E402
import packet  # noqa: E402
import pdk_config  # noqa: E402


# Keep total concurrent simulations <= 12 even if 4 Works execute in parallel
# (W_rf_sch runs with up to 10 simulations; every other check uses SCH_SIM_WORKERS)
RF_SIM_WORKERS = max(4, min(10, (os.cpu_count() or 4) - 2))
SCH_SIM_WORKERS = 2

# Control lines of ble_core on the DCO (finding I5-03): coarse[5:0], ft_a[14:0] (32 fine units each), f_a[4:0] (binary), mod_th[21:0] (1 unit each);
# mod_ovr: override units driven from ua[0]; ckp/ckn: AC-coupled clock for the divider, whose CML stage is no longer in the core (finding I5-04).
RF_FT = [f"ft{k}" for k in range(14, -1, -1)]
RF_FB = [f"f{k}" for k in range(4, -1, -1)]
RF_MT = [f"mt{k}" for k in range(21, -1, -1)]
RF_PORTS = ["p", "n", "vdd", "vss", "cs", "ckp", "ckn", "mod_ovr", "c5", "c4", "c3", "c2", "c1", "c0", *RF_FT, *RF_FB, *RF_MT]
# vb_ref: external bias input (from txio_stage), ibias_div: reference for the divider, dco_en: tail off switch (findings I5-05, I5-06)
BIAS_PORTS = ["vdd", "vss", "vtail", "cs", "vb_ref", "ibias_div", "hold_en", "dco_en"]
BIAS_NODES = " ".join(BIAS_PORTS)
DIV_PORTS = ["ckp", "ckn", "fdiv8", "rst_n", "ibias", "vdd", "vss"]
TXIO_PORTS = [
    "rf_p", "rf_n", "ua0", "ua1", "ua2", "mod_ovr", "ibias_ext",
    "dac4", "dac3", "dac2", "dac1", "dac0", "sw0_en", "sw1_en", "vdd", "vss",
]
# Exact port list of iter5 ble_core.v (source: studies/p0_inputs/digital/rtl/ble_core.v lines 32-57 + iteration 5 coordinator interface.md I5-06/I5-07/I5-09)
DIG_PORTS = [
    "clk", "rst_n", "spi_sclk", "spi_csn", "spi_mosi", "spi_miso",
    "trig_a", "wireless_a", "pcfg_a", "lock_o", "tx_o", "fdiv8",
    "dco_en", "coarse", "fine", "mod_code", "bias_sh", "fine_th", "mod_th",
    "pa_en", "pa_dac", "tap_en", "mon_en",
    "ft_a", "f_a", "tap_dac", "sw0_en", "sw1_en", "mon_o",
]
DIG_RTL_FILES = ("ble_core.v", "adpll.v", "pkt_gen.v", "spi_slave.v", "mod_ds.v")

# ---------------------------------------------------------------------------
# Physical constants with source citations (zero unsourced estimates)
# ---------------------------------------------------------------------------

# RF target frequency f0 = 2.48 GHz (source: studies/p0_inputs/sim/dco.py line 30)
RF_F0_HZ = 2.48e9
# AlCu coil series-resistance TCR = 3.5e-3 /K from 27 C (source: studies/p0_inputs/sim/dco.py line 22)
COIL_TCR_PER_K = 3.5e-3
# PEEC-to-openEMS substrate loss factor = 3.65 / 3.72 (source: studies/p0_inputs/sim/startup_loads.py line 23)
COIL_SUB_FACTOR = 3.65 / 3.72
# On-chip coil L (H) and Q at 2.48 GHz, 27 C: PEEC of the drawn shape (trace 9 um, leads and feed 12 um) under the power grid of the shuttle, studies/coil9.
# Ratio of the field simulation of the DRC-clean coil (openEMS, 0.6 um cells: L 1.847 nH, Q 4.61) to the PEEC of the bare coil, on the same footing as for
# the first coil (trace 12 um: 1.614 nH / 5.33, factors 0.992 and 1.05 against the ideal shape).
COIL_REAL_L, COIL_REAL_Q = 0.996, 1.043
# Series resistance of the drawn tank wiring (rails, strips, vias on metals 2 to 4) referred to the coil current: 0.56 ohm on the DRC-clean RF core
# (grid solver on the GDS; the first version with narrow rails had 1.49 ohm and would not have started at SS 85 C, finding I5-13).  The limit for the layout is tank_wiring_mohm_max of W_rf_lay.
RF_RAIL_OHM = 0.60


def _tank(l_h: float, q_peec: float) -> tuple[float, float]:
    """Coil L and the Q of coil plus tank wiring at 2.48 GHz, 27 C."""
    xl = 2.0 * math.pi * RF_F0_HZ * l_h * COIL_REAL_L
    return l_h * COIL_REAL_L, round(xl / (xl / (q_peec * COIL_SUB_FACTOR * COIL_REAL_Q) + RF_RAIL_OHM), 3)


P0_COILS: dict[str, tuple[float, float]] = {                     # extremes over 8 positions of the power stripes, looped and closed only at the core ring
    "fp_lqmin": (1.591e-9, 2.570),  # start-up: lowest L*Q of all cases (4.09 nH), at the L of the looped grid
    "fp_ring": (1.773e-9, 3.538),   # highest L: top of the band
    "fp_lo": (1.536e-9, 2.662),     # lowest L: bottom of the band
    "fp_hi": (1.685e-9, 2.916),     # looped supply grid: top of the band
}
RF_COILS: dict[str, tuple[float, float]] = {k: _tank(*v) for k, v in P0_COILS.items()}
# Set by run_top.py for the check after layout: extra lines of the deck (extracted wiring) and "only band edges, start-up at the limit, divider"
# Until the tile is drawn, the wires from the core to the divider count with an allowance (integration gate of 2026-12-27: they had been left out, which cost
# 4 MHz at the top of the band and stopped the divider at SS 85 C).  run_top.py puts the extracted values here.
CK_WIRE_FF = 30.0                                                # effective per side: 29 fF on the tile
CS_WIRE_FF = 500.0                                               # common source to the tail: 498 fF on the tile, left out before
RF_POST_LINES = f"Cwire_ckp ckp 0 {CK_WIRE_FF}f\nCwire_ckn ckn 0 {CK_WIRE_FF}f\nCwire_cs cs 0 {CS_WIRE_FF}f\n"
RF_POST_ONLY = False
# Coil + floorplan feed-line capacitances: cp=150 fF/side (studies/p0_inputs/sim/dco.py line 32)
# plus cp_add=22 fF/side and ct_add=10 fF diff (studies/p0_inputs/sim/startup_loads.py line 44)
COIL_CP_SIDE_F = 150e-15 + 22e-15
COIL_CT_ADD_FF = 10.0

# Differential capacitance of the tank wiring on the DRC-clean RF core: Magic extraction of the GDS with the inside of the MOM capacitors removed
# (210.1 fF: 89.5 between p and n, 238 / 244 from p / n to supply, control lines and substrate; the 73.9 fF of the P0 trial layout had neither the
# control lines nor the real transistor pairs, findings I5-13 and I5-18).
# Limit for the layout: tank_wiring_diff_ff_max of W_rf_lay = this value x 1.1.
TANK_WIRE_FF = 210.0
# Wiring extraction uncertainty +-10%, MOM-to-substrate 16..20 fF, and bit-node parasitic 0.8..1.2 fF/LSB
# (source: studies/option_b/laid_out.py lines 26-28)
WIRE_SPREAD = {"lo": 0.9, "hi": 1.1}
MOM_SUB_FF = {"lo": 16.0, "hi": 20.0}
PAR_BIT_FF = {"lo": 0.8, "hi": 1.2}
# 3D field-solve to PDK MOM capacitance ratio = 0.84 and +-10% model spread
# (source: studies/option_b/laid_out.py lines 31-32 & studies/p0_inputs/sim/pvt_feed.py lines 38-39)
K_MOM_FIELD = 0.84
MOM_K = {
    "nom": 1.0,
    "top": 1.1,
    "top_field": 1.1 * K_MOM_FIELD,
    "bot": 0.9,
    "bot_field": 0.9 * K_MOM_FIELD,
}
# Tail & load testbench parameters: mt=160 units of self-cascode 20/0.45 um over 20/1 um hv NMOS
# driven from verify/interface/bias_ref.spice (~5.72 mA at tt, +-130 uA I_tail contract window at cs=0.5 V),
# fine driver R=200 Ohm per line, 20 uA x 0.2 ns kick, 150 ns run, +-10 mV probe step
# (source: verify/interface/bias_ref.spice, iteration 4 coordinator measurement,
# & studies/p0_inputs/sim/dco.py lines 43, 86, 109, 187)
RF_TAIL_MT = 160
RF_HV_W_UM = 20.0
RF_HV_CAS_L_UM = 0.45
RF_HV_L_UM = 1.0
RF_TAIL_PROBE_DV_V = 0.010
RF_RDRV_OHM = 200.0
RF_TSTOP_S = 150.0e-9
RF_TSTEP_S = 4.0e-12
# Trapezoidal integration lowers the frequency by 0.0469 MHz x (step / 1 ps)^2 at 2.508 GHz (measured at 2, 3, 4 and 5 ps, exactly quadratic; theory
# (w h)^2 / 12 gives 0.052).  sim_dco adds it back, so 4 ps gives the same value as 2 ps within 10 kHz in half the time.
RF_STEP_HZ_PER_PS2 = 0.0469e6
# Q_crit log-bisection bounds [1.5, 2.5], 5 iterations, and +-10 mV K_VDD perturbation
# (source: studies/option_b/laid_out.py lines 87, 92)
RF_QCRIT_LO = 1.5
RF_QCRIT_HI = 2.5
RF_QCRIT_ROUNDS, RF_QCRIT_PARTS = 2, 5
RF_KVDD_DV_V = 0.01
# Supply sensitivity in hold: the gate is isolated with the oscillator running, then every supply-level source steps by 2 x RF_KVDD_DV_V
RF_HELD_OPEN_S, RF_HELD_STEP_S = 18.0e-9, 20.0e-9
RF_HELD_TC_DT_K = 10.0
# 100 ns transient duration and +-4 mV held-gate perturbation for RF sensitivity table check
# (source: iteration 4 coordinator measurement)
# Runs that only measure a frequency start with a strong kick.  The bit nodes of switched-off capacitors settle within 17 ns (slowest one, by
# rectification, 7 MHz in total): absolute frequencies use 50..100 ns, frequency differences 30..60 ns.  Start-up runs keep the small kick and 150 ns.
RF_EDGE_TSTOP_S = 100.0e-9
# Tuning is judged over the specified 0..85 C (spec Rev 2.0, P0-3); the points at -40 C must oscillate and are reported
RF_TUNE_T_MIN_C = 0.0
RF_SENS_TSTOP_S = 60.0e-9
# The lock (adpll.v: start at fine code 256, reach gate at 480) ends with at most 31 + K_c/K_f of the 511 fine units high: at most 318 on the drawn core.
# W_dig_rtl.lock_window proves it on the RTL.  The supply sensitivity grows with the units that are high; it is nevertheless judged at every code that
# reaches 2480 MHz, not only up to this number (with the wiring of the common source counted, all of them keep the limits).
RF_LOCK_N_MAX = 352
RF_OVERLAP_MIN_KHZ = 2000                                        # about 40 fine units
# Codes for the 1/f^2 interpolation.  2480 MHz lies at codes 15..33 in every corner; code 63 is only needed at the lowest L (band edges) and does not have to
# oscillate at SS 85 C with the coil of the lowest Q
RF_CODE_HI = 40
RF_CODE_MID = 20
RF_LOCK_N_BASE = 41                                              # 511 - 480 and 10 units for the resolution of the reach gate; plus the measured K_c/K_f
RF_KICK = {"small": "Ik 0 p PULSE(0 20u 1n 0.05n 0.05n 0.2n 1)", "strong": "Ik n p PULSE(0 5m 1n 0.05n 0.05n 0.1n 1)"}
RF_GATE_SENS_DV_V = 0.004
# Ends of the divider's reference current: contract window ibias_div_ua_min/_max of W_bias_sch (coordinator, iteration 5)
# (the bias cell delivers 46..58 uA; W_div_sch and the divider runs of W_rf_sch use both ends)
RF_IDIV_MIN_A = 45.0e-6
RF_IDIV_MAX_A = 60.0e-6
# Effective series drive resistance on mod_ovr when driven via ua[0] path (ua[0] T-switch Ron + 59 Ohm pad route;
# source: iteration 5 coordinator measurement & studies/p0_inputs/sim/ua_pad.py)
RF_ROVR_OHM = 330.0
# +-25% tolerance on individual fine-bank line weights (16-unit binary MSB f4 and 32-unit thermometer line ft8)
# relative to the average fine unit across the bank (source: iteration 5 coordinator specification, Finding I5-03)
RF_FINE_WEIGHT_TOL = 0.25

# Bias & sample-and-hold parameters:
# 1.0 ms warm-up track, 50 ns switch fall edge (source: studies/p0_inputs/sim/sh_tb.py lines 32-33);
# 0.5 V common-source sense voltage at cs (source: iteration 4 coordinator measurement)
SH_T_TRACK_S = 1.0e-3
SH_T_END_S = 1.5e-3
SH_T_EDGE_S = 50.0e-9
SH_VCS_V = 0.5
# BLE 208-bit packet duration 208 us, 50 us drift-rate spacing, 10 us (10-bit) averaging window
# (source: studies/p0_inputs/sim/bias_settling.py lines 33-34, 198)
BLE_T_PKT_S = 208.0e-6
BLE_T_RATE_S = 50.0e-6
BLE_T_AV_S = 10.0e-6
# owner decision 2026-12-26: 0.5 pA with 20 um shield and black encapsulation (was 1.0 pA, docs/rev2.1_proposal.md sec. 4 no. 7)
SH_IPHOTO_MAX_A = 0.5e-12
# Temperature change inside one packet of 208 us (owner decision of 2026-12-27: 8 mK in all, ambient 5 K/s instead of the 48 K/s of P0).  It holds for
#  - 1 ms of warm-up and the middle package of P0 (63 K/W): tile 3.2 + die and package 3.8 + ambient 1.0 mK, and
#  - the worst package (100 K/W, 30 ms) with all analog blocks (11.3 mW), if the warm-up lasts at least 10 ms: tile 0.1 + die and package 5.6 + ambient 1.0 mK.
# The warm-up is the high time of the trigger pin, set by the board: operating rule "at least 10 ms" (second review, N4; docs/iter5_findings.md).
# The frequency follows with the coefficient at the HELD gate (the tail current is not regulated in hold), measured in W_rf_sch: 0.5 to 1.5 MHz/K, not the
# 0.407 MHz/K of P0 (independent review, finding 1 and its continuation).
THERMAL_DT_PKT_K = 8.0e-3
# Shared 5.0 Ohm TT PDN resistance (source: studies/decap/decap.py line 11)
TT_PDN_R_OHM = 5.0
# Digital lock-to-packet current step <= 4.8 uA (source: studies/p0_inputs/handoff_rev2.1.md sec. 3.5 line 139)
DIG_LOCK_TO_TX_DI_A = 4.8e-6
# One-sided / two-sided p99.9 Gaussian factor (z_0.9995 = 3.2905) for p99.9 drift spec (source: intent_spec.json SP-DRIFT)
GAUSS_P999_Z = 3.2905
# Supply decoupling area inside W_bias_lay (12 MOSCAP cells of 14 x 10 um = 2,440 um^2, 20 pF) subtracted from W_bias_lay allocation
# for W_bias_sch area_estimate (source: verify/ledger.py line 25 & docs/rev2.1_proposal.md sec. 3)
BIAS_DECAP_AREA_UM2 = 0  # the decoupling capacitors moved to the top level (iteration 5): they are not in the bias netlist, so LVS would refuse them

# Prescaler divide-by-8 parameters:
# CM=0.8 V, single-ended swing ain=0.25 V, Iref=50 uA, Cload=20 fF, reset release 6.0..6.1 ns, tstop=30 ns, late>12 ns
# (source: studies/prescaler/prescaler.py lines 61, 63, 74, 81, 83, 99, 111)
DIV_CM_V = 0.8
DIV_AIN_V = 0.25
DIV_IREF_A = 50.0e-6
DIV_CLOAD_F = 20.0e-15
DIV_TRST_LO_S = 6.0e-9
DIV_TRST_HI_S = 6.1e-9
DIV_TSTOP_S = 30.0e-9
DIV_TLATE_S = 12.0e-9

# TXIO & ua[0..2] parameters:
# 50 Ohm SDR load at ua[2] (source: studies/p0_inputs/sim/ua_pad.py line 89);
# ua[0..2] pin capacitance 0.24..0.57 pF (source: studies/p0_inputs/handoff_rev2.1.md sec. 2 #12);
# RF input 0.6 V CM (studies/p0_inputs/sim/dco.py line 125) and 0.25 V single-ended swing (studies/prescaler/prescaler.py line 111).
TXIO_RSDR_OHM = 50.0
TXIO_CPIN_MIN_F = 240.0e-15
# Wiring from ua[2] to its pad, and the external DC feed of the open drain in measurement mode: 0.85 V behind the receiver's 50 ohm
# (source: studies/p0_inputs/sim/ua_pad.py for 59 ohm / 570 fF; feed: I4-04 candidate, checked by the coordinator)
TXIO_RPIN_OHM = 59.0
TXIO_FEED_V = 0.85
TXIO_CPIN_MAX_F = 570.0e-15
TXIO_RF_CM_V = 0.6
TXIO_RF_AMP_V = 0.25
# ua[0] mod_ovr control-line DC level = 0.0 V (source: studies/p0_inputs/sim/dco.py line 108 `VF0 fs0 0 0`)
# ua[1] ibias_ext hv-tail diode DC level = 0.85 V (source: studies/option_b/results/sh.json `vb` = 0.845..0.896 V)
TXIO_UA0_DC_V = 0.0
TXIO_UA1_DC_V = 0.85
TXIO_RON_DELTA_V = 1.0e-3

# Digital RTL & synthesis parameters:
# P0 testbench & reference streams for Ch.37/38/39 (832 = 208*4 samples; source: studies/p0_inputs/README.md)
# Unchanged copies of the P0 files below verify/, so that the digest of the frozen checks covers them.
P0_DIG_TB = Path("verify/tb/tb_ble_core.v")
P0_DIG_REF_DIR = Path("verify/tb")
BLE_REF_CHANNELS = ((0, "ch37_codes.txt"), (1, "ch38_codes.txt"), (2, "ch39_codes.txt"))
BLE_CODE_SAMPLES = 832
# Typical digital current 950 uA at 29,006.8 um^2 stdcell area
# (source: verify/ledger.py line 61 & studies/digital_area/results/pnr.json `orig44`)
DIG_REF_IDD_UA = 950.0
DIG_REF_STDCELL_UM2 = 29006.8


# ---------------------------------------------------------------------------
# Wave-1 Schematic & RTL Evaluators
# ---------------------------------------------------------------------------

TXIO_REF_SPICE = Path("verify/interface/txio_ref.spice")
DIV_REF_SPICE = Path("verify/interface/div_ref.spice")
BIAS_REF_SPICE = Path(__file__).resolve().parent / "interface" / "bias_ref.spice"


def _bias_ref_op(
    pdk: Path,
    corner: str,
    temp: float,
    vdd: float,
    *,
    ditail_min_a: float = 0.0,
    ditail_max_a: float = 0.0,
) -> dict[str, float] | None:
    """Evaluate verify/interface/bias_ref.spice by .op at (corner, temp, vdd) with cs=0.5 V.

    Returns vtail_v, itail_a, and the exact small gate-voltage shifts dvtail_min_v / dvtail_max_v
    (keeping m=160 fixed so cs drain capacitance is preserved) that shift I_tail(cs=0.5 V) by
    ditail_min_a / ditail_max_a via quadratic solve over open-loop +-10 mV self-cascode hv-tail probes.
    """
    ok_ref, ref_sp_text, _ = olib.validate_spice_subckt(BIAS_REF_SPICE, "bias_sh", BIAS_PORTS, allow_local=True)
    if not ok_ref or _bias_tail_errors(ref_sp_text):
        return None
    hdr = pdk_config.spice_lib_header(corner, hv=True)
    probe_lines = pdk_config.bias_ref_tail_probe_lines(
        RF_TAIL_PROBE_DV_V, SH_VCS_V, RF_HV_W_UM, RF_HV_CAS_L_UM, RF_HV_L_UM, RF_TAIL_MT
    )
    deck = (
        f"* Agreed bias-to-RF interface reference .op (verify/interface/bias_ref.spice)\n"
        f"{hdr}"
        f".temp {temp}\n"
        f"{ref_sp_text}\n"
        f"VDD vdd 0 {vdd}\n"
        f"VSS vss 0 0\n"
        f"VCS cs 0 {SH_VCS_V}\n"
        f"VG hold_en 0 {vdd}\n"
        f"VEN dco_en 0 {vdd}\n"
        f"{pdk_config.divider_reference_load_lines()}"
        f"XREF {BIAS_NODES} bias_sh\n"
        f"{probe_lines}"
        f".option gmin=1e-15\n"
        f".control\n"
        f"op\n"
        f"print v(vtail) i(VCS) i(VCSP) i(VCSM)\n"
        f"quit\n"
        f".endc\n"
        f".end\n"
    )
    out = olib.run_ngspice_stdout(pdk, deck, timeout=30)
    if not out:
        return None
    parsed: dict[str, float] = {}
    for key in ("v(vtail)", "i(vcs)", "i(vcsp)", "i(vcsm)"):
        m = re.search(rf"^\s*{re.escape(key)}\s*=\s*([-+0-9.eE]+)", out, flags=re.MULTILINE | re.IGNORECASE)
        if not m:
            return None
        parsed[key] = float(m.group(1))
    vtail_v = parsed["v(vtail)"]
    i0_a = -parsed["i(vcs)"]
    ip_a = -parsed["i(vcsp)"]
    im_a = -parsed["i(vcsm)"]
    a1 = 0.5 * (ip_a - im_a)
    a2 = 0.5 * (ip_a + im_a - 2.0 * i0_a)
    if a1 <= 0.0:
        return None

    def _solve_dvtail(di_a: float) -> float:
        if di_a == 0.0:
            return 0.0
        if abs(a2) > 1e-12:
            disc = max(0.0, a1 * a1 + 4.0 * a2 * di_a)
            x = (-a1 + math.sqrt(disc)) / (2.0 * a2)
        else:
            x = di_a / a1
        return x * RF_TAIL_PROBE_DV_V

    return {
        "vtail_v": vtail_v,
        "itail_a": i0_a,
        "dvtail_min_v": _solve_dvtail(ditail_min_a),
        "dvtail_max_v": _solve_dvtail(ditail_max_a),
    }


def _apply_sch_area_estimate(
    sp_text: str,
    top_subckt: str,
    must: dict,
    pdk: Path | None,
    area_limit_um2: int,
    checks: dict[str, str],
    metrics: dict[str, int],
) -> None:
    """Evaluate `area_estimate` check against the matching layout Work's area allocation."""
    metrics["area_limit_um2"] = max(0, int(area_limit_um2))
    ok_a, area_m = olib.estimate_spice_area_um2(
        sp_text, top_subckt, pdk, int(must["area_packing_permille"])
    )
    metrics.update(area_m)
    if ok_a and 0 < area_m["area_estimate_um2"] <= area_limit_um2:
        checks["area_estimate"] = "Pass"


RF_PAIR_DV_V = 0.02        # offset in the gate of one half of the pair (P0: flicker_fm.py, DV)


# Units (fingers of one fixed size, source and drain on the line) that every control line has on each tank side; the order numbers the lines in the metric
RF_CONTROL_UNITS: dict[str, int] = {f"ft{k}": 32 for k in range(15)} | {f"f{k}": 2**k for k in range(5)} | {f"mt{k}": 1 for k in range(22)} | {"mod_ovr": 12}


# Coarse bank: 2^k capacitors of this size (um) per side on bit k; the frequency plan and the layout of W_rf_lay are built on it
RF_COARSE_UNIT_UM = (6.435, 5.025)
RF_COARSE_BITS = 6


def _coarse_bank_errors(devs: list[tuple[str, list[str], dict[str, float]]]) -> tuple[int, int]:
    """(errors, first wrong bit + 1) of the coarse bank: per bit k and side 2^k unit capacitors from the tank to a bottom plate, one switch size between the
    two plates with its gate on c<k>, one resistor from each plate to vss, and nothing else on the plates or on c<k> (second review, N7)."""
    err, first = 0, 0
    seen: set[int] = set()
    plates: dict[str, tuple[int, str]] = {}
    for k in range(RF_COARSE_BITS):
        bad = 0
        sw = [(d, i) for i, d in enumerate(devs) if f"c{k}" in d[1]]
        ends = {tuple(sorted((d[1][0], d[1][2]))) for d, _ in sw if len(d[1]) == 4}
        if len(ends) != 1 or any(len(d[1]) != 4 or d[0] != pdk_config.MOS_MODELS["lv_nmos"] or d[1][1] != f"c{k}" or d[1][3] != "vss" for d, _ in sw):
            bad += 1
        else:
            seen |= {i for _, i in sw}
            on = {"p": 0, "n": 0}
            side: dict[str, str] = {}
            pair = next(iter(ends))
            res = {x: 0 for x in pair}
            for i, (model, nodes, v) in enumerate(devs):
                hit = set(pair) & set(nodes)
                if not hit or i in seen:
                    continue
                x = next(iter(hit))
                if model == pdk_config.SELFTEST_PDK_NAMES["mom_cap"] and nodes[0] in on and nodes[1] == x and side.setdefault(x, nodes[0]) == nodes[0] \
                        and all(abs(v[q] * 1e6 - u) < 1e-4 for q, u in zip("wl", RF_COARSE_UNIT_UM)):
                    on[nodes[0]] += int(v.get("m", 1.0))
                    seen.add(i)
                elif model == pdk_config.SELFTEST_PDK_NAMES["poly_res"] and sorted(nodes) == sorted((x, "vss", "vss")):
                    res[x] += 1
                    seen.add(i)
                else:
                    bad += 1
            if on != {"p": 2**k, "n": 2**k} or len(set(pair)) != 2 or set(side.values()) != {"p", "n"} or list(res.values()) != [1, 1]:
                bad += 1
            for x in pair:
                bad += int(x in plates or x in RF_PORTS)
                plates[x] = (k, side.get(x, ""))
        err += bad
        if bad and not first:
            first = k + 1
    # every other capacitor on the tank feeds the divider
    rest = sorted((nodes[0], nodes[1], round(v["w"] * v["l"] * v.get("m", 1.0) * 1e15)) for i, (model, nodes, v) in enumerate(devs) if model.startswith("cap_") and i not in seen)
    if [r[:2] for r in rest] != [("n", "ckn"), ("p", "ckp")] or rest[0][2] != rest[1][2]:
        err += 1
    return err, first


def _units_wanted(line: str, tank: str, count: int) -> int:
    """A modulation line moves one unit of 0.48 um on one tank node, even lines on p and odd ones on n; every other line the same number of units on both."""
    return count * int(tank == ("p" if int(line[2:]) % 2 == 0 else "n")) if line.startswith("mt") else count


def _rf_structure(sp_text: str) -> dict[str, int]:
    """Facts about the RF netlist that the simulations take for granted (independent review, findings 4 to 6).  All zero: as assumed.

    tank_device_errors: a transistor channel or a capacitor on the tank that the noise and spread models do not cover: only the cross-coupled pair
      (gate on the other tank node, both halves equal) has its channel on p / n; MOM capacitors are cap_cmomf with PLUS on the tank side.
    diffusion_not_stated: transistors on the tank, the plates of the coarse bank or cs without as/ad/ps/pd: the model's own formula differs from the drawing
      by up to 60 % and moves the band edges (second review, N1).
    coarse_bank_errors, first_bad_coarse_bit (k + 1): see _coarse_bank_errors.
    control_line_errors, first_bad_control_line (1 = ft0 .. 15 = ft14, 16 = f0 .., 21 = mt0 .., 43 = mod_ovr, 99 = units of different size inside one bank) and
      first_bad_line_units (what was found on the side that is wrong)."""
    devs = olib.flat_devices(sp_text, "rf_core")
    tank, other = ("p", "n"), {"p": "n", "n": "p"}
    mos = pdk_config.MOS_MODELS
    err = 0
    half: dict[str, dict[tuple, float]] = {"p": {}, "n": {}}
    units = {(ln, s): 0 for ln in RF_CONTROL_UNITS for s in tank}
    sizes: dict[str, set[tuple]] = {"fine": set(), "mt": set(), "mod_ovr": set()}
    line_err = 0
    for model, nodes, v in devs:
        if len(nodes) == 4:
            d, g, s, b = nodes
            if d in RF_CONTROL_UNITS or s in RF_CONTROL_UNITS or g in RF_CONTROL_UNITS:
                if model == mos["lv_nmos"] and d == s and g in tank and b == "vss" and d in RF_CONTROL_UNITS:
                    units[d, g] += int(v.get("m", 1.0))
                    sizes["mod_ovr" if d == "mod_ovr" else "mt" if d.startswith("mt") else "fine"].add((v["w"], v["l"], v.get("ng", 1.0)))
                else:
                    line_err += 1
            for t_node in {d, s} & set(tank):
                rest = s if d == t_node else d
                if model in mos.values() and g == other[t_node] and rest not in tank:
                    k = (model, rest, b, *sorted((k, x) for k, x in v.items() if k != "m"))
                    half[t_node][k] = half[t_node].get(k, 0.0) + v.get("m", 1.0)
                else:
                    err += 1
        elif model.startswith("cap_"):
            if model != pdk_config.SELFTEST_PDK_NAMES["mom_cap"] or (nodes[1] in tank and nodes[0] not in tank) or set(nodes) & set(RF_CONTROL_UNITS):
                err += 1
        elif set(nodes) & set(RF_CONTROL_UNITS):
            line_err += 1
    if half["p"] != half["n"] or not half["p"]:
        err += 1
    first, found = 0, 0
    for i, (ln, want) in enumerate(RF_CONTROL_UNITS.items(), 1):
        for s in tank:
            if units[ln, s] != _units_wanted(ln, s, want):
                line_err += 1
                if not first:
                    first, found = i, units[ln, s]
    if any(len(x) > 1 for x in sizes.values()):                  # the lock needs equal fine units, the modulation equal modulation units
        line_err += 1
        first = first or 99
    coarse_err, coarse_first = _coarse_bank_errors(devs)
    key_nets = {*tank, "cs"} | {n for model, nodes, _ in devs if model.startswith("cap_") for n in nodes}
    open_diff = sum(1 for _, nodes, v in devs if len(nodes) == 4 and {nodes[0], nodes[2]} & key_nets and not {"as", "ad", "ps", "pd"} <= set(v))
    return {"tank_device_errors": err, "control_line_errors": line_err, "first_bad_control_line": first, "first_bad_line_units": found,
            "coarse_bank_errors": coarse_err, "first_bad_coarse_bit": coarse_first, "diffusion_not_stated": open_diff}


def _bias_tail_errors(sp_text: str) -> int:
    """Differences between the tail in the bias cell and the one that every simulation of the RF core uses (rf_external_bias_and_tail_lines): RF_TAIL_MT pairs of
    RF_HV_W_UM / RF_HV_CAS_L_UM on cs over RF_HV_W_UM / RF_HV_L_UM on vss with the same source and drain areas, all gates on vtail, nothing else on cs
    (review finding 8).  0: the same."""
    devs = olib.flat_devices(sp_text, "bias_sh")
    err, count = 0, 0
    lower: dict[str, float] = {}
    upper: dict[str, float] = {}

    def is_part(model: str, nodes: list[str], v: dict[str, float], l_um: float, diff: tuple[float, ...], drain: str) -> bool:
        own = [v.get(k, 0.0) * s for k, s in (("as", 1e12), ("ad", 1e12), ("ps", 1e6), ("pd", 1e6))]
        if nodes[0] != drain:                                    # written the other way round
            own = [own[1], own[0], own[3], own[2]]
        return (model == pdk_config.SELFTEST_PDK_NAMES["hv_nmos"] and nodes[1] == "vtail" and nodes[3] == "vss" and v.get("ng", 1.0) == 1.0
                and abs(v["w"] * 1e6 - RF_HV_W_UM) < 1e-4 and abs(v["l"] * 1e6 - l_um) < 1e-4
                and all(abs(a - b) <= 0.01 * b for a, b in zip(own, diff)))

    for model, nodes, v in devs:
        if "cs" in nodes:
            ends = [n for n in (nodes[0], nodes[2]) if n != "cs"] if len(nodes) == 4 else []
            if len(ends) == 1 and nodes[1] != "cs" and is_part(model, nodes, v, RF_HV_CAS_L_UM, pdk_config.TAIL_CAS_DIFFUSION, "cs"):
                upper[ends[0]] = upper.get(ends[0], 0.0) + v.get("m", 1.0)
                count += int(v.get("m", 1.0))
            else:
                err += 1
    for model, nodes, v in devs:
        hit = set(nodes) & set(upper)
        if hit and "cs" not in nodes:
            if len(nodes) == 4 and {nodes[0], nodes[2]} == {"vss", *hit} and is_part(model, nodes, v, RF_HV_L_UM, pdk_config.TAIL_LOW_DIFFUSION, next(iter(hit))):
                x = next(iter(hit))
                lower[x] = lower.get(x, 0.0) + v.get("m", 1.0)
            else:
                err += 1
    if set(upper) & {"vss", "vdd", "vtail"} or lower != upper:
        err += 1
    return err + abs(count - RF_TAIL_MT)


# Gate capacitance of the oscillator devices, fitted to IHP's published silicon data (IHP-Open-PDK, ihp-sg13g2/libs.doc/meas/MOS; verify/evidence/gate_fringe.json).
# The PDK divides the gate-edge capacitance by the number of fingers (cfrw = 2e-16 / ng).  Read per parallel device of one finger it is 12 to 69 % above the
# measurement for 10 um x 0.13 um fingers; read as one device with all its fingers it agrees for the PMOS, and for the NMOS with the overlap term
# (pre_layout: 1 = as in the PDK) between these two values: large from the capacitance measurement, small from the S-parameters of the RF devices.
PAIR_NMOS_OVERLAP = {"large": 0.78, "small": 0.45}
RF_TOP_COILS = ("fp_ring", "fp_hi")                              # runs for the top of the band: the largest capacitance is the worst case; everywhere else the smallest


def _many_fingers(sp_text: str, size: str) -> str:
    """The cross-coupled pair as devices with many fingers and the measured overlap.  small: the units of the fine and modulation banks lose their own gate edge, too."""
    unit = {"u": 1e-6, "p": 1e-12, "n": 1e-9}
    num = lambda s: float(s[:-1]) * unit[s[-1]] if s[-1] in unit else float(s)   # noqa: E731
    out, pairs = [], 0
    for ln in sp_text.splitlines():
        k = ln.split()
        if len(k) > 7 and k[0][0] in "xX" and k[5] in (pdk_config.MOS_MODELS["lv_nmos"], pdk_config.MOS_MODELS["lv_pmos"]) and all("=" in x for x in k[6:]):
            v = dict(x.split("=", 1) for x in k[6:])
            n = int(float(v.get("m", "1")))
            pair = {k[1], k[3]} & {"p", "n"} and k[2] in ("p", "n", "g_vos") and k[1] != k[3]
            bank = k[1] == k[3] and k[2] in ("p", "n")
            if int(float(v.get("ng", "1"))) == 1 and (pair or (bank and size == "small")):
                for q in ("w", "as", "ad", "ps", "pd"):
                    if q in v:
                        v[q] = f"{num(v[q]) * n:.7g}"
                v["ng"], v["m"] = str(n), "1"
                if pair and k[5] == pdk_config.MOS_MODELS["lv_nmos"]:
                    v["pre_layout"] = str(PAIR_NMOS_OVERLAP[size])
                pairs += bool(pair)
                ln = " ".join(k[:6] + [f"{a}={b}" for a, b in v.items()])
        out.append(ln)
    if pairs < 4:
        raise ValueError(f"cross-coupled pair not found: {pairs}")
    return "\n".join(out) + "\n"


def _merge_tied_devices(sp_text: str, level: dict[str, float]) -> str:
    """One device with a larger m instead of equal parallel ones whose control lines sit at the same ideal voltage (same circuit, a quarter less time).

    Only for varactor units `X.. line tank line vss <model and geometry> m=k` with `line` in `level`; every other line stays as it is.
    The text comes from the validator: lower case and, for the RF core, one flat subcircuit, so nothing can move from one subcircuit to another.
    The source and drain junctions of these units lie between an ideal control line and vss: their size is dropped, or equal lines would not merge."""
    assert sp_text.count(".subckt ") == 1
    out: list[str] = []
    groups: dict[tuple, list] = {}
    for ln in sp_text.splitlines():
        m = re.match(r"^x\S+\s+(\w+)\s+(p|n)\s+(\w+)\s+vss\s+(.*\S)\s+m=(\d+)\s*$", ln)
        if m and m[1] == m[3] and m[1] in level:
            g = groups.setdefault((level[m[1]], m[2], re.sub(r"\s+(as|ad|ps|pd)=\S+", "", m[4])), [m[1], 0, len(out)])
            g[1] += int(m[5])
            if g[2] == len(out):
                out.append("")
        else:
            out.append(ln)
    for k, ((_, tank, rest), (line, count, pos)) in enumerate(groups.items()):
        out[pos] = f"XMRG{k} {line} {tank} {line} vss {rest} m={count}"
    return "\n".join(ln for ln in out if ln) + "\n"


def _pair_side(sp_text: str, kind: str) -> list[list[str]]:
    """Token lists of the devices of one half of the cross-coupled pair: gate on n, channel on p, model kind lv_nmos / lv_pmos."""
    model = pdk_config.MOS_MODELS[kind]
    rows = [ln.split() for ln in sp_text.splitlines() if ln.startswith("x")]
    return [k for k in rows if len(k) > 5 and k[5] == model and k[2] == "n" and "p" in (k[1], k[3])]


def _pair_offset(sp_text: str, opts: dict[str, float]) -> str:
    """A DC source in series with the gates of one half of the pair (opts: vos_lv_nmos / vos_lv_pmos), to measure the frequency per volt of its noise."""
    for key, dv in opts.items():
        if key.startswith("vos_"):
            kind = key[4:]
            hit = {" ".join(k) for k in _pair_side(sp_text, kind)}
            out = []
            for ln in sp_text.splitlines():
                k = ln.split()
                if " ".join(k) in hit:
                    k[2] = "g_vos"
                    ln = " ".join(k)
                if ln.lower().startswith(".ends"):
                    src = f"{dv}" if "held" not in opts else f"PWL(0 0 {RF_HELD_STEP_S} 0 {RF_HELD_STEP_S + 1e-9} {dv})"        # in hold: steps after the gate was isolated
                    out.append(f"Vvos g_vos n {src}")
                out.append(ln)
            sp_text = "\n".join(out) + "\n"
    return sp_text


def _pair_noise(pdk: Path, sp_text: str, kind: str, i_a: float, corner: str, temp: float) -> list[tuple[float, float]] | None:
    """Gate-referred noise (Hz, V^2/Hz) of one half of the pair at the current i_a and 0.6 V across it (P0: studies/p0_inputs/sim/flicker_fm.py).

    The current switches in the oscillator, which lowers the noise of the real device: the steady current is the safe side."""
    side = _pair_side(sp_text, kind)
    if not side:
        return None
    sg = 1.0 if kind.endswith("nmos") else -1.0
    dev = "\n".join(" ".join([f"XM{i}", "d" if k[1] == "p" else "0", "g", "0" if k[1] == "p" else "d", "0", *k[5:]]) for i, k in enumerate(side))
    head = f"* pair noise\n{pdk_config.spice_lib_header(corner, hv=False)}.temp {temp}\n{dev}\nVd dd 0 {sg * 0.6}\nVs dd d 0\nVg g 0 dc @ ac 1\nH1 out 0 Vs 1\n.control\nset wr_singlescale\n"
    iv = olib.run_ngspice_deck(pdk, head.replace("@", "0") + f"dc Vg 0 {sg * 1.1} {sg * 0.005}\nwrdata __OUT__ i(Vs)\nquit\n.endc\n.end\n", timeout=60)
    vg = next((b[0] - (b[0] - a[0]) * (abs(b[1]) - i_a) / (abs(b[1]) - abs(a[1])) for a, b in zip(iv or [], (iv or [])[1:]) if abs(a[1]) < i_a <= abs(b[1])), None)
    if vg is None:
        return None
    rows = olib.run_ngspice_deck(pdk, head.replace("@", str(vg)) + "noise v(out) Vg dec 50 1 10Meg\nsetplot noise1\nwrdata __OUT__ inoise_spectrum\nquit\n.endc\n.end\n", timeout=60)
    return [(r[0], r[1] ** 2) for r in rows] if rows and len(rows) > 10 else None


def _drift_weight(f_hz: float, win_s: float) -> float:
    """Weight of a frequency-noise density in the difference of two 10 us averages win_s apart"""
    arg = math.pi * f_hz * BLE_T_AV_S
    return 4.0 * math.sin(math.pi * f_hz * win_s) ** 2 * ((math.sin(arg) / arg) if arg > 1e-12 else 1.0) ** 2


def _eval_rf_sch(
    scope_files: list[Path],
    must: dict,
    pdk: Path | None,
    area_limit_um2: int,
) -> tuple[dict, dict, dict]:
    checks = {
        "startup": "Fail",
        "tuning_range": "Fail",
        "kvdd": "Fail",
        "sensitivity": "Fail",
        "divider_drive": "Fail",
        "fine_mod_lines": "Fail",
        "area_estimate": "Fail",
    }
    metrics = {
        "dut_valid": 0,
        "pdk_ready": int(pdk is not None),
        "device_body_area_um2": 0,
        "area_estimate_um2": 0,
        "area_limit_um2": max(0, int(area_limit_um2)),
        "tuning_range_measured": 0,
        "startup_measured": 0,
        "kvdd_measured": 0,
        "sensitivity_measured": 0,
        "fine_mod_lines_measured": 0,
        "rf_eval_stage": 0,
        "startup_margin_permille": 0,
        "startup_ss_m40_permille": 0,
        "startup_ss_0_permille": 0,
        "startup_ss_85_permille": 0,
        "top_ring_mom_khz": 0,
        "top_ring_mom_m40_khz": 0,
        "top_ring_mom_0_tap_khz": 0,
        "divider_ratio_min_permille": 0,
        "divider_ratio_max_permille": 0,
        "fine_unit_min_khz": 0,
        "fine_unit_max_khz": 0,
        "line_16_min_khz": 0,
        "line_16_max_khz": 0,
        "line_32_min_khz": 0,
        "line_32_max_khz": 0,
        "mod_unit_min_khz": 0,
        "mod_unit_max_khz": 0,
        "ovr_span_min_khz": 0,
        "ovr_span_max_khz": 0,
        "top_ring_mom_0_khz": 0,
        "top_ring_mom_85_khz": 0,
        "top_ring_field_khz": 0,
        "top_hi_mom_85_khz": 0,
        "bot_lo_field_khz": 0,
        "bot_lo_field_m40_khz": 0,
        "bot_lo_field_0_khz": 0,
        "bot_lo_field_0_vhi_khz": 0,
        "tuning_points_ok": 0,
        "kvdd_khz_per_v": 0,
        "gate_sens_ff_cold_mhz_per_v": 0,
        "gate_sens_tt_cold_mhz_per_v": 0,
        "gate_sens_sf_cold_mhz_per_v": 0,
        "gate_sens_fs_cold_mhz_per_v": 0,
        "gate_sens_ss_cold_mhz_per_v": 0,
        "gate_sens_tt_room_mhz_per_v": 0,
        "gate_sens_ff_hot_mhz_per_v": 0,
        "gate_sens_ss_hot_mhz_per_v": 0,
        "gate_sens_tt_hot_mhz_per_v": 0,
        "gate_sens_sf_hot_mhz_per_v": 0,
        "gate_sens_fs_hot_mhz_per_v": 0,
        "kvdd_ss_hot_mhz_per_v": 0,
        "kvdd_ss_cold_mhz_per_v": 0,
        "kvdd_ff_cold_mhz_per_v": 0,
        "kvdd_ff_cold_code": -1,
        "kvdd_sf_cold_mhz_per_v": 0,
        "kvdd_sf_cold_code": -1,
        "held_tc_m40_khz_per_k": 0,
        "held_tc_27_khz_per_k": 0,
        "held_tc_85_khz_per_k": 0,
        "kvdd_ff_hot_mhz_per_v": 0,
        "kvdd_fs_hot_mhz_per_v": 0,
        "kvdd_sf_hot_mhz_per_v": 0,
        "kvdd_tt_hot_mhz_per_v": 0,
        "kvdd_ss_hot_code": -1,
        "kvdd_ss_cold_code": -1,
        "kvdd_ff_hot_code": -1,
        "kvdd_fs_hot_code": -1,
        "kvdd_sf_hot_code": -1,
        "kvdd_tt_hot_code": -1,
        "kvdd_ss_hot_codes": 0,
        "pair_drift_rms_cold_hz": 0,
        "pair_drift_rms_hot_hz": 0,
        "pair_drift_rms_ss_hot_hz": 0,
        "tank_device_errors": 0,
        "control_line_errors": 0,
        "first_bad_control_line": 0,
        "first_bad_line_units": 0,
        "coarse_bank_errors": 0,
        "first_bad_coarse_bit": 0,
        "diffusion_not_stated": 0,
    }
    sp_path = scope_files[0]
    ok, sp_text, _ = olib.validate_spice_subckt(sp_path, "rf_core", RF_PORTS)
    if ok:
        metrics["dut_valid"] = 1
        _apply_sch_area_estimate(sp_text, "rf_core", must, pdk, area_limit_um2, checks, metrics)
        metrics.update(_rf_structure(sp_text))
        # otherwise the simulations say nothing about this netlist
        ok = not any(metrics[k] for k in ("tank_device_errors", "control_line_errors", "coarse_bank_errors", "diffusion_not_stated"))
    if not ok or pdk is None or shutil.which("ngspice") is None:
        return checks, metrics, {"idd_ua": 0}

    # The tank is always simulated with the blocks that hang on it: the tx/io stage and the divider (finding I4-04: both blocks
    # passed alone for four iterations while the connected oscillator missed the band by 46 MHz).
    ok_io, io_text, _ = olib.validate_spice_subckt(TXIO_REF_SPICE, "txio_stage", TXIO_PORTS)
    ok_dv, dv_text, _ = olib.validate_spice_subckt(DIV_REF_SPICE, "div8_chain", DIV_PORTS, allowed_stdcells=pdk_config.divider_required_stdcells())
    if not (ok_io and ok_dv):
        return checks, metrics, {"idd_ua": 0}
    try:
        load_text = pdk_config.stdcell_spice_subckts(pdk, pdk_config.divider_required_stdcells()) + "\n" + io_text + "\n" + dv_text
    except (OSError, KeyError):
        return checks, metrics, {"idd_ua": 0}

    ditail_min_a = float(must["tail_current_ref_delta_ua_min"]) * 1e-6
    ditail_max_a = float(must["tail_current_ref_delta_ua_max"]) * 1e-6

    ref_cache: dict[tuple[str, float, float], dict[str, float]] = {}

    def get_bias_end(corner: str, temp: float, vdd: float, end: str) -> float | None:
        key = (corner, temp, vdd)
        if key not in ref_cache:
            op = _bias_ref_op(
                pdk, corner, temp, vdd,
                ditail_min_a=ditail_min_a, ditail_max_a=ditail_max_a,
            )
            if op is None:
                return None
            ref_cache[key] = op
        op = ref_cache[key]
        if end == "max":
            return op["vtail_v"] + op["dvtail_max_v"]
        if end == "min":
            return op["vtail_v"] + op["dvtail_min_v"]
        return op["vtail_v"]

    def sim_dco(job: tuple) -> dict | None:
        opts: dict[str, float] = {}
        if len(job) == 13:
            coil, side, corner, temp, vdd, code, cmom_k, q_ov, bias_end, bias_ov, tstop_s, ctrl, opts = job
        elif len(job) == 12:
            coil, side, corner, temp, vdd, code, cmom_k, q_ov, bias_end, bias_ov, tstop_s, ctrl = job
        elif len(job) == 11:
            coil, side, corner, temp, vdd, code, cmom_k, q_ov, bias_end, bias_ov, tstop_s = job
            ctrl = (0, 1)
        else:
            coil, side, corner, temp, vdd, code, cmom_k, q_ov, bias_end, bias_ov = job
            tstop_s = RF_TSTOP_S
            ctrl = (0, 1)
        L, q_nom = RF_COILS[coil]
        q_eff = q_ov if q_ov is not None else q_nom
        rs = 2.0 * math.pi * RF_F0_HZ * L / q_eff
        vhold_v = bias_ov if bias_ov is not None else get_bias_end(corner, temp, vdd, bias_end)
        if vhold_v is None:
            return None
        tank_wire_ff = TANK_WIRE_FF * WIRE_SPREAD[side] + MOM_SUB_FF[side]
        ctank_ff = (tank_wire_ff + COIL_CT_ADD_FF) * cmom_k
        pbit = PAR_BIT_FF[side]
        hdr = pdk_config.spice_lib_header(
            corner, hv=True, res_corner=str(opts.get("res", "res_typ")), cap_corner=None,
            rf_cmom_k=cmom_k, rf_par_bit_ff=pbit,
        )
        tail_rep = pdk_config.rf_external_bias_and_tail_lines(
            vhold_v, RF_HV_W_UM, RF_HV_CAS_L_UM, RF_HV_L_UM, RF_TAIL_MT
        )
        # ctrl (0,0) / (0,1) / (1,1): 0 / 256 / 511 of the fine units high (unless overridden by opts["n_high"]);
        # opts["mod"] sets how many of the 22 modulation lines are high (default 11); opts["ovr"] drives mod_ovr as a fraction of vdd.
        n_high = int(opts["n_high"]) if "n_high" in opts else {(0, 0): 0, (0, 1): 256, (1, 1): 511}[tuple(ctrl)]
        n_mod = int(opts.get("mod", 11))
        lvl = {f"c{k}": (code >> k) & 1 for k in range(6)}
        lvl.update({f"f{k}": (n_high >> k) & 1 for k in range(5)})
        lvl.update({f"mt{k}": int(k < n_mod) for k in range(22)})
        vdd_src = f"{vdd}" if "held" not in opts else f"PWL(0 {vdd} {RF_HELD_STEP_S} {vdd} {RF_HELD_STEP_S + 1e-9} {vdd + float(opts['held'])})"
        if "held" in opts:
            tail_rep = pdk_config.rf_held_tail_lines(tail_rep, RF_HELD_OPEN_S)
        bit_srcs = "\n".join(f"VC{n} {n} 0 {vdd_src if v else 0.0}" for n, v in lvl.items())
        bit_srcs += "\n" + "\n".join(
            f"VFT{k} fts{k} 0 {vdd_src if (n_high >> 5) > k else 0.0}\nRFT{k} fts{k} ft{k} {RF_RDRV_OHM}" for k in range(15)
        )
        # Connected load: tx/io stage (code 0 = wireless, 31 = measurement with ua[2] fed from outside) and divider, both on their own
        # ammeter-free copy of the supply so that i(VDD) stays the current of the core.
        tap = int(opts.get("tap", 0))
        tap_v = " ".join("vddx" if (tap >> k) & 1 else "0" for k in (4, 3, 2, 1, 0))
        ovr_on = "ovr" in opts
        sw0_node = "vddx" if ovr_on else "0"
        load_lines = (
            f"VDDX vddx 0 {vdd_src}\n"
            f"VIBX ibx 0 {TXIO_UA1_DC_V}\n"
            f"XIO p n ua0 ua1 ua2 mod_ovr ibx {tap_v} {sw0_node} 0 vddx vss txio_stage\n"
            f"Cua0 ua0 0 {TXIO_CPIN_MIN_F}\nCua1 ua1 0 {TXIO_CPIN_MIN_F}\n"
            f"Rua2 ua2 ua2pad {TXIO_RPIN_OHM}\nCua2 ua2pad 0 {TXIO_CPIN_MAX_F}\n"
            + (f"VOVR ovs 0 {float(opts['ovr']) * vdd}\nROVR ovs mod_ovr {RF_ROVR_OHM}\n" if ovr_on else "")
            + (f"VFEED ua2f 0 {TXIO_FEED_V}\nRFEED ua2f ua2pad {TXIO_RSDR_OHM}\n" if tap else "")
            + f"IDIV vddx ibdiv {opts.get('idiv', DIV_IREF_A)}\n"
            f"VRSTD rst_n 0 PWL(0 0 {DIV_TRST_LO_S} 0 {DIV_TRST_HI_S} {vdd})\n"
            f"XDIV ckp ckn fdiv8 rst_n ibdiv vddx vss div8_chain\n"
        )
        # No DC source on coil centre tap: series L1 + R1 (tc1=3.5e-3) between p and n (studies/p0_inputs/sim/dco.py)
        deck = (
            f"* W_rf_sch testbench (studies/option_b/laid_out.py & studies/p0_inputs/sim/dco.py)\n"
            f"{hdr}"
            f".temp {temp}\n"
            f"{load_text}\n"
            f"{_many_fingers(_merge_tied_devices(_pair_offset(sp_text, opts), {k: v for k, v in lvl.items() if k[0] in 'fm'}), 'large' if coil in RF_TOP_COILS else 'small')}\n"
            f"VDD vdd 0 {vdd_src}\n"
            f"VSS vss 0 0\n"
            f"L1 p a {L}\n"
            f"R1 a n {rs} tc1={COIL_TCR_PER_K}\n"
            f"Cpp p 0 {COIL_CP_SIDE_F}\n"
            f"Cpn n 0 {COIL_CP_SIDE_F}\n"
            f"Ct p n {ctank_ff}f\n"
            f"{RF_POST_LINES}"
            f"{bit_srcs}\n"
            f"{tail_rep}"
            f"XDUT {' '.join(RF_PORTS)} rf_core\n"
            f"{load_lines}"
            f"{RF_KICK['small' if tstop_s > RF_EDGE_TSTOP_S else 'strong']}\n"
            f".tran {RF_TSTEP_S} {tstop_s} 0 {RF_TSTEP_S}\n"
            f".control\n"
            f"set wr_singlescale\n"
            f"run\n"
            f"wrdata __OUT__ v(p) v(n) i(VDD) v(fdiv8)\n"
            f"quit\n"
            f".endc\n"
            f".end\n"
        )
        rows = olib.run_ngspice_deck(pdk, deck, timeout=240)
        if not rows:
            return None
        res = olib.measure_dco_waveform(rows, tstop_s)
        if res is not None:
            res["f"] = float(res["f"]) + RF_STEP_HZ_PER_PS2 * (RF_TSTEP_S / 1e-12) ** 2 * (float(res["f"]) / 2.508e9) ** 3
            edges = [r1[0] for r0, r1 in zip(rows, rows[1:]) if r1[0] > 0.5 * tstop_s and r0[4] < 0.5 * vdd <= r1[4]]
            f_div = (len(edges) - 1) / (edges[-1] - edges[0]) if len(edges) > 2 else 0.0
            res["ratio"] = float(res["f"]) / f_div if f_div > 0.0 else 0.0
        return res

    target_hz = float(must["tuning_covers_khz"]) * 1000.0
    max_idd_ua = 0

    def run_jobs(jobs: list[tuple]) -> list[dict | None]:
        nonlocal max_idd_ua
        with ThreadPoolExecutor(max_workers=RF_SIM_WORKERS) as pool:
            res = list(pool.map(sim_dco, jobs))
        for r in res:
            if r is not None and bool(r["osc"]):
                max_idd_ua = max(max_idd_ua, int(math.ceil(float(r["idd_a"]) * 1e6)))
        return res

    lock_n: dict[tuple, int] = {}

    def kvdd_at_target(cases: list[tuple]) -> dict[tuple, list[tuple[int, int, float, float]]]:
        """K_VDD (Hz/V) with the tail gate isolated on its hold capacitor (it follows the common source a little), measured at target_hz itself, for every coarse code whose fine range reaches target_hz.

        case = (corner, temp, vdd, bias_end, f(code 0), f(RF_CODE_HI)), both frequencies with 256 fine units high.  RF_CODE_MID gives the curvature of 1/f^2 over the
        code and the width of the fine range; from these follow the reaching codes and, for each, the number of fine units that puts it on target_hz.
        Proof of completeness: the next lower code stays above target_hz with all fine units low, the next higher one below it with all units high.
        Returns rows (code, fine units high, frequency, K_VDD); an empty list if anything did not oscillate or did not hit target_hz within 1.5 MHz."""
        y_t = 1.0 / target_hz**2
        mids = run_jobs([("fp_lqmin", "hi", c, t, v, RF_CODE_MID, MOM_K["nom"], None, e, None, RF_SENS_TSTOP_S, (0, 1), {"n_high": n})
                         for c, t, v, e, _, _ in cases for n in (0, 256, 511)])
        st: dict[tuple, dict] = {}
        for i, (c, t, v, e, f0, f63) in enumerate(cases):
            m0, m1, m2 = mids[3 * i : 3 * i + 3]
            if any(r is None or not bool(r["osc"]) for r in (m0, m1, m2)) or min(f0, f63) <= 0.0:
                continue
            y0, y32, y63 = 1.0 / f0**2, 1.0 / float(m1["f"]) ** 2, 1.0 / f63**2
            a2 = ((y63 - y0) / RF_CODE_HI - (y32 - y0) / RF_CODE_MID) / (RF_CODE_HI - RF_CODE_MID)
            a1 = (y32 - y0) / RF_CODE_MID - RF_CODE_MID * a2
            st[(c, t, v)] = {"e": e, "y": (y0, a1, a2), "du": (1.0 / float(m2["f"]) ** 2 - 1.0 / float(m0["f"]) ** 2) / 511.0, "rows": {}, "above": None, "below": None}

        def units(s: dict, code: int) -> float:
            y0, a1, a2 = s["y"]
            return 256.0 + (y_t - (y0 + a1 * code + a2 * code * code)) / s["du"]

        for key, s in st.items():
            s["codes"] = {c: int(round(units(s, c))) for c in range(64) if 0.0 <= units(s, c) <= 511.0}
            s["dead"] = set()                                    # measured in hold and found not to reach: this decides at the ends of the range, where the
        for _ in range(6):                                       # neighbour check (nominal supply, no hold) can differ by 1 to 2 MHz and would add the code again
            jobs, what = [], []
            for key, s in st.items():
                if s.get("bad"):
                    continue
                vh = get_bias_end(*key, s["e"])
                for c, n in s["codes"].items():
                    if c not in s["rows"]:
                        for step in (0.0, 2.0 * RF_KVDD_DV_V):       # both start 10 mV below; the second one steps to 10 mV above with the gate isolated
                            jobs.append(("fp_lqmin", "hi", key[0], key[1], key[2] - RF_KVDD_DV_V, c, MOM_K["nom"], None, s["e"], vh, RF_SENS_TSTOP_S, (0, 1), {"n_high": n, "held": step}))
                        what.append((key, c, n))
                lo, hi = (min(s["codes"]), max(s["codes"])) if s["codes"] else (None, None)
                if lo is None:
                    s["bad"] = True
                    continue
                for tag, c, n in (("above", lo - 1, 0), ("below", hi + 1, 511)):
                    if s[tag] is None or s[tag][0] != c:
                        if c in s["dead"]:
                            s[tag] = (c, True)
                        elif 0 <= c <= 63:
                            jobs.append(("fp_lqmin", "hi", *key, c, MOM_K["nom"], None, s["e"], vh, RF_SENS_TSTOP_S, (0, 1), {"n_high": n}))
                            what.append((key, tag, c))
                        else:
                            s[tag] = (c, True)
            if not jobs:
                break
            res = iter(run_jobs(jobs))
            for key, a, b in what:
                s = st[key]
                if isinstance(a, int):
                    rm, rp = next(res), next(res)
                    if rm is None or rp is None or not (bool(rm["osc"]) and bool(rp["osc"])):
                        s["bad"] = True
                        continue
                    f = 0.5 * (float(rm["f"]) + float(rp["f"]))
                    n_new = b + (y_t - 1.0 / f**2) / s["du"]
                    if abs(f - target_hz) <= 1.5e6:
                        s["rows"][a] = (a, b, f, abs(float(rp["f"]) - float(rm["f"])) / (2.0 * RF_KVDD_DV_V))
                    elif 0.0 <= n_new <= 511.0:
                        s["codes"][a] = int(round(n_new))
                    else:
                        del s["codes"][a]                        # does not reach after all
                        s["dead"].add(a)
                else:
                    r = next(res)
                    if r is None or not bool(r["osc"]):
                        s["bad"] = True
                        continue
                    f, n = float(r["f"]), 0 if a == "above" else 511
                    if (f > target_hz) if a == "above" else (f < target_hz):
                        s[a] = (b, True)
                    else:
                        s["codes"][b] = max(0, min(511, int(round(n + (y_t - 1.0 / f**2) / s["du"]))))
        out: dict[tuple, list[tuple[int, int, float, float]]] = {}
        for c, t, v, *_ in cases:
            s = st.get((c, t, v))
            done = s is not None and not s.get("bad") and s["codes"] and set(s["rows"]) == set(s["codes"]) and s["above"] == (min(s["codes"]) - 1, True) \
                and s["below"] == (max(s["codes"]) + 1, True)
            out[(c, t, v)] = sorted(s["rows"].values()) if done else []
            if done:                                             # K_c/K_f at target_hz: distance of neighbouring codes in fine units
                cc = min(s["codes"])
                lock_n[(c, t, v)] = int(round(RF_LOCK_N_BASE + abs(units(s, cc + 1) - units(s, cc))))
        return out

    # Pre-warm DC reference operating points from verify/interface/bias_ref.spice
    ref_pts = (
        ("ff", 0.0, 1.32), ("ff", 85.0, 1.32), ("ff", 85.0, 1.08),
        ("ss", 0.0, 1.32), ("ss", 0.0, 1.08),
        ("ss", -40.0, 1.08), ("ss", 85.0, 1.08),
        ("tt", 27.0, 1.20), ("tt", 85.0, 1.08), ("sf", 85.0, 1.08), ("fs", 85.0, 1.08),
        ("ff", -40.0, 1.32), ("tt", -40.0, 1.32), ("sf", -40.0, 1.32),
        ("fs", -40.0, 1.32), ("ss", -40.0, 1.32),
        ("fs", 85.0, 1.32), ("tt", 85.0, 1.32), ("sf", 85.0, 1.32), ("ss", 85.0, 1.32),
        ("ff", -40.0, 1.08), ("tt", -40.0, 1.08), ("sf", -40.0, 1.08), ("fs", -40.0, 1.08),
    )
    with ThreadPoolExecutor(max_workers=RF_SIM_WORKERS) as pool:
        pre_ops = list(pool.map(
            lambda pt: _bias_ref_op(
                pdk, pt[0], pt[1], pt[2],
                ditail_min_a=ditail_min_a, ditail_max_a=ditail_max_a,
            ),
            ref_pts,
        ))
    for pt, op in zip(ref_pts, pre_ops):
        if op is None:
            return checks, metrics, {"idd_ua": 0}
        ref_cache[pt] = op

    # 1. Worst-case PVT tuning edges at the worse contract-window end (Findings I2-04 & I4-07):
    # - Top edges & max I_DD (`fp_ring` across {-40, 0, 85} C and `fp_hi` at 85 C, FF 1.32 V): I_tail at MAXIMUM (+130 uA)
    # - Bottom edges (`fp_lo` at SS {-40, 0} C 1.08 V and SS 0 C 1.32 V): I_tail at MINIMUM (-130 uA)
    # Note: startup/sensitivity -40 C endpoints use coil `fp_lqmin` and `MOM_K["nom"]` (with `nom` bias for sensitivity),
    # so they cannot be reused here (different coil, MOM/wiring spread, and/or tail window; source: iteration 5 coordinator measurement).
    crit_jobs = [
        ("fp_ring", "hi", "ff", -40.0, 1.32, 0,  MOM_K["top"],       None, "max", None, RF_EDGE_TSTOP_S),
        ("fp_ring", "hi", "ff", 0.0,   1.32, 0,  MOM_K["top"],       None, "max", None, RF_EDGE_TSTOP_S),
        ("fp_ring", "hi", "ff", 85.0,  1.32, 0,  MOM_K["top"],       None, "max", None, RF_EDGE_TSTOP_S),
        ("fp_ring", "hi", "ff", 0.0,   1.32, 0,  MOM_K["top_field"], None, "max", None, RF_EDGE_TSTOP_S),
        ("fp_hi",   "hi", "ff", 85.0,  1.32, 0,  MOM_K["top"],       None, "max", None, RF_EDGE_TSTOP_S),
        ("fp_lo",   "lo", "ss", 0.0,   1.32, 63, MOM_K["bot_field"], None, "min", None, RF_EDGE_TSTOP_S),
        ("fp_lo",   "lo", "ss", 0.0,   1.08, 63, MOM_K["bot_field"], None, "min", None, RF_EDGE_TSTOP_S),
        ("fp_lo",   "lo", "ss", -40.0, 1.08, 63, MOM_K["bot_field"], None, "min", None, RF_EDGE_TSTOP_S),
        ("fp_ring", "hi", "ff", 0.0,   1.32, 0,  MOM_K["top"],       None, "max", None, RF_EDGE_TSTOP_S, (0, 1), {"tap": 31}),
        ("fp_lo",   "lo", "ss", 85.0,  1.32, 63, MOM_K["bot_field"], None, "min", None, RF_EDGE_TSTOP_S),
        ("fp_lo",   "lo", "ss", 85.0,  1.08, 63, MOM_K["bot_field"], None, "min", None, RF_EDGE_TSTOP_S),
    ]
    is_top_edge = [True, True, True, True, True, False, False, False, True, False, False]
    edge_metric_keys = (
        "top_ring_mom_m40_khz",
        "top_ring_mom_0_khz",
        "top_ring_mom_85_khz",
        "top_ring_field_khz",
        "top_hi_mom_85_khz",
        "bot_lo_field_0_vhi_khz",
        "bot_lo_field_0_khz",
        "bot_lo_field_m40_khz",
        "top_ring_mom_0_tap_khz",
        "bot_lo_field_85_vhi_khz",
        "bot_lo_field_85_khz",
    )

    with ThreadPoolExecutor(max_workers=RF_SIM_WORKERS) as pool:
        crit_res = list(pool.map(sim_dco, crit_jobs))

    pts_ok = 0
    top_mom_margins: list[int] = []
    bot_field_margins: list[int] = []
    for idx, (res, top_flag, mkey) in enumerate(zip(crit_res, is_top_edge, edge_metric_keys)):
        if res is None:
            continue
        max_idd_ua = max(max_idd_ua, int(math.ceil(float(res["idd_a"]) * 1e6)))
        f_hz = float(res["f"])
        margin_khz = calc.band_margin_khz(f_hz, top_flag)
        metrics[mkey] = margin_khz
        in_spec = crit_jobs[idx][3] >= RF_TUNE_T_MIN_C
        if in_spec and idx in (0, 1, 2, 8):
            top_mom_margins.append(margin_khz)
        elif in_spec and idx in (5, 6, 7, 9, 10):
            bot_field_margins.append(margin_khz)
        if bool(res["osc"]) and (margin_khz >= 0 or not in_spec):
            pts_ok += 1
    if top_mom_margins:
        metrics["top_ring_mom_khz"] = min(top_mom_margins)
    if bot_field_margins:
        metrics["bot_lo_field_khz"] = min(bot_field_margins)

    if all(r is not None and bool(r["osc"]) for r in crit_res):
        evidence.VALUES["SP-BAND"] = {
            "top_cold": min(metrics[k] for k in ("top_ring_mom_0_khz", "top_ring_field_khz", "top_ring_mom_0_tap_khz")),
            "top_hot": min(metrics["top_ring_mom_85_khz"], metrics["top_hi_mom_85_khz"]),
            "bottom_cold": min(metrics["bot_lo_field_0_khz"], metrics["bot_lo_field_0_vhi_khz"]),
            "bottom_hot": min(metrics["bot_lo_field_85_khz"], metrics["bot_lo_field_85_vhi_khz"]),
        }

    # No hole in the band where many capacitor bits change at once: the lowest frequency of code c lies below the highest one of code c + 1
    steps = [(15, 16), (31, 32)]
    hole = run_jobs([("fp_lqmin", "hi", "tt", 27.0, 1.20, c, MOM_K["top"], None, "nom", None, RF_SENS_TSTOP_S, (0, 1), {"n_high": n})
                     for a, b in steps for c, n in ((a, 0), (b, 511))])
    overlap = [int(round((float(hole[2 * k + 1]["f"]) - float(hole[2 * k]["f"])) / 1e3)) if hole[2 * k] and hole[2 * k + 1] else -999999 for k in range(len(steps))]
    metrics["code_overlap_min_khz"] = min(overlap)
    metrics["tuning_points_ok"] = pts_ok
    if all(r is not None for r in crit_res):
        metrics["tuning_range_measured"] = 1
    metrics["rf_eval_stage"] = 1
    if pts_ok == len(crit_jobs) and min(overlap) >= RF_OVERLAP_MIN_KHZ:
        checks["tuning_range"] = "Pass"

    # 2. Startup margin on lowest-L*Q coil fp_lqmin (L=1.417 nH, Q=2.826) at SS 1.08 V across {-40, 0, 85} C
    # plus multi-corner verification across TT, SF, FS with I_tail at its MINIMUM (-130 uA).
    ss_temps = (-40.0, 0.0, 85.0)
    endpoint_jobs = []
    for t_ss in ss_temps:
        endpoint_jobs.append(("fp_lqmin", "hi", "ss", t_ss, 1.08, 0,  MOM_K["nom"], None, "min", None, RF_SENS_TSTOP_S))
        endpoint_jobs.append(("fp_lqmin", "hi", "ss", t_ss, 1.08, RF_CODE_HI, MOM_K["nom"], None, "min", None, RF_SENS_TSTOP_S))

    with ThreadPoolExecutor(max_workers=RF_SIM_WORKERS) as pool:
        ep_res = list(pool.map(sim_dco, endpoint_jobs))

    # 1/f^2 is linear in bank capacitance: predict code within +-1 LSB and evaluate {c-1, c, c+1} in parallel
    cand_codes_by_t: dict[float, list[int]] = {}
    for idx, t_ss in enumerate(ss_temps):
        r0 = ep_res[2 * idx]
        r63 = ep_res[2 * idx + 1]
        if r0 is None or r63 is None or not (r0["osc"] and r63["osc"]):
            return checks, metrics, {"idd_ua": max(1, max_idd_ua)}
        f0, f63 = float(r0["f"]), float(r63["f"])
        if not (f0 >= target_hz >= f63):
            metrics["rf_eval_stage"] = 2
            return checks, metrics, {"idd_ua": max(1, max_idd_ua)}
        y0, y63, yt = 1.0 / (f0 * f0), 1.0 / (f63 * f63), 1.0 / (target_hz * target_hz)
        c_est = int(round(RF_CODE_HI * (yt - y0) / (y63 - y0)))
        c_est = max(0, min(63, c_est))
        cands = sorted({max(0, c_est - 1), c_est, min(63, c_est + 1)})
        cand_codes_by_t[t_ss] = cands

    refine_jobs = [
        ("fp_lqmin", "hi", "ss", t_ss, 1.08, c, MOM_K["nom"], None, "min", None, RF_SENS_TSTOP_S)
        for t_ss in ss_temps for c in cand_codes_by_t[t_ss]
    ]
    with ThreadPoolExecutor(max_workers=RF_SIM_WORKERS) as pool:
        ref_res = list(pool.map(sim_dco, refine_jobs))

    locked_code: dict[float, int] = {}
    su_amp_ok = True
    cursor = 0
    for t_ss in ss_temps:
        cands = cand_codes_by_t[t_ss]
        best_c = None
        best_df = 1e18
        best_r = None
        for c in cands:
            rr = ref_res[cursor]
            cursor += 1
            if rr is not None and rr["osc"]:
                max_idd_ua = max(max_idd_ua, int(math.ceil(float(rr["idd_a"]) * 1e6)))
                df = abs(float(rr["f"]) - target_hz)
                if df < best_df:
                    best_df = df
                    best_c = c
                    best_r = rr
        if best_c is None or best_r is None:
            metrics["rf_eval_stage"] = 3
            return checks, metrics, {"idd_ua": max(1, max_idd_ua)}
        if float(best_r["amp"]) * 1000.0 < must["osc_amp_mv_min"]:
            su_amp_ok = False
        locked_code[t_ss] = best_c

    def drive_check(r_tt: dict | None) -> None:
        # 2b. The divider on the real oscillator: ratio 8 at the weakest and the fastest points, and at both ends of its reference current.
        # Little current with small load resistors is the weak side (loop gain of the latches), much current with large ones the other (headroom).
        drive_jobs = [
            ("fp_lqmin", "hi", "ss", 85.0, 1.08, locked_code[85.0], MOM_K["nom"], None, "min", None, RF_EDGE_TSTOP_S, (0, 1), {"idiv": RF_IDIV_MIN_A, "res": "res_bcs"}),
            ("fp_lqmin", "hi", "ss", 85.0, 1.08, locked_code[85.0], MOM_K["nom"], None, "min", None, RF_EDGE_TSTOP_S, (0, 1), {"idiv": RF_IDIV_MAX_A, "res": "res_wcs"}),
            ("fp_lqmin", "hi", "ss", -40.0, 1.08, locked_code[-40.0], MOM_K["nom"], None, "min", None, RF_EDGE_TSTOP_S, (0, 1), {"idiv": RF_IDIV_MIN_A, "res": "res_bcs"}),
            ("fp_ring", "hi", "ff", -40.0, 1.32, 0, MOM_K["top"], None, "max", None, RF_EDGE_TSTOP_S, (1, 1), {"idiv": RF_IDIV_MIN_A, "res": "res_bcs"}),
        ]
        with ThreadPoolExecutor(max_workers=RF_SIM_WORKERS) as pool:
            drive_res = list(pool.map(sim_dco, drive_jobs))
        drive_all = [*drive_res, r_tt, crit_res[0], crit_res[7]]
        if all(r is not None and bool(r["osc"]) for r in drive_all):
            ratios = [float(r["ratio"]) for r in drive_all]
            metrics["divider_ratio_min_permille"] = int(round(min(ratios) * 1000.0))
            metrics["divider_ratio_max_permille"] = int(round(max(ratios) * 1000.0))
            if all(abs(x - 8.0) <= 0.08 for x in ratios):
                checks["divider_drive"] = "Pass"

    if RF_POST_ONLY:
        q_lim = RF_COILS["fp_lqmin"][1] / (float(must["startup_margin_permille_min"]) / 1000.0)
        res_q = run_jobs([("fp_lqmin", "hi", "ss", t_ss, 1.08, locked_code[t_ss], MOM_K["nom"], q_lim, "min", None) for t_ss in ss_temps]
                         + [("fp_lqmin", "hi", "tt", 27.0, 1.20, 32, MOM_K["nom"], None, "min", None)])
        metrics["startup_measured"] = 1
        if su_amp_ok and all(r is not None and bool(r["osc"]) for r in res_q):
            checks["startup"] = "Pass"
        drive_check(res_q[-1])
        return checks, metrics, {"idd_ua": max(1, max_idd_ua)}

    # Check TT/SF/FS corners at required startup threshold Q_req = Q_coil / (startup_margin_min / 1000)
    # at the minimum bias-window end, and measure K_VDD at target_hz across all reaching coarse codes at
    # SS 85 C 1.08 V +- 10 mV with bias pins held fixed at the 1.08 V operating point
    # (worst-case headroom corner: studies/option_b/results/laid_kvdd37_w10.json & iter5/design.md).
    q_coil_lqmin = RF_COILS["fp_lqmin"][1]
    q_req_other = q_coil_lqmin / (float(must["startup_margin_permille_min"]) / 1000.0)
    c_ss85 = locked_code[85.0]

    aux_jobs = [
        ("fp_lqmin", "hi", "tt", 27.0, 1.20, 32, MOM_K["nom"], None, "min", None),
        ("fp_lqmin", "hi", "sf", 85.0, 1.08, c_ss85, MOM_K["nom"], q_req_other, "min", None),
        ("fp_lqmin", "hi", "fs", 85.0, 1.08, c_ss85, MOM_K["nom"], q_req_other, "min", None),
    ]
    with ThreadPoolExecutor(max_workers=RF_SIM_WORKERS) as pool:
        r_tt, r_sf, r_fs = list(pool.map(sim_dco, aux_jobs))

    if r_tt is not None:
        max_idd_ua = max(max_idd_ua, int(math.ceil(float(r_tt["idd_a"]) * 1e6)))

    other_corners_ok = (
        r_tt is not None and bool(r_tt["osc"]) and float(r_tt["amp"]) * 1000.0 >= must["osc_amp_mv_min"]
        and r_sf is not None and bool(r_sf["osc"])
        and r_fs is not None and bool(r_fs["osc"])
    )

    ss_hot_kvdd = kvdd_at_target([("ss", 85.0, 1.08, "min", float(ep_res[4]["f"]), float(ep_res[5]["f"]))])[("ss", 85.0, 1.08)]
    metrics["kvdd_ss_hot_codes"] = len(ss_hot_kvdd)
    metrics["lock_units_high_max"] = lock_n.get(("ss", 85.0, 1.08), 0)
    if ss_hot_kvdd:
        worst_c_ss85, _, _, worst_k_ss85_hz = max(ss_hot_kvdd, key=lambda row: row[3])
        kvdd_khz = int(round(worst_k_ss85_hz / 1e3))
        metrics["kvdd_khz_per_v"] = kvdd_khz
        metrics["kvdd_ss_hot_mhz_per_v"] = int(round(worst_k_ss85_hz / 1e6))
        metrics["kvdd_ss_hot_code"] = worst_c_ss85
        metrics["kvdd_measured"] = 1
        if kvdd_khz <= must["kvdd_khz_per_v_max"]:
            checks["kvdd"] = "Pass"

    # Critical Q in [1.5, 2.5] at SS {-40, 0, 85} C, 1.08 V: two rounds with four values each on a logarithmic scale (steps of 2.1 %)
    lo_map = {t_ss: RF_QCRIT_LO for t_ss in ss_temps}
    hi_map = {t_ss: RF_QCRIT_HI for t_ss in ss_temps}
    metrics["rf_eval_stage"] = 4
    qcrit_done: dict[float, float] = {}
    q_points: dict[float, list] = {t_ss: [] for t_ss in ss_temps}
    hi_ok = True
    for rnd in range(RF_QCRIT_ROUNDS):
        grid = {t_ss: [lo_map[t_ss] * (hi_map[t_ss] / lo_map[t_ss]) ** (k / RF_QCRIT_PARTS) for k in range(RF_QCRIT_PARTS + 1)] for t_ss in ss_temps}
        pick = range(RF_QCRIT_PARTS + 1) if rnd == 0 else range(1, RF_QCRIT_PARTS)
        jobs_q = [(t_ss, k) for t_ss in ss_temps if t_ss not in qcrit_done for k in pick]
        res_q = run_jobs([("fp_lqmin", "hi", "ss", t_ss, 1.08, locked_code[t_ss], MOM_K["nom"], grid[t_ss][k], "min", None) for t_ss, k in jobs_q])
        alive = {j: r is not None and bool(r["osc"]) for j, r in zip(jobs_q, res_q)}
        for (t_ss, k), ok_q in alive.items():
            q_points[t_ss].append((grid[t_ss][k], ok_q))
        for t_ss in ss_temps:
            if t_ss in qcrit_done:
                continue
            if rnd == 0 and not alive[(t_ss, RF_QCRIT_PARTS)]:
                hi_ok = False
                break
            # the lowest Q from which every higher value oscillates
            k_ok = RF_QCRIT_PARTS
            while k_ok - 1 in pick and alive[(t_ss, k_ok - 1)]:
                k_ok -= 1
            if k_ok == 0:
                qcrit_done[t_ss] = RF_QCRIT_LO
            else:
                hi_map[t_ss], lo_map[t_ss] = grid[t_ss][k_ok], grid[t_ss][k_ok - 1]
        if not hi_ok:
            break

    if hi_ok:
        for t_ss in ss_temps:
            qcrit_done.setdefault(t_ss, hi_map[t_ss])

        margins_pm = {t_ss: calc.startup_margin(q_coil_lqmin, q_points[t_ss]) for t_ss in ss_temps}
        evidence.VALUES["SP-STARTUP"] = {"ss_m40": margins_pm[-40.0], "ss_0": margins_pm[0.0], "ss_85": margins_pm[85.0]}
        at_limit = run_jobs([("fp_lqmin", "hi", "ss", t_ss, 1.08, locked_code[t_ss], MOM_K["nom"], q_req_other, "min", None) for t_ss in ss_temps])
        limit_ok = all(r is not None and bool(r["osc"]) for r in at_limit)
        metrics["startup_at_limit_ok"] = int(limit_ok)
        metrics["startup_ss_m40_permille"] = margins_pm[-40.0]
        metrics["startup_ss_0_permille"] = margins_pm[0.0]
        metrics["startup_ss_85_permille"] = margins_pm[85.0]
        worst_pm = min(margins_pm.values())
        metrics["startup_margin_permille"] = worst_pm
        metrics["startup_measured"] = 1
        metrics["rf_eval_stage"] = 5
        if su_amp_ok and other_corners_ok and limit_ok:
            checks["startup"] = "Pass"

    drive_check(r_tt)

    # 3. Corner/temperature held-gate |df/dV| (+-4 mV) and K_VDD (+-10 mV) sensitivity table
    # on coil fp_lqmin with nominal MOM using 100 ns transients (source: iteration 4 coordinator measurement).
    gate_sens_specs = (
        ("ff", -40.0, 1.32, "gate_sens_ff_cold_mhz_per_v", "gate_sens_mhz_per_v_max_ff_cold"),
        ("tt", -40.0, 1.32, "gate_sens_tt_cold_mhz_per_v", "gate_sens_mhz_per_v_max_tt_cold"),
        ("sf", -40.0, 1.32, "gate_sens_sf_cold_mhz_per_v", "gate_sens_mhz_per_v_max_sf_cold"),
        ("fs", -40.0, 1.32, "gate_sens_fs_cold_mhz_per_v", "gate_sens_mhz_per_v_max_fs_cold"),
        ("ss", -40.0, 1.32, "gate_sens_ss_cold_mhz_per_v", "gate_sens_mhz_per_v_max_ss_cold"),
        ("tt",  27.0, 1.20, "gate_sens_tt_room_mhz_per_v", "gate_sens_mhz_per_v_max_tt_room"),
        ("ff",  85.0, 1.32, "gate_sens_ff_hot_mhz_per_v",  "gate_sens_mhz_per_v_max_ff_hot"),
        ("ss",  85.0, 1.08, "gate_sens_ss_hot_mhz_per_v",  "gate_sens_mhz_per_v_max_ss_hot"),
        # W_bias_sch.hold_drift uses these three limits, too; nothing measured them before 2026-12-30
        ("tt",  85.0, 1.32, "gate_sens_tt_hot_mhz_per_v",  "gate_sens_mhz_per_v_max_tt_hot"),
        ("sf",  85.0, 1.32, "gate_sens_sf_hot_mhz_per_v",  "gate_sens_mhz_per_v_max_sf_hot"),
        ("fs",  85.0, 1.32, "gate_sens_fs_hot_mhz_per_v",  "gate_sens_mhz_per_v_max_fs_hot"),
    )
    kvdd_extra_specs = (
        ("ss", -40.0, 1.08, "kvdd_ss_cold_mhz_per_v", "kvdd_ss_cold_code", "kvdd_mhz_per_v_max_ss"),
        ("ff", -40.0, 1.32, "kvdd_ff_cold_mhz_per_v", "kvdd_ff_cold_code", "kvdd_mhz_per_v_max_other_cold"),
        ("sf", -40.0, 1.32, "kvdd_sf_cold_mhz_per_v", "kvdd_sf_cold_code", "kvdd_mhz_per_v_max_other_cold"),
        ("ff",  85.0, 1.08, "kvdd_ff_hot_mhz_per_v",  "kvdd_ff_hot_code",  "kvdd_mhz_per_v_max_other"),
        ("fs",  85.0, 1.08, "kvdd_fs_hot_mhz_per_v",  "kvdd_fs_hot_code",  "kvdd_mhz_per_v_max_other"),
        ("sf",  85.0, 1.08, "kvdd_sf_hot_mhz_per_v",  "kvdd_sf_hot_code",  "kvdd_mhz_per_v_max_other"),
        ("tt",  85.0, 1.08, "kvdd_tt_hot_mhz_per_v",  "kvdd_tt_hot_code",  "kvdd_mhz_per_v_max_other"),
    )

    # Reuse end-code pairs (0 and 63) already simulated on fp_lqmin/nom for (ss, -40, 1.08) and (ss, 85, 1.08);
    # simulate end codes 0 and 63 (100 ns) for the remaining 7 PVT points (1/f^2 linear in code).
    def _code_from_ends(r0: dict | None, r63: dict | None) -> int | None:
        if r0 is None or r63 is None or not (r0["osc"] and r63["osc"]):
            return None
        f0, f63 = float(r0["f"]), float(r63["f"])
        if f0 <= 0.0 or f63 <= 0.0 or f0 == f63:
            return None
        y0, y63, yt = 1.0 / (f0 * f0), 1.0 / (f63 * f63), 1.0 / (target_hz * target_hz)
        return max(0, min(63, int(round(RF_CODE_HI * (yt - y0) / (y63 - y0)))))

    sens_codes: dict[tuple[str, float, float], int] = {}
    sens_end_pairs: dict[tuple[str, float, float], tuple[tuple[int, float], tuple[int, float]]] = {}
    c_ss_m40 = _code_from_ends(ep_res[0], ep_res[1])
    c_ss_85 = _code_from_ends(ep_res[4], ep_res[5])
    if c_ss_m40 is not None:
        sens_codes[("ss", -40.0, 1.08)] = c_ss_m40
        sens_end_pairs[("ss", -40.0, 1.08)] = ((0, float(ep_res[0]["f"])), (RF_CODE_HI, float(ep_res[1]["f"])))
    if c_ss_85 is not None:
        sens_codes[("ss",  85.0, 1.08)] = c_ss_85
        sens_end_pairs[("ss",  85.0, 1.08)] = ((0, float(ep_res[4]["f"])), (RF_CODE_HI, float(ep_res[5]["f"])))
    sens_ep_ok = (c_ss_m40 is not None and c_ss_85 is not None)

    sens_ep_pts = [
        ("tt",  27.0, 1.20),
        ("ff", -40.0, 1.32),
        ("tt", -40.0, 1.32),
        ("sf", -40.0, 1.32),
        ("fs", -40.0, 1.32),
        ("ss", -40.0, 1.32),
        ("ff",  85.0, 1.32),
        ("ff",  85.0, 1.08),
        ("fs",  85.0, 1.08),
        ("sf",  85.0, 1.08),
        ("tt",  85.0, 1.08),
        ("fs",  85.0, 1.32),
        ("tt",  85.0, 1.32),
        ("sf",  85.0, 1.32),
        ("ss",  85.0, 1.32),
        ("ff", -40.0, 1.08),
        ("tt", -40.0, 1.08),
        ("sf", -40.0, 1.08),
        ("fs", -40.0, 1.08),
    ]
    sens_ep_jobs = []
    for c_s, t_s, v_s in sens_ep_pts:
        sens_ep_jobs.append(("fp_lqmin", "hi", c_s, t_s, v_s, 0,  MOM_K["nom"], None, "nom", None, RF_SENS_TSTOP_S))
        sens_ep_jobs.append(("fp_lqmin", "hi", c_s, t_s, v_s, RF_CODE_HI, MOM_K["nom"], None, "nom", None, RF_SENS_TSTOP_S))

    with ThreadPoolExecutor(max_workers=RF_SIM_WORKERS) as pool:
        sens_ep_res = list(pool.map(sim_dco, sens_ep_jobs))

    for idx, pt in enumerate(sens_ep_pts):
        r0 = sens_ep_res[2 * idx]
        r63 = sens_ep_res[2 * idx + 1]
        c_est = _code_from_ends(r0, r63)
        if c_est is None:
            if pt != ("tt", 27.0, 1.20):
                sens_ep_ok = False
            continue
        for rr in (r0, r63):
            max_idd_ua = max(max_idd_ua, int(math.ceil(float(rr["idd_a"]) * 1e6)))
        sens_codes[pt] = c_est
        sens_end_pairs[pt] = ((0, float(r0["f"])), (RF_CODE_HI, float(r63["f"])))

    # 3b. Individual fine control lines (f4=16 units, ft8=32 units, full 255-unit upper half), modulation bank
    # (mt21..mt0, 0 vs 22 high), and ua[0] mod_ovr span (0..VDD through 330 Ohm with sw0_en=VDD) across
    # TT 27 C 1.2 V, SS 85 C 1.08 V, and FF -40 C 1.32 V on fp_lqmin/hi/nom at 1/f^2 coarse code.
    # Limits: fine_unit in [25, 70] kHz (RTL lock loop verified 30..70 kHz, coordinator open item down to 25 kHz;
    # iter5/design.md fine unit down to ~25 kHz), mod_unit in [23, 60] kHz (only there the gain trim reaches 225..275 kHz deviation),
    # line_16 within 16*fine_unit +-25%, line_32 within 32*fine_unit +-25%, ovr_span >= 250 kHz (Findings I5-03, I5-08).
    # Note: measure_dco_waveform LSQ zero-crossing fit over [50, 100] ns has <0.2 Hz quantization error (<< 5 kHz),
    # so RF_SENS_TSTOP_S (100 ns) is used.
    fm_corners = (
        ("tt",  27.0, 1.20),
        ("ss",  85.0, 1.08),
        ("ff", -40.0, 1.32),
    )
    fm_point_opts = (
        {"n_high": 256},
        {"n_high": 256 + 16},
        {"n_high": 256 + 32},
        {"n_high": 256 + 255},
        {"n_high": 256, "mod": 0},
        {"n_high": 256, "mod": 22},
        {"n_high": 256, "ovr": 0.0},
        {"n_high": 256, "ovr": 1.0},
    )
    # The step of one modulation line at every end of corner, temperature and supply (20 points) and at the nominal one; three of them are among fm_corners
    step_pts = {f"{c}_{'m40' if t < 0 else int(t)}_{int(round(1000 * v))}": (c, t, v) for c in ("tt", "ss", "ff", "sf", "fs") for t in (-40.0, 85.0) for v in (1.08, 1.32)
                if (c, t, v) not in fm_corners}
    if all(pt in sens_codes for pt in (*fm_corners, *step_pts.values())):
        st_res = run_jobs([("fp_lqmin", "hi", *pt, sens_codes[pt], MOM_K["nom"], None, "nom", None, RF_SENS_TSTOP_S, (0, 1), {"n_high": 256, "mod": m})
                           for pt in step_pts.values() for m in (0, 22)])
        fm_jobs = [
            ("fp_lqmin", "hi", c_fm, t_fm, v_fm, sens_codes[(c_fm, t_fm, v_fm)], MOM_K["nom"], None, "nom", None, RF_SENS_TSTOP_S, (0, 1), opts)
            for c_fm, t_fm, v_fm in fm_corners
            for opts in fm_point_opts
        ]
        with ThreadPoolExecutor(max_workers=RF_SIM_WORKERS) as pool:
            fm_res = list(pool.map(sim_dco, fm_jobs))
        for rr in fm_res:
            if rr is not None and bool(rr["osc"]):
                max_idd_ua = max(max_idd_ua, int(math.ceil(float(rr["idd_a"]) * 1e6)))
        if all(rr is not None and bool(rr["osc"]) for rr in (*fm_res, *st_res)):
            steps_hz: dict[str, int] = {}
            fine_units: list[float] = []
            line_16s: list[float] = []
            line_32s: list[float] = []
            mod_units: list[float] = []
            ovr_spans: list[float] = []
            fm_pass = True
            n_pts_fm = len(fm_point_opts)
            for idx_fm in range(len(fm_corners)):
                blk = [float(fm_res[idx_fm * n_pts_fm + j]["f"]) / 1e3 for j in range(n_pts_fm)]
                f256, f272, f288, f511, fm0, fm22, fovr0, fovr1 = blk
                fu = (f511 - f256) / 255.0
                l16 = f272 - f256
                l32 = f288 - f256
                steps_hz[("tt_27_1200", "ss_85_1080", "ff_m40_1320")[idx_fm]] = calc.line_step_hz(1e3 * fm0, 1e3 * fm22)
                mu = steps_hz[("tt_27_1200", "ss_85_1080", "ff_m40_1320")[idx_fm]] / 1e3
                osp = fovr1 - fovr0
                fine_units.append(fu)
                line_16s.append(l16)
                line_32s.append(l32)
                mod_units.append(mu)
                ovr_spans.append(osp)
                if not (float(must["fine_unit_khz_min"]) <= fu <= float(must["fine_unit_khz_max"])):
                    fm_pass = False
                if not (float(must["mod_unit_khz_min"]) <= mu <= float(must["mod_unit_khz_max"])):
                    fm_pass = False
                if not ((1.0 - RF_FINE_WEIGHT_TOL) * 16.0 * fu <= l16 <= (1.0 + RF_FINE_WEIGHT_TOL) * 16.0 * fu):
                    fm_pass = False
                if not ((1.0 - RF_FINE_WEIGHT_TOL) * 32.0 * fu <= l32 <= (1.0 + RF_FINE_WEIGHT_TOL) * 32.0 * fu):
                    fm_pass = False
                if not (osp >= float(must["ovr_span_khz_min"])):
                    fm_pass = False
            for k_st, name in enumerate(step_pts):
                steps_hz[name] = calc.line_step_hz(float(st_res[2 * k_st]["f"]), float(st_res[2 * k_st + 1]["f"]))
                mod_units.append(steps_hz[name] / 1e3)
            if not all(1000 * int(must["mod_unit_khz_min"]) <= v <= 1000 * int(must["mod_unit_khz_max"]) for v in steps_hz.values()):
                fm_pass = False
            evidence.VALUES["SP-MODSTEP"] = steps_hz
            metrics["fine_mod_lines_measured"] = 1
            metrics["fine_unit_min_khz"] = int(round(min(fine_units)))
            metrics["fine_unit_max_khz"] = int(round(max(fine_units)))
            metrics["line_16_min_khz"] = int(round(min(line_16s)))
            metrics["line_16_max_khz"] = int(round(max(line_16s)))
            metrics["line_32_min_khz"] = int(round(min(line_32s)))
            metrics["line_32_max_khz"] = int(round(max(line_32s)))
            metrics["mod_unit_min_khz"] = int(round(min(mod_units)))
            metrics["mod_unit_max_khz"] = int(round(max(mod_units)))
            metrics["ovr_span_min_khz"] = int(round(min(ovr_spans)))
            metrics["ovr_span_max_khz"] = int(round(max(ovr_spans)))
            if fm_pass:
                checks["fine_mod_lines"] = "Pass"

    if sens_ep_ok:
        sens_pert_jobs = []
        for c_s, t_s, v_s, _, _ in gate_sens_specs:
            vhold_0 = get_bias_end(c_s, t_s, v_s, "nom")
            if vhold_0 is None:
                sens_ep_ok = False
                break
            code_s = sens_codes[(c_s, t_s, v_s)]
            sens_pert_jobs.append(("fp_lqmin", "hi", c_s, t_s, v_s, code_s, MOM_K["nom"], None, "nom", vhold_0 - RF_GATE_SENS_DV_V, RF_SENS_TSTOP_S))
            sens_pert_jobs.append(("fp_lqmin", "hi", c_s, t_s, v_s, code_s, MOM_K["nom"], None, "nom", vhold_0 + RF_GATE_SENS_DV_V, RF_SENS_TSTOP_S))

    if sens_ep_ok:
        with ThreadPoolExecutor(max_workers=RF_SIM_WORKERS) as pool:
            sens_pert_res = list(pool.map(sim_dco, sens_pert_jobs))

        all_meas_ok = bool(ss_hot_kvdd)
        all_lim_ok = True

        if ss_hot_kvdd and metrics["kvdd_ss_hot_mhz_per_v"] > must["kvdd_mhz_per_v_max_ss"]:
            all_lim_ok = False

        for idx, (_, _, _, m_key, lim_key) in enumerate(gate_sens_specs):
            rl = sens_pert_res[2 * idx]
            rh = sens_pert_res[2 * idx + 1]
            if rl is None or rh is None or not (rl["osc"] and rh["osc"]):
                all_meas_ok = False
                continue
            dfdv_mhz = int(round(abs(float(rh["f"]) - float(rl["f"])) / (2.0 * RF_GATE_SENS_DV_V) / 1e6))
            metrics[m_key] = dfdv_mhz
            if dfdv_mhz > must[lim_key]:
                all_lim_ok = False

        kv_all = kvdd_at_target([(c_s, t_s, v_s, "nom", sens_end_pairs[(c_s, t_s, v_s)][0][1], sens_end_pairs[(c_s, t_s, v_s)][1][1])
                                 for c_s, t_s, v_s, *_ in kvdd_extra_specs])
        for c_s, t_s, v_s, m_key, code_key, lim_key in kvdd_extra_specs:
            kv_rows = kv_all[(c_s, t_s, v_s)]
            if not kv_rows:
                all_meas_ok = False
                continue
            worst_c, _, _, worst_k_hz = max(kv_rows, key=lambda row: row[3])
            kvdd_mhz = int(round(worst_k_hz / 1e6))
            metrics[m_key] = kvdd_mhz
            metrics[code_key] = worst_c
            if kvdd_mhz > must[lim_key]:
                all_lim_ok = False

        # 3c. Drift by the low-frequency noise of the pair itself (finding I4-01), P0 method: frequency per volt in the gate of one half of the pair,
        # times its gate-referred noise at half the current; two halves of each type, uncorrelated.  rms over 208 us; the limits are inputs of W_bias_sch.
        # Three of the seven corners of 3. are the largest (all seven with a fixed gate: 1.50 1.08 1.17 1.00 0.69 / 2.16 0.71 kHz).  The offset steps with the
        # tail gate isolated: the common source moves with the offset and pulls the gate, which adds up to a quarter (second review, N2).
        pn_pts = (("ff", -40.0, 1.32), ("sf", -40.0, 1.32), ("ff", 85.0, 1.32), ("ss", 85.0, 1.08))
        pn_kinds = ("lv_nmos", "lv_pmos")
        pn_res = run_jobs([("fp_lqmin", "hi", *pt, sens_codes[pt], MOM_K["nom"], None, "nom", None, RF_SENS_TSTOP_S, (0, 1), {f"vos_{k}": s * RF_PAIR_DV_V, "held": 0.0})
                           for pt in pn_pts for k in pn_kinds for s in (1.0, -1.0)])
        for i_pt, pt in enumerate(pn_pts):
            var = 0.0
            for i_k, kind in enumerate(pn_kinds):
                r1, r2 = pn_res[4 * i_pt + 2 * i_k : 4 * i_pt + 2 * i_k + 2]
                ok_r = r1 is not None and r2 is not None and bool(r1["osc"]) and bool(r2["osc"])
                psd = _pair_noise(pdk, sp_text, kind, 0.25 * (float(r1["idd_a"]) + float(r2["idd_a"])), pt[0], pt[1]) if ok_r else None
                if psd is None:
                    all_meas_ok = False
                    continue
                k_hz = (float(r1["f"]) - float(r2["f"])) / (2.0 * RF_PAIR_DV_V)
                y = [2.0 * k_hz**2 * s_v * _drift_weight(f, BLE_T_PKT_S) for f, s_v in psd]
                var += sum(0.5 * (y[j] + y[j + 1]) * (psd[j + 1][0] - psd[j][0]) for j in range(len(y) - 1))
            band = _pair_band(pt[0], pt[1])
            rms_hz = int(math.ceil(math.sqrt(var)))
            metrics[f"pair_drift_rms_{band}_hz"] = max(metrics[f"pair_drift_rms_{band}_hz"], rms_hz)
            if rms_hz > must[f"pair_drift_rms_hz_max_{band}"]:
                all_lim_ok = False

        # 3d. Temperature coefficient with the gate fixed as in hold (the loop cannot follow inside a packet); the limits are inputs of W_bias_sch
        tc_pts = (("ss", -40.0, 1.08, "m40"), ("ff", -40.0, 1.32, "m40"), ("tt", 27.0, 1.20, "27"), ("ff", 85.0, 1.32, "85"), ("ss", 85.0, 1.08, "85"))
        tc_res = run_jobs([("fp_lqmin", "hi", c_s, t_s + s * RF_HELD_TC_DT_K, v_s, sens_codes[(c_s, t_s, v_s)], MOM_K["nom"], None, "nom", get_bias_end(c_s, t_s, v_s, "nom"),
                            RF_SENS_TSTOP_S) for c_s, t_s, v_s, _ in tc_pts for s in (1.0, -1.0)])
        for i_tc, (_, _, _, band) in enumerate(tc_pts):
            r1, r2 = tc_res[2 * i_tc], tc_res[2 * i_tc + 1]
            if r1 is None or r2 is None or not (bool(r1["osc"]) and bool(r2["osc"])):
                all_meas_ok = False
                continue
            tc = int(math.ceil(abs(float(r1["f"]) - float(r2["f"])) / (2.0 * RF_HELD_TC_DT_K) / 1e3))
            metrics[f"held_tc_{band}_khz_per_k"] = max(metrics[f"held_tc_{band}_khz_per_k"], tc)
            if tc > must[f"held_tc_khz_per_k_max_{band}"]:
                all_lim_ok = False

        if all_meas_ok:
            metrics["sensitivity_measured"] = 1
            metrics["rf_eval_stage"] = 6
            if all_lim_ok:
                checks["sensitivity"] = "Pass"

    # W_dig_rtl.lock_window proves the lock only for coarse steps of up to RF_LOCK_N_MAX - RF_LOCK_N_BASE fine units (review finding 12)
    metrics["lock_units_high_max"] = max(lock_n.values(), default=0)
    if not 0 < metrics["lock_units_high_max"] <= RF_LOCK_N_MAX:
        checks["fine_mod_lines"] = "Fail"

    return checks, metrics, {"idd_ua": max(1, max_idd_ua)}


def _bias_ref_itail(pdk: Path, corner: str, temp: float, vdd: float) -> float | None:
    """Compute agreed interface reference itail_ua (at cs=0.5 V) from verify/interface/bias_ref.spice by .op."""
    op = _bias_ref_op(pdk, corner, temp, vdd)
    if op is None:
        return None
    return op["itail_a"] * 1e6


def _gate_sens_hz_per_v(must: dict, corner: str, temp: float) -> float:
    band = "cold" if temp < 0.0 else "room" if temp <= 27.0 else "hot"
    return float(must[f"gate_sens_mhz_per_v_max_{corner}_{band}"]) * 1.0e6


def _kvdd_hz_per_v(must: dict, corner: str, temp: float) -> float:
    key = "kvdd_mhz_per_v_max_ss" if corner == "ss" else "kvdd_mhz_per_v_max_other_cold" if temp <= 27.0 else "kvdd_mhz_per_v_max_other"
    return float(must[key]) * 1.0e6


def _pair_band(corner: str, temp: float) -> str:
    return "cold" if temp <= 27.0 else "ss_hot" if corner == "ss" else "hot"


def _held_tc_khz_per_k(must: dict, temp: float) -> float:
    return float(must["held_tc_khz_per_k_max_" + ("m40" if temp < 0.0 else "27" if temp <= 27.0 else "85")])


def _eval_bias_sch(
    scope_files: list[Path],
    must: dict,
    pdk: Path | None,
    area_limit_um2: int,
) -> tuple[dict, dict, dict]:
    checks = {"settling": "Fail", "hold_drift": "Fail", "reference_out": "Fail", "area_estimate": "Fail"}
    metrics = {
        "dut_valid": 0,
        "pdk_ready": int(pdk is not None),
        "device_body_area_um2": 0,
        "area_estimate_um2": 0,
        "area_limit_um2": max(0, int(area_limit_um2)),
        "tail_differences": 0,
        "hold_cap_ff": 0,
        "op_points_checked": 0,
        "op_points_passed": 0,
        "itail_delta_ref_min_ua": 0,
        "itail_delta_ref_max_ua": 0,
        "ibias_div_min_ua": 0,
        "ibias_div_max_ua": 0,
        "off_tail_na": 0,
        "off_vtail_mv": 0,
        "worst_settle_ns": 0,
        "worst_open_step_khz": 0,
        "drift_leak_pkt_hz": 0,
        "drift_photo_pkt_hz": 0,
        "drift_noise_pkt_hz": 0,
        "drift_thermal_pkt_hz": 0,
        "drift_supply_step_hz": 0,
        "drift_pair_noise_pkt_hz": 0,
        "hold_follow_permille": 0,
        "hold_follow_model_permille": 0,
        "drift_packets_simulated": 0,
        "drift_worst_case": 0,
        "worst_packet_drift_hz": 0,
        "drift_at_1pa_khz": 0,
        "worst_rate_50us_hz": 0,
    }
    sp_path = scope_files[0]
    ok, sp_text, _ = olib.validate_spice_subckt(sp_path, "bias_sh", BIAS_PORTS, allow_local=True)
    if ok:
        metrics["dut_valid"] = 1
        _apply_sch_area_estimate(sp_text, "bias_sh", must, pdk, area_limit_um2, checks, metrics)
        metrics["tail_differences"] = _bias_tail_errors(sp_text)
        ok = metrics["tail_differences"] == 0                    # W_rf_sch simulates one fixed tail; another one here would go unnoticed
    if not ok or pdk is None or shutil.which("ngspice") is None:
        return checks, metrics, {"idd_ua": 0}

    # Full 30-point .op interface grid: all 5 corners x (-40, 27, 85 C) x (1.08, 1.32 V)
    # checking tail current (cs = 0.5 V) against the bias_ref.spice window in contract.json.
    op_grid = [
        (c, t, v)
        for c in ("tt", "ss", "ff", "sf", "fs")
        for t in (-40.0, 27.0, 85.0)
        for v in (1.08, 1.32)
    ]

    # Worst-case transient & drift points (source: studies/option_b/results/sh.json & iteration 4 coordinator measurement):
    # - (fs, -40 C, 1.08 V) & (fs, -40 C, 1.32 V): slowest hv TG PMOS charging of C_H
    # - (ff, -40 C, 1.32 V), (tt, -40 C, 1.32 V), (sf, -40 C, 1.32 V): maximum cold held-gate sensitivity
    # - (sf, 85 C, 1.08 V): largest opening charge-injection step
    # - (ff, 85 C, 1.32 V): maximum off-state leakage, max I_tail, and max branch I_DD
    # - (ss, 85 C, 1.08 V): maximum K_VDD supply-step sensitivity
    # - (ss, -40 C, 1.08 V): minimum I_tail & minimum headroom
    # - (tt, 27 C, 1.20 V): nominal operating point
    bias_cases = [
        ("tt", 27.0, 1.20),
        ("ss", -40.0, 1.08),
        ("ss", 85.0, 1.08),
        ("ff", -40.0, 1.32),
        ("ff", 85.0, 1.32),
        ("sf", 85.0, 1.08),
        ("fs", -40.0, 1.08),
        ("fs", -40.0, 1.32),
        ("tt", -40.0, 1.32),
        ("sf", -40.0, 1.32),
    ]
    bias_cases += [pt for c in ("tt", "ss", "ff", "sf", "fs") for t in (-40.0, 85.0) for v in (1.08, 1.32) if (pt := (c, t, v)) not in bias_cases]

    all_ref_pts = sorted(set(op_grid) | set(bias_cases))

    def _ref_job(pt: tuple[str, float, float]) -> tuple[tuple[str, float, float], float | None]:
        return pt, _bias_ref_itail(pdk, pt[0], pt[1], pt[2])

    with ThreadPoolExecutor(max_workers=RF_SIM_WORKERS) as pool:
        ref_map_raw = dict(pool.map(_ref_job, all_ref_pts))
    if any(v is None for v in ref_map_raw.values()):
        return checks, metrics, {"idd_ua": 0}
    ref_map: dict[tuple[str, float, float], float] = {
        k: v for k, v in ref_map_raw.items() if v is not None
    }

    def sim_bias_op(pt: tuple[str, float, float]) -> dict | None:
        corner, temp, vdd = pt
        hdr = pdk_config.spice_lib_header(corner, hv=True)
        deck = (
            f"* W_bias_sch .op interface check\n"
            f"{hdr}"
            f".temp {temp}\n"
            f"{sp_text}\n"
            f"VDD vdd 0 {vdd}\n"
            f"VSS vss 0 0\n"
            f"VCS cs 0 {SH_VCS_V}\n"
            f"VG hold_en 0 {vdd}\n"
            f"VEN dco_en 0 {vdd}\n"
            f"{pdk_config.divider_reference_load_lines()}"
            f"XDUT {BIAS_NODES} bias_sh\n"
            f".option gmin=1e-15\n"
            f".control\n"
            f"op\n"
            f"print i(VCS) i(VDD) v(vtail) i(VLD)\n"
            f"quit\n"
            f".endc\n"
            f".end\n"
        )
        out = olib.run_ngspice_stdout(pdk, deck, timeout=30)
        if not out:
            return None
        m_it = re.search(r"^\s*i\(vcs\)\s*=\s*([-+0-9.eE]+)", out, flags=re.MULTILINE | re.IGNORECASE)
        m_id = re.search(r"^\s*i\(vdd\)\s*=\s*([-+0-9.eE]+)", out, flags=re.MULTILINE | re.IGNORECASE)
        m_vt = re.search(r"^\s*v\(vtail\)\s*=\s*([-+0-9.eE]+)", out, flags=re.MULTILINE | re.IGNORECASE)
        m_ld = re.search(r"^\s*i\(vld\)\s*=\s*([-+0-9.eE]+)", out, flags=re.MULTILINE | re.IGNORECASE)
        if not (m_it and m_id and m_vt and m_ld):
            return None
        return {
            "pt": pt,
            "ibias_div_ua": float(m_ld.group(1)) * 1e6,
            "itail_ua": -float(m_it.group(1)) * 1e6,
            "idd_ua": max(0.0, -float(m_id.group(1)) * 1e6),
            "vtail_v": float(m_vt.group(1)),
        }

    with ThreadPoolExecutor(max_workers=RF_SIM_WORKERS) as pool:
        op_res = list(pool.map(sim_bias_op, op_grid))
    if any(r is None for r in op_res):
        return checks, metrics, {"idd_ua": 0}

    # Reference current for the divider over the whole grid, and the tail with the DCO switched off (findings I5-05, I5-06).
    def sim_bias_off(pt: tuple[str, float, float]) -> tuple[float, float] | None:
        corner, temp, vdd = pt
        deck = (
            f"* W_bias_sch, DCO off: dco_en = 0 while the hold switch tracks\n"
            f"{pdk_config.spice_lib_header(corner, hv=True)}"
            f".temp {temp}\n"
            f"{sp_text}\n"
            f"VDD vdd 0 {vdd}\n"
            f"VSS vss 0 0\n"
            f"VCS cs 0 {SH_VCS_V}\n"
            f"VG hold_en 0 {vdd}\n"
            f"VEN dco_en 0 0\n"
            f"{pdk_config.divider_reference_load_lines()}"
            f"XDUT {BIAS_NODES} bias_sh\n"
            f".option gmin=1e-15\n"
            f".control\n"
            f"op\n"
            f"print i(VCS) v(vtail)\n"
            f"quit\n"
            f".endc\n"
            f".end\n"
        )
        out = olib.run_ngspice_stdout(pdk, deck, timeout=30)
        m_i = re.search(r"^\s*i\(vcs\)\s*=\s*([-+0-9.eE]+)", out or "", flags=re.MULTILINE | re.IGNORECASE)
        m_v = re.search(r"^\s*v\(vtail\)\s*=\s*([-+0-9.eE]+)", out or "", flags=re.MULTILINE | re.IGNORECASE)
        return (abs(float(m_i.group(1))), float(m_v.group(1))) if m_i and m_v else None

    off_pts = [("tt", 27.0, 1.20), ("ss", -40.0, 1.08), ("ff", 85.0, 1.32), ("sf", 85.0, 1.32), ("fs", 85.0, 1.32)]
    with ThreadPoolExecutor(max_workers=RF_SIM_WORKERS) as pool:
        off_res = list(pool.map(sim_bias_off, off_pts))
    i_div = [float(r["ibias_div_ua"]) for r in op_res]
    metrics["ibias_div_min_ua"] = int(math.floor(min(i_div)))
    metrics["ibias_div_max_ua"] = int(math.ceil(max(i_div)))
    if all(r is not None for r in off_res):
        metrics["off_tail_na"] = int(math.ceil(max(r[0] for r in off_res) * 1e9))
        metrics["off_vtail_mv"] = int(math.ceil(max(r[1] for r in off_res) * 1e3))
        if (min(i_div) >= must["ibias_div_ua_min"] and max(i_div) <= must["ibias_div_ua_max"]
                and max(r[0] for r in off_res) <= must["off_tail_ua_max"] * 1e-6):
            checks["reference_out"] = "Pass"

    def sim_bias_case(case: tuple[str, float, float]) -> dict | None:
        corner, temp, vdd = case
        hdr = pdk_config.spice_lib_header(corner, hv=True)
        # 1. Transient track (0..1 ms) & hold opening (50 ns edge) per studies/p0_inputs/sim/sh_tb.py
        tran_deck = (
            f"* W_bias_sch transient S/H settling & charge-injection TB (studies/p0_inputs/sim/sh_tb.py)\n"
            f"{hdr}"
            f".temp {temp}\n"
            f"{sp_text}\n"
            f"VDD vdd 0 {vdd}\n"
            f"VSS vss 0 0\n"
            f"VCS cs 0 {SH_VCS_V}\n"
            f"VG hold_en 0 PULSE({vdd} 0 {SH_T_TRACK_S} {SH_T_EDGE_S} {SH_T_EDGE_S} 10 20)\n"
            f"VEN dco_en 0 {vdd}\n"
            f"{pdk_config.divider_reference_load_lines()}"
            f"XDUT {BIAS_NODES} bias_sh\n"
            f".ic v(vtail)=0\n"
            f".option gmin=1e-15 reltol=1e-5 vntol=1e-9 abstol=1e-15\n"
            f".tran 0.5u {SH_T_END_S} 0 2u uic\n"
            f".control\n"
            f"set wr_singlescale\n"
            f"run\n"
            f"wrdata __OUT__ i(VCS) v(vtail) i(VDD)\n"
            f"quit\n"
            f".endc\n"
            f".end\n"
        )
        rows = olib.run_ngspice_deck(pdk, tran_deck, timeout=90)
        if not rows:
            return None

        def interp_col(t_q: float, col: int) -> float:
            if t_q <= rows[0][0]:
                return rows[0][col]
            for k in range(len(rows) - 1):
                t0, t1 = rows[k][0], rows[k + 1][0]
                if t0 <= t_q <= t1:
                    w = (t_q - t0) / (t1 - t0) if t1 > t0 else 0.0
                    return rows[k][col] + w * (rows[k + 1][col] - rows[k][col])
            return rows[-1][col]

        i_pre = -interp_col(SH_T_TRACK_S - 2.0e-6, 1)
        vpre = interp_col(SH_T_TRACK_S - 2.0e-6, 2)
        vhold = interp_col(SH_T_TRACK_S + 5.0e-6, 2)
        idd_branch_a = -interp_col(SH_T_TRACK_S - 2.0e-6, 3)
        if i_pre <= 1e-6:
            return None

        t_set = 0.0
        for r in rows:
            if r[0] < SH_T_TRACK_S - 2.0e-6:
                if abs((-r[1]) / i_pre - 1.0) > 1.0e-3:
                    t_set = r[0]

        gate_sens_hz_per_v = _gate_sens_hz_per_v(must, corner, temp)
        step_khz = abs(vhold - vpre) * gate_sens_hz_per_v / 1e3

        # 2. DC leakage + AC hold-node capacitance measurement with switch open (studies/p0_inputs/sim/sh_tb.py leak_net)
        leak_deck = (
            f"* W_bias_sch hold leakage & C_H measurement\n"
            f"{hdr}"
            f".temp {temp}\n"
            f"{sp_text}\n"
            f"VDD vdd 0 {vdd}\n"
            f"VSS vss 0 0\n"
            f"VCS cs 0 {SH_VCS_V}\n"
            f"VG hold_en 0 0\n"
            f"VEN dco_en 0 {vdd}\n"
            f"{pdk_config.divider_reference_load_lines()}"
            f"VH vtail 0 DC {vhold} AC 1\n"
            f"XDUT {BIAS_NODES} bias_sh\n"
            f".option gmin=1e-18\n"
            f".control\n"
            f"op\n"
            f"print i(VH) i(VCS)\n"
            f"ac lin 1 1e6 1e6\n"
            f"print i(VH) i(VCS)\n"
            f"quit\n"
            f".endc\n"
            f".end\n"
        )
        out_lk = olib.run_ngspice_stdout(pdk, leak_deck, timeout=60)
        if not out_lk:
            return None
        vh_matches = re.findall(r"^\s*i\(vh\)\s*=\s*([^\n]+)", out_lk, flags=re.MULTILINE | re.IGNORECASE)
        vcs_matches = re.findall(r"^\s*i\(vcs\)\s*=\s*([^\n]+)", out_lk, flags=re.MULTILINE | re.IGNORECASE)
        if len(vh_matches) < 2 or len(vcs_matches) < 2:
            return None
        i_leak_a = abs(float(vh_matches[0].split(",")[0]))
        hold_idc_a = abs(float(vcs_matches[0].split(",")[0]))
        im_vh = float(vh_matches[1].split(",")[1])
        ch_f = abs(im_vh) / (2.0 * math.pi * 1.0e6)
        gm_tail = abs(float(vcs_matches[1].split(",")[0]))
        if hold_idc_a < 0.5 * i_pre or gm_tail <= 1.0e-9:
            return None

        # 3. Held-tail .noise PSD integration (1 Hz .. 10 MHz, 200 pts/dec) per corner/T/VDD
        # using cs = 0.5 V directly as current sense and converting by gm_tail and contract held-gate sensitivity
        # (source: studies/p0_inputs/sim/bias_settling.py & iteration 4 coordinator measurement)
        noise_deck = (
            f"* W_bias_sch held-tail noise PSD (studies/p0_inputs/sim/bias_settling.py & iteration 4)\n"
            f"{hdr}"
            f".temp {temp}\n"
            f"{sp_text}\n"
            f"VDD vdd 0 {vdd}\n"
            f"VSS vss 0 0\n"
            f"VCS cs 0 {SH_VCS_V}\n"
            f"VG hold_en 0 0\n"
            f"VEN dco_en 0 {vdd}\n"
            f"{pdk_config.divider_reference_load_lines()}"
            f"VH vtail 0 DC {vhold} AC 1\n"
            f"H1 nout 0 VCS 1\n"
            f"XDUT {BIAS_NODES} bias_sh\n"
            f".control\n"
            f"set wr_singlescale\n"
            f"noise v(nout) VH dec 200 1 10Meg\n"
            f"setplot noise1\n"
            f"wrdata __OUT__ onoise_spectrum\n"
            f"quit\n"
            f".endc\n"
            f".end\n"
        )
        n_rows = olib.run_ngspice_deck(pdk, noise_deck, timeout=60)
        if not n_rows or len(n_rows) < 10:
            return None

        noise_f = [r[0] for r in n_rows]
        noise_tail = [((r[1] / gm_tail) * gate_sens_hz_per_v) ** 2 for r in n_rows]              # Hz^2/Hz
        var_pkt = 0.0
        for k in range(len(n_rows) - 1):
            y0, y1 = (noise_tail[m] * _drift_weight(noise_f[m], BLE_T_PKT_S) for m in (k, k + 1))
            var_pkt += 0.5 * (y0 + y1) * (noise_f[k + 1] - noise_f[k])
        noise_pkt_khz = GAUSS_P999_Z * math.sqrt(var_pkt) / 1e3

        # Total hold-node discharge current = measured dark leakage + 0.5 pA optical limit (owner decision 2026-12-26)
        ch_safe = max(ch_f, 1e-18)
        k_hz = gate_sens_hz_per_v
        dv_dt = (i_leak_a + SH_IPHOTO_MAX_A) / ch_safe
        dv_dt_dark = i_leak_a / ch_safe
        dv_dt_photo = SH_IPHOTO_MAX_A / ch_safe
        leak_pkt_khz = dv_dt * BLE_T_PKT_S * k_hz / 1e3
        dark_pkt_khz = dv_dt_dark * BLE_T_PKT_S * k_hz / 1e3
        photo_pkt_khz = dv_dt_photo * BLE_T_PKT_S * k_hz / 1e3

        return {
            "pt": case,
            "corner": corner,
            "gm_tail_s": gm_tail,
            "itail_ua": i_pre * 1e6,
            "idd_ua": max(0.0, idd_branch_a * 1e6),
            "vhold_v": vhold,
            "settle_ns": int(round(t_set * 1e9)),
            "step_khz": step_khz,
            "ch_ff": int(round(ch_f * 1e15)),
            "leak_pkt_khz": leak_pkt_khz,
            "dark_pkt_khz": dark_pkt_khz,
            "photo_pkt_khz": photo_pkt_khz,
            "noise_pkt_khz": noise_pkt_khz,
            "noise_f": noise_f,
            "noise_tail": noise_tail,
        }

    with ThreadPoolExecutor(max_workers=SCH_SIM_WORKERS) as pool:
        case_res = list(pool.map(sim_bias_case, bias_cases))

    if any(r is None for r in case_res):
        return checks, metrics, {"idd_ua": 0}


    worst_settle_ns = max(int(r["settle_ns"]) for r in case_res)
    worst_step_khz = int(math.ceil(max(float(r["step_khz"]) for r in case_res)))
    max_branch_idd_ua = max(
        1,
        int(math.ceil(max(
            max(float(r["idd_ua"]) for r in case_res),
            max(float(r["idd_ua"]) for r in op_res),
        ))),
    )
    metrics["hold_cap_ff"] = int(case_res[0]["ch_ff"])
    metrics["worst_settle_ns"] = worst_settle_ns
    metrics["worst_open_step_khz"] = worst_step_khz

    itail_d_min = float(must["tail_current_ref_delta_ua_min"])
    itail_d_max = float(must["tail_current_ref_delta_ua_max"])

    settle_ok = True
    d_itail_all: list[float] = []
    op_ok_count = 0
    for rop in op_res:
        ref_it_ua = ref_map[rop["pt"]]
        d_it = float(rop["itail_ua"]) - ref_it_ua
        d_itail_all.append(d_it)
        if (
            itail_d_min <= d_it <= itail_d_max
            and float(rop["vtail_v"]) >= SH_VCS_V
        ):
            op_ok_count += 1
        else:
            settle_ok = False

    metrics["op_points_checked"] = len(op_res)
    metrics["op_points_passed"] = op_ok_count

    # Drift and rate inside a packet for 99.9 % of all packets: ramps and the supply step add with the same sign, the two noise sources add statistically
    # (owner decision 2026-12-27; verify/drift.py).  The pair noise is the limit that W_rf_sch has to keep.
    drift_cases = []
    for r in case_res:
        ref_it_ua = ref_map[r["pt"]]
        d_it = float(r["itail_ua"]) - ref_it_ua
        d_itail_all.append(d_it)
        if not (itail_d_min <= d_it <= itail_d_max):
            settle_ok = False
        if float(r["vhold_v"]) < SH_VCS_V:
            settle_ok = False
        if int(r["settle_ns"]) > must["settling_time_ns_max"] or float(r["step_khz"]) > must["open_step_khz_max"]:
            settle_ok = False
        # Supply-step CFO/drift term per corner from digital lock-to-packet current delta on 5 Ohm TT PDN x corner K_VDD limit
        r["supply_khz"] = DIG_LOCK_TO_TX_DI_A * TT_PDN_R_OHM * _kvdd_hz_per_v(must, str(r["corner"]), float(r["pt"][1])) / 1e3
        r["thermal_khz"] = THERMAL_DT_PKT_K * _held_tc_khz_per_k(must, float(r["pt"][1]))
        r["pair_rms_hz"] = float(must["pair_drift_rms_hz_max_" + _pair_band(str(r["corner"]), float(r["pt"][1]))])
        drift_cases += [{"f_hz": r["noise_f"], "tail_hz2_per_hz": r["noise_tail"], "pair_rms_hz": r["pair_rms_hz"], "step_khz": r["supply_khz"],
                         "ramp_khz": float(r["leak_pkt_khz"]) + float(r["thermal_khz"]) + extra} for extra in (0.0, float(r["photo_pkt_khz"]))]
    res_d = olib.run_drift_tool(drift_cases)
    if res_d is None or len(res_d) != 2 * len(case_res):
        return checks, metrics, {"idd_ua": max_branch_idd_ua}
    now, twice = res_d[0::2], res_d[1::2]
    w = max(range(len(now)), key=lambda k: now[k]["drift_khz"])
    v = max(range(len(now)), key=lambda k: now[k]["rate_khz"])
    worst_pkt_drift_hz = calc.drift_hz(now[w]["drift_khz"])
    evidence.VALUES["SP-DRIFT"] = {f"{c}_{'m40' if t < 0 else int(t)}_{int(round(1000 * v))}": calc.drift_hz(x["drift_khz"]) for (c, t, v), x in zip((r["pt"] for r in case_res), now)}
    worst_rate_50_hz = int(math.ceil(now[v]["rate_khz"] * 1e3))

    metrics["itail_delta_ref_min_ua"] = int(math.floor(min(d_itail_all)))
    metrics["itail_delta_ref_max_ua"] = int(math.ceil(max(d_itail_all)))
    metrics["drift_leak_pkt_hz"] = int(round(float(case_res[w]["dark_pkt_khz"]) * 1e3))
    metrics["drift_photo_pkt_hz"] = int(round(float(case_res[w]["photo_pkt_khz"]) * 1e3))
    metrics["drift_noise_pkt_hz"] = int(round(float(case_res[w]["noise_pkt_khz"]) * 1e3))
    metrics["drift_pair_noise_pkt_hz"] = int(round(GAUSS_P999_Z * float(case_res[w]["pair_rms_hz"])))
    metrics["drift_thermal_pkt_hz"] = int(round(float(case_res[w]["thermal_khz"]) * 1e3))
    metrics["drift_supply_step_hz"] = int(round(float(case_res[w]["supply_khz"]) * 1e3))
    metrics["drift_worst_case"] = w
    metrics["drift_packets_simulated"] = int(now[w]["packets"])
    metrics["worst_packet_drift_hz"] = worst_pkt_drift_hz
    metrics["drift_at_1pa_khz"] = int(math.ceil(max(x["drift_khz"] for x in twice)))
    metrics["worst_rate_50us_hz"] = worst_rate_50_hz

    follow_ok = True
    for corner, temp, vdd in (("ff", -40.0, 1.32), ("ss", 85.0, 1.08)):
        vh = next(float(r["vhold_v"]) for r in case_res if r["pt"] == (corner, temp, vdd))
        head = f"* pull of cs on the held gate\n{pdk_config.spice_lib_header(corner, hv=True)}.temp {temp}\nVCS cs 0 {SH_VCS_V} AC 1\nVI vi 0 {vh}\n"
        tail = ".control\nac lin 1 1e6 1e6\nprint vm(vg)\nquit\n.endc\n.end\n"
        cell = (f"{head}{sp_text}\nVDD vdd 0 {vdd}\nVSS vss 0 0\nVG hold_en 0 0\nVEN dco_en 0 {vdd}\n{pdk_config.divider_reference_load_lines()}"
                f"XDUT {BIAS_NODES.replace('vtail', 'vg')} bias_sh\nLI vi vg 1e6\nCw vg cs {pdk_config.RF_HOLD_CS_FF}f\n{tail}")
        ref = (head + re.sub(r"(?m)^VHOLD .*\n", "", pdk_config.rf_external_bias_and_tail_lines(vh, RF_HV_W_UM, RF_HV_CAS_L_UM, RF_HV_L_UM, RF_TAIL_MT) + pdk_config.rf_hold_network_lines())
               + "LI vi vb 1e6\n" + tail.replace("vm(vg)", "vm(vb)"))
        a_cell, a_ref = (float(m[1]) if (m := re.search(r"(?m)^\s*vm\(v[gb]\)\s*=\s*(\S+)", olib.run_ngspice_stdout(pdk, d, timeout=30) or "")) else None for d in (cell, ref))
        if a_cell is None or a_ref is None or a_cell > 1.03 * a_ref:
            follow_ok = False
        if a_cell is not None and a_ref is not None:
            metrics["hold_follow_permille"] = max(metrics["hold_follow_permille"], int(math.ceil(1000.0 * a_cell)))
            metrics["hold_follow_model_permille"] = max(metrics["hold_follow_model_permille"], int(math.floor(1000.0 * a_ref)))

    if settle_ok:
        checks["settling"] = "Pass"
    if (
        settle_ok
        and follow_ok
        and worst_pkt_drift_hz <= 1000 * must["packet_drift_khz_max"]
        and worst_rate_50_hz <= 1000 * must["drift_rate_khz_per_50us_max"]
    ):
        checks["hold_drift"] = "Pass"

    return checks, metrics, {"idd_ua": max_branch_idd_ua}


def _eval_div_sch(
    scope_files: list[Path],
    must: dict,
    pdk: Path | None,
    area_limit_um2: int,
) -> tuple[dict, dict, dict]:
    checks = {"divide_by_8": "Fail", "area_estimate": "Fail"}
    metrics = {
        "dut_valid": 0,
        "pdk_ready": int(pdk is not None),
        "device_body_area_um2": 0,
        "area_estimate_um2": 0,
        "area_limit_um2": max(0, int(area_limit_um2)),
        "pvt_points_passed": 0,
    }
    sp_path = scope_files[0]
    ok, sp_text, _ = olib.validate_spice_subckt(
        sp_path, "div8_chain", DIV_PORTS, allowed_stdcells=pdk_config.divider_required_stdcells()
    )
    if ok:
        metrics["dut_valid"] = 1
        _apply_sch_area_estimate(sp_text, "div8_chain", must, pdk, area_limit_um2, checks, metrics)
    if not ok or pdk is None or shutil.which("ngspice") is None:
        return checks, metrics, {"idd_ua": 0}

    try:
        cells_sp = pdk_config.stdcell_spice_subckts(pdk, pdk_config.divider_required_stdcells())
    except (OSError, KeyError):
        return checks, metrics, {"idd_ua": 0}

    ratio_target = float(must["ratio"])
    tol = ratio_target * float(must["ratio_tol_permille_max"]) / 1000.0
    lo_pct = float(must["cmos_low_pct_vdd_max"]) / 100.0
    hi_pct = float(must["cmos_high_pct_vdd_min"]) / 100.0
    f_lo = float(must["input_mhz_min"]) * 1e6
    f_hi = float(must["input_mhz_max"]) * 1e6

    # Worst-case PVT + resistor corners (studies/prescaler/prescaler.py & results/worst_wn2.json & margin_rl_ain.json):
    # - 1.08 V, -40 C: 2.90 GHz (SS res_bcs/res_wcs, SF/FS res_bcs, TT res_typ) & 2.20 GHz (SS res_wcs) — converter overdrive limit (catches wn=2 um failure)
    # - 1.08 V, 85 C: 2.90 GHz (SS/SF/FS, res_wcs) & 2.20 GHz (SS, res_wcs) — max CML output RC time-constant limit
    # - 1.32 V, FF, res_bcs: -40 C at 2.20 GHz and 85 C at 2.20/2.48/2.90 GHz — low-freq false-toggle and max dynamic + static I_DD limit
    # - 1.20 V, 27 C at 2.48 GHz (TT, res_typ) — nominal operating point
    div_cases = [
        ("ss", "res_bcs", -40.0, 1.08, f_hi),
        ("ss", "res_wcs", -40.0, 1.08, f_hi),
        ("ss", "res_wcs", -40.0, 1.08, f_lo),
        ("sf", "res_bcs", -40.0, 1.08, f_hi),
        ("fs", "res_bcs", -40.0, 1.08, f_hi),
        ("tt", "res_typ", -40.0, 1.08, f_hi),
        ("ss", "res_wcs", 85.0,  1.08, f_hi),
        ("ss", "res_wcs", 85.0,  1.08, f_lo),
        ("sf", "res_wcs", 85.0,  1.08, f_hi),
        ("fs", "res_wcs", 85.0,  1.08, f_hi),
        ("ff", "res_bcs", -40.0, 1.32, f_lo),
        ("ff", "res_bcs", 85.0,  1.32, f_lo),
        ("ff", "res_bcs", 85.0,  1.32, RF_F0_HZ),
        ("ff", "res_bcs", 85.0,  1.32, f_hi),
        ("tt", "res_typ", 27.0,  1.20, RF_F0_HZ),
    ]

    # Every point at both ends of the reference current that the bias cell may deliver (contract window ibias_div_ua_min/_max of W_bias_sch)
    div_cases = [(*case, i_ref) for case in div_cases for i_ref in (RF_IDIV_MIN_A, RF_IDIV_MAX_A)]

    def sim_div(case: tuple[str, str, float, float, float, float]) -> tuple[bool, int]:
        corner, res_c, temp, vdd, fin, i_ref = case
        hdr = pdk_config.spice_lib_header(corner, hv=False, res_corner=res_c, cap_corner="cap_typ")
        deck = (
            f"* W_div_sch divide-by-8 TB (studies/prescaler/prescaler.py)\n"
            f"{hdr}"
            f".temp {temp}\n"
            f"{cells_sp}\n"
            f"{sp_text}\n"
            f"VDD vdd 0 {vdd}\n"
            f"VSS vss 0 0\n"
            f"Iref vdd ibias {i_ref}\n"
            f"VRST rst_n 0 PWL(0 0 {DIV_TRST_LO_S} 0 {DIV_TRST_HI_S} {vdd})\n"
            f"VCKP ckp 0 SIN({DIV_CM_V} {DIV_AIN_V} {fin} 0.2n)\n"
            f"VCKN ckn 0 SIN({DIV_CM_V} {-DIV_AIN_V} {fin} 0.2n)\n"
            f"Ikick 0 ckp PULSE(0 50u 0.05n 0.01n 0.01n 0.1n 1)\n"
            f"XDUT ckp ckn fdiv8 rst_n ibias vdd vss div8_chain\n"
            f"Cload fdiv8 0 {DIV_CLOAD_F}\n"
            f".tran 1p {DIV_TSTOP_S} 0 2p\n"
            f".control\n"
            f"set wr_singlescale\n"
            f"run\n"
            f"wrdata __OUT__ v(fdiv8) i(VDD)\n"
            f"quit\n"
            f".endc\n"
            f".end\n"
        )
        rows = olib.run_ngspice_deck(pdk, deck, timeout=90)
        if not rows:
            return False, 0
        late = [r for r in rows if r[0] > DIV_TLATE_S]
        if len(late) < 20:
            return False, 0
        q_vals = [r[1] for r in late]
        # Iref is fed from node vdd, so -i(VDD) already includes the reference current
        idd_ua = int(math.ceil(sum(-r[2] * 1e6 for r in late) / len(late)))
        th = 0.5 * vdd
        edges: list[float] = []
        for i in range(len(late) - 1):
            if late[i][1] < th <= late[i + 1][1] and late[i + 1][1] > late[i][1]:
                dt_s = late[i + 1][0] - late[i][0]
                dv = late[i + 1][1] - late[i][1]
                edges.append(late[i][0] + (th - late[i][1]) * dt_s / dv)
        ratios = [(edges[k + 1] - edges[k]) * fin for k in range(len(edges) - 1)]
        full_swing = (min(q_vals) < lo_pct * vdd) and (max(q_vals) > hi_pct * vdd)
        pt_ok = len(ratios) >= 3 and full_swing and all(abs(rt - ratio_target) <= tol for rt in ratios)
        return pt_ok, max(0, idd_ua)

    with ThreadPoolExecutor(max_workers=SCH_SIM_WORKERS) as pool:
        results = list(pool.map(sim_div, div_cases))

    passed_pts = sum(1 for ok_pt, _ in results if ok_pt)
    max_idd_ua = max((idd for _, idd in results), default=0)
    metrics["pvt_points_passed"] = passed_pts
    metrics["pvt_points"] = len(div_cases)
    if passed_pts == len(div_cases):
        checks["divide_by_8"] = "Pass"
    return checks, metrics, {"idd_ua": max(1, max_idd_ua)}


def _eval_txio_sch(
    scope_files: list[Path],
    must: dict,
    pdk: Path | None,
    area_limit_um2: int,
) -> tuple[dict, dict, dict]:
    checks = {"amplitude_range": "Fail", "tap_power": "Fail", "ibias_off_leak": "Fail", "area_estimate": "Fail"}
    metrics = {
        "dut_valid": 0,
        "pdk_ready": int(pdk is not None),
        "device_body_area_um2": 0,
        "area_estimate_um2": 0,
        "area_limit_um2": max(0, int(area_limit_um2)),
        "amp_range_db": 0,
        "tap_atten_db": 0,
        "worst_iso_db": 0,
        "worst_switch_ron_ohm": 0,
        "meas_idd_ua": 0,
        "wireless_idd_na": 0,
        "ibias_off_leak_pa": 0,
    }
    sp_path = scope_files[0]
    ok, sp_text, _ = olib.validate_spice_subckt(sp_path, "txio_stage", TXIO_PORTS)
    if ok:
        metrics["dut_valid"] = 1
        _apply_sch_area_estimate(sp_text, "txio_stage", must, pdk, area_limit_um2, checks, metrics)
    if not ok or pdk is None or shutil.which("ngspice") is None:
        return checks, metrics, {"idd_ua": 0}

    # Worst-case PVT corners across all 5 process corners (intent_spec.json -40..85 C, 1.08..1.32 V):
    # - (ss, -40 C, 1.08 V) & (fs, -40 C, 1.08 V): maximum TG switch Ron
    # - (ff, 85 C, 1.32 V) & (sf, 85 C, 1.08 V): maximum leakage and capacitive feedthrough
    # - (tt, 27 C, 1.20 V): nominal 1.2 V core condition
    txio_corners = [
        ("tt", 27.0,  1.20),
        ("ss", -40.0, 1.08),
        ("ff", 85.0,  1.32),
        ("sf", 85.0,  1.08),
        ("fs", -40.0, 1.08),
    ]

    def eval_txio_corner(case: tuple[str, float, float]) -> dict | None:
        corner, temp, vdd = case
        hdr = pdk_config.spice_lib_header(corner, hv=False)
        amps: list[float] = []
        max_idd = 0
        meas_idd = 0.0
        atten_db = 999.0
        iso_db = 0.0

        # 1. RF 2.48 GHz DAC range, ua[2] 50 Ohm || 570 fF tap attenuation, and ua[0..1] 240 fF off-isolation
        for code in (0, 8, 31):
            dac_srcs = "\n".join(
                f"VD{k} dac{k} 0 {vdd if (code >> k) & 1 else 0.0}" for k in range(5)
            )
            deck = (
                f"* W_txio_sch RF tap & DAC TB (studies/p0_inputs/sim/ua_pad.py & handoff_rev2.1.md)\n"
                f"{hdr}"
                f".temp {temp}\n"
                f"{sp_text}\n"
                f"VDD vdd 0 {vdd}\n"
                f"VSS vss 0 0\n"
                f"{dac_srcs}\n"
                f"VSW0 sw0_en 0 0.0\n"
                f"VSW1 sw1_en 0 0.0\n"
                f"VMOVR mov 0 SIN({TXIO_RF_CM_V} {TXIO_RF_AMP_V} {RF_F0_HZ})\n"
                f"RMOVR mov mod_ovr {TXIO_RSDR_OHM}\n"
                f"VIBEXT ibias_ext 0 SIN({TXIO_RF_CM_V} {-TXIO_RF_AMP_V} {RF_F0_HZ})\n"
                f"VRFP rf_p 0 SIN({TXIO_RF_CM_V} {TXIO_RF_AMP_V} {RF_F0_HZ})\n"
                f"VRFN rf_n 0 SIN({TXIO_RF_CM_V} {-TXIO_RF_AMP_V} {RF_F0_HZ})\n"
                f"XDUT rf_p rf_n ua0 ua1 ua2 mod_ovr ibias_ext dac4 dac3 dac2 dac1 dac0 sw0_en sw1_en vdd vss txio_stage\n"
                # ua[2] is an open drain: wiring to the pad, then the receiver's 50 ohm to the external 0.85 V feed.  The 30 dB range is a
                # requirement on this measurement output only; the radiated strength is fixed (owner decision of 2026-12-27).
                f"Rwua2 ua2 pad {TXIO_RPIN_OHM}\n"
                f"Cua2 pad 0 {TXIO_CPIN_MAX_F}\n"
                f"Rua2 pad feed {TXIO_RSDR_OHM}\n"
                f"VFEED feed 0 {TXIO_FEED_V}\n"
                f"Cua0 ua0 0 {TXIO_CPIN_MIN_F}\n"
                f"Cua1 ua1 0 {TXIO_CPIN_MIN_F}\n"
                f".tran 5p 12n\n"
                f".control\n"
                f"set wr_singlescale\n"
                f"run\n"
                f"wrdata __OUT__ v(pad) v(ua0) v(ua1) i(VDD)\n"
                f"quit\n"
                f".endc\n"
                f".end\n"
            )
            rows = olib.run_ngspice_deck(pdk, deck, timeout=60)
            if not rows:
                return None
            late = [r for r in rows if r[0] >= 12e-9 - 4.0 / RF_F0_HZ]   # four periods after the bias of the stage has settled
            if not late:
                return None
            v_ua2 = 0.5 * (max(r[1] for r in late) - min(r[1] for r in late))
            v_ua0 = 0.5 * (max(r[2] for r in late) - min(r[2] for r in late))
            v_ua1 = 0.5 * (max(r[3] for r in late) - min(r[3] for r in late))
            amps.append(max(v_ua2, 1e-9))
            if code == 31:
                meas_idd = max(0.0, -sum(r[4] for r in late) / len(late))
                atten_db = 20.0 * math.log10(TXIO_RF_AMP_V / max(v_ua2, 1e-9))
                iso_db = 20.0 * math.log10(TXIO_RF_AMP_V / max(v_ua0, v_ua1, 1e-9))

        # 2. Static DC supply current in wireless TX mode (sw0_en=0, sw1_en=0)
        dc_off_deck = (
            f"* W_txio_sch wireless DC Idd measurement\n"
            f"{hdr}"
            f".temp {temp}\n"
            f"{sp_text}\n"
            f"VDD vdd 0 {vdd}\n"
            f"VSS vss 0 0\n"
            f"VD4 dac4 0 0\nVD3 dac3 0 0\nVD2 dac2 0 0\nVD1 dac1 0 0\nVD0 dac0 0 0\n"
            f"VSW0 sw0_en 0 0\n"
            f"VSW1 sw1_en 0 0\n"
            f"VRFP rf_p 0 {TXIO_RF_CM_V}\n"
            f"VRFN rf_n 0 {TXIO_RF_CM_V}\n"
            f"VIBEXT ibias_ext 0 {TXIO_UA1_DC_V}\n"
            f"VUA0 ua0 0 0\n"
            f"VUA1 ua1 0 0\n"
            f"XDUT rf_p rf_n ua0 ua1 ua2 mod_ovr ibias_ext dac4 dac3 dac2 dac1 dac0 sw0_en sw1_en vdd vss txio_stage\n"
            f".option gmin=1e-15 abstol=1e-16\n"
            f".control\n"
            f"op\n"
            f"print i(VDD) i(VIBEXT)\n"
            f"quit\n"
            f".endc\n"
            f".end\n"
        )
        out_dc = olib.run_ngspice_stdout(pdk, dc_off_deck, timeout=30)
        if not out_dc:
            return None
        m_idd = re.search(r"^\s*i\(vdd\)\s*=\s*([-+0-9.eE]+)", out_dc, flags=re.MULTILINE | re.IGNORECASE)
        m_leak = re.search(r"^\s*i\(vibext\)\s*=\s*([-+0-9.eE]+)", out_dc, flags=re.MULTILINE | re.IGNORECASE)
        if not m_idd or not m_leak:
            return None
        idd_off_a = abs(float(m_idd.group(1)))
        # Leakage below 1 uA counts as 0 in the budget (its unit is 1 uA); the exact value is the metric wireless_idd_na.
        max_idd = int(idd_off_a * 1e6)
        leak_a = abs(float(m_leak.group(1)))       # drawn from the bias reference by the switched-off ua[1] input (finding I4-08)

        # 3. Direct DC on-resistance measurement of ua[0] and ua[1] switches when enabled (sw0_en=VDD, sw1_en=VDD)
        ron_deck = (
            f"* W_txio_sch ua[0..1] switch Ron DC measurement\n"
            f"{hdr}"
            f".temp {temp}\n"
            f"{sp_text}\n"
            f"VDD vdd 0 {vdd}\n"
            f"VSS vss 0 0\n"
            f"VD4 dac4 0 0\nVD3 dac3 0 0\nVD2 dac2 0 0\nVD1 dac1 0 0\nVD0 dac0 0 0\n"
            f"VSW0 sw0_en 0 {vdd}\n"
            f"VSW1 sw1_en 0 {vdd}\n"
            f"VRFP rf_p 0 {TXIO_RF_CM_V}\n"
            f"VRFN rf_n 0 {TXIO_RF_CM_V}\n"
            f"VMOVR mod_ovr 0 {TXIO_UA0_DC_V}\n"
            f"VIBEXT ibias_ext 0 {TXIO_UA1_DC_V}\n"
            f"VUA0 ua0 0 {TXIO_UA0_DC_V + TXIO_RON_DELTA_V}\n"
            f"VUA1 ua1 0 {TXIO_UA1_DC_V + TXIO_RON_DELTA_V}\n"
            f"Rua2 ua2 0 {TXIO_RSDR_OHM}\n"
            f"XDUT rf_p rf_n ua0 ua1 ua2 mod_ovr ibias_ext dac4 dac3 dac2 dac1 dac0 sw0_en sw1_en vdd vss txio_stage\n"
            f".control\n"
            f"op\n"
            f"print i(VUA0) i(VUA1)\n"
            f"quit\n"
            f".endc\n"
            f".end\n"
        )
        out_ron = olib.run_ngspice_stdout(pdk, ron_deck, timeout=30)
        if not out_ron:
            return None
        m0 = re.search(r"^\s*i\(vua0\)\s*=\s*([-+0-9.eE]+)", out_ron, flags=re.MULTILINE | re.IGNORECASE)
        m1 = re.search(r"^\s*i\(vua1\)\s*=\s*([-+0-9.eE]+)", out_ron, flags=re.MULTILINE | re.IGNORECASE)
        if not m0 or not m1:
            return None
        i0, i1 = abs(float(m0.group(1))), abs(float(m1.group(1)))
        ron0 = TXIO_RON_DELTA_V / max(i0, 1e-15)
        ron1 = TXIO_RON_DELTA_V / max(i1, 1e-15)
        return {
            "amps": amps,
            "atten_db": atten_db,
            "iso_db": iso_db,
            "ron_ohm": max(ron0, ron1),
            "idd_ua": max_idd,
            "idd_off_a": idd_off_a,
            "leak_a": leak_a,
            "meas_idd_a": meas_idd,
        }

    with ThreadPoolExecutor(max_workers=SCH_SIM_WORKERS) as pool:
        c_res = list(pool.map(eval_txio_corner, txio_corners))

    if any(r is None for r in c_res):
        return checks, metrics, {"idd_ua": 0}

    min_range_db = 999
    worst_iso_db = 999
    worst_ron_ohm = 0
    max_static_idd = 0
    amp_ok = True
    tap_ok = True
    nom_atten_db = int(round(float(c_res[0]["atten_db"])))

    for r in c_res:
        amps = r["amps"]
        max_static_idd = max(max_static_idd, int(r["idd_ua"]))
        if not (amps[0] < amps[1] < amps[2]):
            amp_ok = False
        rng_db = int(math.floor(20.0 * math.log10(amps[2] / amps[0])))
        min_range_db = min(min_range_db, rng_db)

        att = float(r["atten_db"])
        iso = float(r["iso_db"])
        ron = float(r["ron_ohm"])
        worst_iso_db = min(worst_iso_db, int(math.floor(iso)))
        worst_ron_ohm = max(worst_ron_ohm, int(math.ceil(ron)))
        if not (must["tap_atten_db_min"] <= att <= must["tap_atten_db_max"]):
            tap_ok = False
        if iso < must["switch_iso_db_min"] or ron > must["switch_ron_ohm_max"]:
            tap_ok = False

    metrics["amp_range_db"] = min_range_db if min_range_db < 999 else 0
    metrics["tap_atten_db"] = nom_atten_db
    metrics["worst_iso_db"] = worst_iso_db if worst_iso_db < 999 else 0
    metrics["worst_switch_ron_ohm"] = worst_ron_ohm

    if amp_ok and min_range_db >= must["amplitude_range_db_min"]:
        checks["amplitude_range"] = "Pass"
    metrics["meas_idd_ua"] = int(math.ceil(max(float(r["meas_idd_a"]) for r in c_res) * 1e6))
    metrics["wireless_idd_na"] = int(math.ceil(max(float(r["idd_off_a"]) for r in c_res) * 1e9))
    metrics["ibias_off_leak_pa"] = int(math.ceil(max(float(r["leak_a"]) for r in c_res) * 1e12))
    if amp_ok and tap_ok and metrics["meas_idd_ua"] <= must["meas_idd_ua_max"]:
        checks["tap_power"] = "Pass"
    if metrics["ibias_off_leak_pa"] <= must["ibias_off_leak_na_max"] * 1000:
        checks["ibias_off_leak"] = "Pass"

    return checks, metrics, {"idd_ua": max_static_idd}


def _validate_dig_rtl_bundle(scope_files: list[Path]) -> tuple[bool, dict[str, str]]:
    by_name = {p.name: p for p in scope_files}
    expected_set = {*DIG_RTL_FILES, "ble_consts.vh"}
    if set(by_name.keys()) != expected_set:
        return False, {}
    texts: dict[str, str] = {}
    allowed_inc = {"ble_consts.vh"}
    for nm, p in sorted(by_name.items()):
        exp_mod = "ble_core" if nm == "ble_core.v" else (nm[:-2] if nm.endswith(".v") else None)
        exp_ports = DIG_PORTS if nm == "ble_core.v" else None
        ok, raw, _ = olib.validate_verilog_dut(p, exp_mod, exp_ports, allowed_includes=allowed_inc)
        if not ok:
            return False, {}
        texts[nm] = raw
    return True, texts


# Closed-loop analog-interface check for iter5 ble_core outputs ft_a, f_a, tap_dac, sw0_en, sw1_en, mon_o
# (source: iteration 5 coordinator interface.md I5-06, I5-07, I5-09; behavioural DCO constants from studies/p0_inputs/digital/tb/tb_ble_core.v)
ANALOG_LINES_TB = """`timescale 1ns/1fs
module tb_analog_lines;
    real clk_mhz = 16.0, kf = 50e3, kc = 12e6, f0 = 2.85e9, km, f_dco, half_ns;
    reg clk = 0, rst_n = 0, sclk = 0, csn = 1, mosi = 0, trig = 0, wireless = 0, fdiv8 = 0;
    reg [8:0] pcfg = 9'd0;
    wire miso, lock_o, tx_o, dco_en, pa_en, tap_en, mon_en, bias_sh;
    wire [5:0] coarse; wire [8:0] fine; wire signed [4:0] mod_code; wire [4:0] pa_dac;
    wire [14:0] fine_th; wire [21:0] mod_th;
    wire [14:0] ft_a; wire [4:0] f_a; wire [4:0] tap_dac;
    wire sw0_en, sw1_en, mon_o;

    ble_core #(.LOCK_TICKS(2000)) dut (
        .clk(clk), .rst_n(rst_n), .spi_sclk(sclk), .spi_csn(csn), .spi_mosi(mosi), .spi_miso(miso),
        .trig_a(trig), .wireless_a(wireless), .pcfg_a(pcfg), .lock_o(lock_o), .tx_o(tx_o), .fdiv8(fdiv8),
        .dco_en(dco_en), .coarse(coarse), .fine(fine), .mod_code(mod_code), .bias_sh(bias_sh),
        .fine_th(fine_th), .mod_th(mod_th),
        .pa_en(pa_en), .pa_dac(pa_dac), .tap_en(tap_en), .mon_en(mon_en),
        .ft_a(ft_a), .f_a(f_a), .tap_dac(tap_dac), .sw0_en(sw0_en), .sw1_en(sw1_en), .mon_o(mon_o)
    );

    always #(500.0 / clk_mhz) clk = ~clk;

    initial begin
        km = 250e3 / 7.0;
        forever begin
            f_dco = f0 - coarse * kc - fine * kf + $signed(mod_code) * km;
            half_ns = 4.0e9 / f_dco;
            if (dco_en) #(half_ns) fdiv8 = ~fdiv8;
            else #(10.0);
        end
    end

    task spi_xfer(input [15:0] frame, output [7:0] rd);
        integer i;
        begin
            rd = 0; csn = 0; #500;
            for (i = 15; i >= 0; i = i - 1) begin
                mosi = frame[i]; #500; sclk = 1;
                if (i < 8) rd = {rd[6:0], miso};
                #500; sclk = 0;
            end
            #500; csn = 1; #1000;
        end
    endtask
    task wr(input [3:0] a, input [7:0] d); reg [7:0] dummy; begin spi_xfer({1'b1, a, 3'b000, d}, dummy); end endtask
    task rd(input [3:0] a, output [7:0] d); begin spi_xfer({1'b0, a, 3'b000, 8'h00}, d); end endtask

    reg chk_en = 0, mon_measure = 0, hold_window = 0, prev_mon_o = 0;
    reg [27:0] held_lines = 28'd0;
    integer errors = 0, clk_edges = 0, hold_clks = 0, hold_glitches = 0;
    integer fdiv8_cnt = 0, last_toggle_cnt = 0, mon_toggles = 0;
    integer tap_off_seen = 0, tap_on_nz_seen = 0, off_edges = 0, off_seen = 0;

    always @(posedge clk or negedge clk) begin
        if (chk_en) begin
            #1;
            clk_edges = clk_edges + 1;
            // DCO off: the sample switch closes within two clk, or the tail gate keeps its voltage and the tail its current (review finding 11)
            if (rst_n === 1'b1 && dco_en !== 1'b1) begin
                off_edges = off_edges + 1;
                if (off_edges > 8) begin off_seen = off_seen + 1; if (bias_sh !== 1'b1) errors = errors + 1; end
            end else off_edges = 0;
            if (ft_a !== ~fine_th || (^ft_a === 1'bx)) errors = errors + 1;
            if (f_a !== ~fine[4:0] || (^f_a === 1'bx)) errors = errors + 1;
            if (tap_en === 1'b0) begin
                if (tap_dac !== 5'd0) errors = errors + 1;
                tap_off_seen = tap_off_seen + 1;
            end else if (tap_en === 1'b1) begin
                if (tap_dac !== pa_dac) errors = errors + 1;
                if (pa_dac != 5'd0) tap_on_nz_seen = tap_on_nz_seen + 1;
            end else begin
                errors = errors + 1;
            end
            if (mon_en === 1'b0) begin
                if (mon_o !== 1'b0) errors = errors + 1;
            end else if (mon_en !== 1'b1) begin
                errors = errors + 1;
            end
            if (hold_window && tx_o === 1'b1) begin
                hold_clks = hold_clks + 1;
                if ({ft_a, f_a, tap_dac, sw0_en, sw1_en, mon_o} !== held_lines)
                    errors = errors + 1;
            end
        end
    end

    always @(negedge fdiv8) begin
        if (chk_en) begin
            if (mon_en === 1'b0 && mon_o !== 1'b0) errors = errors + 1;
            if (mon_measure) begin
                if (mon_en !== 1'b1 || (mon_o !== 1'b0 && mon_o !== 1'b1)) begin
                    errors = errors + 1;
                end else begin
                    fdiv8_cnt = fdiv8_cnt + 1;
                    if (fdiv8_cnt == 1) begin
                        prev_mon_o = mon_o;
                    end else if (mon_o !== prev_mon_o) begin
                        prev_mon_o = mon_o;
                        if (mon_toggles > 0 && (fdiv8_cnt - last_toggle_cnt) != 8)
                            errors = errors + 1;
                        last_toggle_cnt = fdiv8_cnt;
                        mon_toggles = mon_toggles + 1;
                    end
                end
            end
        end
    end

    always @(ft_a or f_a or tap_dac or sw0_en or sw1_en or mon_o) begin
        if (hold_window && tx_o === 1'b1) begin
            if ({ft_a, f_a, tap_dac, sw0_en, sw1_en, mon_o} !== held_lines) begin
                hold_glitches = hold_glitches + 1;
                errors = errors + 1;
            end
        end
    end

    reg [7:0] rd_v;
    initial begin
        #300; chk_en = 1;
        #700; rst_n = 1; #1000;
        if (sw0_en !== 1'b0 || sw1_en !== 1'b0 || tap_dac !== 5'd0 || mon_o !== 1'b0)
            errors = errors + 1;

        // Measurement mode (wireless = 0): exercise tap_dac gating/pass-through, mon_o at fdiv8/16, and fine codes
        wr(4'd3, 8'h15); #200;
        if (pa_dac !== 5'h15 || sw0_en !== 1'b0 || sw1_en !== 1'b0 || tap_en !== 1'b0 || tap_dac !== 5'd0)
            errors = errors + 1;
        wr(4'd0, 8'h87); #500;  // manual=1, mon_en=1, tap_en=1, rf_en=1
        if (tap_en !== 1'b1 || tap_dac !== 5'h15 || mon_en !== 1'b1 || dco_en !== 1'b1)
            errors = errors + 1;
        fdiv8_cnt = 0; mon_toggles = 0; last_toggle_cnt = 0;
        mon_measure = 1; #6000; mon_measure = 0;
        if (mon_toggles < 32) errors = errors + 1;

        // Disable mon_en and tap_en while fdiv8 continues toggling
        wr(4'd0, 8'h81); #2000;
        if (tap_en !== 1'b0 || tap_dac !== 5'd0 || mon_en !== 1'b0 || mon_o !== 1'b0)
            errors = errors + 1;

        // Sweep manual fine values across upper thermometer and lower binary bits
        wr(4'd1, 8'h00); #200;
        wr(4'd1, 8'h55); #200;
        wr(4'd1, 8'hAA); #200;
        wr(4'd1, 8'hFF); #200;
        wr(4'd0, 8'h00); wr(4'd1, 8'd155); #500;

        // Wireless mode override with non-zero pa_dac and CTRL tap/mon bits set, then SPI write 0x60 to register 3
        wireless = 1; #500;
        wr(4'd3, 8'h7A);
        wr(4'd0, 8'h07); #500;
        if (tap_en !== 1'b0 || tap_dac !== 5'd0 || mon_en !== 1'b0 || mon_o !== 1'b0)
            errors = errors + 1;

        wr(4'd3, 8'h60); #200;
        rd(4'd3, rd_v);
        if (rd_v !== 8'h60 || sw0_en !== 1'b1 || sw1_en !== 1'b1 || pa_dac !== 5'd0)
            errors = errors + 1;

        // Closed-loop wireless lock -> hold -> end of packet: none of the 6 analog outputs may change
        #1000 trig = 1; #20000 trig = 0;
        wait (dut.hold === 1'b1); #1;
        if (dut.lock_ok !== 1'b1 || tx_o !== 1'b1) errors = errors + 1;
        held_lines = {ft_a, f_a, tap_dac, sw0_en, sw1_en, mon_o};
        hold_clks = 0; hold_glitches = 0; hold_window = 1;
        wait (tx_o === 1'b0);
        hold_window = 0;
        #2000;
        if (hold_clks < 6000 || hold_glitches != 0 || clk_edges < 8000 || tap_off_seen == 0 || tap_on_nz_seen == 0 || off_seen < 100)
            errors = errors + 1;
        if (errors == 0)
            $display("ANALOG_LINES_PASS_@TOKEN@ clk_edges=%0d mon_toggles=%0d hold_clks=%0d", clk_edges, mon_toggles, hold_clks);
        else
            $display("ANALOG_LINES_FAIL errors=%0d clk_edges=%0d mon_toggles=%0d hold_clks=%0d hold_glitches=%0d",
                     errors, clk_edges, mon_toggles, hold_clks, hold_glitches);
        $finish;
    end
    initial begin #8_000_000; $display("ANALOG_LINES_TIMEOUT"); $finish; end
endmodule
"""


LOCK_WINDOW_TB = """`timescale 1ns/1ps
// ADPLL with a behavioural DCO: where does the fine code end at hold?  (iteration 5, finding I5-17)
module tb_lock;
    reg clk = 0, rst = 1, start = 0, fd = 0;
    wire [5:0] coarse; wire [8:0] fine; wire ok, done;
    real f, kc, kf, f0;
    integer s;
    always #31.25 clk = ~clk;
    adpll d(.clk(clk), .rst(rst), .rst_n_async(~rst), .fdiv8(fd), .start(start), .n_div(8'd155), .meas_mode(1'b0), .warm(1'b0), .warm_done(),
            .coarse(coarse), .fine(fine), .lock_ok(ok), .done(done), .div16(), .phi());
    initial begin s = $value$plusargs("KC=%f", kc); s = $value$plusargs("KF=%f", kf); s = $value$plusargs("F0=%f", f0); end
    always begin f = f0 - coarse * kc - fine * kf; #(4.0e9 / f) fd = ~fd; end
    initial begin
        #500 rst = 0; #500 @(posedge clk) start = 1; @(posedge clk) start = 0;
        fork begin wait(done); $display("LOCK_@TOKEN@ %0d %0d %0d", coarse, fine, ok); $finish; end begin #4000000 $display("LOCK none"); $finish; end join
    end
endmodule
"""
# K_c (MHz) and K_f (kHz): the drawn core has K_c/K_f 150..277, the window is proven up to 311 (RF_LOCK_N_MAX); the last pair is the smallest fine unit
# of the contract with a ratio of 400, which only has to lock
LOCK_WINDOW_GAINS = ((9.0, 52.0), (11.0, 47.0), (12.5, 47.0), (14.0, 45.0), (12.0, 30.0))


def _lock_window(scope_files: list[Path], wd: Path) -> tuple[bool, int, int]:
    """(all locked, lowest, highest fine code at hold) for the gains of the drawn core and ten target positions each."""
    adpll = [p for p in scope_files if p.name == "adpll.v"]
    iv, vvp = shutil.which("iverilog"), shutil.which("vvp")
    if not adpll or not iv or not vvp:
        return False, 0, 0
    token = secrets.token_hex(8)
    (wd / "tb_lock.v").write_text(LOCK_WINDOW_TB.replace("@TOKEN@", token), encoding="utf-8")
    r = subprocess.run([iv, "-g2005", "-o", str(wd / "lock.vvp"), str(wd / "tb_lock.v"), str(adpll[0].resolve())], cwd=wd, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        return False, 0, 0

    def one(job: tuple[float, float, float]) -> tuple[bool, int, float]:
        kc, kf, x = job
        f0 = 2480e6 + 256.0 * kf * 1e3 + (20.0 + x) * kc * 1e6
        q = subprocess.run([vvp, "-n", str(wd / "lock.vvp"), f"+KC={kc * 1e6}", f"+KF={kf * 1e3}", f"+F0={f0}"], cwd=wd, capture_output=True, text=True, timeout=120)
        m = re.search(rf"LOCK_{token} (\d+) (\d+) (\d)", q.stdout)
        return (m is not None and m[3] == "1", int(m[2]) if m else 0, kc / kf)

    jobs = [(kc, kf, x) for kc, kf in LOCK_WINDOW_GAINS for x in (0.02, 0.15, 0.3, 0.45, 0.6, 0.75, 0.85, 0.9, 0.95, 0.98)]
    with ThreadPoolExecutor(max_workers=4) as pool:
        res = list(pool.map(one, jobs))
    drawn = [fine for ok, fine, ratio in res if ratio < 0.32]
    return all(ok for ok, _, _ in res), min(drawn), max(drawn)


def _eval_dig_rtl(scope_files: list[Path], must: dict, pdk: Path | None) -> tuple[dict, dict, dict]:
    checks = {"rtl_regression": "Fail", "synth_area": "Fail", "analog_lines": "Fail", "lock_window": "Fail"}
    metrics = {
        "dut_valid": 0,
        "pdk_ready": int(pdk is not None),
        "channels_matched": 0,
        "analog_lines_ok": 0,
        "stdcell_area_um2": 0,
        "latch_count": 0,
    }
    ok, texts = _validate_dig_rtl_bundle(scope_files)
    if not ok:
        return checks, metrics, {"idd_ua": 0}
    metrics["dut_valid"] = 1

    iv_exe = shutil.which("iverilog")
    vvp_exe = shutil.which("vvp")
    yosys_exe = shutil.which("yosys")
    if not iv_exe or not vvp_exe or not yosys_exe or not P0_DIG_TB.is_file():
        return checks, metrics, {"idd_ua": 0}

    with tempfile.TemporaryDirectory(prefix="dig_rtl_") as td:
        wd = Path(td)
        for nm, txt in texts.items():
            (wd / nm).write_text(txt, encoding="utf-8")

        # 1. Closed-loop P0 testbench + bit-exact Ch.37/38/39 832-sample reference check
        # (source: studies/p0_inputs/README.md & studies/p0_inputs/digital/tb/tb_ble_core.v)
        vvp_bin = wd / "tb.vvp"
        token = secrets.token_hex(8)
        tb_p0 = P0_DIG_TB.read_text(encoding="utf-8")
        (wd / "tb_p0.v").write_text(tb_p0.replace('"TB PASS"', f'"TB PASS {token}"'), encoding="utf-8")
        r_iv = subprocess.run(
            [iv_exe, "-g2005", "-o", str(vvp_bin), "tb_p0.v", *DIG_RTL_FILES],
            cwd=wd, capture_output=True, text=True, timeout=60,
        )
        if r_iv.returncode == 0 and vvp_bin.is_file():
            ch_ok = 0
            for ch_idx, ref_fn in BLE_REF_CHANNELS:
                ref_path = P0_DIG_REF_DIR / ref_fn
                if not ref_path.is_file():
                    break
                prefix = f"r_ch{ch_idx}"
                r_vvp = subprocess.run(
                    [vvp_exe, "-n", str(vvp_bin), f"+CHAN={ch_idx}", f"+OUT={prefix}"],
                    cwd=wd, capture_output=True, text=True, timeout=300,
                )
                codes_file = wd / f"{prefix}_codes.txt"
                if (
                    r_vvp.returncode == 0
                    and f"TB PASS {token}" in r_vvp.stdout
                    and "TB FAIL" not in r_vvp.stdout
                    and codes_file.is_file()
                ):
                    got_codes = [int(x) for x in codes_file.read_text(encoding="utf-8").split()]
                    ref_codes = [int(x) for x in ref_path.read_text(encoding="utf-8").split()]
                    if len(got_codes) == BLE_CODE_SAMPLES and got_codes == ref_codes:
                        ch_ok += 1
            metrics["channels_matched"] = ch_ok
            if ch_ok == len(BLE_REF_CHANNELS):
                checks["rtl_regression"] = "Pass"

        # 1b. Analog interface lines check (I5-06, I5-07, I5-09: ft_a, f_a, tap_dac, sw0_en, sw1_en, mon_o)
        tb_al = wd / "tb_analog_lines.v"
        token = secrets.token_hex(8)                               # unknown to the design: a printed PASS text must come from the testbench
        tb_al.write_text(ANALOG_LINES_TB.replace("@TOKEN@", token), encoding="utf-8")
        vvp_al = wd / "tb_al.vvp"
        r_iv_al = subprocess.run(
            [iv_exe, "-g2005", "-o", str(vvp_al), str(tb_al), *DIG_RTL_FILES],
            cwd=wd, capture_output=True, text=True, timeout=60,
        )
        if r_iv_al.returncode == 0 and vvp_al.is_file():
            r_vvp_al = subprocess.run(
                [vvp_exe, "-n", str(vvp_al)],
                cwd=wd, capture_output=True, text=True, timeout=300,
            )
            if (
                r_vvp_al.returncode == 0
                and f"ANALOG_LINES_PASS_{token} " in r_vvp_al.stdout
                and "ANALOG_LINES_FAIL" not in r_vvp_al.stdout
                and "ANALOG_LINES_TIMEOUT" not in r_vvp_al.stdout
            ):
                metrics["analog_lines_ok"] = 1
                checks["analog_lines"] = "Pass"

        # Where the lock ends: at most 320 of the 511 fine units high (fine code >= 191), never at the rail; W_rf_sch judges the supply sensitivity there
        locked, f_lo, f_hi = _lock_window(scope_files, wd)
        metrics.update({"lock_all_ok": int(locked), "lock_fine_min": f_lo, "lock_fine_max": f_hi})
        if locked and f_lo >= 511 - RF_LOCK_N_MAX and f_hi <= 480:
            checks["lock_window"] = "Pass"

        # 2. Yosys 0.33 synthesis to PDK stdcell Liberty (using `tee -q -o stat.json`, avoiding shell `>`)
        if pdk is not None:
            typ_lib = pdk_config.stdcell_typ_liberty(pdk)
            if typ_lib is not None and typ_lib.is_file():
                clk_period_ps = int(round(1.0e9 / float(must["clock_khz"])))
                stat_json = wd / "stat.json"
                ys_cmd = (
                    f"read_verilog {' '.join(DIG_RTL_FILES)}; "
                    "synth -top ble_core; "
                    f"dfflibmap -liberty {typ_lib}; "
                    f"abc -liberty {typ_lib} -D {clk_period_ps}; "
                    f"tee -q -o {stat_json} stat -liberty {typ_lib} -json"
                )
                r_syn = subprocess.run([yosys_exe, "-q", "-p", ys_cmd], cwd=wd, capture_output=True, text=True, timeout=120)
                if r_syn.returncode == 0 and stat_json.is_file():
                    st = json.loads(stat_json.read_text(encoding="utf-8"))
                    design = st.get("design") or {}
                    area_um2 = int(math.ceil(float(design.get("area", 0.0))))
                    by_type = design.get("num_cells_by_type") or {}
                    latches = sum(
                        int(cnt) for ctype, cnt in by_type.items()
                        if "latch" in ctype.lower() or "dlh" in ctype.lower()
                    )
                    metrics["stdcell_area_um2"] = area_um2
                    metrics["latch_count"] = latches
                    idd_est_ua = max(1, int(math.ceil(area_um2 * DIG_REF_IDD_UA / DIG_REF_STDCELL_UM2)))
                    if 0 < area_um2 <= must["stdcell_area_um2_max"] and latches <= must["latch_count_max"]:
                        checks["synth_area"] = "Pass"
                    return checks, metrics, {"idd_ua": idd_est_ua}

    return checks, metrics, {"idd_ua": 0}


# ---------------------------------------------------------------------------
# Wave-2 Physical Layout Evaluators (Hash-bound Cross-Work LVS)
# ---------------------------------------------------------------------------

GATE_LOCKSTEP_TB = """`timescale 1ns/1fs
// RTL (ble_core) and mapped netlist (ble_core_gate) side by side on the same pins; the oscillator model listens only to the lines that leave the
// netlist for the analog blocks (coarse, ft_a, f_a, mod_th, dco_en).  Every output is compared at every clk and fdiv8 edge.
module tb_ble_gate;
    real kf = 50e3, kc = 12e6, f0 = 2.85e9, km, f_dco, half_ns;
    integer fd_codes, fd_air, nsamp = 0, errors = 0, ncmp = 0, scn = 0, i;
    reg clk = 0, rst_n = 1, sclk = 0, csn = 1, mosi = 0, trig = 0, wireless = 1, fdiv8 = 0, chk = 0;
    reg [8:0] pcfg = 9'd0;
    localparam W = 97;
    wire [W-1:0] a, b;                                            // a: RTL, b: netlist
    reg  [W-1:0] seen0 = 0, seen1 = 0;
    ble_core rtl (
        .clk(clk), .rst_n(rst_n), .spi_sclk(sclk), .spi_csn(csn), .spi_mosi(mosi), .trig_a(trig), .wireless_a(wireless), .pcfg_a(pcfg), .fdiv8(fdiv8),
        .spi_miso(a[96]), .lock_o(a[95]), .tx_o(a[94]), .dco_en(a[93]), .coarse(a[92:87]), .fine(a[86:78]), .mod_code(a[77:73]), .bias_sh(a[72]),
        .fine_th(a[71:57]), .mod_th(a[56:35]), .pa_en(a[34]), .pa_dac(a[33:29]), .tap_en(a[28]), .mon_en(a[27]),
        .ft_a(a[26:12]), .f_a(a[11:7]), .tap_dac(a[6:2]), .sw0_en(a[1]), .sw1_en(a[0]), .mon_o(mon_a));
    ble_core_gate gate (
        .clk(clk), .rst_n(rst_n), .spi_sclk(sclk), .spi_csn(csn), .spi_mosi(mosi), .trig_a(trig), .wireless_a(wireless), .pcfg_a(pcfg), .fdiv8(fdiv8),
        .spi_miso(b[96]), .lock_o(b[95]), .tx_o(b[94]), .dco_en(b[93]), .coarse(b[92:87]), .fine(b[86:78]), .mod_code(b[77:73]), .bias_sh(b[72]),
        .fine_th(b[71:57]), .mod_th(b[56:35]), .pa_en(b[34]), .pa_dac(b[33:29]), .tap_en(b[28]), .mon_en(b[27]),
        .ft_a(b[26:12]), .f_a(b[11:7]), .tap_dac(b[6:2]), .sw0_en(b[1]), .sw1_en(b[0]), .mon_o(mon_b));
    wire mon_a, mon_b;
    reg  mon_seen0 = 0, mon_seen1 = 0;
    wire miso = b[96], lock_o = b[95], tx_o = b[94], dco_en = b[93], bias_sh = b[72];
    wire [5:0] coarse = b[92:87];

    function integer ones(input [21:0] x); integer k; begin ones = 0; for (k = 0; k < 22; k = k + 1) ones = ones + x[k]; end endfunction
    // what the oscillator sees: 511 - (units high) and (modulation lines high) - 11
    wire [31:0] units = 32 * ones({7'd0, b[26:12]}) + b[11:7];
    wire signed [31:0] mod = ones(b[56:35]) - 11;

    always #31.25 clk = ~clk;
    initial begin
        if (!$value$plusargs("F0=%f", f0)) f0 = 2.85e9;
        km = 250e3 / 7.0;
        forever begin
            f_dco = f0 - coarse * kc - (511.0 - units) * kf + mod * km;
            half_ns = 4.0e9 / f_dco;
            if (dco_en === 1'b1) #(half_ns) fdiv8 = ~fdiv8;
            else #(10.0);
        end
    end

    task cmp; begin
        ncmp = ncmp + 1;
        if (a !== b || mon_a !== mon_b || (^b) === 1'bx || mon_b === 1'bx) begin
            if (errors < 5) $display("MISMATCH at %0.1f ns: rtl %h/%b gate %h/%b diff %h", $realtime, a, mon_a, b, mon_b, a ^ b);
            errors = errors + 1;
        end
        seen1 = seen1 | b; seen0 = seen0 | ~b;
        if (mon_b) mon_seen1 = 1; else mon_seen0 = 1;
    end endtask
    always @(clk)   if (chk) begin #0.5  cmp; end
    always @(fdiv8) if (chk) begin #0.25 cmp; end

    task spi_xfer(input [15:0] frame, output [7:0] rd);
        integer k;
        begin
            rd = 0; csn = 0; #300;
            for (k = 15; k >= 0; k = k - 1) begin
                mosi = frame[k]; #250; sclk = 1;
                if (k < 8) rd = {rd[6:0], miso};
                #250; sclk = 0;
            end
            #300; csn = 1; #400;
        end
    endtask
    reg [7:0] v;
    task wr(input [3:0] ad, input [7:0] d); begin spi_xfer({1'b1, ad, 3'b000, d}, v); end endtask
    task rd(input [3:0] ad); begin spi_xfer({1'b0, ad, 3'b000, 8'h00}, v); end endtask
    task rd_all; integer k; begin for (k = 0; k < 11; k = k + 1) rd(k[3:0]); end endtask

    // packet codes as the oscillator gets them, one of four clk
    reg [1:0] sub = 2'd0; reg cap = 1'b0;
    // and at every clk of the transmission, for the receiver in verify/packet.py
    always @(posedge clk) if (tx_o === 1'b1) $fdisplay(fd_air, "%0d", mod);
    always @(posedge clk) begin
        if (!cap && tx_o && mod != 0) begin cap <= 1'b1; sub <= 2'd1; $fdisplay(fd_codes, "%0d", mod); nsamp = nsamp + 1; end
        else if (cap && nsamp < 832) begin
            if (sub == 2'd0) begin $fdisplay(fd_codes, "%0d", mod); nsamp = nsamp + 1; end
            sub <= sub + 2'd1;
        end
    end

    reg [8*24-1:0] tok, out;
    initial begin
        if (!$value$plusargs("SCN=%d", scn)) scn = 0;
        if (!$value$plusargs("TOK=%s", tok)) tok = "none";
        if (!$value$plusargs("OUT=%s", out)) out = "gl";
        fd_codes = $fopen({out, "_codes.txt"}, "w"); fd_air = $fopen({out, "_air.txt"}, "w");
        #100 rst_n = 0; #900 chk = 1; #300 rst_n = 1; #1000;
        case (scn)
        0: begin                                                  // wireless packet on channel 39 by the pin, registers read back
            wr(4'd1, 8'd155); rd(4'd1); if (v !== 8'd155) errors = errors + 1;
            wr(4'd2, {6'd34, 2'd2}); wr(4'd0, 8'h07); rd_all;
            trig = 1; #20000 trig = 0;
            wait (tx_o === 1'b1); wait (tx_o === 1'b0); #2000;
            if (lock_o !== 1'b1 || dco_en !== 1'b0 || bias_sh !== 1'b1) errors = errors + 1;
            rd_all;
        end
        1: begin                                                  // measurement mode: all control lines by registers, then a lock by SPI and steady carriers
            wireless = 0; #300;
            for (i = 0; i < 8; i = i + 1) wr(4'd3, 8'h01 << i);
            wr(4'd3, 8'h7f); wr(4'd0, 8'h87);                      // manual, monitor, tap
            for (i = 0; i < 8; i = i + 1) begin wr(4'd1, 8'h01 << i); wr(4'd1, ~(8'h01 << i)); wr(4'd4, 8'h01 << i); wr(4'd4, ~(8'h01 << i)); end
            for (i = 0; i < 16; i = i + 1) begin wr(4'd1, {i[3:0], ~i[3:0]}); wr(4'd3, 8'h15 ^ (i * 8'd9)); end
            wr(4'd4, 8'd20); rd_all;
            wr(4'd0, 8'h00); wr(4'd1, 8'd155); #1000;
            wr(4'd0, 8'h3f);                                      // zero code, SPI trigger with its own warm-up
            wait (lock_o === 1'b1 && dco_en === 1'b1 && bias_sh === 1'b0); #20000;
            wr(4'd0, 8'h66); #400000; rd_all; wr(4'd0, 8'h56); #400000; rd_all;
            wr(4'd0, 8'h00); #5000; if (dco_en !== 1'b0 || bias_sh !== 1'b1) errors = errors + 1;
        end
        2: begin                                                  // largest modulation gain on channel 37, reset in the middle of the next lock
            wr(4'd2, {6'd63, 2'd0}); wr(4'd0, 8'h01);
            trig = 1; #20000 trig = 0;
            wait (tx_o === 1'b1); wait (tx_o === 1'b0); #2000; rd_all;
            trig = 1; #5000 trig = 0; #300000 chk = 0; rst_n = 0; #1000 chk = 1; #1000 rst_n = 1; #2000; rd_all;
        end
        4: begin                                                  // smallest modulation gain on channel 38
            wr(4'd2, {6'd0, 2'd1}); wr(4'd0, 8'h01);
            trig = 1; #20000 trig = 0;
            wait (tx_o === 1'b1); wait (tx_o === 1'b0); #2000; rd_all;
        end
        default: begin                                            // +F0 out of reach: the lock fails, nothing may be sent
            wr(4'd2, {6'd0, 2'd1}); wr(4'd0, 8'h01);
            trig = 1; #20000 trig = 0;
            wait (tx_o === 1'b1); wait (tx_o === 1'b0); #3000; rd_all;
            if (lock_o !== 1'b0 || dco_en !== 1'b0 || nsamp != 0) errors = errors + 1;
        end
        endcase
        $fclose(fd_codes); $fclose(fd_air);
        $display("GL %0s errors=%0d ncmp=%0d seen0=%h seen1=%h mon=%b%b end", tok, errors, ncmp, seen0, seen1, mon_seen0, mon_seen1);
        $finish;
    end
    initial begin #6_000_000; $display("GL timeout"); $finish; end
endmodule
"""
# scenario of the testbench, extra arguments: wireless packet; registers, measurement mode and steady carrier; largest modulation and a reset; a lock that
# must fail; smallest modulation
GATE_SCENARIOS = ((0, ()), (1, ()), (2, ()), (3, ("+F0=2.2e9",)), (4, ()))
# scenario -> channel and frequency step per line: the trim range has to serve every step that W_rf_sch may deliver (contract mod_unit_khz_min / _max)
AIR_SCENARIOS = {0: (39, "nominal"), 2: (37, "mod_unit_khz_min"), 4: (38, "mod_unit_khz_max")}
GATE_LINES = 97
DIG_STA_EVIDENCE = Path("verify/evidence/sta_dig_lay.json")
DIG_CDC_EVIDENCE = Path("verify/evidence/cdc_dig_lay.json")      # arrival times of the lines between the two clocks, from the delay files of the same run
DIG_SDC = Path("verify/evidence/ble_core.sdc")                   # the constraints of that analysis, original file


# Mismatch of one modulation line (one 0.48 x 0.13 um unit): 4.37 % rms, the largest value of 400 draws per corner of the PDK model (field test M2: 4.05 % for two
# units of 0.28 x 0.13 um), scaled to the area.
LINE_SPREAD_SIGMA, LINE_SPREAD_DRAWS = 0.0437, 100


def _line_spread(air: list[int], unit_khz: float, channel: int) -> int:
    """How many of a fixed set of chips with unequal modulation lines still send a packet that decodes.  The lines switch in thermometer order."""
    good = 0
    for draw in range(LINE_SPREAD_DRAWS):
        rng = random.Random(1000 * channel + draw)
        st = [unit_khz * (1.0 + rng.gauss(0.0, LINE_SPREAD_SIGMA)) for _ in range(22)]
        level = {0: 0.0}
        for k in range(1, 12):
            level[k], level[-k] = level[k - 1] + st[10 + k], level[-k + 1] - st[11 - k]
        good += int(packet.decode([level[c] for c in air], 1.0, channel)[0])
    return good


def _gate_lockstep(gate_v: Path, rtl_files: list[Path], pdk: Path, wd: Path) -> tuple[bool, dict[str, int]]:
    """The mapped netlist does on every pin what the RTL does (review finding 2: a netlist with 50 dead control lines had passed).

    Both run side by side; every output is compared at every clk and fdiv8 edge, and the oscillator model sees only the lines that reach the analog blocks.
    Each output has to be seen low and high, so that the comparison says something about it."""
    met = {"gate_compares": 0, "gate_mismatches": 999999, "gate_lines_toggled": 0}
    code = gate_v.read_text(encoding="utf-8")
    code, n = re.subn(r"\bmodule\s+ble_core\b", "module ble_core_gate", code)
    if n != 1:
        return False, met
    (wd / "ls_gate.v").write_text(code, encoding="utf-8")
    (wd / "ls_cells.v").write_text(pdk_config.stdcell_verilog_for_icarus(pdk), encoding="utf-8")
    (wd / "ls_tb.v").write_text(GATE_LOCKSTEP_TB, encoding="utf-8")
    rtl = [str(p.resolve()) for p in rtl_files if p.suffix == ".v"]
    r = subprocess.run([shutil.which("iverilog") or "iverilog", "-g2005", "-DFUNCTIONAL", "-DUNIT_DELAY=#0", "-I", str(rtl_files[0].resolve().parent), "-o", "ls.vvp",
                        "ls_tb.v", "ls_cells.v", "ls_gate.v", *rtl], cwd=wd, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return False, met
    token = secrets.token_hex(8)

    def one(job: tuple[int, tuple[str, ...]]) -> re.Match | None:
        try:
            q = subprocess.run([shutil.which("vvp") or "vvp", "-n", "ls.vvp", f"+SCN={job[0]}", f"+OUT=gl{job[0]}", f"+TOK={token}", *job[1]],
                               cwd=wd, capture_output=True, text=True, timeout=900)
        except subprocess.TimeoutExpired:
            return None
        return re.search(rf"^GL {token} errors=(\d+) ncmp=(\d+) seen0=([0-9a-f]+) seen1=([0-9a-f]+) mon=([01])([01]) end$", q.stdout, re.M) if q.returncode == 0 else None

    with ThreadPoolExecutor(max_workers=4) as pool:
        res = list(pool.map(one, GATE_SCENARIOS))
    if any(m is None for m in res):
        return False, met
    low = high = 0
    for m in res:
        low, high = low | int(m[3], 16), high | int(m[4], 16)
    mon = any(m[5] == "1" for m in res) and any(m[6] == "1" for m in res)
    met = {"gate_compares": sum(int(m[2]) for m in res), "gate_mismatches": sum(int(m[1]) for m in res), "gate_lines_toggled": bin(low & high).count("1") + int(mon)}
    codes = [int(x) for x in (wd / "gl0_codes.txt").read_text(encoding="utf-8").split()]
    ref = [int(x) for x in (P0_DIG_REF_DIR / "ch39_codes.txt").read_text(encoding="utf-8").split()]
    lead = next((k for k, x in enumerate(ref) if x != 0), 0)          # recording starts with the first code that is not zero
    codes_ok = len(codes) >= BLE_CODE_SAMPLES - lead and codes[: len(ref) - lead] == ref[lead:]
    # The packets as a receiver sees them: all three channels, at the smallest, nominal and largest frequency step
    rf = json.loads(Path("governance/contract.json").read_text(encoding="utf-8"))["must"]["W_rf_sch"]
    good = 0
    for scn, (channel, unit) in AIR_SCENARIOS.items():
        air = [int(x) for x in (wd / f"gl{scn}_air.txt").read_text(encoding="utf-8").split()]
        ok, why, m = packet.decode(air, 250.0 / 7.0 if unit == "nominal" else float(rf[unit]), channel)
        good += int(ok)
        met |= {f"air{channel}_{k}": v for k, v in m.items()}
        if not ok:
            print(f"gate_level: packet of channel {channel}: {why} {m}", file=sys.stderr)
    met["air_packets_decoded"] = good
    met["air_line_spread_good"] = sum(
        _line_spread([int(x) for x in (wd / f"gl{scn}_air.txt").read_text(encoding="utf-8").split()], 250.0 / 7.0 if unit == "nominal" else float(rf[unit]), channel)
        for scn, (channel, unit) in AIR_SCENARIOS.items())
    codes_ok = codes_ok and good == len(AIR_SCENARIOS) and met["air_line_spread_good"] == LINE_SPREAD_DRAWS * len(AIR_SCENARIOS)
    return met["gate_mismatches"] == 0 and met["gate_lines_toggled"] == GATE_LINES + 1 and met["gate_compares"] > 1_000_000 and codes_ok, met


def _sdc_as_recorded(ev: dict) -> bool:
    """The constraint file is the one of the analysis, and it says the same clocks and margins as the record."""
    raw = DIG_SDC.read_bytes()
    text = "\n".join(ln for ln in raw.decode("utf-8").splitlines() if not ln.lstrip().startswith("#"))
    clocks = {n: float(p) for n, p in re.findall(r"^create_clock -name (\w+)\s+-period (\S+)", text, re.M)}
    margins = {k: float(v) for k, v in re.findall(r"^set_clock_uncertainty -(setup|hold) (\S+) \[all_clocks\]", text, re.M)}
    return sha256(raw).hexdigest() == ev["sdc_sha256"] and clocks == ev["clocks_ns"] and margins == ev["uncertainty_ns"]


def clock_crossings(netlist: str) -> list[tuple[str, str, str]] | None:
    """Data paths between the two clocks of the mapped core: (source flip-flop, kind of path, capturing flip-flop).  None if one of them is not safe.

    The counter value crosses as Gray code, one bit per count.  That holds only if the bits arrive together: every line has to be a flip-flop of the divided clock, one
    gate and a flip-flop of the 16 MHz clock, all lines alike, and the captured bit may go to nothing but a second flip-flop (review 3, H2-11)."""
    cells = {m[2].strip(): (m[1], {k: v.strip() for k, v in re.findall(r"\.(\w+)\s*\(\s*([^()]*?)\s*\)", m[3])})
             for m in re.finditer(r"^\s*(sg13\w+)\s+(\\\S+\s|\w+)\s*\((.*?)\);", netlist, re.M | re.S)}
    outs = ("Q", "Q_N", "X", "Y")
    driver = {p[k]: n for n, (_, p) in cells.items() for k in outs if k in p}
    loads: dict[str, list[tuple[str, str]]] = {}
    for n, (_, p) in cells.items():
        for k, v in p.items():
            if k not in outs:
                loads.setdefault(v, []).append((n, k))
    is_ff = lambda n: "CLK" in cells[n][1] and "D" in cells[n][1]   # noqa: E731

    def clock(net: str) -> str:
        for _ in range(20):
            if net not in driver or "A" not in cells[driver[net]][1]:
                return net
            net = cells[driver[net]][1]["A"]
        return "?"
    dom = {n: clock(p["CLK"]) for n, (_, p) in cells.items() if is_ff(n)}
    if set(dom.values()) != {"clk", "fdiv8"}:
        return None

    def sources(net: str, seen: set[str]) -> set[str]:
        if net in seen or net not in driver:
            return set()
        seen.add(net)
        n = driver[net]
        return {n} if is_ff(n) else set().union(*(sources(v, seen) for k, v in cells[n][1].items() if k not in outs))
    found = []
    for ff in dom:
        net = cells[ff][1]["D"]
        src = {s for s in sources(net, set()) if dom[s] != dom[ff]}
        if not src:
            continue
        gate = driver[net]
        pins = {k: v for k, v in cells[gate][1].items() if k not in outs}
        direct = [k for k, v in pins.items() if driver.get(v) in src]
        rest = set().union(set(), *(sources(v, set()) for k, v in pins.items() if k not in direct))
        if is_ff(gate) or len(src) != 1 or len(direct) != 1 or rest & src or dom[ff] != "clk":
            return None
        out, second = cells[ff][1].get("Q", ""), ""
        for _ in range(6):                                        # through hold buffers and the gate of the enable, without a branch, to the second flip-flop
            if len(loads.get(out, [])) != 1:
                return None
            second, pin = loads[out][0]
            if is_ff(second):
                break
            out = next(v for k, v in cells[second][1].items() if k in outs)
        if not is_ff(second) or pin != "D" or dom[second] != "clk":
            return None
        s = src.pop()
        found.append((s, f"{cells[s][0]}/{cells[gate][0]}.{direct[0]}/{cells[ff][0]}", ff))
    return sorted(found)


def crossing_skew_ps(ev: dict, sta: dict, lines: list[tuple[str, str, str]] | None) -> int | None:
    """Largest difference of the arrival times of the crossing lines, earliest of all against latest of all, in the worst corner.  None: the record does not fit."""
    if not lines or len(lines) != 5 or len({kind for _, kind, _ in lines}) != 1 or ev["schema"] != "ttihp27a-ble/cdc/v1":
        return None
    if any(ev[k] != sta[k] for k in ("gate_v_sha256", "layout_gds_sha256")) or set(ev["arrival_ps"]) != set(sta["corners"]):
        return None
    if any(set(t) != {f"{a}>{b}" for a, _, b in lines} or any(type(x) is not int or x <= 0 for v in t.values() for x in v) for t in ev["arrival_ps"].values()):
        return None
    return max(max(v[1] for v in t.values()) - min(v[0] for v in t.values()) for t in ev["arrival_ps"].values())


def _dig_timing(gate_v: Path, gds: Path) -> tuple[bool, dict[str, int]]:
    """Setup and hold of the placed and routed core (review finding 15).

    The checking environment has no static timing tool.  The result of LibreLane's multi-corner analysis is therefore frozen with the checks and belongs to
    exactly one netlist and one layout.  ANOTHER DIGITAL LAYOUT FAILS HERE, however good it is: it needs a new analysis, a new evidence file and a new approval."""
    met = {"timing_evidence_match": 0, "setup_slack_min_ps": -999999, "hold_slack_min_ps": -999999, "timing_corners": 0}
    try:
        ev = json.loads(DIG_STA_EVIDENCE.read_text(encoding="utf-8"))
        same = ev["schema"] == "ttihp27a-ble/sta/v1" and ev["gate_v_sha256"] == sha256(gate_v.read_bytes()).hexdigest() and ev["layout_gds_sha256"] == sha256(gds.read_bytes()).hexdigest() and _sdc_as_recorded(ev)
        slack = calc.sta_slack_ps(ev)
        skew = crossing_skew_ps(json.loads(DIG_CDC_EVIDENCE.read_text(encoding="utf-8")), ev, clock_crossings(gate_v.read_text(encoding="utf-8")))
        room = int(1000.0 * (ev["clocks_ns"]["fdiv8"] - ev["uncertainty_ns"]["setup"]))       # one count of the divided clock
    except (OSError, KeyError, TypeError, ValueError, RecursionError):
        return False, met
    if not same or slack is None or skew is None:
        return False, met
    evidence.VALUES["SP-STA"] = slack
    setup, hold = ([v for k, v in slack.items() if k.startswith(kind)] for kind in ("setup", "hold"))
    met = {"timing_evidence_match": 1, "setup_slack_min_ps": min(setup), "hold_slack_min_ps": min(hold), "timing_corners": len(setup),
           "crossing_skew_ps": skew, "crossing_skew_limit_ps": room}
    return min(setup) >= 0 and min(hold) >= 0 and skew <= room, met


def _eval_layout_work(
    work: str,
    scope_files: list[Path],
    must: dict,
    box_um: list[int],
    pdk: Path | None,
    artifacts: dict[str, str],
) -> tuple[dict, dict, dict]:
    gds_path = scope_files[0]
    max_w = int(box_um[2] - box_um[0])
    max_h = int(box_um[3] - box_um[1])
    is_coil = (work == "W_coil_lay")
    is_dig = (work == "W_dig_lay")

    pre = olib.run_klayout_gds_precheck(
        gds_path,
        max_w_um=max_w,
        max_h_um=max_h,
        grid_nm=int(must["grid_nm"]),
        required_pins=list(must["required_pins"]),
        require_mos_gate=not is_coil,
        min_coil_outer_um=int(must.get("coil_outer_um_min", 0)),
        min_coil_trace_width_nm=int(must.get("coil_trace_width_nm_min", 0)),
        require_coil_continuity=is_coil,
        min_shield_overhang_nm=int(must.get("shield_overhang_nm_min", 0)),
    )
    area_um2 = int(pre.get("area_um2", 0))
    metrics = {
        "area_um2": area_um2,
        "w_nm": int(pre.get("w_nm", 0)),
        "h_nm": int(pre.get("h_nm", 0)),
        "offgrid": int(pre.get("offgrid", 0)),
        "bad_angle": int(pre.get("bad_angle", 0)),
        "forbidden_shapes": int(pre.get("forbidden_shapes", 0)),
        "bad_vias": int(pre.get("bad_vias", 0)),
        "mom_markers": int(pre.get("mom_markers", 0)),
        "mom_layers_min": int(pre.get("mom_layers_min", 0)),
        "pdk_ready": int(pdk is not None),
    }

    if is_coil:
        # The simulated oscillator is only as good as L and Q: the coil has to be the one that was solved, not just any coil of that size
        same = olib.run_tile_tool("coil", str(gds_path), "governance/connections.json")
        metrics["coil_differences"] = len(same.get("reasons", [1]))
        checks = {"gds_precheck": "Pass" if pre.get("ok") and same.get("ok") else "Fail", "drc": "Fail"}
        drc_ok, drc_cnt = olib.run_pdk_drc(gds_path, pdk, int(must["drc_errors_max"]))
        metrics["drc_violations"] = max(0, drc_cnt) if drc_cnt >= 0 else 999999
        if drc_ok:
            checks["drc"] = "Pass"
        return checks, metrics, {"area_um2": area_um2}

    if is_dig:
        checks = {
            "gds_precheck": "Pass" if pre.get("ok") else "Fail",
            "gate_level": "Fail",
            "timing": "Fail",
            "drc": "Fail",
            "lvs": "Fail",
        }
        gate_v = scope_files[1]
        v_ok, _, _ = olib.validate_verilog_dut(gate_v, "ble_core", DIG_PORTS, allowed_includes=set())
        metrics["gate_netlist_valid"] = int(v_ok)

        # Require upstream bound W_dig_rtl files (mounted via DAG `bind` edge from W_dig_rtl)
        up_rtl_dir = Path("workspace/cells/W_dig_rtl")
        up_rtl_paths = [up_rtl_dir / fn for fn in (*DIG_RTL_FILES, "ble_consts.vh")]
        up_rtl_ok = all(p.is_file() for p in up_rtl_paths) and _validate_dig_rtl_bundle(up_rtl_paths)[0]
        metrics["upstream_bound_valid"] = int(up_rtl_ok)
        if up_rtl_ok:
            h_rtl = sha256()
            for p in sorted(up_rtl_paths):
                h_rtl.update(p.name.encode("utf-8") + b"\0" + p.read_bytes() + b"\0")
            artifacts["upstream_rtl_sha256"] = h_rtl.hexdigest()

        drc_ok, drc_cnt = olib.run_pdk_drc(gds_path, pdk, int(must["drc_errors_max"]))
        if drc_cnt >= 0:
            metrics["drc_violations"] = drc_cnt
        if drc_ok:
            checks["drc"] = "Pass"

        tim_ok, tim_met = _dig_timing(gate_v, gds_path)
        metrics.update(tim_met)
        if tim_ok:
            checks["timing"] = "Pass"

        yosys_exe = shutil.which("yosys")
        iv_exe = shutil.which("iverilog")
        vvp_exe = shutil.which("vvp")
        if v_ok and up_rtl_ok and pdk is not None and yosys_exe and iv_exe and vvp_exe:
            v_cells = pdk_config.stdcell_verilog_path(pdk)
            typ_lib = pdk_config.stdcell_typ_liberty(pdk)
            if v_cells.is_file() and typ_lib is not None and typ_lib.is_file():
                with tempfile.TemporaryDirectory(prefix="dig_gl_") as td:
                    wd = Path(td)
                    # Verify gate.v contains strictly mapped PDK standard cells (0 generic $/RTL cells)
                    gate_stat = wd / "gate_stat.json"
                    r_chk = subprocess.run(
                        [yosys_exe, "-q", "-p",
                         f"read_liberty -lib {typ_lib}; read_verilog {gate_v.resolve()}; "
                         f"hierarchy -check -top ble_core; flatten; tee -q -o {gate_stat} stat -liberty {typ_lib} -json"],
                        cwd=wd, capture_output=True, text=True, timeout=60,
                    )
                    pure_gates = False
                    if r_chk.returncode == 0 and gate_stat.is_file():
                        gst = json.loads(gate_stat.read_text(encoding="utf-8"))
                        by_type = (gst.get("design") or {}).get("num_cells_by_type") or {}
                        total_cells = sum(int(v) for v in by_type.values())
                        bad_cells = sum(int(v) for k, v in by_type.items() if k.startswith("$"))
                        pure_gates = (total_cells >= 500 and bad_cells == 0)
                        metrics["gate_stdcells"] = total_cells

                    # The netlist against the RTL on every pin, and the packet of channel 39 as the oscillator gets it
                    if pure_gates:
                        gl_ok, gl_met = _gate_lockstep(gate_v, up_rtl_paths, pdk, wd)
                        metrics.update(gl_met)
                        if gl_ok:
                            checks["gate_level"] = "Pass"

                    # LVS comparing layout.gds against gate.v converted to SPICE + PDK stdcells
                    if pure_gates:
                        # Yosys' write_spice knows neither the pin order of the PDK's CDL cells nor their supplies: convert from JSON (finding I5-11)
                        js_gate = wd / "gate.json"
                        r_sp = subprocess.run(
                            [yosys_exe, "-q", "-p",
                             f"read_verilog {gate_v.resolve()}; hierarchy -top ble_core; write_json {js_gate}"],
                            cwd=wd, capture_output=True, text=True, timeout=60,
                        )
                        if r_sp.returncode == 0 and js_gate.is_file():
                            try:
                                lvs_ok, lvs_metrics = olib.run_pdk_lvs(
                                    gds_path,
                                    pdk_config.gate_json_to_cdl(json.loads(js_gate.read_text(encoding="utf-8")), "ble_core",
                                                                pdk_config.stdcell_cdl_path(pdk).read_text(encoding="utf-8")),
                                    pdk,
                                    expected_subckt="ble_core",
                                    include_stdcells=True,
                                )
                            except subprocess.TimeoutExpired:      # a netlist that does not match can keep the comparison busy for minutes
                                lvs_ok, lvs_metrics = False, {"lvs_timeout": 1}
                            metrics.update(lvs_metrics)
                            if lvs_ok:
                                checks["lvs"] = "Pass"

        return checks, metrics, {"area_um2": area_um2}

    if int(must.get("shield_overhang_nm_min", 0)) > 0:
        sh = olib.run_tile_tool("shield", str(gds_path), str(int(must["shield_overhang_nm_min"]) / 1000.0), "vtail")
        metrics["shield_open_um2"] = int(math.ceil(float(sh.get("uncovered_um2", 999999.0))))
        metrics["shield_open_over_junction_nm2"] = int(round(1e6 * float(sh.get("over_junction_um2", 999.0))))
        if not (sh.get("ok") and float(sh["uncovered_um2"]) <= olib.SHIELD_OPEN_UM2_MAX and float(sh["over_junction_um2"]) <= olib.SHIELD_OPEN_OVER_JUNCTION_UM2_MAX):
            pre = {**pre, "ok": False}

    # Analog Layout Works: W_rf_lay, W_bias_lay, W_div_lay, W_txio_lay
    # Cross-Work LVS compares layout.gds strictly against the upstream Wave-1 schematic netlist
    # mounted via the DAG `bind` edge (NEVER a local netlist inside W_*_lay).
    checks = {
        "gds_precheck": "Pass" if pre.get("ok") else "Fail",
        "drc": "Fail",
        "lvs": "Fail",
        "pex": "Fail",
    }
    upstream_map = {
        "W_rf_lay":   (Path("workspace/cells/W_rf_sch/netlist.spice"),   "rf_core",    RF_PORTS,   False),
        "W_bias_lay": (Path("workspace/cells/W_bias_sch/netlist.spice"), "bias_sh",    BIAS_PORTS, False),
        "W_div_lay":  (Path("workspace/cells/W_div_sch/netlist.spice"),  "div8_chain", DIV_PORTS,  True),
        "W_txio_lay": (Path("workspace/cells/W_txio_sch/netlist.spice"), "txio_stage", TXIO_PORTS, False),
    }
    up_sp_path, exp_sub, exp_ports, inc_std = upstream_map[work]
    sp_ok, up_sp_text, _ = olib.validate_spice_subckt(
        up_sp_path,
        exp_sub,
        exp_ports,
        allowed_stdcells=pdk_config.divider_required_stdcells() if inc_std else (),
        allow_local=exp_sub == "bias_sh",
    )
    metrics["upstream_bound_valid"] = int(sp_ok)
    if sp_ok:
        artifacts["upstream_netlist_sha256"] = sha256(up_sp_path.read_bytes()).hexdigest()

    drc_ok, drc_cnt = olib.run_pdk_drc(gds_path, pdk, int(must["drc_errors_max"]))
    if drc_cnt >= 0:
        metrics["drc_violations"] = drc_cnt
    if drc_ok:
        checks["drc"] = "Pass"

    if sp_ok:
        lvs_ok, lvs_metrics = olib.run_pdk_lvs(
            gds_path,
            up_sp_text,
            pdk,
            expected_subckt=exp_sub,
            include_stdcells=inc_std,
            compare_diffusion=True,
        )
        metrics.update(lvs_metrics)
        if lvs_ok:
            checks["lvs"] = "Pass"

    if work == "W_rf_lay":
        # Capacitance of the wiring alone: the drawn MOM capacitors are devices of the netlist, Magic would add them to the wiring (1.3 pF instead of 0.16)
        with tempfile.TemporaryDirectory(prefix="rf_nomom_") as td:
            bare = Path(td) / gds_path.name
            olib.run_wiring_tool("strip", str(gds_path), str(bare))
            pex_ok, c_ff = olib.run_magic_pex_cap(bare, pdk, diff_pair=("p", "n"), max_ff=int(must["tank_wiring_diff_ff_max"]))
        metrics["tank_wiring_diff_ff"] = max(0, c_ff)
        # Series resistance of the tank wiring: it lowers the loop gain directly (finding I5-13).  The testbench of W_rf_sch assumes RF_RAIL_OHM.
        checks["tank_loss"] = "Fail"
        loss = olib.run_wiring_tool("loss", str(gds_path), "governance/rf_wiring.json")
        metrics["tank_wiring_mohm"] = int(round(1000.0 * loss["ohm"])) if loss and loss.get("ohm") else 999999
        if loss and metrics["tank_wiring_mohm"] <= int(must["tank_wiring_mohm_max"]):
            checks["tank_loss"] = "Pass"
    elif work == "W_bias_lay":
        # The hold node spans the whole tail (about 90 x 70 um), so its total capacitance is mostly harmless.  Judged is the coupling to
        # nets that move: the drains cs, the hold switch controls, the supply (finding I5-02; limits derived from a complete trial layout).
        pex_ok, c_ff, by_net = olib.run_magic_pex_couplings(gds_path, pdk, "vtail", {
            "cs": int(must["hold_couple_cs_ff_max"]), "vdd": int(must["hold_couple_vdd_ff_max"]),
            "hold_en": int(must["hold_couple_ctrl_ff_max"]), "dco_en": int(must["hold_couple_ctrl_ff_max"]),
            "vb_ref": int(must["hold_couple_ref_ff_max"]), "ibias_div": int(must["hold_couple_ref_ff_max"]),
        })
        metrics.update({f"hold_couple_{k}_ff": v for k, v in by_net.items()} | {"hold_couple_total_ff": max(0, c_ff)})
        # Everything together, substrate included: the same limit as on the finished tile (run_top.py)
        pex_ok = pex_ok and 0 < c_ff <= int(must["hold_couple_total_ff_max"])
    elif work == "W_div_lay":
        pex_ok, c_ff = olib.run_magic_pex_cap(gds_path, pdk, target_net="fdiv8", max_ff=int(must["node_wiring_ff_max"]))
    else:
        pex_ok, c_ff = olib.run_magic_pex_cap(gds_path, pdk, target_net="ua2", max_ff=int(must["ua2_parasitic_ff_max"]))

    if pex_ok:
        checks["pex"] = "Pass"
        metrics["extracted_cap_ff"] = c_ff

    return checks, metrics, {"area_um2": area_um2}


def main() -> None:
    if os.environ.get("PRISM_STAGE") == "QUALIFICATION":
        return evidence.qualification()
    work = os.environ["PRISM_WORK_ID"]
    plan = json.loads(Path("governance/plan.json").read_text(encoding="utf-8"))
    contract = json.loads(Path("governance/contract.json").read_text(encoding="utf-8"))
    floorplan = yaml.safe_load(Path("governance/floorplan.yaml").read_text(encoding="utf-8"))
    budget = yaml.safe_load(Path("governance/budget.yaml").read_text(encoding="utf-8"))
    allocs = budget.get("allocations") or {}

    gate = plan["atomic_gates"][work]
    scope_rel = list(plan["subagent_tasks"][work]["write_scope"])
    scope_paths = [Path(p) for p in scope_rel]

    fail_checks = {c: "Fail" for c in gate["required_checks"]}
    zero_budget = {a: 0 for a in gate["budget_axes"]}

    # Missing or unreadable DUT files -> Fail cleanly without crashing
    artifacts: dict[str, str] = {}
    h_all = sha256()
    for rel, p in zip(scope_rel, scope_paths):
        if not p.is_file():
            print(json.dumps({
                "schema": "prism.work-measurement/v1",
                "work": work,
                "recipe": gate["recipe"],
                "corners": gate["corners"],
                "checks": fail_checks,
                "metrics": {"dut_present": 0},
                "budget_usage": zero_budget,
                "artifacts": {},
            }, sort_keys=True))
            return
        try:
            blob = p.read_bytes()
        except OSError:
            print(json.dumps({
                "schema": "prism.work-measurement/v1",
                "work": work,
                "recipe": gate["recipe"],
                "corners": gate["corners"],
                "checks": fail_checks,
                "metrics": {"dut_present": 0},
                "budget_usage": zero_budget,
                "artifacts": {},
            }, sort_keys=True))
            return
        f_sha = sha256(blob).hexdigest()
        artifacts[Path(rel).name.replace(".", "_")] = f_sha
        h_all.update(rel.encode("utf-8") + b"\0" + blob + b"\0")
    artifacts["dut"] = h_all.hexdigest()

    must = contract["must"][work]
    pdk = olib.find_pdk_root()

    try:
        if work == "W_rf_sch":
            lim_um2 = int((allocs.get("W_rf_lay") or {}).get("area_um2", 0))
            checks, metrics, usage = _eval_rf_sch(scope_paths, must, pdk, lim_um2)
        elif work == "W_bias_sch":
            lim_um2 = int((allocs.get("W_bias_lay") or {}).get("area_um2", 0)) - BIAS_DECAP_AREA_UM2
            checks, metrics, usage = _eval_bias_sch(scope_paths, must, pdk, lim_um2)
        elif work == "W_div_sch":
            lim_um2 = int((allocs.get("W_div_lay") or {}).get("area_um2", 0))
            checks, metrics, usage = _eval_div_sch(scope_paths, must, pdk, lim_um2)
        elif work == "W_txio_sch":
            lim_um2 = int((allocs.get("W_txio_lay") or {}).get("area_um2", 0))
            checks, metrics, usage = _eval_txio_sch(scope_paths, must, pdk, lim_um2)
        elif work == "W_dig_rtl":
            checks, metrics, usage = _eval_dig_rtl(scope_paths, must, pdk)
        else:
            box_um = floorplan["regions_um"][work]
            checks, metrics, usage = _eval_layout_work(work, scope_paths, must, box_um, pdk, artifacts)
    except Exception:
        checks = fail_checks
        metrics = {"dut_present": 1, "oracle_exception": 1}
        usage = zero_budget

    metrics["dut_present"] = 1
    evidence.enforce(work, checks)
    out_checks = {c: ("Pass" if checks.get(c) == "Pass" else "Fail") for c in gate["required_checks"]}
    out_usage = {a: max(0, int(usage.get(a, 0))) for a in gate["budget_axes"]}

    out = {
        "schema": "prism.work-measurement/v1",
        "work": work,
        "recipe": gate["recipe"],
        "corners": gate["corners"],
        "checks": out_checks,
        "metrics": {k: int(v) for k, v in metrics.items()},
        "budget_usage": out_usage,
        "artifacts": artifacts,
    }
    evidence.emit(work, out)
    print(json.dumps(out, sort_keys=True))


if __name__ == "__main__":
    main()
