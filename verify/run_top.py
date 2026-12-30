"""Checks of the finished tile: Work gate of W_top_lay and integration gate I_top (findings I5-09, I5-16, I5-18).

W_top_lay (stage Work):        tile_format, blocks_match, drc, lvs
I_top     (stage INTEGRATION): the same on the integrated tree, plus pex_post_sim: the connected oscillator with the wiring extracted from this tile,
                               built from the netlists of the verified Works (not from verify/interface).
The reference netlist comes from governance/connections.json, never from the layout Work."""
from __future__ import annotations

from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yaml

import calc  # noqa: E402
import evidence  # noqa: E402
import ledger  # noqa: E402
import oracles_lib as olib  # noqa: E402
import pdk_config  # noqa: E402
import schematic  # noqa: E402

GDS = Path("workspace/cells/W_top_lay/top.gds")
LEF = Path("workspace/cells/W_top_lay/top.lef")
CONN = Path("governance/connections.json")
TILE = Path("governance/tile.json")


HOLD_MOD_LINE_AF_MAX, HOLD_MOD_SUM_AF_MAX = 10, 50              # coupling of the modulation lines to the held gate, 1e-18 F
# Sum over every net that is not static (all but the tail source, the supplies and the two references): 25 fF, the bound of the first contract.  The limits per net
# (DEC-10) alone would let many nets of just under 5 fF each pass.  Lines of the digital core: 0.5 fF in sum.
HOLD_OTHER_SUM_FF_MAX, HOLD_DIGITAL_SUM_AF_MAX = 25, 500
# Everything on the hold node, substrate included: 917.5 fF drawn.  More would change the hold capacitance (19 pF) by over 5 %, the basis of the
# drift figures.  The contract (W_bias_lay.hold_couple_total_ff_max) applies as well, to the cell and to the tile; the smaller one counts.
HOLD_TOTAL_FF_MAX = 1000


def _gate_cdl(gate_v: Path, top: str, std_cdl: str, wd: Path) -> tuple[str, list[str]] | None:
    """Gate netlist of the digital core as CDL, with the supplies and the pin order of the PDK's cells; inputs without any load are left out."""
    yosys = shutil.which("yosys")
    if not yosys:
        return None
    js = wd / "gate.json"
    r = subprocess.run([yosys, "-q", "-p", f"read_verilog {gate_v.resolve()}; hierarchy -top {top}; write_json {js}"], cwd=wd, capture_output=True, text=True, timeout=180)
    if r.returncode != 0 or not js.is_file():
        return None
    m = json.loads(js.read_text(encoding="utf-8"))["modules"][top]
    order = {q[1].lower(): q[2].split() for q in re.finditer(r"(?im)^\.subckt\s+(\S+)\s+(.*)$", std_cdl.replace("\n+", " "))}
    label = lambda port, p, i: port if len(p["bits"]) == 1 else f"{port}[{i}]"   # noqa: E731
    name: dict = {}
    for port, p in m["ports"].items():
        for i, b in enumerate(p["bits"]):
            name.setdefault(b, label(port, p, i))
    net = lambda b: {"0": "vss", "1": "vdd"}.get(b, "vss") if isinstance(b, str) else name.get(b, f"n{b}")   # noqa: E731
    used = {b for c in m["cells"].values() for v in c["connections"].values() for b in v}
    ports = [label(port, p, i) for port, p in m["ports"].items() for i, b in enumerate(p["bits"]) if b in used]
    out, nc = [f".subckt {top} vdd vss " + " ".join(ports)], 0
    for inst, c in m["cells"].items():
        con = {k.upper(): v[0] for k, v in c["connections"].items() if v}
        if c["type"].lower() not in order:
            return None
        row = []
        for q in order[c["type"].lower()]:
            u = q.upper()
            if u in ("VDD", "VSS"):
                row.append(u.lower())
            elif u in con and con[u] != "x":
                row.append(net(con[u]))
            else:
                nc += 1
                row.append(f"nc{nc}")
        out.append(f"X{re.sub(r'[^A-Za-z0-9_]', '_', inst)} " + " ".join(row) + f" {c['type']}")
    out.append(f".ends {top}")
    return "\n".join(out) + "\n", ports


