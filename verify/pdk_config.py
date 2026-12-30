"""Single PDK- and toolchain-specific configuration module for verify/ oracles.

This is the ONLY module in verify/ that knows the PDK identifier, PDK filesystem paths,
GDSII layer/datatype numbers, via cut dimensions, compact-model library names, OSDI objects,
or PDK DRC/LVS/Magic runner invocations. Every path and tool configuration is loaded from
`verify/toolchain.json` (with `PRISM_PDK_ROOT` overriding `pdk.root` as specified there).
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil

TOOLCHAIN_PATH = Path(__file__).resolve().parent / "toolchain.json"


def load_toolchain() -> dict:
    tc = json.loads(TOOLCHAIN_PATH.read_text(encoding="utf-8"))
    prefixes = [str(p) for p in (tc.get("path_prefix") or []) if p]
    if prefixes:
        cur = os.environ.get("PATH", "")
        parts = cur.split(":") if cur else []
        for pref in reversed(prefixes):
            if pref not in parts:
                parts.insert(0, pref)
        os.environ["PATH"] = ":".join(parts)
    return tc


def tool_version(name: str) -> str:
    tc = load_toolchain()
    return str((tc.get("tools") or {}).get(name, "unknown"))


def pdk_python_exe() -> str:
    tc = load_toolchain()
    cand = str(tc.get("pdk_python") or "")
    if cand and Path(cand).is_file():
        return cand
    return shutil.which("python3") or "python3"


def resolve_pdk_root() -> Path | None:
    """Resolve PDK root strictly from PRISM_PDK_ROOT or verify/toolchain.json (no filesystem guessing)."""
    tc = load_toolchain()
    raw = os.environ.get("PRISM_PDK_ROOT") or (tc.get("pdk") or {}).get("root")
    if not raw:
        return None
    root = Path(str(raw))
    # PRISM r23 passes the parent folder of the PDK (PRISM_PDK_ROOT/PRISM_PDK_ID); older versions passed the PDK itself
    sub = root / os.environ.get("PRISM_PDK_ID", "ihp-sg13cmos5l")
    root = sub if sub.is_dir() else root
    req = (
        root / "libs.tech/ngspice/osdi/psp103.osdi",
        root / "libs.tech/ngspice/models/cornerMOSlv.lib",
        root / "libs.tech/magic/ihp-sg13cmos5l.magicrc",
        root / "libs.ref/sg13cmos5l_stdcell/spice/sg13cmos5l_stdcell.spice",
    )
    return root if all(p.is_file() for p in req) else None


# ---------------------------------------------------------------------------
# GDSII layer numbers & physical rules (source: PDK libs.tech/klayout/tech/sg13cmos5l.map & sg13cmos5l.lyp)
# ---------------------------------------------------------------------------

# Allowed physical drawing layers on the 5-metal-minus-TM1 analog tile:
# Activ(1/0), GatPoly(5/0), Cont(6/0), nSD(7/0), Metal1(8/0), Metal2(10/0), pSD(14/0),
# Via1(19/0), Via2(29/0), Metal3(30/0), NWell(31/0), ThickGateOx(44/0), Via3(49/0), Metal4(50/0).
# Source: PDK libs.tech/klayout/tech/sg13cmos5l.map & studies/trial_layout/trial.py line 13.
DRAW_LAYERS: list[tuple[int, int]] = [
    (1, 0), (5, 0), (6, 0), (7, 0), (8, 0), (10, 0), (14, 0),
    (19, 0), (29, 0), (30, 0), (31, 0), (44, 0), (49, 0), (50, 0),
    (28, 0), (111, 0), (128, 0),    # salicide block, extension block, poly resistor: the same list as verify/tile.py
]

# Metals and vias used for wiring, their sheet resistance and the resistance of one via cut at 25 C (typical; Magic extraction deck of the PDK,
# ihp-sg13cmos5l-extract.tech lines 77-81: 110 / 88 / 88 / 88 mohm per square; via 9 ohm per cut from the technology LEF)
WIRING_LAYERS = {"m1": (8, 0), "v1": (19, 0), "m2": (10, 0), "v2": (29, 0), "m3": (30, 0), "v3": (49, 0), "m4": (50, 0)}
SHEET_OHM = {"m1": 0.110, "m2": 0.088, "m3": 0.088, "m4": 0.088}
VIA_OHM = 9.0
# Recognition markers of the MOM capacitors (Recog.mom, Recog.momf): the metal inside is the device, not wiring
MOM_MARKER_LAYERS = [(99, 39), (99, 40)]

# Forbidden layers inside the Tiny Tapeout SG13CMOS5L analog tile:
# HeatTrans(51/0), HeatRes(52/0) [studies/trial_layout/trial.py line 100];
# Via4(66/0), Metal5(67/0), TopVia2(133/0), TopMetal2(134/0) [absent in SG13CMOS5L: sg13cmos5l.map line 75];
# TopVia1(125/0), TopMetal1(126/0) [reserved for TT chip-level PDN: intent_spec.json & studies/p0_inputs/README.md];
# NoMetFiller(160/24) [forbidden by studies/p0_inputs/handoff_rev2.1.md sec. 2 #13].
FORBIDDEN_LAYERS: list[tuple[int, int]] = [
    (51, 0), (52, 0), (66, 0), (67, 0), (125, 0), (126, 0), (133, 0), (134, 0),
]

# Exact square cut dimensions in nm: Cont=160 nm, Via1=190 nm, Via2=190 nm, Via3=190 nm.
# Source: PDK libs.tech/klayout/tech/drc/rule_decks/ & studies/trial_layout/trial.py lines 40, 46.
# Contacts (6/0): squares of 160 nm, or bars of 160 nm x at least 340 nm in the PDK's resistors (rules Cnt.a, CntB.a, CntB.a1)
CONTACT_LAYER = (6, 0)
CONTACT_BAR_MIN_LEN_NM = 340
VIA_SPECS_NM: dict[tuple[int, int], int] = {
    (6, 0): 160,
    (19, 0): 190,
    (29, 0): 190,
    (49, 0): 190,
}

# Metal drawing layer -> valid pin/text label layers (source: PDK libs.tech/klayout/tech/sg13cmos5l.map).
METAL_PIN_MAP: list[tuple[tuple[int, int], list[tuple[int, int]]]] = [
    ((8, 0), [(8, 25), (8, 2), (63, 0)]),
    ((10, 0), [(10, 25), (10, 2), (63, 0)]),
    ((30, 0), [(30, 25), (30, 2), (63, 0)]),
    ((50, 0), [(50, 25), (50, 2), (63, 0)]),
]

PRBOUNDARY_LAYER: tuple[int, int] = (189, 4)   # DIEAREA / prBoundary (sg13cmos5l.map line 81)
ACTIVE_LAYER: tuple[int, int] = (1, 0)         # Activ (studies/trial_layout/trial.py line 13)
POLY_LAYER: tuple[int, int] = (5, 0)           # GatPoly (studies/trial_layout/trial.py line 13)
THICK_OX_LAYER: tuple[int, int] = (44, 0)      # ThickGateOx (studies/trial_layout/trial.py line 14)
SHIELD_LAYERS: list[tuple[int, int]] = [(30, 0), (50, 0)]  # M3 & M4 optical shield (studies/p0_inputs/handoff_rev2.1.md sec. 3.4)

# Fringe MOM capacitor (`cap_cmomf`) LVS recognition marker and Metal1..Metal4 finger layers (mmin=1, mmax=4).
# Source: PDK libs.tech/klayout/tech/lvs/rule_decks/{layers_definitions.lvs,cap_cmomf_derivations.lvs}
# (`recog_momf = get_polygons(99, 40)`) & libs.tech/klayout/python/sg13cmos5l_pycell_lib/ihp/cap_cmomf_code.py.
MOM_CAP_MARKER_LAYER: tuple[int, int] = (99, 40)
MOM_FINGER_METALS: list[tuple[int, int]] = [(8, 0), (10, 0), (30, 0), (50, 0)]

# On-chip differential coil layers: M2 || M3 || M4 winding with M1 crossunder and Via1/Via2/Via3 interconnects.
# Source: studies/p0_inputs/README.md ("M2・M3・M4 を並列にした 3 層、交差部は M1") & sg13cmos5l.map.
COIL_WINDING_LAYERS: list[tuple[int, int]] = [(10, 0), (30, 0), (50, 0)]
COIL_CROSSUNDER_LAYER: tuple[int, int] = (8, 0)
COIL_STACK_METALS: list[tuple[int, int]] = [(8, 0), (10, 0), (30, 0), (50, 0)]
COIL_STACK_VIAS: list[tuple[tuple[int, int], tuple[int, int], tuple[int, int]]] = [
    ((8, 0), (19, 0), (10, 0)),
    ((10, 0), (29, 0), (30, 0)),
    ((30, 0), (49, 0), (50, 0)),
]
COIL_PIN_TEXT_LAYERS: list[tuple[tuple[int, int], tuple[int, int]]] = [
    ((50, 25), (50, 0)),
    ((50, 2), (50, 0)),
    ((30, 25), (30, 0)),
    ((30, 2), (30, 0)),
    ((10, 25), (10, 0)),
    ((10, 2), (10, 0)),
]

# L1 minimal KLayout probe layer specs: M1(8/0, min width 0.16 um), Via1(19/0, width 0.19 um), M2(10/0).
# Source: PDK libs.tech/klayout/tech/sg13cmos5l.map & studies/trial_layout/trial.py.
L1_PROBE_LAYERS = {
    "m1": (8, 0),
    "v1": (19, 0),
    "m2": (10, 0),
    "m1_min_w_um": 0.16,
    "v1_w_um": 0.19,
}

# L1 reference standard cell for DRC + LVS round-trip verification (source: PDK libs.ref/sg13cmos5l_stdcell).
L1_REF_STDCELL = "sg13cmos5l_inv_1"

# ---------------------------------------------------------------------------
# SPICE / OSDI / PDK Device & Deck Helpers
# ---------------------------------------------------------------------------

# Allowed PDK active/passive device models in SPICE netlists:
# name -> (pin_count, positive_params, non_negative_params).
# Source: PDK libs.tech/ngspice/models/{sg13g2_moslv_mod.lib,sg13g2_moshv_mod.lib,resistors_mod.lib,cap_cmomf.lib,cap_cmomi.lib}.
_MOS_POS_PARAMS: frozenset[str] = frozenset({"w", "l", "ng", "m"})
_MOS_NONNEG_PARAMS: frozenset[str] = frozenset({"as", "ad", "ps", "pd"})
_MOM_POS_PARAMS: frozenset[str] = frozenset({"w", "l", "m", "mmin", "mmax"})
_MOM_NONNEG_PARAMS: frozenset[str] = frozenset({"subblock"})
_RES_POS_PARAMS: frozenset[str] = frozenset({"w", "l", "m"})
_RES_NONNEG_PARAMS: frozenset[str] = frozenset()
# What the PDK's LVS does with each parameter (custom_reader.lvs map_mos_params / map_capacitor_params / map_resistor_params), and what closes the gap:
#   MOS  w*m, l     compared
#        as ad ps pd ng   ignored  -> compared with the extraction in run_pdk_lvs (compare_mos_diffusion)
#        rfmode     selects another device class -> not allowed (no RF transistor is drawn)
#   MOM  w l m      not primary   -> compared in run_pdk_lvs (compare_mom_netlists); the capacitance depends on w*l only
#        mmin mmax  ignored       -> only the four metals that the layout check demands are allowed
#        subblock   ignored, no electrical effect in the model -> free, the testbench does not use it
#   poly resistors  w l m   compared exactly; b (bends) and ps ignored for rsil or without use here -> not allowed
#   calls of standard cells and local subcircuits: m is not compared -> no parameter allowed
FIXED_PARAMS: dict[str, dict[str, float]] = {"cap_cmomf": {"mmin": 1.0, "mmax": 4.0}, "cap_cmomi": {"mmin": 1.0, "mmax": 4.0}}
INTEGER_PARAMS: frozenset[str] = frozenset({"m", "ng", "mmin", "mmax", "subblock"})
# Diffusion of a drawn finger: 0.34 um beside an outer gate, 0.38 um between two gates, shared by both (z1, z2 of sg13g2_moslv_mod.lib)
MOS_DIFF_OUTER_M = 0.34e-6
MOS_DIFF_INNER_M = 0.38e-6
MOS_DIFF_LEAST_M = 0.18e-6                                       # two gates at minimum distance without a contact between them (rule Gat.b)
MOS_MIN_FINGER_M = 0.15e-6


def mos_diffusion(w: float, ng: float, given: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    """as, ad, ps, pd of one device (m = 1) as the simulation model takes them: the given values if as > 0, else its own formula.

    Source: PDK libs.tech/ngspice/models/{sg13g2_moslv_mod.lib,sg13g2_moshv_mod.lib}, .subckt sg13_lv_nmos."""
    if given[0] > 1e-50:
        return given
    z1, z2, wf, n = MOS_DIFF_OUTER_M, MOS_DIFF_INNER_M, max(w / ng, MOS_MIN_FINGER_M), int(ng)
    if n % 2:
        a, q = wf * (z1 + (n - 1) / 2 * z2), 2 * (wf * ((n - 1) / 2 + 1) + z1 + (n - 1) / 2 * z2)
        return a, a, q, q
    return (wf * (2 * z1 + (n - 2) / 2 * z2), wf * z2 / 2 * n, 2 * (wf * (2 + (n - 2) / 2) + 2 * z1 + (n - 2) / 2 * z2), (wf + z2) * n)


PDK_SPICE_DEVICES: dict[str, tuple[int, frozenset[str], frozenset[str]]] = {
    "sg13_lv_nmos": (4, _MOS_POS_PARAMS, _MOS_NONNEG_PARAMS),
    "sg13_lv_pmos": (4, _MOS_POS_PARAMS, _MOS_NONNEG_PARAMS),
    "sg13_hv_nmos": (4, _MOS_POS_PARAMS, _MOS_NONNEG_PARAMS),
    "sg13_hv_pmos": (4, _MOS_POS_PARAMS, _MOS_NONNEG_PARAMS),
    "cap_cmomf": (2, _MOM_POS_PARAMS, _MOM_NONNEG_PARAMS),
    "cap_cmomi": (2, _MOM_POS_PARAMS, _MOM_NONNEG_PARAMS),
    "rhigh": (3, _RES_POS_PARAMS, _RES_NONNEG_PARAMS),
    "rppd": (3, _RES_POS_PARAMS, _RES_NONNEG_PARAMS),
    "rsil": (3, _RES_POS_PARAMS, _RES_NONNEG_PARAMS),
}

# Pin counts for standard cells provided by testbenches (source: PDK libs.ref/sg13cmos5l_stdcell/spice/sg13cmos5l_stdcell.spice).
STDCELL_SPICE_PINS: dict[str, int] = {
    "sg13cmos5l_dfrbpq_1": 6,
    "sg13cmos5l_inv_1": 4,
    "sg13cmos5l_inv_2": 4,
}

# Other reserved PDK subcircuit/model names that a local .subckt must never shadow
# (source: PDK libs.tech/ngspice/models/*.lib & libs.ref/sg13cmos5l_*/spice/*.spice).
_PDK_RESERVED_NAMES: frozenset[str] = frozenset({
    *PDK_SPICE_DEVICES.keys(),
    *STDCELL_SPICE_PINS.keys(),
    "ptap1", "ntap1", "rparasitic", "dantenna", "dpantenna",
    "pnpmpa", "nmoscl_2", "nmoscl_4", "bondpad",
    "diodevdd_2kv", "diodevdd_4kv", "diodevss_2kv", "diodevss_4kv",
})

# Core transistor models by kind (oscillating pair in W_rf_sch).
MOS_MODELS: dict[str, str] = {"lv_nmos": "sg13_lv_nmos", "lv_pmos": "sg13_lv_pmos"}

MOS_MODELS_ALL: frozenset[str] = frozenset({"sg13_lv_nmos", "sg13_lv_pmos", "sg13_hv_nmos", "sg13_hv_pmos"})

# Representative PDK device identifiers exposed for guard_selftest.py (so no PDK names appear outside pdk_config.py).
SELFTEST_PDK_NAMES: dict[str, str] = {
    "lv_nmos": "sg13_lv_nmos",
    "lv_pmos": "sg13_lv_pmos",
    "hv_nmos": "sg13_hv_nmos",
    "mom_cap": "cap_cmomf",
    "poly_res": "rhigh",
    "std_inv": "sg13cmos5l_inv_1",
    "std_dff": "sg13cmos5l_dfrbpq_1",
    "std_and2": "sg13cmos5l_and2_1",
    "std_buf": "sg13cmos5l_buf_1",
}


def is_pdk_device_or_cell_name(name: str) -> bool:
    """Return True if `name` matches any PDK primitive subckt, standard cell, or IO cell."""
    low = name.lower()
    return low in _PDK_RESERVED_NAMES or low.startswith("sg13")


PDK_DEVICE_RE = re.compile(
    r"\b(sg13_lv_nmos|sg13_lv_pmos|sg13_hv_nmos|sg13_hv_pmos|cap_cmomf|cap_cmomi|rhigh|rppd|rsil|sg13cmos5l_\w+)\b",
    re.IGNORECASE,
)

# Unit MOM cell area for 40.00 fF at 1.287 fF/um^2 (5.575 um x 5.575 um = 31.080625 um^2).
# Source: PDK libs.tech/ngspice/models/cap_cmomf.lib (areacap(1,4) = 0.372 + 3*0.305 = 1.287 fF/um^2).
MOM_UNIT_40FF_AREA_M2 = 31.080625e-12

# PDK MOM capacitor model names whose drawn w, l, and unit count m are ignored by the stock PDK LVS comparison
# (source: PDK libs.tech/klayout/tech/lvs/rule_decks/{custom_mim_extractor.lvs,custom_reader.lvs} &
# libs.tech/klayout/tech/lvs/testing/testcases/manual_tests/cap_cmomf_checks/chain_wrong_wl.cdl).
MOM_CAP_MODELS: frozenset[str] = frozenset({"cap_cmomf", "cap_cmomi"})


def spiceinit_content(pdk: Path) -> str:
    """Generate .spiceinit content loading all PDK model search paths and OSDI compact models.

    Source: PDK libs.tech/ngspice/.spiceinit.
    """
    osdis = (
        "psp103.osdi",
        "psp103_nqs.osdi",
        "r3_cmc.osdi",
        "mosvar.osdi",
        "cap_cmomi.osdi",
        "cap_cmomf.osdi",
    )
    osdi_lines = "\n".join(
        f"osdi '{pdk}/libs.tech/ngspice/osdi/{fn}'"
        for fn in osdis
        if (pdk / "libs.tech/ngspice/osdi" / fn).is_file()
    )
    return (
        f"setcs sourcepath = ( $sourcepath {pdk}/libs.tech/ngspice/models "
        f"{pdk}/libs.ref/sg13cmos5l_stdcell/spice {pdk}/libs.ref/sg13cmos5l_io/spice )\n"
        "set ngbehavior=hsa\n"
        "set num_threads=1\n"
        f"{osdi_lines}\n"
    )


def spice_lib_header(
    corner: str,
    *,
    hv: bool = False,
    res_corner: str | None = "res_typ",
    cap_corner: str | None = "cap_typ",
    rf_cmom_k: float | None = None,
    rf_par_bit_ff: float = 0.0,
) -> str:
    """Return SPICE .lib / .include header lines for a process corner.

    When `rf_cmom_k` is provided (for W_rf_sch MOM +-10% & 3D field-solve 0.84x spread checks per
    studies/option_b/laid_out.py), wraps `cap_cmomf` (which has no corner model in cornerCAP.lib): every
    capacitor scales by `rf_cmom_k` and carries `rf_par_bit_ff` fF per 31 um^2 (one unit of the coarse bank)
    from its MINUS node to ground.  `subblock` has no say in it: LVS does not compare it (review finding 4).
    """
    c = corner if corner.startswith("mos_") else f"mos_{corner}"
    lines = [f".lib cornerMOSlv.lib {c}"]
    if hv:
        lines.append(f".lib cornerMOShv.lib {c}")
    if res_corner:
        lines.append(f".lib cornerRES.lib {res_corner}")
    if rf_cmom_k is not None:
        lines.append(".include cap_cmomi.lib")
        lines.append(f".param prism_cmom_k={rf_cmom_k} prism_par_bit={rf_par_bit_ff}")
        lines.append(".subckt cap_cmomf PLUS MINUS w=5e-6 l=5e-6 mmin=1 mmax=4 subblock=0 mm_ok=1")
        lines.append(".param m=1")
        lines.append(
            "Ncap PLUS MINUS cap_cmomf_mod w={w} l={l*prism_cmom_k} "
            "mmin={mmin} mmax={mmax} subblock={subblock} m={m}"
        )
        lines.append(
            f"Cpar MINUS 0 {{m * (w * l / {MOM_UNIT_40FF_AREA_M2}) * prism_par_bit * 1e-15}}"
        )
        lines.append(".model cap_cmomf_mod cap_cmomf")
        lines.append(".ends cap_cmomf")
    elif cap_corner:
        lines.append(f".lib cornerCAP.lib {cap_corner}")
    return "\n".join(lines) + "\n"


def l1_mos_inverter_lines() -> str:
    """Minimal LV CMOS inverter lines for L1 ngspice probe (source: PDK cornerMOSlv.lib)."""
    return (
        ".lib cornerMOSlv.lib mos_tt\n"
        "XMN inv_y in 0 0 sg13_lv_nmos w=1u l=0.13u ng=1 m=1\n"
        "XMP inv_y in vdd vdd sg13_lv_pmos w=2u l=0.13u ng=1 m=1\n"
    )


def bias_ref_tail_probe_lines(
    dv_v: float,
    vcs_v: float,
    hv_w_um: float,
    hv_cas_l_um: float,
    hv_l_um: float,
    mt: int,
) -> str:
    """Open-loop +-dv_v self-cascode hv-tail gate probes for quadratic solve of gate-voltage shift at I_tail +- delta_I.

    Source: verify/interface/bias_ref.spice (`XM_HV_CAS` 160 x 20/0.45 um over `XM_HV_TAIL` 160 x 20/1 um at `cs = 0.5 V`,
    iteration 4 coordinator measurement).
    """
    return (
        f"VDVP vg_p vtail {dv_v}\n"
        f"VDVM vg_m vtail {-dv_v}\n"
        f"VCSP cs_p 0 {vcs_v}\n"
        f"VCSM cs_m 0 {vcs_v}\n"
        f"XMCP cs_p vg_p xp 0 sg13_hv_nmos w={hv_w_um}u l={hv_cas_l_um}u ng=1 m={mt}\n"
        f"XMTP xp vg_p 0 0 sg13_hv_nmos w={hv_w_um}u l={hv_l_um}u ng=1 m={mt}\n"
        f"XMCM cs_m vg_m xm 0 sg13_hv_nmos w={hv_w_um}u l={hv_cas_l_um}u ng=1 m={mt}\n"
        f"XMTM xm vg_m 0 0 sg13_hv_nmos w={hv_w_um}u l={hv_l_um}u ng=1 m={mt}\n"
    )


def divider_reference_load_lines() -> str:
    """Input diode of the divider on the reference output of the bias cell, with an ammeter (source: `XBI` in W_div_sch, 2/0.5 um)."""
    return "VLD ibias_div ibd 0\nXLD ibd ibd 0 0 sg13_lv_nmos w=2u l=0.5u ng=1 m=1\n"


# Drawn source and drain of one tail pair (as, ad in um^2, ps, pd in um): contacted strips on cs and vss, none on the inner node; extraction of W_bias_lay.
# The bias netlist has to state the same values (run_work._bias_tail_errors), the LVS step compares them with the layout.
TAIL_CAS_DIFFUSION = (2.5, 3.8, 20.25, 20.38)
TAIL_LOW_DIFFUSION = (3.931, 2.5, 21.27, 20.25)


def _diffusion_text(v: tuple[float, float, float, float]) -> str:
    return f"as={v[0]}p ad={v[1]}p ps={v[2]}u pd={v[3]}u"


def rf_external_bias_and_tail_lines(
    vhold_v: float,
    hv_w_um: float,
    hv_cas_l_um: float,
    hv_l_um: float,
    mt: int,
) -> str:
    """External held tail gate voltage source and self-cascode hv-tail arrays for W_rf_sch testbench.

    Driven from verify/interface/bias_ref.spice shifted to the contract window ends (+-130 uA I_tail at cs = 0.5 V).
    Source: verify/interface/bias_ref.spice & iteration 4 coordinator measurement
    (hv_w=20 um, hv_cas_l=0.45 um, hv_l=1 um, mt=160).
    """
    return (
        f"VHOLD vb 0 {vhold_v}\n"
        f"XMTC cs vb x 0 sg13_hv_nmos w={hv_w_um}u l={hv_cas_l_um}u ng=1 {_diffusion_text(TAIL_CAS_DIFFUSION)} m={mt}\n"
        f"XMT x vb 0 0 sg13_hv_nmos w={hv_w_um}u l={hv_l_um}u ng=1 {_diffusion_text(TAIL_LOW_DIFFUSION)} m={mt}\n"
    )


# What hangs on the held gate besides the gates of the tail: the MOS hold capacitor of W_bias_sch (w um, l um, count) and the wiring to the common source
# (limit hold_couple_cs_ff_max of W_bias_lay).  W_bias_sch checks that its cell is not pulled more than this network.
RF_HOLD_MOS = (15.02, 9.0, 3)
RF_HOLD_CS_FF = 200.0


def rf_hold_network_lines() -> str:
    w, l, m = RF_HOLD_MOS
    return f"XMCH 0 vb 0 0 sg13_hv_nmos w={w}u l={l}u ng=1 m={m}\nCcsvb vb cs {RF_HOLD_CS_FF}f\n"


def rf_held_tail_lines(tail_lines: str, t_open_s: float) -> str:
    """The tail lines of rf_external_bias_and_tail_lines with the gate isolated on its hold capacitor from t_open_s on."""
    return (
        tail_lines.replace("VHOLD vb 0", "VHOLD vbs 0")
        + "Shold vbs vb hctl 0 swhold OFF\n.model swhold SW(Ron=1 Roff=1e14 Vt=0.5 Vh=0.1)\n"
        + f"Vhctl hctl 0 PWL(0 1 {t_open_s} 1 {t_open_s + 1e-10} 0)\n"
        + rf_hold_network_lines()
    )


def divider_required_stdcells() -> tuple[str, ...]:
    """Standard cells instantiated by the divide-by-8 prescaler (source: studies/prescaler/prescaler.py)."""
    return ("sg13cmos5l_dfrbpq_1", "sg13cmos5l_inv_1", "sg13cmos5l_inv_2")


def stdcell_spice_subckts(pdk: Path, names: tuple[str, ...]) -> str:
    sp_file = pdk / "libs.ref/sg13cmos5l_stdcell/spice/sg13cmos5l_stdcell.spice"
    text = sp_file.read_text(encoding="utf-8")
    out: list[str] = []
    for nm in names:
        lines: list[str] = []
        on = False
        for ln in text.splitlines():
            low = ln.lower()
            if low.startswith(f".subckt {nm.lower()} "):
                on = True
            if on:
                lines.append(ln)
                if low.startswith(".ends"):
                    break
        if not lines:
            raise KeyError(nm)
        out.append("\n".join(lines))
    return "\n".join(out) + "\n"


def stdcell_verilog_for_icarus(pdk: Path) -> str:
    """Cell models that Icarus Verilog can run: the PDK's flip-flops get their data and clock through `delayed_*` nets that only
    `$setuphold` drives, which Icarus does not support, and their primitives are in a second file (finding I5-10)."""
    v = stdcell_verilog_path(pdk)
    txt = re.sub(r"(?s)\bspecify\b.*?\bendspecify\b", "", v.read_text(encoding="utf-8"))
    txt = re.sub(
        r"(?m)^(\s*)wire (delayed_[A-Za-z0-9_, ]+);",
        lambda m: m[0] + "".join(f" assign {n.strip()} = {n.strip()[len('delayed_'):]};" for n in m[2].split(",")),
        txt,
    )
    return txt + "\n" + "\n".join(u.read_text(encoding="utf-8") for u in sorted(v.parent.glob("*udp*.v")))


def gate_json_to_cdl(netlist: dict, top: str, cell_cdl: str) -> str:
    """Yosys JSON of a mapped netlist -> CDL with the pin order of the PDK's cells and vdd / vss on their supply pins."""
    mod = netlist["modules"][top]
    pins = {m[1].lower(): m[2].split() for m in re.finditer(r"(?im)^\.subckt\s+(\S+)\s+(.*)$", cell_cdl.replace("\n+", " "))}
    bits = [(port if len(d["bits"]) == 1 else f"{port}[{i}]", b) for port, d in mod["ports"].items() for i, b in enumerate(d["bits"])]
    name: dict = {}
    for port, b in bits:
        if b in name:
            raise ValueError(f"ports {name[b]} and {port} share one net: LVS needs a cell between them")
        name[b] = port
    used = {b for inst in mod["cells"].values() for v in inst["connections"].values() for b in v}

    def net(b) -> str:
        return {"0": "vss", "1": "vdd"}[b] if isinstance(b, str) else name.get(b, f"n{b}")

    out = [f".subckt {top} vdd vss " + " ".join(port for port, b in bits if b in used)]     # an input without any load has no device to compare
    n_open = 0
    for inst, d in mod["cells"].items():
        con = {k.upper(): v[0] for k, v in d["connections"].items() if v}
        row = []
        for pin in pins[d["type"].lower()]:
            u = pin.upper()
            if u in ("VDD", "VSS"):
                row.append(u.lower())
            elif u in con and con[u] != "x":
                row.append(net(con[u]))
            else:
                n_open += 1
                row.append(f"open{n_open}")
        out.append(f"X{re.sub(r'[^A-Za-z0-9_]', '_', inst)} " + " ".join(row) + f" {d['type']}")
    return "\n".join([*out, f".ends {top}"]) + "\n"


