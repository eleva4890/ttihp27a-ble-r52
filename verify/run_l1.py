"""L1 walking skeleton (prism.l1-measurement/v1).

Exercises the configured EDA tool chain (KLayout, PDK DRC & LVS decks, ngspice, Magic, Yosys,
and Icarus Verilog) on minimal reference circuits inside a scratch directory. Reads all PDK
paths, layers, and tool settings exclusively through `verify/pdk_config.py` (`verify/toolchain.json`).
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yaml

import guard_selftest  # noqa: E402
import oracles_lib  # noqa: E402
import pdk_config  # noqa: E402


L1_SAMPLE = Path("workspace/l1_sample/lvs_reference.cdl")


def swap_supplies(cdl: str) -> str:
    """Exchange VDD and VSS on the devices of a cell; its pin list stays."""
    out, joined = [], cdl.replace("\n+", " ")
    for ln in joined.splitlines():
        if ln[:1].upper() in ("M", "X"):
            ln = " ".join({"VDD": "VSS", "VSS": "VDD"}.get(t.upper(), t) for t in ln.split())
        out.append(ln)
    return "\n".join(out) + "\n"


def _probe_klayout(td: Path) -> tuple[bool, int, str]:
    exe = shutil.which("klayout")
    if not exe:
        return False, 0, "missing_tool:klayout"
    gds = td / "l1_probe.gds"
    lyrdb = td / "l1_probe.lyrdb"
    lp = pdk_config.L1_PROBE_LAYERS
    m1_l, m1_d = lp["m1"]
    v1_l, v1_d = lp["v1"]
    m2_l, m2_d = lp["m2"]
    v1_w = float(lp["v1_w_um"])
    m1_w = float(lp["m1_min_w_um"])
    # 2.0 um x 1.0 um probe metal rectangle = 2,000,000 nm^2 (L1 geometric sanity check)
    gen_py = td / "gen_probe.py"
    gen_py.write_text(
        "import json, pya\n"
        "ly = pya.Layout()\n"
        "ly.dbu = 0.001\n"
        "top = ly.create_cell('l1_probe')\n"
        f"top.shapes(ly.layer({m1_l}, {m1_d})).insert(pya.DBox(0.0, 0.0, 2.0, 1.0))\n"
        f"top.shapes(ly.layer({v1_l}, {v1_d})).insert(pya.DBox(0.4, 0.4, {0.4 + v1_w:.3f}, {0.4 + v1_w:.3f}))\n"
        f"top.shapes(ly.layer({m2_l}, {m2_d})).insert(pya.DBox(0.0, 0.0, 2.0, 1.0))\n"
        f"ly.write({str(gds)!r})\n"
        "chk = pya.Layout()\n"
        f"chk.read({str(gds)!r})\n"
        "bb = chk.top_cell().dbbox()\n"
        "print(json.dumps({'area_nm2': int(round(bb.area() * 1_000_000))}))\n",
        encoding="utf-8",
    )
    r_gen = subprocess.run([exe, "-zz", "-b", "-r", str(gen_py)], cwd=td, capture_output=True, text=True, timeout=30)
    if r_gen.returncode != 0 or not gds.is_file():
        return False, 0, "failed_tool:klayout_gds"

    drc_script = td / "probe.drc"
    drc_script.write_text(
        f"source({str(gds)!r})\n"
        f"report('l1_drc', {str(lyrdb)!r})\n"
        f"m1 = input({m1_l}, {m1_d})\n"
        f"v1 = input({v1_l}, {v1_d})\n"
        f"m1.width({m1_w}.um).output('M1.w', 'M1 width < min')\n"
        f"v1.width({v1_w}.um).output('V1.w', 'Via1 width < min')\n",
        encoding="utf-8",
    )
    r_drc = subprocess.run([exe, "-zz", "-b", "-r", str(drc_script)], cwd=td, capture_output=True, text=True, timeout=30)
    if r_drc.returncode != 0 or not lyrdb.is_file():
        return False, 0, "failed_tool:klayout_drc"
    n_items = sum(1 for _ in ET.parse(lyrdb).getroot().iter("item"))
    area_nm2 = 0
    for ln in reversed(r_gen.stdout.splitlines()):
        ln = ln.strip()
        if ln.startswith("{"):
            area_nm2 = int(json.loads(ln)["area_nm2"])
            break
    if n_items != 0 or area_nm2 != 2_000_000:
        return False, area_nm2, "failed_tool:klayout_verify"
    return True, area_nm2, ""


def _probe_pdk_drc_lvs(td: Path, pdk: Path | None) -> tuple[bool, bool, str]:
    """Verify PDK DRC and LVS decks end-to-end (both LVS match and LVS mismatch rejection)."""
    if pdk is None:
        return False, False, "missing_pdk"
    kl_exe = shutil.which("klayout")
    if not kl_exe:
        return False, False, "missing_tool:klayout"
    cell_name = pdk_config.L1_REF_STDCELL
    std_gds = pdk_config.stdcell_gds_path(pdk)
    if not std_gds.is_file():
        return False, False, "missing_pdk_stdcell_gds"

    ref_gds = td / "l1_stdcell.gds"
    ext_py = td / "ext_stdcell.py"
    ext_py.write_text(
        f"import pya\n"
        f"ly = pya.Layout(); ly.read({str(std_gds)!r})\n"
        f"src = ly.cell({cell_name!r})\n"
        f"out = pya.Layout(); out.dbu = ly.dbu\n"
        f"dst = out.create_cell({cell_name!r})\n"
        f"dst.copy_tree(src)\n"
        f"out.write({str(ref_gds)!r})\n"
        # the same cell with its input and output label exchanged: a pin name on the wrong line (H2-05)
        f"n = 0\n"
        f"for li in out.layer_indexes():\n"
        f"    for s in [s for s in dst.shapes(li).each() if s.is_text() and s.text.string in ('A', 'Y')]:\n"
        f"        s.text = pya.Text('Y' if s.text.string == 'A' else 'A', s.text.trans); n += 1\n"
        f"assert n == 2\n"
        f"out.write({str(td / 'l1_labels.gds')!r})\n",
        encoding="utf-8",
    )
    r_ext = subprocess.run([kl_exe, "-zz", "-b", "-r", str(ext_py)], cwd=td, capture_output=True, text=True, timeout=30)
    if r_ext.returncode != 0 or not ref_gds.is_file():
        return False, False, "failed_tool:stdcell_extract"

    py_exe = pdk_config.pdk_python_exe()
    env = pdk_config.klayout_env(pdk)
    drc_dir = td / "pdk_drc"
    r_drc = subprocess.run(
        [py_exe, str(pdk_config.drc_runner_path(pdk)), "--path", str(ref_gds),
         "--topcell", cell_name, "--no_density", "--run_dir", str(drc_dir)],
        cwd=td, env=env, capture_output=True, text=True, timeout=90,
    )
    lyrdbs = sorted(drc_dir.rglob("*.lyrdb")) if drc_dir.is_dir() else []
    if r_drc.returncode != 0 or not lyrdbs:
        return False, False, "failed_tool:pdk_drc"
    drc_viol = sum(sum(1 for _ in ET.parse(f).getroot().iter("item")) for f in lyrdbs)
    if drc_viol != 0:
        return False, False, "failed_tool:pdk_drc_violations"

    sp_sub = pdk_config.stdcell_spice_subckts(pdk, (cell_name,))
    cdl_good = td / "l1_good.cdl"
    cdl_good.write_text(pdk_config.ngspice_to_lvs_cdl(sp_sub), encoding="utf-8")
    def lvs_matches(cdl: Path, name: str, gds: Path = ref_gds) -> bool:
        r = subprocess.run(
            [py_exe, str(pdk_config.lvs_runner_path(pdk)), "--layout", str(gds),
             "--topcell", cell_name, "--netlist", str(cdl), "--run_dir", str(td / name)],
            cwd=td, env=env, capture_output=True, text=True, timeout=90,
        )
        log = (r.stdout + "\n" + r.stderr).lower()
        # "no result at all" must not count as a detected mismatch
        ran = any((td / name).rglob("*.lvsdb"))
        same = r.returncode == 0 and ("congratulations" in log or "comparison mode: pass" in log) and "netlists don't match" not in log
        return same if ran else name in ("pdk_lvs_bad", "pdk_lvs_labels")             # each of the three jobs fails when nothing was compared

    # The same cell with the two supplies exchanged inside (pins unchanged) has to be rejected.
    good_text = cdl_good.read_text(encoding="utf-8")
    cdl_bad = td / "l1_bad.cdl"
    cdl_bad.write_text(swap_supplies(good_text), encoding="utf-8")
    # Sample for the controls of PRISM (verify/fixtures/L1): a netlist that is compared with the same layout.  Absent in the chip itself.
    jobs = [(cdl_good, "pdk_lvs_good"), (cdl_bad, "pdk_lvs_bad"), (cdl_good, "pdk_lvs_labels", td / "l1_labels.gds")]
    if L1_SAMPLE.is_file():
        jobs.append((L1_SAMPLE.resolve(), "pdk_lvs_sample"))
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(lambda j: lvs_matches(*j), jobs))
    if not res[0]:
        return True, False, "failed_tool:pdk_lvs_match"
    if res[1]:
        return True, False, "failed_tool:pdk_lvs_accepts_wrong_netlist"
    if res[2]:
        return True, False, "failed_tool:pdk_lvs_accepts_exchanged_labels"
    if len(res) > 3 and not res[3]:
        return True, False, "failed_sample:pdk_lvs"

    return True, True, ""


def _probe_pdk_mom_lvs(td: Path, pdk: Path | None) -> tuple[bool, int, str]:
    """Verify post-LVS MOM w/l/m comparison AND KLayout MOM 4-metal layer pre-check on PDK MOM test cases.

    Uses `--ignore_top_ports_mismatch` solely for these PDK manual test cells (as PDK run_lvs.sh does),
    never for chip Works. Also proves Finding I3-02 on the PDK MOM chain layout as-is (must pass) and on a
    temporary KLayout copy with one finger metal layer deleted inside one MOM marker (must fail).
    """
    if pdk is None:
        return False, 0, "missing_pdk"
    kl_exe = shutil.which("klayout")
    if not kl_exe:
        return False, 0, "missing_tool:klayout"
    cases = pdk_config.mom_lvs_testcases(pdk)
    if not cases or any(not gds.is_file() or not cdl.is_file() for _, gds, _, cdl, _ in cases):
        return False, 0, "missing_pdk_mom_lvs_testcases"

    def _run_one(case: tuple[str, Path, str, Path, bool]) -> tuple[str, bool, bool, dict[str, int]]:
        name, gds, topcell, cdl, exp_pass = case
        ok, mom_m = oracles_lib.run_pdk_lvs(
            gds,
            cdl.read_text(encoding="utf-8"),
            pdk,
            expected_subckt=topcell,
            ignore_top_ports_mismatch=True,
        )
        return name, ok, exp_pass, mom_m

    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(_run_one, cases))

    for name, ok, exp_pass, _mom_m in results:
        if ok != exp_pass:
            return False, len(cases), f"failed_tool:pdk_mom_lvs:{name}"

    # Finding I3-02: PDK MOM chain layout as-is must pass MOM 4-metal pre-check;
    # a copy with one finger layer deleted inside one marker must fail.
    chain_gds = cases[0][1]
    pre_good = oracles_lib.run_klayout_gds_precheck(
        chain_gds,
        max_w_um=100,
        max_h_um=100,
        grid_nm=5,
        required_pins=[],
        require_mos_gate=False,
    )
    if not pre_good.get("ok") or pre_good.get("mom_markers", 0) <= 0 or pre_good.get("mom_layers_min") != len(pdk_config.MOM_FINGER_METALS):
        return False, len(cases) + 2, f"failed_tool:pdk_mom_precheck_good:{pre_good.get('reason', '')}"

    bad_gds = td / "mom_chain_missing_layer.gds"
    mk_l, mk_d = pdk_config.MOM_CAP_MARKER_LAYER
    del_l, del_d = pdk_config.MOM_FINGER_METALS[1]  # delete Metal2 inside one MOM marker
    strip_py = td / "strip_mom_layer.py"
    strip_py.write_text(
        "import pya\n"
        f"ly = pya.Layout(); ly.read({str(chain_gds.resolve())!r})\n"
        "top = list(ly.top_cells())[0]\n"
        "top.flatten(True)\n"
        f"li_mk = ly.find_layer({mk_l}, {mk_d})\n"
        f"li_del = ly.find_layer({del_l}, {del_d})\n"
        "r_mk = pya.Region(top.shapes(li_mk)).merged()\n"
        "one_mk = pya.Region(next(iter(r_mk.each())))\n"
        "r_rem = pya.Region(top.shapes(li_del)).merged() - one_mk\n"
        "top.shapes(li_del).clear()\n"
        "top.shapes(li_del).insert(r_rem)\n"
        f"ly.write({str(bad_gds)!r})\n",
        encoding="utf-8",
    )
    r_strip = subprocess.run([kl_exe, "-zz", "-b", "-r", str(strip_py)], cwd=td, capture_output=True, text=True, timeout=30)
    if r_strip.returncode != 0 or not bad_gds.is_file():
        return False, len(cases) + 2, "failed_tool:pdk_mom_strip_gds"

    pre_bad = oracles_lib.run_klayout_gds_precheck(
        bad_gds,
        max_w_um=100,
        max_h_um=100,
        grid_nm=5,
        required_pins=[],
        require_mos_gate=False,
    )
    if (
        pre_bad.get("ok")
        or pre_bad.get("mom_markers") != pre_good.get("mom_markers")
        or pre_bad.get("mom_layers_min") != len(pdk_config.MOM_FINGER_METALS) - 1
        or "mom_missing_finger_layer" not in str(pre_bad.get("reason", ""))
    ):
        return False, len(cases) + 2, f"failed_tool:pdk_mom_precheck_bad:{pre_bad.get('reason', '')}"

    return True, len(cases) + 2, ""


def _probe_ngspice(td: Path, pdk: Path | None) -> tuple[bool, int, str]:
    exe = shutil.which("ngspice")
    if not exe:
        return False, 0, "missing_tool:ngspice"
    out = td / "rc_out.txt"
    sp = td / "l1_rc.sp"
    if pdk is not None:
        init_txt = pdk_config.spiceinit_content(pdk)
        (td / ".spiceinit").write_text(init_txt, encoding="utf-8")
        home_dir = os.environ.get("HOME")
        if home_dir and Path(home_dir).is_dir() and os.access(home_dir, os.W_OK):
            (Path(home_dir) / ".spiceinit").write_text(init_txt, encoding="utf-8")
        mos_line = pdk_config.l1_mos_inverter_lines()
        wr_sigs = "v(out) v(inv_y)"
    else:
        mos_line = ""
        wr_sigs = "v(out)"

    # 1.2 V core supply (intent_spec.json), R=1 kOhm, C=1 pF (tau=1 ns -> >99.7% settled at 6 ns)
    sp.write_text(
        "* L1 minimal RC + CMOS inverter probe\n"
        f"{mos_line}"
        "VDD vdd 0 1.2\n"
        "VIN in 0 PWL(0 0 20p 1.2)\n"
        "R1 in out 1k\n"
        "C1 out 0 1p\n"
        ".tran 50p 6n\n"
        ".control\n"
        "set wr_singlescale\n"
        "run\n"
        f"wrdata {out} {wr_sigs}\n"
        "quit\n"
        ".endc\n"
        ".end\n",
        encoding="utf-8",
    )
    r = subprocess.run([exe, "-b", str(sp)], cwd=td, capture_output=True, text=True, timeout=30)
    if r.returncode != 0 or not out.is_file():
        return False, 0, "failed_tool:ngspice"
    rows = []
    for ln in out.read_text(encoding="utf-8").splitlines():
        parts = ln.split()
        if len(parts) >= 2:
            try:
                rows.append([float(x) for x in parts])
            except ValueError:
                continue
    if not rows:
        return False, 0, "failed_tool:ngspice_empty"
    v_end_mv = int(round(rows[-1][1] * 1000))
    if not (1180 <= v_end_mv <= 1210):
        return False, v_end_mv, "failed_tool:ngspice_rc_value"
    if pdk is not None and (len(rows[-1]) < 3 or rows[-1][2] > 0.15):
        return False, v_end_mv, "failed_tool:ngspice_osdi_model"
    return True, v_end_mv, ""


def _probe_magic(td: Path, pdk: Path | None) -> tuple[bool, str]:
    exe = shutil.which("magic")
    if not exe:
        return False, "missing_tool:magic"
    if pdk is None:
        return False, "missing_pdk"
    rc = pdk_config.magic_rcfile_path(pdk)
    gds = td / "l1_probe.gds"
    if not gds.is_file():
        return False, "failed_tool:magic_no_gds"
    tcl = td / "l1_magic.tcl"
    sp = td / "l1_probe.spice"
    tcl.write_text(
        f"gds read {gds}\n"
        "load l1_probe\n"
        "select top cell\n"
        f"extract path {td}\n"
        "extract all\n"
        "ext2spice lvs\n"
        "ext2spice cthresh 0\n"
        f"ext2spice -p {td} -o {sp}\n"
        "quit -noprompt\n",
        encoding="utf-8",
    )
    r = subprocess.run([exe, "-dnull", "-noconsole", "-rcfile", str(rc), str(tcl)],
                       cwd=td, capture_output=True, text=True, timeout=60)
    if r.returncode != 0 or not sp.is_file():
        return False, "failed_tool:magic_extract"
    return True, ""


def _probe_yosys_and_iverilog(td: Path) -> tuple[bool, bool, int, str]:
    ys_exe = shutil.which("yosys")
    iv_exe = shutil.which("iverilog")
    vvp_exe = shutil.which("vvp")
    if not ys_exe:
        return False, False, 0, "missing_tool:yosys"
    if not iv_exe or not vvp_exe:
        return True, False, 0, "missing_tool:iverilog"

    v_file = td / "l1_cnt.v"
    tb_file = td / "l1_cnt_tb.v"
    stat_json = td / "l1_stat.json"
    v_file.write_text(
        "module l1_cnt(input wire clk, input wire rst, output reg [1:0] q);\n"
        "  always @(posedge clk) begin\n"
        "    if (rst) q <= 2'b00;\n"
        "    else q <= q + 2'b01;\n"
        "  end\n"
        "endmodule\n",
        encoding="utf-8",
    )
    tb_file.write_text(
        "module l1_cnt_tb;\n"
        "  reg clk = 0, rst = 1;\n"
        "  wire [1:0] q;\n"
        "  l1_cnt dut(.clk(clk), .rst(rst), .q(q));\n"
        "  always #5 clk = ~clk;\n"
        "  initial begin\n"
        "    #12 rst = 0;\n"
        "    #30 if (q === 2'd3) $display(\"L1_IV_PASS\");\n"
        "    $finish;\n"
        "  end\n"
        "endmodule\n",
        encoding="utf-8",
    )
    ys = (
        f"read_verilog {v_file}; "
        "synth -top l1_cnt; "
        f"tee -q -o {stat_json} stat -json"
    )
    r_ys = subprocess.run([ys_exe, "-q", "-p", ys], cwd=td, capture_output=True, text=True, timeout=30)
    if r_ys.returncode != 0 or not stat_json.is_file():
        return False, False, 0, "failed_tool:yosys"
    st = json.loads(stat_json.read_text(encoding="utf-8"))
    mod = (st.get("modules") or {}).get("\\l1_cnt") or st.get("design") or {}
    cells = int(mod.get("num_cells", 0))
    if cells <= 0:
        return False, False, 0, "failed_tool:yosys_empty"

    vvp_bin = td / "l1.vvp"
    r_iv = subprocess.run([iv_exe, "-g2005", "-o", str(vvp_bin), str(tb_file), str(v_file)],
                          cwd=td, capture_output=True, text=True, timeout=30)
    if r_iv.returncode != 0 or not vvp_bin.is_file():
        return True, False, cells, "failed_tool:iverilog_compile"
    r_vvp = subprocess.run([vvp_exe, "-n", str(vvp_bin)], cwd=td, capture_output=True, text=True, timeout=30)
    if r_vvp.returncode != 0 or "L1_IV_PASS" not in r_vvp.stdout:
        return True, False, cells, "failed_tool:iverilog_sim"
    return True, True, cells, ""


def main() -> None:
    if os.environ.get("PRISM_STAGE") == "QUALIFICATION":
        import evidence
        return evidence.qualification()
    pdk_config.load_toolchain()
    blockers: set[str] = set()
    pdk = pdk_config.resolve_pdk_root()
    if pdk is None:
        blockers.add("missing_pdk")

    with tempfile.TemporaryDirectory(prefix="l1_probe_") as tmp:
        td = Path(tmp)
        kl_ok, kl_area_nm2, kl_blk = _probe_klayout(td)
        if kl_blk:
            blockers.add(kl_blk)

        drc_ok, lvs_ok, dl_blk = _probe_pdk_drc_lvs(td, pdk)
        if dl_blk:
            blockers.add(dl_blk)

        mom_lvs_ok, mom_lvs_cases, mom_blk = _probe_pdk_mom_lvs(td, pdk)
        if mom_blk:
            blockers.add(mom_blk)

        ng_ok, ng_mv, ng_blk = _probe_ngspice(td, pdk)
        if ng_blk:
            blockers.add(ng_blk)

        mg_ok, mg_blk = _probe_magic(td, pdk)
        if mg_blk:
            blockers.add(mg_blk)

        ys_ok, iv_ok, ys_cells, ys_blk = _probe_yosys_and_iverilog(td)
        if ys_blk:
            blockers.add(ys_blk)

        try:
            guard_ok, guard_cases, guard_blk = guard_selftest.run_guard_selftest()
        except Exception as e:  # noqa: BLE001 - a self-test that cannot run is a blocker with a reason, never a missing measurement
            guard_ok, guard_cases, guard_blk = False, 0, f"failed_guard_selftest:{type(e).__name__}"
        if guard_blk:
            blockers.add(guard_blk)

    # The three G1 results: the behavioural packet, the working tools, and the first-order sums (tank capacitance, area and current allocations)
    import evidence
    fun = evidence._probe_functional({"wrong_bit": 100})
    tank = evidence._probe_feasibility({"l_ph": 1846.5})["tank_ff"]
    budget = yaml.safe_load(Path("governance/budget.yaml").read_text(encoding="utf-8"))
    fits = all(sum(int(a.get(ax, 0)) for a in budget["allocations"].values()) <= int(budget["total"][ax]) for ax in ("area_um2", "idd_ua"))
    metrics = {
        "guard_selftest_cases": guard_cases,
        "functional": int(fun == {"decoded": 1, "wrong_bit_decoded": 0}),
        "environment": int(all((kl_ok, drc_ok, lvs_ok, mom_lvs_ok, ng_ok, mg_ok, ys_ok, iv_ok, guard_ok, pdk is not None))),
        "feasibility": int(fits and 2000 <= tank <= 3000),
        "guard_selftest_ok": int(guard_ok),
        "iverilog_ok": int(iv_ok),
        "klayout_area_nm2": kl_area_nm2,
        "klayout_ok": int(kl_ok),
        "magic_ok": int(mg_ok),
        "ngspice_ok": int(ng_ok),
        "ngspice_rc_mv": ng_mv,
        "pdk_drc_ok": int(drc_ok),
        "pdk_lvs_ok": int(lvs_ok),
        "pdk_mom_lvs_cases": mom_lvs_cases,
        "pdk_mom_lvs_ok": int(mom_lvs_ok),
        "pdk_ok": int(pdk is not None),
        "yosys_cells": ys_cells,
        "yosys_ok": int(ys_ok),
    }
    raw_payload = json.dumps({"metrics": metrics, "blockers": sorted(blockers)}, sort_keys=True).encode()
    print(json.dumps({
        "schema": "prism.l1-measurement/v1",
        "recipe": "ttihp27a-ble-l1/v2",
        "corners": ["tt"],
        "metrics": metrics,
        "blockers": sorted(blockers),
        "raw_sha256": sha256(raw_payload).hexdigest(),
        "visuals": [],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