def reference_cdl(conn: dict, pdk: Path, wd: Path) -> tuple[str | None, list[str]]:
    """Netlist of the tile from the verified netlists and the connection table; every pin must be in the table and every net must have two ends."""
    why: list[str] = []
    std = pdk_config.stdcell_cdl_path(pdk).read_text(encoding="utf-8", errors="replace")
    ends: dict[str, int] = {}
    inst, body = [], []
    for b, d in conn["blocks"].items():
        table = conn["nets"][b]
        if b == "coil":
            continue
        if "gate_netlist" in d:
            got = _gate_cdl(Path(d["gate_netlist"]), d["cell"], std, wd)
            if got is None:
                return None, ["digital_netlist"]
            text, ports = got
            ports = ["vdd", "vss", *ports]
            free = {q for q in ports if q not in table}          # observation outputs of the RTL
            if any(not re.match(r"(fine|mod_code|fine_th|pa_dac|pa_en|tap_en|mon_en|pcfg_a)\b", q) for q in free):
                why.append(f"pins_without_net:{b}:{sorted(free)[:5]}")
            body.append(text)
        else:
            src = Path(d["netlist"]).read_text(encoding="utf-8", errors="replace")
            m = re.search(rf"(?im)^\.subckt\s+{re.escape(d['cell'])}\s+(.*)$", re.sub(r"\n\+", " ", src))
            if not m:
                return None, [f"netlist:{b}"]
            ports = m[1].split()
            free = set()
            if set(ports) != set(table):
                why.append(f"pin_table:{b}:{sorted(set(ports) ^ set(table))[:6]}")
            body.append(pdk_config.ngspice_to_lvs_cdl(re.sub(r"(?im)^\s*\.end\s*$", "", src)))
        row = []
        for q in ports:
            n = table.get(q, "nc_" + b + "_" + re.sub(r"\W", "_", q))
            row.append(n)
            if q not in free:
                ends[n] = ends.get(n, 0) + 1
        inst.append(f"X{b} " + " ".join(row) + f" {d['cell']}")
    for n, k in ends.items():
        # vtail stays inside the bias cell; p and n also go to the coil
        if k < 2 and n not in conn["tile_pins"] and n != "vtail":
            why.append(f"net_with_one_end:{n}")
    top = conn["top_cell"]
    w = conn["coil_as_wire"]
    lines = [f".subckt {top} " + " ".join(conn["tile_pins"])] + inst
    lines += [f"Rcoil{k} {w['nets'][0]} {w['nets'][1]} {m} w={wu}u l={lu}u" for k, (m, wu, lu) in enumerate(w["devices"])]
    dc = conn["decoupling"]                                      # MOS capacitors of the tile itself: number and size are fixed here, so the comparison proves them
    lines += [f"Mdecap{k} {dc['others']} {dc['gate']} {dc['others']} {dc['others']} {dc['device']} w={u['w_um']}u l={u['l_um']}u ng=1 m={u['count']}" for k, u in enumerate(dc["units"])]
    lines.append(f".ends {top}")
    return "\n".join([pdk_config.ngspice_to_lvs_cdl(std), *body, *lines]) + "\n", why


def run_lvs(ref: str, pdk: Path, wd: Path, top: str) -> tuple[bool, str]:
    cdl = wd / "ref.cdl"
    cdl.write_text(ref, encoding="utf-8")
    r = subprocess.run(list(map(str, pdk_config.build_lvs_cmd(pdk, GDS.resolve(), top, cdl, wd / "lvs"))), cwd=wd, env=pdk_config.klayout_env(pdk), capture_output=True, text=True, timeout=olib.LAYOUT_TOOL_TIMEOUT_S)
    log = (r.stdout + r.stderr).lower()
    ok = r.returncode == 0 and re.search("congratulations|comparison mode: pass", log) is not None and "don't match" not in log
    ext = next(iter(sorted((wd / "lvs").glob("*_extracted.cir"))), None)
    return ok, sha256(ext.read_bytes()).hexdigest() if ext else ""