def stdcell_spice_path(pdk: Path) -> Path:
    return pdk / "libs.ref/sg13cmos5l_stdcell/spice/sg13cmos5l_stdcell.spice"


def stdcell_cdl_path(pdk: Path) -> Path:
    cdl = pdk / "libs.ref/sg13cmos5l_stdcell/cdl/sg13cmos5l_stdcell.cdl"
    return cdl if cdl.is_file() else stdcell_spice_path(pdk)


def stdcell_verilog_path(pdk: Path) -> Path:
    return pdk / "libs.ref/sg13cmos5l_stdcell/verilog/sg13cmos5l_stdcell.v"


def stdcell_gds_path(pdk: Path) -> Path:
    return pdk / "libs.ref/sg13cmos5l_stdcell/gds/sg13cmos5l_stdcell.gds"


def stdcell_lef_paths(pdk: Path) -> list[Path]:
    """Return LEF files defining standard cell MACRO SIZE geometries (source: PDK libs.ref/sg13cmos5l_stdcell/lef)."""
    lef_dir = pdk / "libs.ref/sg13cmos5l_stdcell/lef"
    return sorted(lef_dir.glob("*.lef")) if lef_dir.is_dir() else []


def stdcell_typ_liberty(pdk: Path) -> Path | None:
    lib_dir = pdk / "libs.ref/sg13cmos5l_stdcell/lib"
    if not lib_dir.is_dir():
        return None
    libs = sorted(lib_dir.glob("*typ*1p20V*25C*.lib")) or sorted(lib_dir.glob("*.lib"))
    return libs[0] if libs else None


