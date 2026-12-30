"""Evidence of the single requirements of the design contract (governance/plan.json, design_contract).

emit()          writes one raw file per requirement and prism_review.json into PRISM_ARTIFACTS_DIR and enters their digests in the measurement.
qualification() answers PRISM's calibration inputs (stage QUALIFICATION) with the same functions that the checks use (verify/calc.py)."""
from __future__ import annotations

from hashlib import sha256
import json
import math
import os
from pathlib import Path

import calc

VALUES: dict[str, dict[str, int]] = {}          # requirement -> condition -> value, filled by the checks while they run
FILES: dict[str, bytes] = {}                    # further artifacts of the node (final layout, schematics)
TILE: dict[str, dict[str, int]] = {}            # the same requirements of W_rf_sch, measured again with the wiring of the finished tile (figures of I_top)
# Figure of the sign-off plot plan -> requirement, condition name for (trace, x), digits after the point of the plotted value (value / 10**digits)
FIGURES = {"P-DRIFT": ("SP-DRIFT", "{trace}_{x}", 3), "P-STEP": ("SP-MODSTEP", "{trace}_{x}", 3),
           "P-START": ("SP-STARTUP", "{trace}_{x}", 3), "P-BAND": ("SP-BAND", "{trace}_{x}", 3)}
X_NAME = {"P-START": {-40: "m40", 0: "0", 85: "85"}, "P-BAND": {0: "cold", 85: "hot"}}


def canon(x) -> bytes:
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(x) -> str:
    return sha256(canon(x)).hexdigest()


def _margin(rule: dict, v: int) -> int:
    if rule["direction"] == "range":
        return min(v - rule.get("min_scaled", rule["limit_scaled"]), rule["max_scaled"] - v)
    return (v - rule["limit_scaled"]) * (1 if rule["direction"] == "min" else -1)


def within(rid: str) -> bool:
    """All conditions of the requirement measured and inside its limits.  A requirement that the plan does not contain, or a plan that cannot be read, is a failure."""
    rule = _rules().get(rid)
    if rule is None:
        return False
    got = VALUES.get(rid, {})
    return set(got) == set(rule["conditions"]) and all(type(v) is int and _margin(rule, v) >= 0 for v in got.values())


def enforce(node: str, checks: dict[str, str]) -> None:
    """Every requirement of the design contract at this node decides its check too, so that contract.json and the design contract cannot drift apart unnoticed."""
    for rid, rule in _rules().items():
        if rule["node"] == node and not within(rid):
            checks[rule["check"]] = "Fail"


def _rules() -> dict:
    try:
        return json.loads(Path("governance/plan.json").read_text(encoding="utf-8")).get("design_contract", {}).get("requirements", {})
    except (OSError, ValueError):
        return {}


def _closure(item: dict) -> tuple[str, bytes]:
    """An obligation is closed by a recorded result that answers its criterion.  No record: open, which blocks the tape-out, not the design work."""
    p = Path("verify/evidence") / item["evidence"]
    raw = p.read_bytes() if p.is_file() else b'{"status":"open"}'
    try:
        ok = CLOSE[item["id"]](json.loads(raw))
    except (KeyError, TypeError, ValueError, OSError):
        ok = False
    return ("Pass" if ok else "Fail"), raw


def _fringe_closed(d: dict) -> bool:
    """The gate capacitance that the oscillator checks use agrees with silicon: every measured value within 15 % of the range between the two model limits."""
    import run_work as rw
    want = {(dev, v) for dev in ("nmos", "pmos") for v in (0, 300, 600, 900, 1200)}
    near = all(0.85 * r["small_af_um"] <= r["measured_af_um"] <= 1.15 * r["large_af_um"] and 0 < r["small_af_um"] <= r["large_af_um"] for r in d["rows"])
    return d["schema"] == "ttihp27a-ble/gate-fringe/v2" and d["status"] == "confirmed" and d["source"] == "silicon_measurement" and len(d["reference"].strip()) >= 20 \
        and d["nmos_overlap"] == rw.PAIR_NMOS_OVERLAP and len(d["rows"]) == len(want) and {(r["device"], r["vg_mv"]) for r in d["rows"]} == want and near


def _coil_closed(d: dict) -> bool:
    """A second field solution with a finer mesh of exactly the frozen coil: L within 2 %, Q within 10 %."""
    coil = sha256(Path("verify/coil_em.gds").read_bytes()).hexdigest()
    a, b = d["reference"], d["finer"]
    return d["schema"] == "ttihp27a-ble/coil-mesh/v1" and d["coil_sha256"] == coil and b["cell_nm"] <= 0.75 * a["cell_nm"] \
        and abs(b["l_ph"] / a["l_ph"] - 1.0) <= 0.02 and abs(b["q_milli"] / a["q_milli"] - 1.0) <= 0.10