def coupling_checks(caps: dict[tuple[str, str], float], conn: dict, must: dict, switch_iso_db: float) -> tuple[dict[str, bool], dict[str, int]]:
    """Coupling between nets that meet only on the tile, against the limits of the block checks.

    isolation: ua[2] carries the RF output.  Its swing on the chip is at most the reference amplitude, less the smallest allowed attenuation, times (59 + 50) / 50 ohm
    (series resistance to the pad).  The capacitive divider into the smallest pin capacitance of ua[0] / ua[1] and the leakage of the switched-off switches
    (measured on the same netlist) are added as amplitudes, i.e. as if they arrived in phase.
    hold node: the limits of W_bias_lay (tail source, supply, any switching line) for every net of the whole tile."""
    import run_work as rw

    v = lambda a, b: caps.get((a, b), 0.0)   # noqa: E731
    met: dict[str, int] = {}
    txio, bias = must["W_txio_sch"], must["W_bias_lay"]
    swing = 10.0 ** (-float(txio["tap_atten_db_min"]) / 20.0) * (rw.TXIO_RPIN_OHM + rw.TXIO_RSDR_OHM) / rw.TXIO_RSDR_OHM
    leak = 10.0 ** (-switch_iso_db / 20.0)
    iso_ok = switch_iso_db > 0
    for pin in ("ua0", "ua1"):
        total = sum(c for (a, _), c in caps.items() if a == pin)
        iso = -20.0 * math.log10(max(leak + swing * v("ua2", pin) / (rw.TXIO_CPIN_MIN_F * 1e15 + total), 1e-9))
        met[f"{pin}_isolation_db"] = int(math.floor(iso))
        met[f"ua2_{pin}_coupling_af"] = int(round(1000.0 * v("ua2", pin)))
        iso_ok = iso_ok and total > 0.0 and iso >= float(txio["switch_iso_db_min"])
    # Every net of an analog block has to be found by its name.  A modulation line without its label counted as "other" and passed with 4 fF instead of 0.01 fF
    # (review 4, H2-13).  The names are changed here exactly as _magic_net_caps changes them.
    plain = lambda s: re.sub(r"_uq\d+$", "", re.sub(r"_\d+$", "", re.sub(r"\W", "", s))).lower()   # noqa: E731
    found = {a for a, _ in caps} | ({"vgnd"} if any(a == "substrate" for a, _ in caps) else set())        # ground is the substrate: one net in the extraction, under that name
    lost = sorted({plain(n) for b, t in conn["nets"].items() if b not in ("dig", "coil") for n in t.values()} - found)
    met["tile_nets_not_found"] = len(lost)
    if lost:
        print(f"run_top: nets without a name in the extraction: {lost[:12]}", file=sys.stderr)
    # Every other net, with or without a name (all lines of the digital core, the clock, the pins, inner nodes); static ones are listed apart
    quiet = {"vtail", "cs", "vdpwr", "vgnd", "substrate", "vb_ref", "ibias_div"}
    others = {b: c for (a, b), c in caps.items() if a == "vtail" and b not in quiet}
    label = lambda s: re.sub(r"\W", "", s).lower()   # noqa: E731
    digital = {label(n) for n in conn["nets"]["dig"].values()} - quiet
    met["tile_hold_couple_digital_sum_af"] = int(round(1000.0 * sum(c for b, c in others.items() if b in digital)))
    # Lines that switch inside a packet (the 22 modulation lines): every 0.01 fF moves the frequency by about 1.4 kHz per edge (second review, N3)
    moving = {b: c for b, c in others.items() if re.fullmatch(r"mt\d+", label(b))}
    met["tile_hold_couple_mod_line_af"] = int(math.ceil(1000.0 * max(moving.values(), default=0.0)))
    met["tile_hold_couple_mod_sum_af"] = int(math.ceil(1000.0 * sum(moving.values())))
    got = {"cs": v("vtail", "cs"), "vdd": v("vtail", "vdpwr"), "switching": max(others.values(), default=0.0)}
    met |= {f"tile_hold_couple_{k}_ff": int(math.ceil(c - 1e-9)) for k, c in got.items()} | {"tile_hold_couple_vb_ref_ff": int(math.ceil(v("vtail", "vb_ref") - 1e-9))}
    lim = {"cs": bias["hold_couple_cs_ff_max"], "vdd": bias["hold_couple_vdd_ff_max"], "switching": bias["hold_couple_ctrl_ff_max"]}
    hold_ok = not lost and got["cs"] > 0.0 and all(met[f"tile_hold_couple_{k}_ff"] <= int(m) for k, m in lim.items())
    hold_ok = hold_ok and met["tile_hold_couple_mod_line_af"] <= HOLD_MOD_LINE_AF_MAX and met["tile_hold_couple_mod_sum_af"] <= HOLD_MOD_SUM_AF_MAX
    met["tile_hold_couple_other_sum_ff"] = int(math.ceil(sum(others.values()) - 1e-9))
    hold_ok = hold_ok and met["tile_hold_couple_other_sum_ff"] <= HOLD_OTHER_SUM_FF_MAX and met["tile_hold_couple_digital_sum_af"] <= HOLD_DIGITAL_SUM_AF_MAX
    # Reference lines: they do not switch, but they drift and carry noise; 7 fF to vb_ref add 15 Hz (at most 0.44 kHz) to the packet drift (field test M1)
    refs = {k: calc.coupling_af(caps, "vtail", k) for k in ("vb_ref", "ibias_div")}
    met["tile_hold_total_ff"] = int(math.ceil(sum(c for (a, _), c in caps.items() if a == "vtail")))
    if all(x is not None for x in refs.values()):
        evidence.VALUES["SP-HOLDREF"] = refs
    hold_ok = hold_ok and all(x is not None for x in refs.values()) and evidence.within("SP-HOLDREF") and met["tile_hold_total_ff"] <= min(HOLD_TOTAL_FF_MAX, int(bias["hold_couple_total_ff_max"]))
    return {"isolation": iso_ok, "hold_coupling": hold_ok}, met


