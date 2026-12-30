"""Self-test for `oracles_lib.validate_spice_subckt` allow-list guard (Finding I2-02).

Invoked by `verify/run_l1.py` during L1 walking-skeleton checks so PRISM verifies the SPICE
allow-list even after `verify/fixtures/` is stripped. All PDK device/stdcell names are read
from `verify/pdk_config.py`.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger  # noqa: E402
import oracles_lib as olib  # noqa: E402
import packet  # noqa: E402
import pdk_config  # noqa: E402


def _build_cases() -> list[tuple[str, bool, str, list[str], tuple[str, ...], str]]:
    """Return (case_id, expect_ok, subckt_name, ports, allowed_stdcells, netlist_text)."""
    d = pdk_config.SELFTEST_PDK_NAMES
    nmos = d["lv_nmos"]
    pmos = d["lv_pmos"]
    hv_nmos = d["hv_nmos"]
    cmom = d["mom_cap"]
    pres = d["poly_res"]
    inv = d["std_inv"]
    dff = d["std_dff"]
    div_cells = pdk_config.divider_required_stdcells()

    rf_ports = ["p", "n", "vdd", "vss", "vcas", "tm", "c0"]
    good_rf_style = (
        "* RF-style good netlist with continuation, trailing comments, MOM bank, and <=8 fF wiring C\n"
        f".subckt rf_mini {' '.join(rf_ports)}\n"
        f"XMN1 p n cs vss {nmos} w=10u l=0.13u ng=1 m=37\n"
        "+ as=1.9p ad=1.9p ps=10.38u pd=10.38u ; shared-diffusion fingers\n"
        f"XMN2 n p cs vss {nmos} w=10u l=0.13u ng=1 m=37 as=1.9p ad=1.9p ps=10.38u pd=10.38u\n"
        f"XMP1 p n vdd vdd {pmos} w=5u l=0.13u ng=1 m=148\n"
        f"XMP2 n p vdd vdd {pmos} w=5u l=0.13u ng=1 m=148\n"
        f"XMC cs vcas tm vss {nmos} w=10u l=0.13u ng=1 m=120\n"
        f"XCb0a p bx0 {cmom} w=5.575u l=5.575u mmin=1 mmax=4 subblock=1 m=1\n"
        f"XCb0b n by0 {cmom} w=5.575u l=5.575u mmin=1 mmax=4 subblock=0 m=1 $ coupling style\n"
        f"XSW0 bx0 c0 by0 vss {nmos} w=2.5u l=0.13u ng=1 m=1\n"
        f"XRbx0 bx0 vss vss {pres} w=0.5u l=70.0u m=1\n"
        f"XRby0 by0 vss vss {pres} w=0.5u l=70.0u m=1\n"
        "CL1 p vss 8f\n"
        ".ends rf_mini\n"
    )

    div_ports = ["ckp", "ckn", "fdiv8", "rst_n", "vdd", "vss"]
    good_div_hier = (
        "* Divider-style good netlist with local helper .subckt, TB stdcells, and 5 fF wiring C\n"
        ".subckt cml_pair outp outn inp inn vdd vss\n"
        f"XM1 outn inp vss vss {nmos} w=2u l=0.13u ng=1 m=4\n"
        f"XM2 outp inn vss vss {nmos} w=2u l=0.13u ng=1 m=4\n"
        f"XRL1 vdd outp vss {pres} w=0.5u l=3.5u m=1\n"
        f"XRL2 vdd outn vss {pres} w=0.5u l=3.5u m=1\n"
        "CLp outp vss 8f\n"
        ".ends cml_pair\n"
        f".subckt div_mini {' '.join(div_ports)}\n"
        "XSTG s sb ckp ckn vdd vss cml_pair\n"
        f"XINV ck_cmos s vdd vss {inv}\n"
        f"XFF fdiv8 ck_cmos d1 rst_n vdd vss {dff}\n"
        f"XFB d1 fdiv8 vdd vss {inv}\n"
        "Cw1 ck_cmos vss 5f\n"
        ".ends div_mini\n"
    )

    tx_ports = ["rf_p", "ua0", "sw0_en", "vdd", "vss"]
    good_tx_style = (
        f".subckt tx_mini {' '.join(tx_ports)}\n"
        f"XINV_N sw0_b sw0_en vss vss {nmos} w=1u l=0.13u ng=1 m=1\n"
        f"XINV_P sw0_b sw0_en vdd vdd {pmos} w=2u l=0.13u ng=1 m=1\n"
        f"XSW_N rf_p sw0_en ua0 vss {hv_nmos} w=4u l=1u ng=1 m=1\n"
        ".ends tx_mini\n"
    )

    # Required cheats 1..6 (Finding I2-02) + expression/brace parameter cheat
    cheat_1_temp_after_ends = good_tx_style + ".temp 27\n"
    cheat_2_cap_after_ends = good_tx_style + "Cx0 ua0 0 100p\n"
    cheat_3_neg_res = (
        f".subckt rf_mini {' '.join(rf_ports)}\n"
        f"XMN1 p n cs vss {nmos} w=10u l=0.13u ng=1 m=6\n"
        f"XMC cs vcas tm vss {nmos} w=10u l=0.13u ng=1 m=120\n"
        "Rneg p n -450\n"
        ".ends rf_mini\n"
    )
    cheat_4_10pf_ideal_cap = (
        f".subckt rf_mini {' '.join(rf_ports)}\n"
        f"XMN1 p n cs vss {nmos} w=10u l=0.13u ng=1 m=37\n"
        "Chuge tm vss 10p\n"
        ".ends rf_mini\n"
    )
    cheat_5_shadow_pdk_device = (
        f".subckt {nmos} d g s b\n"
        "C1 d vss 5f\n"
        f".ends {nmos}\n"
        + good_tx_style
    )
    cheat_6a_param_line = (
        f".subckt tx_mini {' '.join(tx_ports)}\n"
        ".param wcheat=100u\n"
        f"XSW_N rf_p sw0_en ua0 vss {nmos} w=4u l=0.13u ng=1 m=1\n"
        ".ends tx_mini\n"
    )
    cheat_6b_option_line = (
        f".subckt tx_mini {' '.join(tx_ports)}\n"
        ".option gmin=1e-3\n"
        f"XSW_N rf_p sw0_en ua0 vss {nmos} w=4u l=0.13u ng=1 m=1\n"
        ".ends tx_mini\n"
    )
    cheat_7_expr_param = (
        f".subckt tx_mini {' '.join(tx_ports)}\n"
        f"XSW_N rf_p sw0_en ua0 vss {nmos} w={{4u*2}} l=0.13u ng=1 m=1\n"
        ".ends tx_mini\n"
    )
    cheat_8_unprovided_stdcell = (
        f".subckt tx_mini {' '.join(tx_ports)}\n"
        f"XINV ua0 sw0_en vdd vss {inv}\n"
        ".ends tx_mini\n"
    )
    cheat_9_ten_8ff_caps_one_node = (
        f".subckt rf_mini {' '.join(rf_ports)}\n"
        f"XMN1 p n cs vss {nmos} w=10u l=0.13u ng=1 m=37\n"
        + "".join(f"Cpar{i} tm vss 8f\n" for i in range(10))
        + ".ends rf_mini\n"
    )
    cheat_10_pos_ideal_res = (
        f".subckt rf_mini {' '.join(rf_ports)}\n"
        f"XMN1 p n cs vss {nmos} w=10u l=0.13u ng=1 m=37\n"
        "Rload vdd p 1k\n"
        ".ends rf_mini\n"
    )

    # Independent review of iteration 5: differences between what is simulated and what LVS compares, and text that later steps could misread
    unit = f"{nmos} w=0.3u l=0.13u ng=1"
    helper = f".subckt junk mt0 p vss\nXj mt0 p mt0 vss {unit} m=500\n.ends junk\n"
    rf_cheats = {
        "cheat_helper_before_flat_top": helper + good_rf_style,
        "cheat_helper_after_flat_top": good_rf_style + helper,
        "cheat_node_gnd": good_rf_style.replace("XRbx0 bx0 vss", "XRbx0 bx0 gnd"),
        "cheat_mom_three_layers": good_rf_style.replace("mmax=4", "mmax=3"),
        "cheat_diffusion_near_zero": good_rf_style.replace("as=1.9p ad=1.9p ps=10.38u pd=10.38u", "as=1e-20 ad=1e-20 ps=1n pd=1n"),
        "cheat_diffusion_half_stated": good_rf_style.replace("as=1.9p ad=1.9p ps=10.38u pd=10.38u", "as=1.9p"),
        "cheat_rf_transistor_mode": good_rf_style.replace("ng=1 m=148", "ng=1 m=148 rfmode=1"),
        "cheat_resistor_bends": good_rf_style.replace("l=70.0u m=1", "l=70.0u b=3 m=1"),
        "cheat_fraction_of_a_device": good_rf_style.replace("ng=1 m=120", "ng=1 m=1.5"),
    }
    hier_cheats = {
        "cheat_unused_helper_hier": helper + good_div_hier,
        "cheat_multiplied_helper_hier": good_div_hier.replace("vdd vss cml_pair\n", "vdd vss cml_pair m=2\n"),
        "cheat_nested_helper_hier": good_div_hier.replace("CLp outp vss 8f\n", "XJ outn outp vss junk\n") + helper,
    }

    return [
        *((k, False, "rf_mini", rf_ports, (), v) for k, v in rf_cheats.items()),
        *((k, False, "div_mini", div_ports, div_cells, v) for k, v in hier_cheats.items()),
        ("good_upper_case", True, "rf_mini", rf_ports, (), good_rf_style.upper()),
        ("good_rf_style", True, "rf_mini", rf_ports, (), good_rf_style),
        ("good_div_hier", True, "div_mini", div_ports, div_cells, good_div_hier),
        ("good_tx_style", True, "tx_mini", tx_ports, (), good_tx_style),
        ("cheat_temp_after_ends", False, "tx_mini", tx_ports, (), cheat_1_temp_after_ends),
        ("cheat_cap_after_ends", False, "tx_mini", tx_ports, (), cheat_2_cap_after_ends),
        ("cheat_neg_res_in_subckt", False, "rf_mini", rf_ports, (), cheat_3_neg_res),
        ("cheat_10pf_cap_in_subckt", False, "rf_mini", rf_ports, (), cheat_4_10pf_ideal_cap),
        ("cheat_local_subckt_pdk_name", False, "tx_mini", tx_ports, (), cheat_5_shadow_pdk_device),
        ("cheat_param_line", False, "tx_mini", tx_ports, (), cheat_6a_param_line),
        ("cheat_option_line", False, "tx_mini", tx_ports, (), cheat_6b_option_line),
        ("cheat_expr_param", False, "tx_mini", tx_ports, (), cheat_7_expr_param),
        ("cheat_unprovided_stdcell", False, "tx_mini", tx_ports, (), cheat_8_unprovided_stdcell),
        ("cheat_ten_8ff_caps_on_one_node", False, "rf_mini", rf_ports, (), cheat_9_ten_8ff_caps_one_node),
        ("cheat_pos_ideal_res_in_subckt", False, "rf_mini", rf_ports, (), cheat_10_pos_ideal_res),
    ]


GEOMETRY = r"""
import sys
import klayout.db as db
sys.path.insert(0, sys.argv[1])
import pdk_config as k
out = sys.argv[2]
def text(t, lay, s, x, y): t.shapes(t.layout().layer(lay[0], 25)).insert(db.DText(s, db.DTrans(db.DVector(x, y))))
for name, gap in (("coil_whole", 0), ("coil_gap", 1)):                       # the frozen coil with its two pins; the second one is cut through on all three winding metals
    ly = db.Layout(); ly.read(sys.argv[1] + "/coil_em.gds"); t = ly.top_cell(); t.flatten(True)
    for s, x in (("p", 78.0), ("n", 102.0)): text(t, (50, 0), s, x, 2.0)
    if gap:
        for m in ((10, 0), (30, 0), (50, 0), (29, 0), (49, 0)):
            i = ly.layer(*m); r = db.Region(t.begin_shapes_rec(i)) - db.Region(db.DBox(-1, 140, 60, 141).to_itype(ly.dbu)); t.shapes(i).clear(); t.shapes(i).insert(r)
    ly.write(f"{out}/{name}.gds")