def klayout_env(pdk: Path) -> dict[str, str]:
    return {**os.environ, "KLAYOUT_PATH": str(pdk / "libs.tech/klayout")}


def drc_runner_path(pdk: Path) -> Path:
    return pdk / "libs.tech/klayout/tech/drc/run_drc.py"


def lvs_runner_path(pdk: Path) -> Path:
    return pdk / "libs.tech/klayout/tech/lvs/run_lvs.py"


def build_drc_cmd(pdk: Path, gds_path: Path, topcell: str, run_dir: Path) -> list[str]:
    return [
        pdk_python_exe(),
        str(drc_runner_path(pdk)),
        "--path", str(gds_path.resolve()),
        "--topcell", topcell,
        "--no_density",
        "--antenna",                                             # not part of the deck's default run
        "--run_dir", str(run_dir),
    ]


def build_lvs_cmd(
    pdk: Path,
    gds_path: Path,
    topcell: str,
    netlist_path: Path,
    run_dir: Path,
    *,
    ignore_top_ports_mismatch: bool = False,
) -> list[str]:
    cmd = [
        pdk_python_exe(),
        str(lvs_runner_path(pdk)),
        "--layout", str(gds_path.resolve()),
        "--topcell", topcell,
        "--netlist", str(netlist_path.resolve()),
        "--run_dir", str(run_dir),
    ]
    if ignore_top_ports_mismatch:
        cmd.append("--ignore_top_ports_mismatch")
    return cmd