CLOSE = {"OB-GATE-FRINGE": _fringe_closed, "OB-COIL-MESH": _coil_closed}


def emit(node: str, out: dict) -> None:
    folder = os.environ.get("PRISM_ARTIFACTS_DIR")
    plan = json.loads(Path("governance/plan.json").read_text(encoding="utf-8"))
    contract = plan.get("design_contract")
    if not folder or not contract or "PRISM_FROZEN_COMMIT" not in os.environ:
        return
    plan_sha, tree_sha = os.environ["PRISM_EFFECTIVE_PLAN_SHA256"], os.environ["PRISM_ORACLE_TREE_SHA256"]
    # the metrics of the requirements are published even when the evidence is incomplete, but never invented

    def put(name: str, raw: bytes) -> str:
        (Path(folder) / name).write_bytes(raw)
        out["artifacts"][name] = sha256(raw).hexdigest()
        return out["artifacts"][name]

    rows: dict[str, dict] = {}
    for rid, rule in contract["requirements"].items():
        if rule["node"] != node:
            continue
        got, key = VALUES.get(rid, {}), digest(rule)
        full = set(got) == set(rule["conditions"]) and all(type(v) is int for v in got.values())
        raw = canon({"schema": "prism.condition-values/v1", "contract_sha256": key, "values": got if full else {}})
        sha = put(rule["evidence"], raw)
        rows[rid] = {cid: {"point": point, "valid": full, "value": got.get(cid, 0), "contract_sha256": key,
                           "idealizations": rule["idealizations"], "file": rule["evidence"], "sha256": sha} for cid, point in rule["conditions"].items()}
        if full:
            worst = min(got, key=lambda c: (_margin(rule, got[c]), c))
            out["metrics"][rule["metric"]] = got[worst]
    closures = []
    for o in contract.get("obligations", []):
        if o["node"] != node:
            continue
        item = {**o, "obligation_id": "contract:" + o["id"]}
        result, raw = _closure(o)
        sha = put(o["evidence"], raw)
        out["checks"]["closure:" + digest(item)] = result
        closures.append({"obligation_id": item["obligation_id"], "obligation_sha256": digest(item), "check": o["check"], "plan_sha256": plan_sha,
                         "oracle_tree_sha256": tree_sha, "evidence": o["evidence"], "sha256": sha, "result": result})
    for name, raw in FILES.items():
        put(name, raw)
    figures = _figures(plan, node)
    if rows or closures or FILES or figures:
        put("prism_review.json", canon({"schema": "prism.review-measurements/v1", "node": node, "frozen_commit": os.environ["PRISM_FROZEN_COMMIT"],
                                         "candidate_commit": os.environ["PRISM_CANDIDATE_COMMIT"], "plan_sha256": plan_sha, "oracle_tree_sha256": tree_sha,
                                         "requirements": rows, "closures": closures} | ({"plots": figures} if figures else {})))


def _figures(plan: dict, node: str) -> dict[str, dict]:
    """Samples of the required figures: the measured values of the requirements, nothing computed anew.  A missing value leaves the figure out, and PRISM reports it."""
    out = {}
    for spec in plan.get("signoff_plot_plan", {}).get("plots", []):
        if spec["node"] != node or spec["id"] not in FIGURES:
            continue
        rid, name, digits = FIGURES[spec["id"]]
        got = (TILE if node == "I_top" else VALUES).get(rid, {})
        traces = {tr: [[x, got.get(name.format(trace=tr, x=X_NAME.get(spec["id"], {}).get(x, x)))] for x in spec["x_points"]] for tr in spec["conditions"]}
        if all(type(y) is int for pts in traces.values() for _, y in pts):
            dec = lambda y: f"{'-' if y < 0 else ''}{abs(y) // 10**digits}.{abs(y) % 10**digits:0{digits}d}"   # noqa: E731
            out[spec["id"]] = {"spec_sha256": digest(spec), "traces": {tr: [[x, dec(y)] for x, y in pts] for tr, pts in traces.items()}}
    return out


def _tone(f_hz: float, amp_v: float, t_end: float, dt: float, vdd_a: float = 5e-3) -> list[list[float]]:
    """Columns as in the oscillator testbench: time, v(p), v(n), i(VDD), divider output."""
    n = int(round(t_end / dt))
    w = 2.0 * math.pi * f_hz
    return [[k * dt, 0.6 + 0.5 * amp_v * math.sin(w * k * dt), 0.6 - 0.5 * amp_v * math.sin(w * k * dt), -vdd_a, 0.0] for k in range(n + 1)]


