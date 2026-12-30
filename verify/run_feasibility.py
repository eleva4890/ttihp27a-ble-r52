"""Pre-HG1 feasibility oracle (prism.feasibility-study/v1): area, current and divider evidence.

The sweeps of divider and oscillator take minutes on 12 cores, so their recorded results are read from verify/evidence/
(inside the frozen snapshot) and are labelled as recorded, not re-simulated.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger  # noqa: E402
import pdk_config  # noqa: E402

OPTION_B = Path("verify/evidence/option_b.json")
DIVIDER = Path("verify/evidence/divider_wn4.json")
WAVE_SUMMARY = (
    "Wave 1: rf_sch, bias_sch, div_sch, txio_sch, dig_rtl, coil_lay; "
    "Wave 2: rf_lay, bias_lay, div_lay, txio_lay, dig_lay -> budget & top"
)

# The cases that have to be in the recorded results: number and digest of the sorted list.  A shortened, repeated or exchanged list is no evidence.
REQUIRED_CASES = {'tuning': (50, 'c55bf4669297b38f'), 'startup': (3, '79d3324575a26b07'), 'hold': (21, 'bb45bef82a67b95e'), 'divider': (30, 'ecff3b90f307c7a2')}
DIVIDER_KEYS = ('corner', 'res', 'temp', 'vdd', 'fin', 'iref_uA')
SETTLE_US_MAX = 80.0
# The recorded results themselves: an edited margin, start-up value or drift is no evidence either
RECORDED = {OPTION_B: "e1db4a95fd95cc326f1f9571d26b0e35c23f7be2904ec7015ad9d7846b45d3ce", DIVIDER: "fd31153d9d3e4fd8d727e5a15f4de8841b72b089e6e58c0e84c6d8d27b11f7aa"}


def complete(kind: str, cases: list) -> bool:
    return (len(cases), sha256(json.dumps(sorted(json.dumps(c) for c in cases)).encode()).hexdigest()[:16]) == REQUIRED_CASES[kind]


def bound(bid, parameter, limit, value, unit, cond, direction="max"):
    left = limit - value if direction == "max" else value - limit
    return {"id": bid, "block": "Top", "parameter": parameter, "direction": direction,
            "hard_limit_scaled": limit, "predicted_worst_scaled": value, "scale": 1,
            "hard_limit_text": str(limit), "predicted_worst_text": str(value), "unit": unit,
            "worst_condition": cond, "margin_ppm": left * 1_000_000 // limit,
            "margin_text": f"{left:+d} {unit}", "passed": left >= 0}


def axis(cap, used, unit):
    return {"total_cap": cap, "estimated_used": used, "reserve_amount": cap - used,
            "reserve_permille": (cap - used) * 1000 // cap, "unit": unit}


def main():
    cap, idd_cap = ledger.TILE_UM2, ledger.SPEC_IDD_UA
    area = {k: ledger.totals(ledger.area_rows(**v)) for k, v in ledger.VARIANTS.items()}
    idds = {k: ledger.totals(ledger.idd_rows(**v))[1] for k, v in ledger.VARIANTS.items()}
    raw_div = DIVIDER.read_bytes()
    div = json.loads(raw_div)
    n_ok = sum(r["ok"] is True for r in div)
    div_ok = n_ok == len(div) and complete("divider", [[r[k] for k in DIVIDER_KEYS] for r in div])
    raw_b = OPTION_B.read_bytes()
    ev = json.loads(raw_b)
    startup = min(int(r["margin"] * 1000) for r in ev["startup"])        # a case without a code raises: no silent pass
    tuned = sum(r["osc"] and r["margin_MHz"] >= 0 for r in ev["tuning"])
    drift_max_hz = 1000 * int(json.loads(Path("governance/contract.json").read_text(encoding="utf-8"))["must"]["W_bias_sch"]["packet_drift_khz_max"])
    held = sum(r["settled"] is True and 0 <= r["worst_of_all_cases"]["drift_hz"] <= drift_max_hz and 0 < r["worst_of_all_cases"]["settle_us"] <= SETTLE_US_MAX
               for r in ev["hold"])
    tuned_ok = tuned == len(ev["tuning"]) and complete("tuning", [r["case"] for r in ev["tuning"]])
    held_ok = held == len(ev["hold"]) and complete("hold", [r["case"] for r in ev["hold"]])
    started_ok = startup >= 1300 and complete("startup", [r["case"] for r in ev["startup"]])
    part = lambda k: sha256(json.dumps(ev[k], sort_keys=True).encode()).hexdigest()   # noqa: E731 - each probe has the digest of its own results
    sha_b = sha256(raw_b).hexdigest()
    sims_ok = started_ok and tuned_ok and held_ok
    fits = [k for k, (_, e) in area.items() if e <= cap and idds[k] <= idd_cap]
    recorded = all(sha256(p.read_bytes()).hexdigest() == h for p, h in RECORDED.items())
    feasible = bool(fits) and div_ok and sims_ok and recorded
    sel = fits[0] if feasible else ""       # VARIANTS is in order of preference (docs/option_comparison.md)
    # Without a feasible option, report the most compact one: the tile fails even for that.
    shown = sel or min(area, key=lambda k: area[k][1])
    low, exp = area[shown]
    idd = idds[shown]
    raw = json.dumps({"area": area, "rows": ledger.area_rows(), "idd": idds,
                      "divider": sha256(raw_div).hexdigest(), "option_b": sha_b}, sort_keys=True).encode()
    report = {
        "schema": "prism.feasibility-study/v1", "recipe": "ttihp27a-ble-feasibility/v1",
        "verdict": "FEASIBLE_WITH_CONSTRAINTS" if feasible else "INFEASIBLE", "selected_option_id": sel,
        "options_evaluated": [
            {"option_id": k, "title": ", ".join(f"{a}={b}" for a, b in v.items()),
             "status": "SELECTED" if k == sel else "RULED_OUT",
             "dag_wave_summary": WAVE_SUMMARY,
             "key_metrics": f"area low {area[k][0]}, expected {area[k][1]}, tile {cap} um2",
             "verdict_reason": f"Expected area is {area[k][1] * 100 // cap} % of the tile; peak current {idds[k]} of {idd_cap} uA."}
            for k, v in ledger.VARIANTS.items()],
        "analytical_bounds": [
            bound("FB-AREA-LOW", f"Area, most favourable, {shown}", cap, low, "um2", "ideal packing, no routing"),
            bound("FB-AREA", f"Area, expected, {shown}", cap, exp, "um2", "P0 overhead factors"),
            bound("FB-IDD", "Transmit peak supply current", idd_cap, idd, "uA", "spec rev 2.0 section 4.3"),
            bound("FB-STARTUP", "Start-up margin x1000, option B", 1300, startup, "x0.001", "SS 1.08 V, -40, 0 and 85 C, lowest L*Q coil", "min"),
        ],
        "pdk_probes": [{"probe_id": "PROBE_DIVIDE_BY_8", "tool": f"ngspice-{pdk_config.tool_version('ngspice')} schematic, recorded result",
                        "corners": sorted({r["corner"] for r in div}), "passed": div_ok,
                        "summary": f"{n_ok}/{len(div)} PVT points divide by 8 at 2.2, 2.48 and 2.9 GHz, at 45 and 60 uA reference current",
                        "raw_sha256": sha256(raw_div).hexdigest()},
                       {"probe_id": "PROBE_TUNING_B", "tool": f"ngspice-{pdk_config.tool_version('ngspice')} schematic with the limits of the wiring, recorded result", "corners": ["tt", "ss", "ff", "sf", "fs"],
                        "passed": tuned_ok, "summary": f"{tuned}/{len(ev['tuning'])} edge points cover 2480 MHz with the wiring at the contract limits, all loads and the devices fitted to silicon",
                        "raw_sha256": part("tuning")},
                       {"probe_id": "PROBE_HOLD_B", "tool": f"ngspice-{pdk_config.tool_version('ngspice')} schematic, recorded result", "corners": ["tt", "ss", "ff", "sf", "fs"],
                        "passed": held_ok, "summary": f"{held}/{len(ev['hold'])} points settle within 80 us and keep the drift limit (W_bias_sch)",
                        "raw_sha256": part("hold")}],
        "budget_envelope": {"area_um2": axis(cap, exp, "um2"), "idd_ua": axis(idd_cap, idd, "uA")},
        "bottlenecks": ["Coil keep-out and digital macro alone take 76 % of the largest analog tile.",
                        "Tuning range: 20 MHz left at the top edge (FF, 0 C, 1.32 V, largest coil) and 10 MHz at the bottom edge (SS, 0 C, 1.32 V, smallest coil).  The devices are fitted to IHP's silicon data of SG13G2, taken to hold for SG13CMOS5L."],
        "raw_sha256": sha256(raw).hexdigest(),
    }
    if not feasible:
        report["counterexample"] = {
            "violated_spec_id": "FB-AREA" if exp > cap else "FB-IDD" if idd > idd_cap else "PROBE_DIVIDE_BY_8" if not div_ok else "FB-STARTUP",
            "summary": f"No evaluated option meets every limit; {shown} is the most compact one.",
            "measured_vs_limit": f"area low {low} / expected {exp} vs {cap} um2; idd {idd} vs {idd_cap} uA",
            "recommended_relaxations": [
                "Move digital functions to the RP2040 to shrink the macro.",
                "Shrink the coil or its keep-out, then repeat EM, link and start-up analysis.",
                "Lower the tail current or restate the 10 mA peak-current limit."]}
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