def mom_lvs_testcases(pdk: Path) -> list[tuple[str, Path, str, Path, bool]]:
    """Return PDK cap_cmomf_checks LVS test cases for L1 verification (Finding I2-11).

    Source: PDK libs.tech/klayout/tech/lvs/testing/testcases/manual_tests/cap_cmomf_checks/run_lvs.sh.
    Tuple fields: (case_name, gds_path, topcell, cdl_path, expected_pass).
    """
    base = pdk / "libs.tech/klayout/tech/lvs/testing/testcases/manual_tests/cap_cmomf_checks"
    gds = base / "cmomf_chain.gds"
    return [
        ("chain_match", gds, "cmomf_chain", base / "chain_match.cdl", True),
        ("chain_wrong_wl", gds, "cmomf_chain", base / "chain_wrong_wl.cdl", False),
        ("chain_wrong_m", gds, "cmomf_chain", base / "chain_wrong_m.cdl", False),
    ]


def magic_rcfile_path(pdk: Path) -> Path:
    return pdk / "libs.tech/magic/ihp-sg13cmos5l.magicrc"


def ngspice_to_lvs_cdl(spice_text: str, *, top_subckt_rename: tuple[str, str] | None = None) -> str:
    """Convert ngspice X-wrapped PDK primitive calls into KLayout LVS CDL M/C/R primitives.

    Source: PDK libs.tech/klayout/tech/lvs/rule_decks/custom_reader.lvs & lvs/testing/testcases/.
    """
    out: list[str] = []
    for ln in spice_text.splitlines():
        s = ln.strip()
        if top_subckt_rename is not None:
            old_nm, new_nm = top_subckt_rename
            if re.match(rf"^\.subckt\s+{re.escape(old_nm)}\b", s, flags=re.IGNORECASE):
                ln = re.sub(rf"^(\s*\.subckt\s+){re.escape(old_nm)}\b", rf"\1{new_nm}", ln, flags=re.IGNORECASE)
                out.append(ln)
                continue
            if re.match(rf"^\.ends\s+{re.escape(old_nm)}\b", s, flags=re.IGNORECASE):
                ln = re.sub(rf"^(\s*\.ends\s+){re.escape(old_nm)}\b", rf"\1{new_nm}", ln, flags=re.IGNORECASE)
                out.append(ln)
                continue
        if s and s[0].upper() == "X":
            low = s.lower()
            if re.search(r"\bsg13_(lv|hv)_(n|p)mos\b", low):
                ln = "M" + s[1:]
            elif re.search(r"\bcap_cmom[fi]\b", low):
                cleaned = re.sub(r"\s+", " ", re.sub(r"\b(subblock|mm_ok)=\S+", "", s[1:])).strip()
                # The PDK's netlist reader ignores m of these capacitors, while the layout side counts the parallel units: one line per unit (finding I5-12)
                m_u = re.search(r"\bm=(\d+)\b", cleaned, flags=re.IGNORECASE)
                n_u = int(m_u[1]) if m_u else 1
                if n_u > 1:
                    nm, rest = re.sub(r"\bm=\d+\b", "m=1", cleaned, flags=re.IGNORECASE).split(" ", 1)
                    out.extend(f"C{nm}_{k} {rest}" for k in range(1, n_u))
                    cleaned = f"{nm}_{n_u} {rest}"
                ln = "C" + cleaned
            elif re.search(r"\b(rhigh|rppd|rsil)\b", low):
                cleaned = re.sub(r"\bmm_ok=\S+", "", s[1:])
                ln = "R" + re.sub(r"\s+", " ", cleaned).strip()
        out.append(ln)
    return "\n".join(out) + "\n"