def _observe(q: dict) -> dict[str, int] | None:
    """One calibration input -> observed values.  None: the reading is refused."""
    kind = q["kind"]
    if kind == "area":
        v = calc.tile_area(q.get("w_nm"), q.get("h_nm"))
        return None if v is None else {"area": v}
    if kind == "startup":
        v = calc.startup_margin(q["q_coil"], q["points"])
        return None if v is None else {"margin": v}
    if kind == "tones":                                        # known sine waves through the frequency measurement of the oscillator checks
        import oracles_lib as olib
        f = []
        for t in q["tones"]:
            r = olib.measure_dco_waveform(_tone(t["f_hz"], t["amp_mv"] / 1e3, t["t_end_ns"] / 1e9, t["dt_ps"] / 1e12), t["t_end_ns"] / 1e9)
            if r is None or not r["osc"]:
                return None
            f.append(float(r["f"]))
        if q["use"] == "step":
            return {"step_hz": 100 * int(round(calc.line_step_hz(f[0], f[1]) / 100.0))}
        return {"margin_khz": calc.band_margin_khz(f[0], q["top"])}
    if kind == "drift":
        import oracles_lib as olib
        r = olib.run_drift_tool(q["cases"])
        v = None if r is None or len(r) != len(q["cases"]) else calc.drift_hz(max(x["drift_khz"] for x in r))
        return None if v is None else {"drift_100hz": int(round(v / 100.0))}
    if kind == "supply":
        v = calc.supply_ua(q["rf_ua"], q["budget"])
        return None if v is None else {"supply_ua": v}
    if kind == "coupling":
        v = calc.coupling_af({(a, b): c for a, b, c in q["caps"]}, q["net"], q["other"])
        return None if v is None else {"coupling_af": v}
    if kind == "sta":
        v = calc.sta_slack_ps(q["analysis"])
        return None if v is None else v
    if kind == "probe":
        return PROBES[q["probe"]](q)
    raise ValueError(kind)


def _probe_functional(q: dict) -> dict[str, int]:
    """The behavioural packet: reference modulation codes -> frequency -> bits -> CRC, and the same stream with one wrong bit."""
    import packet
    codes = [int(x) for x in Path("verify/tb/ch39_codes.txt").read_text(encoding="utf-8").split() for _ in range(4)]
    bad = list(codes)
    a = q["wrong_bit"] * packet.SPB
    bad[a:a + packet.SPB] = [-c for c in bad[a:a + packet.SPB]]
    return {"decoded": int(packet.decode(codes, 250.0 / 7.0, 39)[0]), "wrong_bit_decoded": int(packet.decode(bad, 250.0 / 7.0, 39)[0])}


def _probe_environment(q: dict) -> dict[str, int]:
    """The PDK is the declared one and its device model answers: drain current of a 10/0.13 um transistor within a wide known window."""
    import oracles_lib as olib
    import pdk_config
    pdk = olib.find_pdk_root()
    deck = (f"* probe\n{pdk_config.spice_lib_header('tt')}.temp 27\nVD d 0 1.2\nVG g 0 1.2\nXM d g 0 0 sg13_lv_nmos w=10u l=0.13u ng=1 m=1\n"
            ".control\nop\nprint i(VD)\nquit\n.endc\n.end\n")
    import re
    m = re.search(r"i\(vd\)\s*=\s*(\S+)", olib.run_ngspice_stdout(pdk, deck, timeout=60) or "", re.I) if pdk else None
    ma = -1000.0 * float(m[1]) if m else 0.0
    return {"pdk": int(pdk is not None), "current_in_window": int(q["min_ma"] <= ma <= q["max_ma"])}


def _probe_feasibility(q: dict) -> dict[str, int]:
    """Tank equation by hand: L of the coil (1.8465 nH) with the capacitance that the band needs."""
    c_ff = 1e15 / ((2.0 * math.pi * 2.48e9) ** 2 * q["l_ph"] * 1e-12)
    return {"tank_ff": int(round(c_ff))}


PROBES = {"functional": _probe_functional, "environment": _probe_environment, "feasibility": _probe_feasibility}


def qualification() -> None:
    q = json.loads(Path(os.environ["PRISM_CONTROL_INPUT"]).read_text(encoding="utf-8"))
    try:
        got = _observe(q)
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        got = None
    print(json.dumps({"valid": got is not None, "observations": got if got is not None else {"refused": 1}}, sort_keys=True))
