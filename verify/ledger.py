"""Area and supply-current ledger of the BLE beacon (integers: um2, uA).

Each row: block, item, low, expected, basis.  'low' is the most favourable reading of the evidence
(ideal packing, no routing), 'expected' includes the overhead quoted in the P0 documents.
Sources: P0 = ttihp27a-ble docs/handoff_rev2.1.md and p0-3_rf/results.md; U = 2026-12-16 Undine layouts
(bounding boxes in studies/area/measured.json); PS = studies/prescaler.
"""

TILE_UM2 = 131620            # 419.52 x 313.74 um, largest analog tile in the TT IHP template (1x2 or 2x2)
SPEC_IDD_UA = 10000          # spec rev 2.0 section 4.3, transmit peak 6-10 mA


# Option B with the finished trial layouts of iteration 5 (every block and the whole tile: DRC 0, LVS match; good samples in verify/fixtures).
# 'low' is the drawn outline, 'expected' the allocation in governance/budget.yaml.
TRIAL_ROWS = [
    ("coil", "keep-out 210 x 309 um", 64890, 64890, "P0 floorplan_v0, coil drawn in W_coil_lay"),
    ("W_digital", "ble_core macro 200.16 x 173.88 um", 34804, 34804, "placed and routed, W_dig_lay"),
    ("W_rf_core", "drawn 98 x 121.28 um", 11885, 12050, "W_rf_lay"),
    ("W_bias_sh", "drawn 107 x 106 um", 11342, 11350, "W_bias_lay"),
    ("W_divider", "drawn, with well and guard ring", 601, 610, "W_div_lay"),
    ("W_txio", "drawn", 945, 950, "W_txio_lay"),
    ("decap", "no separate cells: only about 4 pF inside the digital macro", 0, 0, "open point, docs/iter5_findings.md"),
    ("margins", "tile edge, supply stripes and wiring channels between the blocks", 5881, 5881, "P0 floorplan_v0: usable 200.16 x 304 um; the tile is drawn"),
]