def post_layout(conn: dict, pdk: Path, wd: Path) -> tuple[bool, dict[str, int], str]:
    """The oscillator with everything connected and the wiring of this tile: every check of W_rf_sch (band edges, start-up margin, supply and gate sensitivity
    at every reaching code, modulation step, divider ratio) with the extracted instead of the budgeted wiring, and what only exists on the tile."""
    import run_work as rw

    met: dict[str, int] = {}
    part = wd / "tile_analog.gds"
    if not olib.run_tile_tool("analog", str(GDS), str(CONN), str(part)).get("ok"):
        return False, met, ""
    caps = olib._magic_net_caps(part, pdk)
    if not caps:
        return False, met, ""
    tot = lambda n, but: sum(v for (a, b), v in caps.items() if a == n and b != but)   # noqa: E731
    pn, cp, cn = caps.get(("p", "n"), 0.0), tot("p", "n"), tot("n", "p")
    wire = pn + cp * cn / max(cp + cn, 1e-9)
    # The two clock lines swing against each other like p and n: their mutual capacitance is a capacitor between them (it loads each line twice), not one to ground.
    ck_x = caps.get(("ckp", "ckn"), 0.0)
    ck = [tot("ckp", "ckn"), tot("ckn", "ckp")]
    loss = olib.run_wiring_tool("loss", conn["blocks"]["rf"]["gds"], "governance/rf_wiring.json")
    if not loss or not loss.get("ohm") or wire < 50.0:
        return False, met, ""
    met.update({"tank_wiring_diff_ff": int(round(wire)), "tank_wiring_mohm": int(round(1000 * loss["ohm"])), "ckp_ckn_coupling_ff": int(round(ck_x)),
                "ckp_wiring_eff_ff": int(round(ck[0] + 2.0 * ck_x)), "ckn_wiring_eff_ff": int(round(ck[1] + 2.0 * ck_x))})
    path = {b: Path(d["netlist"]) for b, d in conn["blocks"].items() if "netlist" in d}
    rw.BIAS_REF_SPICE, rw.TXIO_REF_SPICE, rw.DIV_REF_SPICE = path["bias"], path["txio"], path["div"]
    rw.TANK_WIRE_FF = wire
    rw.RF_RAIL_OHM = float(loss["ohm"])
    rw.RF_COILS = {k: rw._tank(*v) for k, v in rw.P0_COILS.items()}
    # Tail node: wiring to supply, held gate and substrate; what couples to p, n and the clock lines is counted there
    cs = tot("cs", "") - sum(caps.get(("cs", k), 0.0) for k in ("p", "n", "ckp", "ckn"))
    met["cs_wiring_ff"] = int(round(cs))
    lines = "".join(f"Cwire_{n} {n} 0 {c:.2f}f\n" for n, c in (("ckp", ck[0]), ("ckn", ck[1]), ("cs", cs))) + f"Cwire_ck ckp ckn {ck_x:.2f}f\n"
    rw.RF_POST_LINES, rw.RF_POST_ONLY = lines, False
    limits = json.loads(Path("governance/contract.json").read_text(encoding="utf-8"))["must"]
    _, m_io, _ = rw._eval_txio_sch([path["txio"]], limits["W_txio_sch"], pdk, 10**6)
    extra, m = coupling_checks(caps, conn, limits, float(m_io.get("worst_iso_db", 0)))
    met.update(m)
    if not all(extra.values()):
        return False, met, ""                                  # a tile that fails here needs no hour of oscillator runs
    must = limits["W_rf_sch"]
    checks, m, usage = rw._eval_rf_sch([path["rf"]], must, pdk, 10**6)
    met.update({f"post_{k}": v for k, v in m.items() if k.startswith(("top_", "bot_", "tuning_", "divider_", "startup_", "kvdd_", "gate_sens_", "pair_drift_", "held_tc_", "mod_unit_", "lock_units_"))})
    met["post_idd_ua"] = int(usage.get("idd_ua", 0))
    idd_ok, m = ledger.mode_currents(met["post_idd_ua"], int(m_io.get("meas_idd_ua", 0)), yaml.safe_load(Path("governance/budget.yaml").read_text(encoding="utf-8")))
    met.update(m)
    total = calc.supply_ua(met["post_idd_ua"], yaml.safe_load(Path("governance/budget.yaml").read_text(encoding="utf-8")))
    for k in ("SP-STARTUP", "SP-BAND", "SP-MODSTEP"):           # requirements of W_rf_sch: judged there
        evidence.TILE[k] = evidence.VALUES.pop(k, {})          # with the wiring of the tile: shown in the figures of I_top
    if total is not None:
        evidence.VALUES["SP-IDD"] = {"wireless": total}
    # The runs above use a written-out tail.  Simulating the whole bias cell instead gave the same numbers in all digits at five times the time, so compare the devices.
    ok_b, bias_text, _ = olib.validate_spice_subckt(path["bias"], conn["blocks"]["bias"]["cell"], rw.BIAS_PORTS, allow_local=True)
    met["tail_differences"] = rw._bias_tail_errors(bias_text) if ok_b else 999
    checks |= {k: "Pass" if good else "Fail" for k, good in extra.items()} | {"tail": "Pass" if met["tail_differences"] == 0 else "Fail"}
    need = ("tuning_range", "startup", "divider_drive", "kvdd", "sensitivity", "fine_mod_lines", "isolation", "hold_coupling", "tail")
    met.update({f"post_{k}_ok": int(checks.get(k) == "Pass") for k in need})
    netlist = "\n".join(path[b].read_text(encoding="utf-8", errors="replace") for b in ("rf", "bias", "div", "txio")) + lines + f"* tank wiring {wire:.2f} fF differential, {loss['ohm']:.4f} ohm\n"
    netlist += "\n".join(f"* C {a} {b} {v:.3f}f" for (a, b), v in sorted(caps.items()) if a < b and v >= 0.05) + "\n"
    ok = all(checks.get(k) == "Pass" for k in need) and met["post_idd_ua"] <= 6800 and idd_ok and evidence.within("SP-IDD")
    return ok, met, sha256(netlist.encode()).hexdigest()