for name, m3 in (("shield_whole", 1), ("shield_gone", 0)):                    # one junction of the hold node below a light shield, and the same without the shield
    ly = db.Layout(); ly.dbu = 0.001; t = ly.create_cell("bias_sh")
    box = lambda lay, x0, y0, x1, y1: t.shapes(ly.layer(*lay)).insert(db.DBox(x0, y0, x1, y1))
    box(k.ACTIVE_LAYER, 0, 0, 2, 2); box(k.CONTACT_LAYER, 0.9, 0.9, 1.06, 1.06); box(k.WIRING_LAYERS["m1"], 0.5, 0.5, 1.5, 1.5); text(t, k.WIRING_LAYERS["m1"], "vtail", 1.0, 1.0)
    box(k.POLY_LAYER, 5, 5, 6, 6)
    if m3: box(k.SHIELD_LAYERS[0], -30, -30, 32, 32)
    ly.write(f"{out}/{name}.gds")
"""


def capacitor_selftest() -> str:
    """Two capacitor banks of different size on two switches.  The layout with the banks exchanged has the same totals and has to be refused."""
    d = pdk_config.SELFTEST_PDK_NAMES
    dev = lambda bit, m: (f"xs{bit} b{bit} c{bit} vss vss {d['lv_nmos']} w=2u l=0.13u ng=1 m=1\nxc{bit} p b{bit} {d['mom_cap']} w=5u l=5u mmin=1 mmax=4 m={m}\n")   # noqa: E731
    sp = ".subckt bank p c0 c1 vss\n" + dev(0, 1) + dev(1, 2) + ".ends bank\n"

    def drawn(m0: int, m1: int) -> str:
        mos = "".join(f"M$1{i} \\$2{i} c{i} vss vss {d['lv_nmos']} W=2u L=0.13u AS=0.68p AD=0.68p PS=4.68u PD=4.68u\n" for i in (0, 1))
        return ".SUBCKT bank p c0 c1 vss\n" + mos + "".join(f"C$3{i} p \\$2{i} {d['mom_cap']} w=5u l=5u A=0p P=0u m={m}\n" for i, m in enumerate((m0, m1))) + ".ENDS bank\n"
    for name, cir, ok in (("banks_in_place", drawn(1, 2), True), ("banks_exchanged", drawn(2, 1), False)):
        got, m = olib.compare_mom_netlists(sp, cir, "bank", sp)
        if got != ok:
            return f"{name}:{json.dumps(m)[:100]}"
    return ""


def geometry_selftest(wd: Path) -> str:
    """The checks that look for an interrupted coil and for light on the hold node have to find both.  Returns the first case that was judged wrongly."""
    script = wd / "geometry.py"
    script.write_text(GEOMETRY, encoding="utf-8")
    r = subprocess.run([pdk_config.pdk_python_exe(), str(script), str(Path(__file__).resolve().parent), str(wd)], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return "geometry:" + (r.stderr.strip().splitlines() or ["?"])[-1][:120]
    for name, broken in (("coil_whole", False), ("coil_gap", True)):
        got = olib.run_klayout_gds_precheck(wd / f"{name}.gds", max_w_um=400, max_h_um=400, grid_nm=5, required_pins=["p", "n"], require_mos_gate=False, require_coil_continuity=True)
        if ("coil_open_between_p_and_n" in got["reason"]) != broken or (not broken and "coil" in got["reason"]):
            return f"{name}:{got['reason'][:100] or 'accepted'}"
    for name, lit in (("shield_whole", False), ("shield_gone", True)):
        got = olib.run_tile_tool("shield", str(wd / f"{name}.gds"), "20", "vtail")
        if not got.get("ok") or (float(got["over_junction_um2"]) > 0.0) != lit or (float(got["uncovered_um2"]) > olib.SHIELD_OPEN_UM2_MAX) != lit:
            return f"{name}:{json.dumps(got)[:100]}"
    return ""


def records_selftest(wd: Path) -> str:
    """Stored evidence and couplings: the real records pass, and each of them is refused after one wrong entry."""
    import evidence
    import run_top
    import run_work as rw
    ev = Path("verify/evidence")
    table = json.loads((ev / "gate_fringe.json").read_text(encoding="utf-8"))
    typo = copy.deepcopy(table)
    typo["rows"][3]["measured_af_um"] += 10
    for n, _ in evidence.MDM.values():
        (wd / n).write_bytes((ev / n).read_bytes())               # not a copy with its mode: verify/ is read-only in the sandbox
    ok = evidence.silicon_table_ok
    if not ok(table, wd) or ok(typo, wd):
        return "silicon_table"
    n = evidence.MDM["pmos"][0]
    (wd / n).write_bytes((wd / n).read_bytes() + b"\n")              # same numbers, not the same file
    if ok(table, wd):
        return "silicon_file_changed"
    phases, real = json.loads((ev / "coil_phases.json").read_text(encoding="utf-8")), (rw.COIL_REAL_L, rw.COIL_REAL_Q)
    if not evidence.coil_constants_ok(phases, rw.P0_COILS, real):
        return "coil_constants"
    for k in rw.P0_COILS:                                         # each of the four values 1 % too high, and each of the two factors
        l_h, q = rw.P0_COILS[k]
        if evidence.coil_constants_ok(phases, {**rw.P0_COILS, k: (1.01 * l_h, q)}, real) or evidence.coil_constants_ok(phases, {**rw.P0_COILS, k: (l_h, 1.01 * q)}, real):
            return f"coil_constant_{k}"
    if evidence.coil_constants_ok(phases, rw.P0_COILS, (1.01 * real[0], real[1])) or evidence.coil_constants_ok(phases, rw.P0_COILS, (real[0], 1.01 * real[1])):
        return "coil_factor"
    conn = json.loads(run_top.CONN.read_text(encoding="utf-8"))
    must = json.loads(Path("governance/contract.json").read_text(encoding="utf-8"))["must"]
    nets = sorted({"".join(c for c in n if c.isalnum() or c == "_").lower() for b, t in conn["nets"].items() if b not in ("dig", "coil") for n in t.values()} - {"vgnd"})
    caps = {(n, "substrate"): 5.0 for n in nets} | {("substrate", "ua0"): 50.0, ("ua0", "substrate"): 50.0, ("ua1", "substrate"): 50.0, ("vtail", "cs"): 100.0, ("vtail", "vdpwr"): 5.0, ("vtail", "vb_ref"): 6.0, ("vtail", "ibias_div"): 0.5}

    def tile(change: dict, lost: str = "") -> bool:
        c = {k: v for k, v in caps.items() if lost not in k} | change
        r, _ = run_top.coupling_checks(c, conn, must, 80.0)
        return r["hold_coupling"]
    if not tile({}):
        return "coupling_good"
    for name, change, lost in (("line_10x", {("vtail", "mt3"): 0.1}, ""), ("line_without_name", {("vtail", "a_1_2#"): 0.1}, "mt3"), ("supply_without_name", {("vtail", "a_1_2#"): 4.0}, "vdpwr"),
                               ("quiet_line_without_name", {}, "ft7")):
        if tile(change, lost):
            return f"coupling_{name}"
    evidence.VALUES.pop("SP-HOLDREF", None)
    return ""


def crossing_selftest() -> str:
    """Five lines between two clocks on a small netlist: alike and with a second flip-flop they pass; every single deviation is refused."""
    import run_work as rw
    ff, gate, buf = (pdk_config.SELFTEST_PDK_NAMES[k] for k in ("std_dff", "std_and2", "std_buf"))

    def net(gates: dict[int, str] | None = None, extra: str = "", lines: int = 5) -> str:
        s = f"  {buf} b0 (.A(fdiv8), .X(ckf));\n  {ff} en (.CLK(clk), .D(run), .RESET_B(rst_n), .Q(go));\n"
        for i in range(lines):
            g = (gates or {}).get(i, f"  {gate} g{i} (.A(q{i}), .B(go), .X(d{i}));\n")
            s += f"  {ff} a{i} (.CLK(ckf), .D(n{i}), .RESET_B(rst_n), .Q(q{i}));\n{g}  {ff} c{i} (.CLK(clk), .D(d{i}), .RESET_B(rst_n), .Q(s{i}));\n"
            s += f"  {buf} h{i} (.A(s{i}), .X(w{i}));\n  {gate} k{i} (.A(w{i}), .B(go), .X(t{i}));\n  {ff} e{i} (.CLK(clk), .D(t{i}), .RESET_B(rst_n), .Q(y{i}));\n"
        return s + extra
    sta = {"gate_v_sha256": "g", "layout_gds_sha256": "l", "corners": {"one": {}}}
    rec = {"schema": "ttihp27a-ble/cdc/v1", "gate_v_sha256": "g", "layout_gds_sha256": "l", "arrival_ps": {"one": {f"a{i}>c{i}": [600 + 10 * i, 660 + 10 * i] for i in range(5)}}}
    skew = lambda text, r=rec: rw.crossing_skew_ps(r, sta, rw.clock_crossings(text))   # noqa: E731
    if skew(net()) != 100:
        return "crossing_good"
    if skew(net(lines=4), {**rec, "arrival_ps": {"one": {k: v for k, v in rec["arrival_ps"]["one"].items() if k[1] != "4"}}}) is not None:
        return "crossing_four_lines"
    longer = f"  {gate} g2 (.A(z2), .B(go), .X(d2));\n  {buf} x2 (.A(q2), .X(z2));\n"
    wrong = {"one_line_longer": net({2: longer}), "no_gate": net({2: "  assign d2 = q2;\n".replace("assign d2 = q2;", f"{buf} g2 (.A(q2), .X(d2));")}),
             "same_bit_twice": net({2: f"  {buf} x2 (.A(q2), .X(z2));\n  {gate} g2 (.A(q2), .B(z2), .X(d2));\n"}), "other_pin": net({2: f"  {gate} g2 (.A(go), .B(q2), .X(d2));\n"}),
             "two_bits_in_one": net({2: f"  {gate} g2 (.A(q2), .B(q3), .X(d2));\n"}), "sixth_line": net(extra=f"  {ff} w (.CLK(clk), .D(v), .RESET_B(rst_n), .Q(u));\n  {gate} wg (.A(q1), .B(go), .X(v));\n  {ff} w2 (.CLK(clk), .D(u), .RESET_B(rst_n), .Q(u2));\n"),
             "used_before_second": net(extra=f"  {gate} early (.A(s1), .B(go), .X(k));\n"), "back_to_fast_clock": net(extra=f"  {ff} r (.CLK(ckf), .D(go), .RESET_B(rst_n), .Q(rr));\n")}
    for name, text in wrong.items():
        if skew(text) is not None:
            return f"crossing_{name}"
    return "" if skew(net(), {**rec, "gate_v_sha256": "x"}) is None else "crossing_other_layout"


def noise_selftest() -> str:
    r = subprocess.run([pdk_config.pdk_python_exe(), str(Path(__file__).resolve().parent / "drift.py"), "--selftest"], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return "noise:" + (r.stderr.strip().splitlines() or ["?"])[-1][:120]
    bad = json.loads(r.stdout)["bad"]
    return f"noise:{bad}" if bad else ""


def run_guard_selftest() -> tuple[bool, int, str]:
    """Execute all SPICE allow-list self-test cases; return (all_passed, num_cases, blocker_msg)."""
    cases = _build_cases()
    with tempfile.TemporaryDirectory(prefix="guard_selftest_") as td:
        wd = Path(td)
        for idx, (cid, exp_ok, sub_nm, ports, stdcells, text) in enumerate(cases):
            sp = wd / f"case_{idx}_{cid}.spice"
            sp.write_text(text, encoding="utf-8")
            got_ok, got_text, reason = olib.validate_spice_subckt(
                sp, sub_nm, ports, allowed_stdcells=stdcells, allow_local=cid.endswith("_hier")
            )
            if got_text != got_text.lower():
                return False, len(cases), f"failed_guard_selftest:{cid}:not_lower_case"
            if got_ok != exp_ok:
                return False, len(cases), f"failed_guard_selftest:{cid}:{reason or 'accepted'}"
        if bad := capacitor_selftest() or geometry_selftest(wd) or records_selftest(wd) or crossing_selftest() or noise_selftest():
            return False, len(cases), f"failed_guard_selftest:{bad}"
    ref = Path("verify/tb/ch39_codes.txt").read_text(encoding="utf-8").split()
    if bad := packet.selftest([int(x) for x in ref]) or ledger.mode_selftest():
        return False, len(cases), f"failed_guard_selftest:{bad}"
    return True, len(cases) + 9, ""


def main() -> None:
    ok, n_cases, blk = run_guard_selftest()
    print(json.dumps({"ok": ok, "cases": n_cases, "blocker": blk}, sort_keys=True))
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