def area_rows(tail_w=40, ch_pf=20, decap_um2=12660, lsb_ff=20, i_ma=8, coil_pct=100, small_digital=False, trial=False):
    if trial:
        return TRIAL_ROWS
    mt = 15 * i_ma                              # tail units, 8 mA = 120
    coil = (180 * coil_pct // 100 + 30) * 309   # full-height column; the strip above a shorter coil is not counted as free
    # Unmodified P0 RTL placed and routed at 200.16 x 173.88 um (44 rows, 88 %): DRC 0, STA met, studies/digital_area
    dig = 34804 if small_digital else 36317
    # Coarse bank: per side 2*LSB*(2^6-1), two sides.  Density 1.29 fF/um2 (PDK model, 5x5 um plate) to
    # 1.13 fF/um2 (bounding box of the 3.5 um unit cell, 15.8 fF / 14.0 um2).
    mom_ff = 2 * 2 * lsb_ff * 63
    # hv tail: 120 x W/1 um; finger pitch 1.36 um = gate 1.0 + contacted diffusion 0.36 (low), 1.59 um = U coupon / 4
    return [
        ("coil", f"keep-out, coil at {coil_pct} %", coil, coil, "P0 floorplan_v0, 15 um clearance"),
        ("W_digital", "ble_core macro", dig, dig, "U ble_core.gds; small: studies/digital_area"),
        ("margins", "tile edge and gaps of the left part", 0, 5881, "P0 floorplan_v0: usable 200.16 x 304 um"),
        ("W_rf_core", "cross-coupled pair", 2497, 2497, "U dco_pair.gds"),
        ("W_rf_core", "CML /2 without load resistors", 2172, 2172, "U cml_div2.gds"),
        ("W_rf_core", f"coarse MOM bank {mom_ff} fF", mom_ff * 100 // 129, mom_ff * 100 // 113, "P0 ch_cap / U mom_15f.gds"),
        ("W_rf_core", "fine + modulation bank, 1066 units", 1300, 2400, "P0 pitch 1.0-1.5 um (estimate)"),
        ("W_rf_core", f"lv cascode {mt} x 10/0.13 um", 5 * mt, 6 * mt, "estimate, pitch 0.5 um"),
        ("W_bias_sh", f"hv tail {mt} x {tail_w}/1 um", mt * tail_w * 136 // 100, mt * tail_w * 159 // 100, "U tail_hv.gds"),
        ("W_bias_sh", f"hold capacitor {ch_pf} pF", ch_pf * 1000 * 100 // 370, ch_pf * 1000 * 130 // 370, "P0 results 4.6, 3.70 fF/um2, x1.0 / x1.3"),
        ("W_bias_sh", "reference, mirrors, replica, S/H switch", 1000, 1500, "estimate"),
        ("W_divider", "converter and /4", 200, 300, "PS, estimate"),
        ("W_txio", "amplitude DAC, ua[2] stage, ua[0..1] switches", 300, 500, "estimate, not designed"),
        ("decap", "MOSCAP", decap_um2, decap_um2, "P0 floorplan_v0, 76 pF"),
    ]


def idd_rows(i_ma=8, **_):
    # Simulated supply current, not the nominal 8 mA: W_rf_sch 6.66 mA at most in iteration 5 (P0: 7.0 mA), rounded up to 6.8 mA.
    # For 7 mA nominal it is scaled by the simulated ratio 5.96 / 6.78 (FF 85 C 1.32 V, studies/rf_compare).
    dco = {8: 6800, 7: 5980}[i_ma]
    return [
        ("W_rf_core", f"DCO, {i_ma} mA nominal", dco, dco, "P0 hv_tail, studies/rf_compare"),
        ("W_divider", "CML /2, converter and /4", 830, 1800, "W_div_sch at 60 uA reference: 1677 uA, rounded up"),
        ("W_digital", "ble_core", 950, 950, "P0 power_windows, typical"),
        ("W_bias_sh", "tail reference and replica branches", 134, 200, "2 x 8 mA/120, plus core (estimate)"),
    ]


def totals(rows):
    return sum(r[2] for r in rows), sum(r[3] for r in rows)


# decap 3166 um2 = 19 pF is what floorplan v1 leaves for option B; see studies/decap for the ripple estimate.
SMALL = dict(tail_w=20, ch_pf=10, decap_um2=3166, small_digital=True)
VARIANTS = {
    "OPT_A_P0_RECOMMENDED": dict(tail_w=40, ch_pf=20, decap_um2=12660),
    "OPT_B_COMPACT_8MA": dict(SMALL, trial=True),
    "OPT_C_COMPACT_7MA": dict(SMALL, i_ma=7),
    "OPT_D_7MA_COIL95": dict(SMALL, i_ma=7, coil_pct=95),
    "OPT_E_8MA_COIL95": dict(SMALL, coil_pct=95),
    "OPT_F_8MA_COIL90": dict(SMALL, coil_pct=90),
}


MEAS_IDD_UA = 10800         # owner decision 2026-12-27 (DEC-02): whole chip in measurement mode; the wireless limit is budget.yaml total.idd_ua
# Lines that the digital core drives only outside the wireless mode: monitor clock 19.375 MHz (uo_out[0]) and 16 MHz SPI at most, 2 pF each, 1.32 V
MEAS_LINES_UA = 95


def mode_currents(rf_ua: int, meas_ua: int, budget: dict) -> tuple[bool, dict[str, int]]:
    """Peak supply current of the whole chip in both modes.  rf_ua: oscillator with the wiring of the tile, meas_ua: measurement output, both simulated at their
    worst corner; divider, bias and digital core with their full allocation, which their own checks may not exceed.  All peaks are taken as simultaneous."""
    al = budget["allocations"]
    rest = sum(int(al[w]["idd_ua"]) for w in ("W_div_sch", "W_bias_sch", "W_dig_rtl"))
    wireless = rf_ua + rest
    met = {"mode_wireless_idd_ua": wireless, "mode_meas_idd_ua": wireless + meas_ua + MEAS_LINES_UA}
    return rf_ua > 0 and meas_ua > 0 and wireless <= int(budget["total"]["idd_ua"]) and met["mode_meas_idd_ua"] <= MEAS_IDD_UA, met


def mode_selftest() -> str:
    b = {"total": {"idd_ua": 10000}, "allocations": {"W_div_sch": {"idd_ua": 1800}, "W_bias_sch": {"idd_ua": 200}, "W_dig_rtl": {"idd_ua": 950}}}
    for name, rf, meas, want in (("good", 6619, 619, True), ("wireless_over", 7051, 100, False), ("meas_over", 6800, 956, False), ("rf_missing", 0, 619, False), ("meas_missing", 6619, 0, False)):
        if mode_currents(rf, meas, b)[0] != want:
            return f"mode_current_{name}"
    return ""
