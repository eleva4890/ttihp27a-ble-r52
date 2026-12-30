"""The calculations that turn raw readings into the values of the design contract.

Every function is used twice: by the check itself and by its calibration (verify/evidence.py, stage QUALIFICATION), which feeds inputs whose
answer is known independently.  All results are integers in the unit and scale of the contract; None means that the reading is not usable."""
from __future__ import annotations

import math

BAND_KHZ = 2_480_000


def tile_area(w_nm: int, h_nm: int) -> int | None:
    """Area in 1/10000 um2: exact for sizes on the 5 nm grid (1 nm2 = 1e-6 um2)."""
    if type(w_nm) is not int or type(h_nm) is not int or w_nm <= 0 or h_nm <= 0:
        return None
    return -(-w_nm * h_nm // 100)


def critical_q(points: list) -> float | None:
    """The lowest tank Q from which every higher simulated value oscillates.  points: (Q, oscillates).  None if the highest one does not."""
    best = None
    for q, alive in sorted(points, key=lambda r: -r[0]):
        if not alive:
            break
        best = q
    return best


def startup_margin(q_coil: float, points: list) -> int | None:
    q = critical_q(points)
    return int(round(1000.0 * q_coil / q)) if q else None


def line_step_hz(f_none_hz: float, f_all_hz: float, lines: int = 22) -> int | None:
    """Mean frequency step of one modulation line: all lines high against all lines low."""
    if not (f_none_hz > 0.0 and f_all_hz > 0.0):
        return None
    return int(round((f_all_hz - f_none_hz) / lines))


def band_margin_khz(f_hz: float, top: bool) -> int | None:
    if not f_hz > 0.0:
        return None
    return int(round(((f_hz / 1e3) - BAND_KHZ) * (1 if top else -1)))


def drift_hz(drift_khz: float) -> int | None:
    return int(math.ceil(drift_khz * 1e3)) if math.isfinite(drift_khz) else None


def supply_ua(rf_ua: int, budget: dict) -> int | None:
    """Wireless peak: simulated oscillator plus the full allocations of the other blocks, all at the same time."""
    al = budget["allocations"]
    if rf_ua <= 0:
        return None
    return rf_ua + sum(int(al[w]["idd_ua"]) for w in ("W_div_sch", "W_bias_sch", "W_dig_rtl"))


def coupling_af(caps: dict, net: str, other: str) -> int | None:
    """Extracted capacitance between two nets, 1e-18 F, rounded up.  A net without any capacitance was not extracted: no reading, for either of the two."""
    if not all(any(n in pair and c > 0.0 for pair, c in caps.items()) for n in (net, other)):
        return None
    return int(math.ceil(1000.0 * caps.get((net, other), 0.0) - 1e-9))


STA_CLOCKS_NS = {"clk": 62.5, "fdiv8": 2.759}
STA_UNCERTAINTY_NS = {"setup": 0.25, "hold": 0.15}
STA_CORNERS = {"fast": "nom_fast_1p32V_m40C", "typ": "nom_typ_1p20V_25C", "slow": "nom_slow_1p08V_125C"}


def sta_slack_ps(ev: dict) -> dict[str, int] | None:
    """Slack per corner and analysis.  None if the analysis used other clocks or margins, or if a corner is missing."""
    try:
        if ev["clocks_ns"] != STA_CLOCKS_NS or ev["uncertainty_ns"] != STA_UNCERTAINTY_NS or set(ev["corners"]) != set(STA_CORNERS.values()):
            return None
        out = {}
        for short, name in STA_CORNERS.items():
            for kind in ("setup", "hold"):
                n = ev["corners"][name][f"{kind}_violations"]
                if type(n) is not int or n != 0:
                    return None
                out[f"{kind}_{short}"] = int(math.floor(1000.0 * float(ev["corners"][name][f"{kind}_slack_ns"])))
        return out
    except (KeyError, TypeError, ValueError):
        return None