def main() -> None:
    stage = os.environ.get("PRISM_STAGE", "")
    if stage == "QUALIFICATION":
        return evidence.qualification()
    integ = stage == "INTEGRATION"
    plan = json.loads(Path("governance/plan.json").read_text(encoding="utf-8"))
    gate = plan["integration_gate"] if integ else plan["atomic_gates"][os.environ.get("PRISM_WORK_ID", "W_top_lay")]
    checks = {c: "Fail" for c in gate["required_checks"]}
    metrics: dict[str, int] = {"dut_present": int(GDS.is_file() and LEF.is_file())}
    art: dict[str, str] = {}
    usage = {a: 0 for a in gate.get("budget_axes", [])}
    if metrics["dut_present"]:
        art["final_gds"] = sha256(GDS.read_bytes()).hexdigest()
        art["lef"] = sha256(LEF.read_bytes()).hexdigest()
        art["dut"] = sha256(art["final_gds"].encode() + art["lef"].encode()).hexdigest()
        pdk = olib.find_pdk_root()
        conn = json.loads(CONN.read_text(encoding="utf-8"))
        def guarded(name: str, run, default):
            """A tool that crashes or takes too long is a failed check with a reason on stderr, never a missing measurement."""
            try:
                return run()
            except Exception as e:  # noqa: BLE001
                metrics["tool_errors"] = metrics.get("tool_errors", 0) + 1
                print(f"run_top: {name}: {type(e).__name__}: {str(e)[:300]}", file=sys.stderr)
                return default

        f = olib.run_tile_tool("format", str(GDS), str(LEF), str(TILE))
        metrics["tile_format_errors"] = len(f.get("reasons", [1]))
        checks["tile_format"] = "Pass" if f.get("ok") else "Fail"
        b = olib.run_tile_tool("blocks", str(GDS), str(CONN), str(TILE))
        metrics["blocks_errors"] = len(b.get("reasons", [1]))
        checks["blocks_match"] = "Pass" if b.get("ok") else "Fail"
        for name, r in (("tile_format", f), ("blocks_match", b)):
            if r.get("reasons"):
                print(f"run_top: {name}: {r['reasons'][:10]}", file=sys.stderr)
        if pdk is not None:
            with tempfile.TemporaryDirectory(prefix="tile_") as td:
                wd = Path(td)
                ok, n = guarded("drc", lambda: olib.run_pdk_drc(GDS, pdk, 0), (False, -1))
                metrics["drc_violations"] = n if n >= 0 else 999999
                checks["drc"] = "Pass" if ok else "Fail"
                ref, why = guarded("reference netlist", lambda: reference_cdl(conn, pdk, wd), (None, ["error"]))
                metrics["connection_errors"] = len(why)
                if ref is not None and not why:
                    ok, ext = guarded("lvs", lambda: run_lvs(ref, pdk, wd, conn["top_cell"]), (False, ""))
                    checks["lvs"] = "Pass" if ok else "Fail"
                    art["reference_netlist"] = sha256(ref.encode()).hexdigest()
                    if ext:
                        art["extracted_netlist"] = ext
                if "pex_post_sim" in checks:
                    ok, m, sha = guarded("pex_post_sim", lambda: post_layout(conn, pdk, wd), (False, {}, ""))
                    checks["pex_post_sim"] = "Pass" if ok else "Fail"
                    metrics.update(m)
                    if sha:
                        art["pex_netlist"] = sha
        if "area_um2" in usage:
            # The blocks are charged by their own Works and the rest of the tile lies in the margins (budget.yaml).  Charged here: what the measured outline
            # exceeds the tile by; without a measurement the whole tile, which no allocation covers.
            out_um2, die_um2 = float(f.get("outline_um2") or 0.0), float(f.get("die_um2") or 0.0)
            metrics["tile_outline_um2"] = int(math.ceil(out_um2))
            area = calc.tile_area(f.get("outline_nm", [None, None])[0], f.get("outline_nm", [None, None])[1])
            if area is not None:
                evidence.VALUES["SP-AREA"] = {"tile": area}
            if not evidence.within("SP-AREA"):
                checks["tile_format"] = "Fail"
            usage["area_um2"] = int(math.ceil(max(0.0, out_um2 - die_um2))) if out_um2 > 0.0 and die_um2 > 0.0 else 131621
    evidence.enforce(os.environ.get("PRISM_NODE_ID", "I_top") if integ else os.environ.get("PRISM_WORK_ID", "W_top_lay"), checks)
    checks = {c: checks[c] for c in gate["required_checks"]}
    out = {"recipe": gate["recipe"], "corners": gate["corners"], "checks": checks, "metrics": {k: int(v) for k, v in metrics.items()}, "artifacts": art}
    if integ:
        node = os.environ.get("PRISM_NODE_ID", "I_top")
        out |= {"schema": "prism.integration-measurement/v1", "node": node}
        if metrics["dut_present"]:
            try:
                evidence.FILES |= {n: t.encode() for n, t in schematic.build(json.loads(CONN.read_text(encoding="utf-8"))).items()} | {"top.gds": GDS.read_bytes()}
            except (OSError, KeyError, AssertionError) as e:       # a missing netlist: the drawing is missing too, and with it the evidence
                print(f"run_top: schematic: {type(e).__name__}: {e}", file=sys.stderr)
    else:
        node = os.environ.get("PRISM_WORK_ID", "W_top_lay")
        out |= {"schema": "prism.work-measurement/v1", "work": node, "budget_usage": usage}
    evidence.emit(node, out)
    print(json.dumps(out, sort_keys=True))


if __name__ == "__main__":
    main()
