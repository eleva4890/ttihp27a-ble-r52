"""Shared measurement helpers for verify/run_work.py (pure stdlib, zero hardcoded PDK paths/layers).

All checks measure real DUT files (.spice, .v, .gds) using real EDA executables
(klayout, ngspice, magic, yosys, iverilog, vvp) configured through `verify/pdk_config.py`.
No check ever trusts self-reported metadata or distinguishes a control fixture from a candidate design.
"""
from __future__ import annotations

from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

import pdk_config


ALLOW_IDEAL_RESISTORS = False  # Finding I2-05: only PDK resistor subckts allowed for LVS parity

# Maximum allowed ideal wiring-estimate capacitor per C... element AND summed per node inside a SPICE .subckt (8 fF).
# Source: studies/p0_inputs/sim/dco.py line 105 & studies/prescaler/prescaler.py line 52 (CL1/CL2 = 8 fF max;
# converter/FF internal cw = 5 fF in studies/prescaler/prescaler.py lines 63-87, 136).
MAX_IDEAL_WIRE_CAP_F = 8e-15

# Maximum relative MOM capacitor area error allowed per net pair after a matching PDK LVS (1 % = 10,000 ppm).
# Note: PDK cap_cmomf / cap_cmomi carry is_primary=false on w/l and drop m in custom_reader.lvs
# (PDK libs.tech/klayout/tech/lvs/testing/testcases/manual_tests/cap_cmomf_checks/chain_wrong_wl.cdl &
# chain_wrong_m.cdl; custom_devices.lvs line 150 defines 1 % tolerance only on diode area A).
# No MOM-specific PDK or P0 tolerance source exists -> marked under Left in handoff.md for owner confirmation.
MOM_AREA_REL_TOL = 0.01

# MOM finger-metal coverage thresholds inside each MOM recognition marker (Finding I3-02).
# Source geometry: PDK MOM PCell generator (`pdk_config.py` `MOM_FINGER_METALS`, bottom-metal mw/pitch =
# 0.16/0.34 = 0.4706, upper-metal mw/pitch = 0.20/0.41 = 0.4878; across the full 2..100 um PCell range
# each active layer covers 0.440..0.612 of the marker area with min_layer/max_layer >= 0.758, and >= 0.865
# on all chip schematic MOM sizes).
# Exact guard cutoffs (0.30 absolute share, 0.70 min/max layer similarity) have no separate PDK DRC/LVS rule
# -> noted under Left in handoff.md for owner confirmation.
MOM_MIN_LAYER_SHARE = 0.30
MOM_MIN_LAYER_SHARE_RATIO = 0.70

_SPICE_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_SPICE_NODE_RE = re.compile(r"^[A-Za-z0-9_]+$")
_SPICE_PLAIN_NUM_RE = re.compile(
    r"^(\d+(?:\.\d+)?|\.\d+)(?:([eE][+-]?\d+))?(meg|[tgkmunpfa])?$",
    re.IGNORECASE,
)
_SPICE_SUFFIX_SCALE: dict[str, float] = {
    "": 1.0,
    "t": 1e12,
    "g": 1e9,
    "meg": 1e6,
    "k": 1e3,
    "m": 1e-3,
    "u": 1e-6,
    "n": 1e-9,
    "p": 1e-12,
    "f": 1e-15,
    "a": 1e-18,
}

# Verilog of a candidate: plain synthesizable logic only.  Everything that lets a file behave differently in simulation and in synthesis, reach into the
# testbench or write to the output is refused (finding of the review of 2026-12-27: a crafted comment hid an `initial` block that printed the PASS text).
VERILOG_TOKEN_RE = re.compile(r'"(?:\\.|[^"\\\n])*"|//[^\n]*|/\*.*?\*/|\\[^\s]+', re.DOTALL)
FORBIDDEN_VERILOG_RE = re.compile(
    r"\b(initial|force|release|deassign|defparam|wait|fork|join|disable|event|forever|specify|primitive|table|config|library|real|realtime|time)\b"
    r"|\(\*(?!\s*\))"                                         # attributes: (* full_case *) and the like; @(*) stays allowed
    r"|#(?!\s*\(\s*(?:\.|parameter\b))"                       # delays; only parameter lists may follow a #
)
# a dot that does not open a named port connection is a hierarchical name, for example of a testbench variable
HIERARCHICAL_VERILOG_RE = re.compile(r"[^\s(,]\s*\.")
VERILOG_PRAGMA_RE = re.compile(r"translate_o(?:n|ff)|full_case|parallel_case|synopsys|\bpragma\b", re.IGNORECASE)
VERILOG_SYSTEM_ALLOWED = {"$signed", "$unsigned"}
VERILOG_DIRECTIVES_ALLOWED = {"`default_nettype", "`include"}

VERILOG_INCLUDE_RE = re.compile(r'`include\s+"([^"]+)"')


def strip_verilog_comments(raw: str) -> str | None:
    """Code without comments, read once from left to right as a compiler does (strings and escaped names first come, first served); None if a comment stays open.

    Escaped names become a plain word, so nothing inside them is taken for code."""
    def rep(m: re.Match) -> str:
        s = m[0]
        return s if s[0] == '"' else " escaped_name " if s[0] == "\\" else " "

    out = VERILOG_TOKEN_RE.sub(rep, raw)
    return None if "/*" in out or "*/" in out else out


def find_pdk_root() -> Path | None:
    pdk_config.load_toolchain()
    return pdk_config.resolve_pdk_root()


def _parse_plain_spice_number(token: str) -> float | None:
    """Parse an unsigned plain number with optional scientific exponent and SPICE suffix (no expressions/signs)."""
    m = _SPICE_PLAIN_NUM_RE.match(token)
    if not m:
        return None
    mant = m.group(1)
    exp = m.group(2) or ""
    suf = (m.group(3) or "").lower()
    try:
        val = float(mant + exp) * _SPICE_SUFFIX_SCALE[suf]
    except (ValueError, KeyError, OverflowError):
        return None
    return val if math.isfinite(val) else None


def _valid_subckt_node(tok: str) -> bool:
    """ngspice connects `0` and `gnd` to its ground wherever they appear, LVS takes them as ordinary nets"""
    return bool(_SPICE_NODE_RE.match(tok)) and not re.fullmatch(r"0+|gnd\w*", tok, flags=re.IGNORECASE)


def validate_spice_subckt(
    spice_path: Path,
    expected_subckt: str,
    expected_ports: list[str],
    *,
    require_pdk_devices: bool = True,
    allowed_stdcells: tuple[str, ...] = (),
    allow_local: bool = False,
) -> tuple[bool, str, str]:
    """Allow-list SPICE DUT validator: permits only .subckt/.ends blocks and safe PDK/wiring instances.

    Returns the netlist in one normal form that every later step (simulation, LVS, text functions) uses: lower case, no comments, continuation
    lines joined.  One flat subcircuit; with `allow_local` (bias cell) also helpers that the top itself calls, one level deep and without parameters."""
    try:
        raw = spice_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False, "", "unreadable_spice"
    if not raw.strip():
        return False, "", "empty_spice"
    if "\x00" in raw:
        return False, "", "nul_byte_in_spice"

    # Drop full-line `*` comments and trailing `;` / `$` comments per physical line, then join `+` continuations.
    joined_lines: list[str] = []
    for phys_ln in raw.splitlines():
        lstripped = phys_ln.lstrip()
        if not lstripped or lstripped.startswith("*"):
            continue
        decommented = re.sub(r"[;$].*$", "", lstripped).strip().lower()
        if not decommented:
            continue
        if decommented.startswith("+"):
            if not joined_lines:
                return False, "", "orphan_continuation"
            rest = decommented[1:].strip()
            if rest:
                joined_lines[-1] += " " + rest
        else:
            joined_lines.append(decommented)

    if not joined_lines:
        return False, "", "empty_spice"

    stdcell_pins: dict[str, int] = {}
    for sc in allowed_stdcells:
        sc_low = sc.lower()
        if sc_low not in pdk_config.STDCELL_SPICE_PINS:
            return False, "", f"unknown_allowed_stdcell:{sc}"
        stdcell_pins[sc_low] = pdk_config.STDCELL_SPICE_PINS[sc_low]

    # Pass 1: Verify strict .subckt / .ends block structure; reject anything outside blocks or any other dot command.
    local_subckts: dict[str, list[str]] = {}
    body_lines: list[tuple[str, str]] = []
    current_subckt: str | None = None

    for ln in joined_lines:
        toks = ln.split()
        t0_low = toks[0].lower()
        if current_subckt is None:
            if t0_low != ".subckt":
                return False, "", f"statement_outside_subckt:{toks[0]}"
            if len(toks) < 3:
                return False, "", "malformed_subckt_header"
            sub_name = toks[1]
            sub_low = sub_name.lower()
            if not _SPICE_IDENT_RE.match(sub_name):
                return False, "", f"invalid_subckt_name:{sub_name}"
            if pdk_config.is_pdk_device_or_cell_name(sub_name) or sub_low in stdcell_pins:
                return False, "", f"subckt_reuses_pdk_name:{sub_name}"
            if sub_low in local_subckts:
                return False, "", f"duplicate_subckt:{sub_name}"
            ports: list[str] = []
            for p in toks[2:]:
                if not _SPICE_IDENT_RE.match(p) or not _valid_subckt_node(p) or p.lower() in ports:
                    return False, "", f"invalid_subckt_port:{p}"
                ports.append(p.lower())
            local_subckts[sub_low] = ports
            current_subckt = sub_low
        else:
            if toks[0].startswith("."):
                if t0_low == ".ends":
                    if len(toks) > 2:
                        return False, "", "malformed_ends"
                    if len(toks) == 2 and toks[1].lower() != current_subckt:
                        return False, "", f"mismatched_ends:{toks[1]}"
                    current_subckt = None
                else:
                    return False, "", f"forbidden_dot_command:{t0_low}"
            else:
                body_lines.append((current_subckt, ln))

    if current_subckt is not None:
        return False, "", f"unclosed_subckt:{current_subckt}"

    exp_low = expected_subckt.lower()
    if exp_low not in local_subckts:
        return False, "", "missing_expected_subckt"
    if local_subckts[exp_low] != [p.lower() for p in expected_ports]:
        return False, "", "subckt_port_mismatch"
    if not allow_local and len(local_subckts) > 1:
        return False, "", "local_subckt_not_allowed"

    # Pass 2: Allow-list instance lines inside .subckt blocks (`X...`, wiring `C...` <= 8 fF/node to vss, gated `R...`).
    seen_insts: dict[str, set[str]] = {k: set() for k in local_subckts}
    direct_pdk: dict[str, bool] = {k: False for k in local_subckts}
    call_edges: dict[str, set[str]] = {k: set() for k in local_subckts}
    direct_node_cap: dict[str, dict[str, float]] = {k: {} for k in local_subckts}
    local_x_calls: dict[str, list[tuple[str, str, list[str], float]]] = {k: [] for k in local_subckts}

    for sub_low, ln in body_lines:
        toks = ln.split()
        inst = toks[0]
        inst_low = inst.lower()
        if not re.match(r"^[A-Za-z][A-Za-z0-9_]*$", inst):
            return False, "", f"invalid_instance_name:{inst}"
        if inst_low in seen_insts[sub_low]:
            return False, "", f"duplicate_instance:{inst}"
        seen_insts[sub_low].add(inst_low)

        lead = inst[0].upper()
        if lead == "X":
            eq_idx = next((i for i in range(1, len(toks)) if "=" in toks[i]), len(toks))
            pos_toks = toks[:eq_idx]
            param_toks = toks[eq_idx:]
            if any("=" not in pt for pt in param_toks):
                return False, "", f"positional_after_param:{inst}"
            if len(pos_toks) < 3:
                return False, "", f"malformed_x_instance:{inst}"
            nodes = pos_toks[1:-1]
            target_raw = pos_toks[-1]
            target_low = target_raw.lower()
            if not all(_valid_subckt_node(n) for n in nodes):
                return False, "", f"invalid_x_node:{inst}"

            if target_low in pdk_config.PDK_SPICE_DEVICES:
                exp_pins, pos_params, nonneg_params = pdk_config.PDK_SPICE_DEVICES[target_low]
                direct_pdk[sub_low] = True
            elif target_low in stdcell_pins:
                exp_pins = stdcell_pins[target_low]
                pos_params, nonneg_params = frozenset(), frozenset()
                direct_pdk[sub_low] = True
            elif target_low in local_subckts:
                exp_pins = len(local_subckts[target_low])
                pos_params, nonneg_params = frozenset(), frozenset()
                if sub_low != exp_low:
                    return False, "", f"nested_subckt_call:{inst}"
                call_edges[sub_low].add(target_low)
            else:
                return False, "", f"disallowed_x_target:{target_raw}"

            if len(nodes) != exp_pins:
                return False, "", f"pin_count_mismatch:{inst}:{target_raw}"

            seen_params: set[str] = set()
            pvals: dict[str, float] = {}
            for pt in param_toks:
                if pt.count("=") != 1:
                    return False, "", f"malformed_param:{pt}"
                k, v = pt.split("=", 1)
                kl = k.lower()
                if not k or kl in seen_params:
                    return False, "", f"duplicate_or_empty_param:{pt}"
                seen_params.add(kl)
                if kl not in pos_params and kl not in nonneg_params:
                    return False, "", f"disallowed_param:{k}"
                val = _parse_plain_spice_number(v)
                if val is None:
                    return False, "", f"invalid_param_value:{pt}"
                if kl in pos_params and val <= 0.0:
                    return False, "", f"nonpositive_param:{pt}"
                if kl in nonneg_params and val < 0.0:
                    return False, "", f"negative_param:{pt}"
                if kl in pdk_config.INTEGER_PARAMS and val != int(val):
                    return False, "", f"non_integer_param:{pt}"
                if pdk_config.FIXED_PARAMS.get(target_low, {}).get(kl, val) != val:
                    return False, "", f"param_not_as_drawn:{pt}"
                pvals[kl] = val

            if target_low in local_subckts:
                local_x_calls[sub_low].append((inst, target_low, [n.lower() for n in nodes], 1.0))
            diff = [pvals.get(k) for k in ("as", "ad", "ps", "pd")]
            if any(v is not None for v in diff):
                # Early catch; the drawn values are compared in the LVS step.  Least possible: two gates at minimum distance without a contact between them.
                w_v, z = pvals.get("w", 0.0), pdk_config.MOS_DIFF_LEAST_M
                low = (0.5 * z * w_v, 0.5 * z * w_v, w_v + z, w_v + z)
                if any(v is None or v < 0.9 * b for v, b in zip(diff, low)):
                    return False, "", f"diffusion_too_small:{inst}"

        elif lead == "C":
            if len(toks) != 4:
                return False, "", f"malformed_c_instance:{inst}"
            n1, n2, val_s = toks[1], toks[2], toks[3]
            if not (_valid_subckt_node(n1) and _valid_subckt_node(n2)):
                return False, "", f"invalid_c_node:{inst}"
            if (n1.lower() == "vss") == (n2.lower() == "vss"):
                return False, "", f"ideal_cap_not_to_vss:{inst}"
            val = _parse_plain_spice_number(val_s)
            if val is None or val <= 0.0:
                return False, "", f"invalid_cap_value:{inst}"
            if val > MAX_IDEAL_WIRE_CAP_F * (1.0 + 1e-9):
                return False, "", f"ideal_cap_exceeds_8ff:{inst}"
            sig_node = n2.lower() if n1.lower() == "vss" else n1.lower()
            new_sum = direct_node_cap[sub_low].get(sig_node, 0.0) + val
            if new_sum > MAX_IDEAL_WIRE_CAP_F * (1.0 + 1e-9):
                return False, "", f"node_ideal_cap_sum_exceeds_8ff:{sub_low}:{sig_node}"
            direct_node_cap[sub_low][sig_node] = new_sum

        elif lead == "R":
            if not ALLOW_IDEAL_RESISTORS:
                return False, "", f"ideal_resistor_forbidden:{inst}"
            if len(toks) != 4:
                return False, "", f"malformed_r_instance:{inst}"
            n1, n2, val_s = toks[1], toks[2], toks[3]
            if not (_valid_subckt_node(n1) and _valid_subckt_node(n2)) or n1.lower() == n2.lower():
                return False, "", f"invalid_r_node:{inst}"
            val = _parse_plain_spice_number(val_s)
            if val is None or val <= 0.0:
                return False, "", f"invalid_resistor_value:{inst}"

        else:
            return False, "", f"disallowed_element:{inst}"

    # Reject cyclic local .subckt hierarchies and verify transitive PDK device usage.
    visiting: set[str] = set()
    visited: set[str] = set()

    def _has_cycle(node: str) -> bool:
        if node in visiting:
            return True
        if node in visited:
            return False
        visiting.add(node)
        for nxt in call_edges[node]:
            if _has_cycle(nxt):
                return True
        visiting.remove(node)
        visited.add(node)
        return False

    for k in local_subckts:
        if _has_cycle(k):
            return False, "", "recursive_subckt"

    # Enforce per-node ideal capacitance sum <= 8 fF across local .subckt instantiations as well.
    eff_node_caps: dict[str, dict[str, float]] = {}

    def _compute_node_caps(sub_nm: str) -> tuple[bool, str]:
        if sub_nm in eff_node_caps:
            return True, ""
        totals = dict(direct_node_cap[sub_nm])
        for _inst, child_nm, call_nodes, mult in local_x_calls[sub_nm]:
            ok_c, err_c = _compute_node_caps(child_nm)
            if not ok_c:
                return False, err_c
            child_caps = eff_node_caps[child_nm]
            child_ports = local_subckts[child_nm]
            child_port_set = set(child_ports)
            for c_node, c_val in child_caps.items():
                if c_node not in child_port_set and mult * c_val > MAX_IDEAL_WIRE_CAP_F * (1.0 + 1e-9):
                    return False, f"node_ideal_cap_sum_exceeds_8ff:{child_nm}:{c_node}"
            for p_nm, caller_node in zip(child_ports, call_nodes):
                if caller_node == "vss":
                    continue
                add_c = mult * child_caps.get(p_nm, 0.0)
                if add_c > 0.0:
                    totals[caller_node] = totals.get(caller_node, 0.0) + add_c
                    if totals[caller_node] > MAX_IDEAL_WIRE_CAP_F * (1.0 + 1e-9):
                        return False, f"node_ideal_cap_sum_exceeds_8ff:{sub_nm}:{caller_node}"
        eff_node_caps[sub_nm] = totals
        return True, ""

    for k in local_subckts:
        ok_cap, cap_err = _compute_node_caps(k)
        if not ok_cap:
            return False, "", cap_err

    def _uses_pdk(node: str) -> bool:
        return direct_pdk[node] or any(_uses_pdk(nxt) for nxt in call_edges[node])

    if require_pdk_devices and not _uses_pdk(exp_low):
        return False, "", "no_pdk_devices_in_subckt"
    if set(local_subckts) - {exp_low} != call_edges[exp_low]:
        return False, "", "unused_subckt"

    clean_text = "\n".join(joined_lines) + "\n"
    return True, clean_text, ""


def flat_devices(sp_text: str, top: str) -> list[tuple[str, list[str], dict[str, float]]]:
    """(model, nodes, parameters) of every device below `top`, internal nodes of helper subcircuits as `instance.node`.  Input: text of the validator."""
    body: dict[str, list[list[str]]] = {}
    ports: dict[str, list[str]] = {}
    cur = ""
    for ln in sp_text.splitlines():
        k = ln.split()
        if not k:
            continue
        if k[0] == ".subckt":
            cur, ports[k[1]], body[k[1]] = k[1], k[2:], []
        elif k[0] != ".ends":
            body[cur].append(k)
    out: list[tuple[str, list[str], dict[str, float]]] = []

    def walk(sub: str, net: dict[str, str], path: str) -> None:
        for k in body[sub]:
            if k[0][0] != "x":
                continue
            pos = [q for q in k[1:] if "=" not in q]
            nodes = [net.get(n, path + n) for n in pos[:-1]]
            if pos[-1] in body:
                walk(pos[-1], dict(zip(ports[pos[-1]], nodes)), f"{path}{k[0]}.")
            else:
                out.append((pos[-1], nodes, {a: _parse_plain_spice_number(b) or 0.0 for a, b in (q.split("=", 1) for q in k[1:] if "=" in q)}))

    walk(top.lower(), {}, "")
    return out


def load_stdcell_areas_um2(pdk: Path | None) -> dict[str, float]:
    """Parse standard cell areas (um^2) from PDK LEF MACRO SIZE definitions (or Liberty fallback).

    Source: PDK libs.ref/sg13cmos5l_stdcell/lef (`SIZE <w> BY <h> ;`).
    """
    if pdk is None:
        return {}
    areas: dict[str, float] = {}
    for lef_path in pdk_config.stdcell_lef_paths(pdk):
        try:
            text = lef_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        cur_macro: str | None = None
        for ln in text.splitlines():
            m_mac = re.match(r"^\s*MACRO\s+(\S+)", ln)
            if m_mac:
                cur_macro = m_mac.group(1).lower()
                continue
            if cur_macro is not None:
                m_sz = re.match(r"^\s*SIZE\s+([0-9.eE+-]+)\s+BY\s+([0-9.eE+-]+)\s*;", ln, flags=re.IGNORECASE)
                if m_sz:
                    w_um = float(m_sz.group(1))
                    h_um = float(m_sz.group(2))
                    if w_um > 0.0 and h_um > 0.0:
                        areas[cur_macro] = w_um * h_um
                elif re.match(rf"^\s*END\s+{re.escape(cur_macro)}\b", ln, flags=re.IGNORECASE):
                    cur_macro = None
    if areas:
        return areas

    typ_lib = pdk_config.stdcell_typ_liberty(pdk)
    if typ_lib is not None and typ_lib.is_file():
        try:
            lib_txt = typ_lib.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return areas
        for m_cell in re.finditer(r"\bcell\s*\(\s*\"?([A-Za-z0-9_]+)\"?\s*\)\s*\{([^{}]*)", lib_txt):
            m_area = re.search(r"\barea\s*:\s*([0-9.eE+-]+)\s*;", m_cell.group(2))
            if m_area:
                val = float(m_area.group(1))
                if val > 0.0:
                    areas[m_cell.group(1).lower()] = val
    return areas


def estimate_spice_area_um2(
    spice_text: str,
    top_subckt: str,
    pdk: Path | None,
    packing_permille: int,
) -> tuple[bool, dict[str, int]]:
    """Sum `w * l * m` of all MOS, MOM, and resistor devices plus PDK standard cell areas, times packing factor.

    Returns `(ok, {"device_body_area_um2": ..., "area_estimate_um2": ...})`.
    Source: packing factor 1570 permille = 8,028 um^2 / 5,104 um^2 from studies/trial_layout & docs/rev2.1_proposal.md.
    """
    if packing_permille <= 0:
        return False, {"device_body_area_um2": 0, "area_estimate_um2": 0}

    joined: list[str] = []
    for phys_ln in spice_text.splitlines():
        lstripped = phys_ln.lstrip()
        if not lstripped or lstripped.startswith("*"):
            continue
        decommented = re.sub(r"[;$].*$", "", lstripped).strip()
        if not decommented:
            continue
        if decommented.startswith("+"):
            if not joined:
                return False, {"device_body_area_um2": 0, "area_estimate_um2": 0}
            rest = decommented[1:].strip()
            if rest:
                joined[-1] += " " + rest
        else:
            joined.append(decommented)

    subckts: dict[str, tuple[list[str], list[str]]] = {}
    cur_name: str | None = None
    cur_ports: list[str] = []
    cur_body: list[str] = []
    for ln in joined:
        toks = ln.split()
        t0 = toks[0].lower()
        if cur_name is None:
            if t0 == ".subckt":
                if len(toks) < 3:
                    return False, {"device_body_area_um2": 0, "area_estimate_um2": 0}
                cur_name = toks[1].lower()
                cur_ports = [p.lower() for p in toks[2:]]
                cur_body = []
        else:
            if t0 == ".ends":
                subckts[cur_name] = (cur_ports, cur_body)
                cur_name = None
            elif not t0.startswith("."):
                cur_body.append(ln)

    top_low = top_subckt.lower()
    if cur_name is not None or top_low not in subckts:
        return False, {"device_body_area_um2": 0, "area_estimate_um2": 0}

    std_areas = load_stdcell_areas_um2(pdk)

    def _sum_subckt(sub_nm: str, mult: float, stack: frozenset[str]) -> float | None:
        if sub_nm in stack:
            return None
        _ports, body = subckts[sub_nm]
        total_um2 = 0.0
        for ln in body:
            toks = ln.split()
            lead = toks[0][0].upper()
            if lead != "X":
                continue
            eq_idx = next((i for i in range(1, len(toks)) if "=" in toks[i]), len(toks))
            pos_toks = toks[:eq_idx]
            param_toks = toks[eq_idx:]
            if len(pos_toks) < 3:
                return None
            target_low = pos_toks[-1].lower()
            pdict: dict[str, float] = {}
            for pt in param_toks:
                if "=" not in pt:
                    return None
                k, v = pt.split("=", 1)
                val = _parse_plain_spice_number(v)
                if val is None:
                    return None
                pdict[k.lower()] = val
            inst_m = pdict.get("m", 1.0)
            if inst_m <= 0.0:
                return None
            eff_m = mult * inst_m

            if target_low in pdk_config.PDK_SPICE_DEVICES:
                w_m = pdict.get("w")
                l_m = pdict.get("l")
                if w_m is None or l_m is None or w_m <= 0.0 or l_m <= 0.0:
                    return None
                total_um2 += (w_m * 1.0e6) * (l_m * 1.0e6) * eff_m
            elif target_low in subckts:
                child_um2 = _sum_subckt(target_low, eff_m, stack | {sub_nm})
                if child_um2 is None:
                    return None
                total_um2 += child_um2
            elif target_low in std_areas:
                total_um2 += std_areas[target_low] * eff_m
            else:
                return None
        return total_um2

    body_um2 = _sum_subckt(top_low, 1.0, frozenset())
    if body_um2 is None or body_um2 <= 0.0:
        return False, {"device_body_area_um2": 0, "area_estimate_um2": 0}

    est_um2_f = body_um2 * (float(packing_permille) / 1000.0)
    body_int = max(1, int(math.ceil(body_um2 - 1e-9)))
    est_int = max(1, int(math.ceil(est_um2_f - 1e-9)))
    return True, {
        "device_body_area_um2": body_int,
        "area_estimate_um2": est_int,
    }


def validate_verilog_dut(
    verilog_path: Path,
    expected_module: str | None,
    expected_ports: list[str] | None,
    *,
    allowed_includes: set[str] | None = None,
) -> tuple[bool, str, str]:
    """Verify Verilog file contains no testbench/behavioral cheats and matches expected module ports."""
    try:
        raw = verilog_path.read_text(encoding="utf-8")
    except OSError:
        return False, "", "unreadable_verilog"
    if not raw.strip():
        return False, "", "empty_verilog"

    if not raw.isascii() or "\0" in raw:
        return False, "", "verilog_not_ascii"
    if VERILOG_PRAGMA_RE.search(raw):
        return False, "", "synthesis_pragma"
    no_comments = strip_verilog_comments(raw)
    if no_comments is None:
        return False, "", "unbalanced_verilog_comment"
    if FORBIDDEN_VERILOG_RE.search(no_comments):
        return False, "", "forbidden_verilog_construct"
    for name in re.findall(r"\$\w*", no_comments):
        if name not in VERILOG_SYSTEM_ALLOWED:
            return False, "", f"system_task:{name}"
    code = VERILOG_INCLUDE_RE.sub("`include", no_comments)
    if '"' in code:
        return False, "", "string_literal"
    if HIERARCHICAL_VERILOG_RE.search(code):
        return False, "", "hierarchical_name"
    for name in re.findall(r"`\w*", code):
        if name not in VERILOG_DIRECTIVES_ALLOWED:
            return False, "", f"compiler_directive:{name}"
    if len(re.findall(r"`include\b", no_comments)) != len(VERILOG_INCLUDE_RE.findall(no_comments)):
        return False, "", "unsafe_include"

    for inc in VERILOG_INCLUDE_RE.findall(no_comments):
        if "/" in inc or "\\" in inc or ".." in inc:
            return False, "", f"unsafe_include:{inc}"
        if allowed_includes is not None and inc not in allowed_includes:
            return False, "", f"disallowed_include:{inc}"

    if expected_module is not None:
        m = re.search(
            rf"\bmodule\s+{re.escape(expected_module)}\b(?:\s*#\s*\(.*?\))?\s*\((.*?)\)\s*;",
            no_comments,
            flags=re.DOTALL,
        )
        if not m or "endmodule" not in no_comments:
            return False, "", "missing_expected_module"
        if expected_ports is not None:
            port_blob = m.group(1)
            for port in expected_ports:
                if not re.search(rf"\b{re.escape(port)}\b", port_blob):
                    return False, "", f"missing_port:{port}"
    return True, raw, ""


# Time limit of one DRC, LVS or geometry run.  A run that takes longer is a failed check, not a crash.
LAYOUT_TOOL_TIMEOUT_S = 600
# Light shield over the hold switch: metal 3 and metal 4 have to cover the box around the junctions of the hold node, 20 um larger on every side.
# Allowed opening: the plates are wider than 30 um and need slits (rule Slt).  The slits of the two metals only cross, in two squares of 0.7 um (0.98 um^2), 4 um beside the switch.
SHIELD_OPEN_UM2_MAX = 1.2
# Nothing may be open straight above a junction of the hold node
SHIELD_OPEN_OVER_JUNCTION_UM2_MAX = 0.0


def run_klayout_gds_precheck(
    gds_path: Path,
    *,
    max_w_um: int,
    max_h_um: int,
    grid_nm: int,
    required_pins: list[str],
    require_mos_gate: bool,
    min_coil_outer_um: int = 0,
    min_coil_trace_width_nm: int = 0,
    require_coil_continuity: bool = False,
    min_shield_overhang_nm: int = 0,
) -> dict:
    """Measure physical GDSII geometry, grid, angles, forbidden layers, vias, pins, and block rules in KLayout."""
    if not gds_path.is_file():
        return {"ok": False, "area_um2": 0, "reason": "missing_gds"}
    klayout_exe = shutil.which("klayout")
    if not klayout_exe:
        return {"ok": False, "area_um2": 0, "reason": "missing_tool:klayout"}

    cfg = {
        "gds": str(gds_path.resolve()),
        "max_w_um": max_w_um,
        "max_h_um": max_h_um,
        "grid_nm": grid_nm,
        "required_pins": required_pins,
        "require_mos_gate": require_mos_gate,
        "min_coil_outer_um": min_coil_outer_um,
        "min_coil_trace_width_nm": min_coil_trace_width_nm,
        "require_coil_continuity": require_coil_continuity,
        "min_shield_overhang_nm": min_shield_overhang_nm,
        "draw_layers": pdk_config.DRAW_LAYERS,
        "forbidden_layers": pdk_config.FORBIDDEN_LAYERS,
        "via_specs_nm": [[k[0], k[1], v] for k, v in pdk_config.VIA_SPECS_NM.items()],
        "metal_pin_map": [[m, t] for m, t in pdk_config.METAL_PIN_MAP],
        "contact_layer": list(pdk_config.CONTACT_LAYER),
        "contact_bar_min_len_nm": pdk_config.CONTACT_BAR_MIN_LEN_NM,
        "prboundary_layer": list(pdk_config.PRBOUNDARY_LAYER),
        "active_layer": list(pdk_config.ACTIVE_LAYER),
        "poly_layer": list(pdk_config.POLY_LAYER),
        "thick_ox_layer": list(pdk_config.THICK_OX_LAYER),
        "shield_layers": pdk_config.SHIELD_LAYERS,
        "coil_winding_layers": pdk_config.COIL_WINDING_LAYERS,
        "coil_crossunder_layer": list(pdk_config.COIL_CROSSUNDER_LAYER),
        "coil_stack_metals": pdk_config.COIL_STACK_METALS,
        "coil_stack_vias": pdk_config.COIL_STACK_VIAS,
        "coil_pin_text_layers": pdk_config.COIL_PIN_TEXT_LAYERS,
        "mom_marker_layer": list(pdk_config.MOM_CAP_MARKER_LAYER),
        "mom_finger_metals": pdk_config.MOM_FINGER_METALS,
        "mom_min_layer_share": MOM_MIN_LAYER_SHARE,
        "mom_min_layer_share_ratio": MOM_MIN_LAYER_SHARE_RATIO,
    }

    script_body = """import json, math, os, pya

cfg = json.loads(os.environ["PRISM_GDS_CFG"])
res = {"ok": False, "area_um2": 0, "w_nm": 0, "h_nm": 0, "offgrid": 0, "bad_angle": 0,
       "forbidden_shapes": 0, "bad_vias": 0, "mom_markers": 0, "mom_layers_min": 0,
       "missing_pins": [], "reason": ""}

try:
    ly = pya.Layout()
    ly.read(cfg["gds"])
except Exception:
    res["reason"] = "corrupt_gds"
    print("PRISM_GDS_JSON:" + json.dumps(res))
    raise SystemExit(0)

tops = list(ly.top_cells())
if len(tops) != 1:
    res["reason"] = f"top_cell_count:{len(tops)}"
    print("PRISM_GDS_JSON:" + json.dumps(res))
    raise SystemExit(0)

top = tops[0]
dbu_um = ly.dbu
nm_per_dbu = dbu_um * 1000.0
grid_nm = cfg["grid_nm"]

for fl in cfg["forbidden_layers"]:
    li = ly.find_layer(fl[0], fl[1])
    if li is not None:
        reg = pya.Region(top.begin_shapes_rec(li))
        res["forbidden_shapes"] += reg.count()

total_box = pya.Box()
offgrid = 0
bad_angle = 0
shape_count = 0

for dl in cfg["draw_layers"]:
    li = ly.find_layer(dl[0], dl[1])
    if li is None:
        continue
    reg = pya.Region(top.begin_shapes_rec(li))
    if reg.is_empty():
        continue
    shape_count += reg.count()
    total_box += reg.bbox()
    merged = reg.merged()
    for poly in merged.each():
        pts = list(poly.each_point_hull())
        n = len(pts)
        for idx, pt in enumerate(pts):
            x_nm = round(pt.x * nm_per_dbu, 4)
            y_nm = round(pt.y * nm_per_dbu, 4)
            if abs(x_nm - round(x_nm / grid_nm) * grid_nm) > 1e-3 or abs(y_nm - round(y_nm / grid_nm) * grid_nm) > 1e-3:
                offgrid += 1
            nxt = pts[(idx + 1) % n]
            dx = abs(nxt.x - pt.x)
            dy = abs(nxt.y - pt.y)
            if dx != 0 and dy != 0 and dx != dy:
                bad_angle += 1

for vl_l, vl_d, sz_nm in cfg["via_specs_nm"]:
    li = ly.find_layer(vl_l, vl_d)
    if li is None:
        continue
    reg = pya.Region(top.begin_shapes_rec(li)).merged()
    exp_dbu = int(round(sz_nm / nm_per_dbu))
    for poly in reg.each():
        bb = poly.bbox()
        w_s, w_l = min(bb.width(), bb.height()), max(bb.width(), bb.height())
        if [vl_l, vl_d] == cfg["contact_layer"] and poly.area() == bb.area() and abs(w_s - exp_dbu) <= 1 and w_l * nm_per_dbu >= cfg["contact_bar_min_len_nm"]:
            continue  # contact bar of a PDK resistor (rules CntB.a / CntB.a1, checked by the PDK DRC); finding I5-01
        if abs(bb.width() - exp_dbu) > 1 or abs(bb.height() - exp_dbu) > 1 or poly.area() != bb.area():
            res["bad_vias"] += 1

res["offgrid"] = offgrid
res["bad_angle"] = bad_angle

if shape_count == 0 or total_box.empty():
    res["reason"] = "empty_physical_layers"
    print("PRISM_GDS_JSON:" + json.dumps(res))
    raise SystemExit(0)

bnd_l, bnd_d = cfg["prboundary_layer"]
li_bnd = ly.find_layer(bnd_l, bnd_d)
if li_bnd is not None:
    r_bnd = pya.Region(top.begin_shapes_rec(li_bnd))
    if not r_bnd.is_empty():
        total_box += r_bnd.bbox()

w_um = total_box.width() * dbu_um
h_um = total_box.height() * dbu_um
res["w_nm"] = int(round(w_um * 1000))
res["h_nm"] = int(round(h_um * 1000))
res["area_um2"] = max(1, int(math.ceil(w_um * h_um - 1e-9)))

found_pins = set()
for m_lay, txt_lays in cfg["metal_pin_map"]:
    mli = ly.find_layer(m_lay[0], m_lay[1])
    if mli is None:
        continue
    m_reg = pya.Region(top.begin_shapes_rec(mli)).merged()
    if m_reg.is_empty():
        continue
    for t_lay in txt_lays:
        tli = ly.find_layer(t_lay[0], t_lay[1])
        if tli is None:
            continue
        it = top.begin_shapes_rec(tli)
        while not it.at_end():
            sh = it.shape()
            if sh.is_text():
                t_obj = sh.text.transformed(it.trans())
                pt = pya.Point(t_obj.x, t_obj.y)
                probe_box = pya.Box(pt.x - 1, pt.y - 1, pt.x + 1, pt.y + 1)
                if not (m_reg & pya.Region(probe_box)).is_empty():
                    base_lbl = t_obj.string.split(":")[0].strip()
                    found_pins.add(base_lbl)
            it.next()

missing_pins = [p for p in cfg["required_pins"] if p not in found_pins]
res["missing_pins"] = missing_pins

fail_reasons = []
if res["forbidden_shapes"] > 0:
    fail_reasons.append("forbidden_layer")
if offgrid > 0:
    fail_reasons.append("offgrid_vertex")
if bad_angle > 0:
    fail_reasons.append("non_45_90_angle")
if res["bad_vias"] > 0:
    fail_reasons.append("plate_or_oversized_via")
if w_um > cfg["max_w_um"] + 1e-6 or h_um > cfg["max_h_um"] + 1e-6:
    fail_reasons.append("exceeds_floorplan_box")
if missing_pins:
    fail_reasons.append("missing_pins:" + ",".join(missing_pins))

if cfg["require_mos_gate"]:
    act_l, act_d = cfg["active_layer"]
    pol_l, pol_d = cfg["poly_layer"]
    li_act = ly.find_layer(act_l, act_d)
    li_poly = ly.find_layer(pol_l, pol_d)
    if li_act is None or li_poly is None:
        fail_reasons.append("no_mos_layers")
    else:
        gates = pya.Region(top.begin_shapes_rec(li_act)).merged() & pya.Region(top.begin_shapes_rec(li_poly)).merged()
        if gates.is_empty():
            fail_reasons.append("no_mos_gate_channel")

if cfg["min_coil_outer_um"] > 0:
    # Verify parallel M2, M3, and M4 winding layers plus M1 crossunder (studies/p0_inputs/README.md)
    xu_l, xu_d = cfg["coil_crossunder_layer"]
    li_xu = ly.find_layer(xu_l, xu_d)
    if li_xu is None or pya.Region(top.begin_shapes_rec(li_xu)).is_empty():
        fail_reasons.append("missing_coil_crossunder_metal")
    for wl, wd in cfg["coil_winding_layers"]:
        li_w = ly.find_layer(wl, wd)
        if li_w is None:
            fail_reasons.append(f"missing_coil_winding_layer:{wl}/{wd}")
            continue
        r_w = pya.Region(top.begin_shapes_rec(li_w)).merged()
        if r_w.is_empty():
            fail_reasons.append(f"empty_coil_winding_layer:{wl}/{wd}")
            continue
        bb_w = r_w.bbox()
        if min(bb_w.width() * dbu_um, bb_w.height() * dbu_um) < cfg["min_coil_outer_um"] - 1e-6:
            fail_reasons.append(f"coil_outer_span_too_small:{wl}/{wd}")
        if cfg["min_coil_trace_width_nm"] > 0:
            min_w_dbu = int(round(cfg["min_coil_trace_width_nm"] / nm_per_dbu))
            if not r_w.width_check(min_w_dbu).is_empty():
                fail_reasons.append(f"coil_trace_too_narrow:{wl}/{wd}")

if cfg["require_coil_continuity"] and not missing_pins:
    l2n = pya.LayoutToNetlist(pya.RecursiveShapeIterator(ly, top, []))
    m_map = {}
    for ml, md in cfg["coil_stack_metals"]:
        key = (ml, md)
        m_map[key] = l2n.make_layer(ly.layer(ml, md), f"m_{ml}_{md}")
        l2n.connect(m_map[key])
    for m_lo, v_mid, m_hi in cfg["coil_stack_vias"]:
        v_reg = l2n.make_layer(ly.layer(v_mid[0], v_mid[1]), f"v_{v_mid[0]}_{v_mid[1]}")
        l2n.connect(m_map[(m_lo[0], m_lo[1])], v_reg)
        l2n.connect(v_reg, m_map[(m_hi[0], m_hi[1])])
    l2n.extract_netlist()
    p_pts = {}
    for t_lay, m_lay in cfg["coil_pin_text_layers"]:
        tli = ly.find_layer(t_lay[0], t_lay[1])
        if tli is None:
            continue
        it = top.begin_shapes_rec(tli)
        while not it.at_end():
            sh = it.shape()
            if sh.is_text():
                t_obj = sh.text.transformed(it.trans())
                nm = t_obj.string.split(":")[0].strip()
                if nm in ("p", "n") and nm not in p_pts:
                    p_pts[nm] = (pya.DPoint(t_obj.x * dbu_um, t_obj.y * dbu_um), m_map[(m_lay[0], m_lay[1])])
            it.next()
    if "p" not in p_pts or "n" not in p_pts:
        fail_reasons.append("coil_pin_lookup_failed")
    else:
        net_p = l2n.probe_net(p_pts["p"][1], p_pts["p"][0])
        net_n = l2n.probe_net(p_pts["n"][1], p_pts["n"][0])
        if net_p is None or net_n is None or net_p.cluster_id != net_n.cluster_id:
            fail_reasons.append("coil_open_between_p_and_n")

if cfg["min_shield_overhang_nm"] > 0:
    tgo_l, tgo_d = cfg["thick_ox_layer"]
    li_tgo = ly.find_layer(tgo_l, tgo_d)
    r_sh = pya.Region()
    sh_present = True
    for sl, sd in cfg["shield_layers"]:
        li_s = ly.find_layer(sl, sd)
        if li_s is None:
            sh_present = False
        else:
            r_sh += pya.Region(top.begin_shapes_rec(li_s))
    if li_tgo is None or not sh_present:
        fail_reasons.append("missing_hv_or_shield_layers")
    else:
        r_sh = r_sh.merged()
        r_tgo = pya.Region(top.begin_shapes_rec(li_tgo)).merged()
        if r_tgo.is_empty() or r_sh.is_empty():
            fail_reasons.append("empty_hv_or_shield")
        else:
            sw_poly = min(list(r_tgo.each()), key=lambda q: q.area())
            sw_bb = sw_poly.bbox()
            sh_bb = r_sh.bbox()
            ov_dbu = min(
                sw_bb.left - sh_bb.left,
                sh_bb.right - sw_bb.right,
                sw_bb.bottom - sh_bb.bottom,
                sh_bb.top - sw_bb.top,
            )
            if ov_dbu * nm_per_dbu < cfg["min_shield_overhang_nm"] - 1.0:
                fail_reasons.append("insufficient_optical_shield_overhang")

mom_l, mom_d = cfg["mom_marker_layer"]
li_mom = ly.find_layer(mom_l, mom_d)
if li_mom is not None:
    r_mom = pya.Region(top.begin_shapes_rec(li_mom)).merged()
    mom_count = r_mom.count()
    res["mom_markers"] = mom_count
    if mom_count > 0:
        f_metals = cfg["mom_finger_metals"]
        f_regs = []
        for ml, md in f_metals:
            li_fm = ly.find_layer(ml, md)
            f_regs.append(pya.Region(top.begin_shapes_rec(li_fm)).merged() if li_fm is not None else pya.Region())
        min_share_abs = float(cfg["mom_min_layer_share"])
        min_share_rel = float(cfg["mom_min_layer_share_ratio"])
        layers_min = len(f_metals)
        bad_mom_markers = 0
        for mk_poly in r_mom.each():
            mk_reg = pya.Region(mk_poly)
            mk_area = float(mk_reg.area())
            if mk_area <= 0.0:
                layers_min = 0
                bad_mom_markers += 1
                continue
            shares = [(mk_reg & f_reg).area() / mk_area for f_reg in f_regs]
            max_sh = max(shares) if shares else 0.0
            req_sh = max(min_share_abs, min_share_rel * max_sh)
            valid_cnt = sum(1 for sh in shares if sh >= req_sh)
            if valid_cnt < layers_min:
                layers_min = valid_cnt
            if valid_cnt < len(f_metals):
                bad_mom_markers += 1
        res["mom_layers_min"] = layers_min
        if bad_mom_markers > 0:
            fail_reasons.append(f"mom_missing_finger_layer:markers={bad_mom_markers}:min_layers={layers_min}")

res["ok"] = len(fail_reasons) == 0
res["reason"] = ";".join(fail_reasons)
print("PRISM_GDS_JSON:" + json.dumps(res))
"""

    with tempfile.TemporaryDirectory(prefix="gds_chk_") as td:
        sc = Path(td) / "chk.py"
        sc.write_text(script_body, encoding="utf-8")
        env = {**os.environ, "PRISM_GDS_CFG": json.dumps(cfg)}
        try:
            r = subprocess.run([klayout_exe, "-zz", "-b", "-r", str(sc)],
                               cwd=td, env=env, capture_output=True, text=True, timeout=LAYOUT_TOOL_TIMEOUT_S)
        except (OSError, subprocess.TimeoutExpired):
            return {"ok": False, "area_um2": 0, "reason": "klayout_timeout"}
    for ln in reversed(r.stdout.splitlines()):
        if ln.startswith("PRISM_GDS_JSON:"):
            return json.loads(ln[len("PRISM_GDS_JSON:"):])
    return {"ok": False, "area_um2": 0, "reason": "klayout_script_failed"}


def run_tile_tool(*args: str) -> dict:
    """verify/tile.py (coil, shield, format, blocks, analog) in the Python that has KLayout; a failure is an answer with ok = False and a reason."""
    try:
        r = subprocess.run([pdk_config.pdk_python_exe(), str(Path(__file__).resolve().parent / "tile.py"), *args], capture_output=True, text=True, timeout=LAYOUT_TOOL_TIMEOUT_S)
        return json.loads(r.stdout) if r.returncode == 0 else {"ok": False, "reasons": ["tool_error:" + (r.stderr.strip().splitlines() or ["?"])[-1][:160]]}
    except (OSError, subprocess.TimeoutExpired, ValueError) as e:
        return {"ok": False, "reasons": [f"tool_error:{type(e).__name__}"]}


def topcell_name(gds_path: Path) -> str | None:
    klayout_exe = shutil.which("klayout")
    if not klayout_exe or not gds_path.is_file():
        return None
    with tempfile.TemporaryDirectory(prefix="gds_top_") as td:
        sc = Path(td) / "top.py"
        sc.write_text(
            f"import pya\nly = pya.Layout()\nly.read({str(gds_path.resolve())!r})\n"
            "tops = list(ly.top_cells())\n"
            "if len(tops) == 1:\n    print('TOPCELL:' + tops[0].name)\n",
            encoding="utf-8",
        )
        try:
            r = subprocess.run([klayout_exe, "-zz", "-b", "-r", str(sc)], capture_output=True, text=True, timeout=120)
        except (OSError, subprocess.TimeoutExpired):
            return None
    for ln in r.stdout.splitlines():
        if ln.startswith("TOPCELL:"):
            return ln.split(":", 1)[1].strip()
    return None


def run_pdk_drc(gds_path: Path, pdk: Path | None, max_errors: int = 0) -> tuple[bool, int]:
    """Run real PDK KLayout DRC deck using toolchain configuration."""
    if pdk is None or not gds_path.is_file():
        return False, -1
    if not pdk_config.drc_runner_path(pdk).is_file():
        return False, -1
    top = topcell_name(gds_path)
    if not top:
        return False, -1
    with tempfile.TemporaryDirectory(prefix="pdk_drc_") as td:
        run_dir = Path(td) / "drc_out"
        env = pdk_config.klayout_env(pdk)
        try:
            r = subprocess.run(
                pdk_config.build_drc_cmd(pdk, gds_path, top, run_dir),
                cwd=td, env=env, capture_output=True, text=True, timeout=LAYOUT_TOOL_TIMEOUT_S,
            )
        except (OSError, subprocess.TimeoutExpired):
            return False, -1
        lyrdbs = sorted(run_dir.rglob("*.lyrdb")) if run_dir.is_dir() else []
        if not lyrdbs:
            return False, -1
        violations = 0
        for f in lyrdbs:
            violations += sum(1 for _ in ET.parse(f).getroot().iter("item"))
    return (r.returncode == 0 and violations <= max_errors), violations


def _extract_mom_elements(
    netlist_text: str,
    top_subckt: str,
) -> tuple[bool, list[tuple[tuple[str, str], float, int, int | None]]]:
    """Extract flattened MOM capacitor elements `(net_pair, w*l*m, units, n_plate_layers)` from SPICE/CDL/.cir."""
    joined: list[str] = []
    for phys_ln in netlist_text.splitlines():
        s = phys_ln.lstrip()
        if not s or s.startswith("*"):
            continue
        # Strip `;` inline comments only; preserve `$` because KLayout `.cir` names devices/nets `C$1`, `\$2`.
        s = re.sub(r";.*$", "", s).strip()
        if not s:
            continue
        if s.startswith("+"):
            if not joined:
                return False, []
            rest = s[1:].strip()
            if rest:
                joined[-1] += " " + rest
        else:
            joined.append(s)

    subckts: dict[str, tuple[list[str], list[str]]] = {}
    cur_name: str | None = None
    cur_ports: list[str] = []
    cur_body: list[str] = []
    top_body: list[str] = []

    for ln in joined:
        norm_ln = re.sub(r"\s*=\s*", "=", ln)
        toks = norm_ln.split()
        t0 = toks[0].lower()
        if cur_name is None:
            if t0 == ".subckt":
                if len(toks) < 2:
                    return False, []
                cur_name = toks[1].lower()
                cur_ports = [p.lstrip("\\").lower() for p in toks[2:]]
                cur_body = []
            elif not t0.startswith("."):
                top_body.append(norm_ln)
        else:
            if t0 == ".ends":
                subckts[cur_name] = (cur_ports, cur_body)
                cur_name = None
            elif not t0.startswith("."):
                cur_body.append(norm_ln)

    if cur_name is not None:
        return False, []

    top_low = top_subckt.lower()
    if top_low not in subckts:
        if not subckts and top_body:
            subckts[top_low] = ([], top_body)
        else:
            return False, []

    elems: list[tuple[tuple[str, str], float, int, int | None]] = []

    def _expand(sub_nm: str, net_map: dict[str, str], prefix: str, mult: float, stack: frozenset[str]) -> bool:
        if sub_nm in stack:
            return False
        _ports, body = subckts[sub_nm]
        for ln in body:
            toks = ln.split()
            inst = toks[0]
            lead = inst[0].upper()
            if lead not in ("C", "X"):
                continue
            pos_toks = [t for t in toks if "=" not in t]
            param_toks = [t for t in toks if "=" in t]
            if len(pos_toks) < 3:
                continue
            target_low = pos_toks[-1].lower()
            pdict: dict[str, str] = {}
            for pt in param_toks:
                k, v = pt.split("=", 1)
                pdict[k.lower()] = v

            if target_low in pdk_config.MOM_CAP_MODELS:
                if len(pos_toks) != 4:
                    return False
                rn1 = pos_toks[1].lstrip("\\").lower()
                rn2 = pos_toks[2].lstrip("\\").lower()
                n1 = net_map.get(rn1, prefix + rn1)
                n2 = net_map.get(rn2, prefix + rn2)
                pair = (n1, n2) if n1 <= n2 else (n2, n1)
                w_v = _parse_plain_spice_number(pdict.get("w", ""))
                l_v = _parse_plain_spice_number(pdict.get("l", ""))
                m_v = _parse_plain_spice_number(pdict.get("m", "1"))
                if w_v is None or l_v is None or m_v is None or w_v <= 0.0 or l_v <= 0.0 or m_v <= 0.0:
                    return False
                eff_m = m_v * mult
                units = int(round(eff_m))
                if units < 1 or abs(eff_m - units) > 1e-6:
                    return False
                n_layers: int | None = None
                if "mmin" in pdict and "mmax" in pdict:
                    mmin_v = _parse_plain_spice_number(pdict["mmin"])
                    mmax_v = _parse_plain_spice_number(pdict["mmax"])
                    if mmin_v is None or mmax_v is None or mmin_v < 1.0 or mmax_v < mmin_v:
                        return False
                    n_layers = int(round(mmax_v - mmin_v)) + 1
                elems.append((pair, w_v * l_v * units, units, n_layers))
            elif lead == "X" and target_low in subckts:
                c_ports, _ = subckts[target_low]
                call_nets = [n.lstrip("\\").lower() for n in pos_toks[1:-1]]
                if len(call_nets) != len(c_ports):
                    return False
                x_m = _parse_plain_spice_number(pdict.get("m", "1"))
                if x_m is None or x_m <= 0.0:
                    return False
                child_map = {cp: net_map.get(cn, prefix + cn) for cp, cn in zip(c_ports, call_nets)}
                if not _expand(target_low, child_map, f"{prefix}{inst.lower()}.", mult * x_m, stack | {sub_nm}):
                    return False
        return True

    ok = _expand(top_low, {}, "", 1.0, frozenset())
    return ok, elems


def compare_mom_netlists(
    sch_text: str,
    lay_cir_text: str,
    top_subckt: str,
    sp_text: str | None = None,
) -> tuple[bool, dict[str, int]]:
    """Compare total MOM capacitor area and unit count per net pair between schematic and LVS `.cir`.

    The extracted netlist names only the ports.  With `sp_text` (the netlist that was simulated) every other net is recognised by the transistors on it
    (net_labels), so a bank of the right size on the wrong bit is found.  The PDK's deck does not compare w, l and m of these capacitors.

    Includes plate finger layer span `(mmax - mmin + 1)` in the area product `w * l * m` whenever
    both schematic and extracted `.cir` provide `mmin`/`mmax` (current KLayout CapMomExtractor emits
    only `w`, `l`, `m` on `.cir`, in which case `w * l * m` is compared on both sides).
    If net names differ between layout and schematic (e.g. KLayout `$2`/`$5` net IDs on unlabeled
    internal nodes), compares the sorted list of `(area, count)` groups instead (sorted by
    `(count, area)` so groups with identical integer unit counts align in increasing area order).
    """
    ok_s, sch_elems = _extract_mom_elements(sch_text, top_subckt)
    ok_l, lay_elems = _extract_mom_elements(lay_cir_text, top_subckt)

    use_layers = (
        bool(sch_elems)
        and bool(lay_elems)
        and all(e[3] is not None for e in sch_elems)
        and all(e[3] is not None for e in lay_elems)
    )

    def _agg(items: list[tuple[tuple[str, str], float, int, int | None]]) -> dict[tuple[str, str], tuple[float, int]]:
        out: dict[tuple[str, str], tuple[float, int]] = {}
        for pair, base_area, units, n_layers in items:
            factor = float(n_layers) if (use_layers and n_layers is not None) else 1.0
            prev_a, prev_u = out.get(pair, (0.0, 0))
            out[pair] = (prev_a + base_area * factor, prev_u + units)
        return out

    sch_by_pair = _agg(sch_elems)
    lay_by_pair = _agg(lay_elems)
    placed = True
    if sp_text is not None and ok_s and ok_l and lay_elems:
        rows, named = extracted_mos(lay_cir_text)
        g_s = mos_groups(simulated_mos(sp_text, top_subckt))
        kinds = {g[:3] for g in g_s}                            # the layout also holds the transistors of the standard cells
        lab_s, lab_l = net_labels(g_s, named), net_labels([g for g in mos_groups(rows or []) if g[:3] in kinds], named)

        def by_label(pairs: dict, lab: dict[str, str]) -> dict[tuple[str, str], list[tuple[int, float]]]:
            out: dict[tuple[str, str], list[tuple[int, float]]] = {}
            for (a, b), (area, cnt) in pairs.items():
                out.setdefault(tuple(sorted(lab.get(n, n if n in named else "?") for n in (a, b))), []).append((cnt, area))
            return {k: sorted(v) for k, v in out.items()}

        a_s, a_l = by_label(sch_by_pair, lab_s), by_label(lay_by_pair, lab_l)
        placed = set(a_s) == set(a_l) and all(len(a_s[k]) == len(a_l[k]) and all(x[0] == y[0] and abs(x[1] - y[1]) <= MOM_AREA_REL_TOL * x[1] for x, y in zip(a_s[k], a_l[k])) for k in a_s)
    sch_units = sum(u for _, u in sch_by_pair.values())
    lay_units = sum(u for _, u in lay_by_pair.values())

    if not ok_s or not ok_l:
        return False, {
            "mom_units_schematic": sch_units,
            "mom_units_layout": lay_units,
            "mom_max_area_err_ppm": 1_000_000,
        }
    if sch_units == 0 and lay_units == 0:
        return True, {
            "mom_units_schematic": 0,
            "mom_units_layout": 0,
            "mom_max_area_err_ppm": 0,
        }

    if set(sch_by_pair.keys()) == set(lay_by_pair.keys()):
        paired = [(sch_by_pair[k], lay_by_pair[k]) for k in sorted(sch_by_pair)]
        same_group_count = True
    else:
        # Net names differ between extracted layout `.cir` and schematic: compare the sorted list of
        # (area, count) groups instead (sorted by (count, area) so equal-count groups pair monotonically).
        sch_groups = sorted(sch_by_pair.values(), key=lambda g: (g[1], g[0]))
        lay_groups = sorted(lay_by_pair.values(), key=lambda g: (g[1], g[0]))
        same_group_count = len(sch_groups) == len(lay_groups)
        paired = list(zip(sch_groups, lay_groups))

    max_rel_err = 0.0
    all_ok = same_group_count and (sch_units == lay_units) and placed
    for (s_area, s_cnt), (l_area, l_cnt) in paired:
        rel_err = (abs(l_area - s_area) / s_area) if s_area > 0.0 else (0.0 if l_area == 0.0 else 1.0)
        if rel_err > max_rel_err:
            max_rel_err = rel_err
        if s_cnt != l_cnt or rel_err > MOM_AREA_REL_TOL:
            all_ok = False

    if not same_group_count:
        max_rel_err = max(max_rel_err, 1.0)

    err_ppm = int(math.ceil(max_rel_err * 1_000_000.0 - 1e-12)) if max_rel_err > 0.0 else 0
    return all_ok, {
        "mom_units_schematic": sch_units,
        "mom_units_layout": lay_units,
        "mom_max_area_err_ppm": err_ppm,
        "mom_nets_ok": int(placed),
    }


MOS_DIFFUSION_REL_TOL = 0.10            # drawn against simulated junction area and perimeter of a net (good cells: at most 4 %)


def mos_groups(rows: list[tuple[str, list[str], dict[str, float]]]) -> list[tuple]:
    """Parallel transistors as one: (model, L in nm, W in 10 nm, gate, bulk, ((net, area, perimeter), (net, area, perimeter))), nodes in the order d g s b"""
    par: dict[tuple, list[float]] = {}
    for model, (d, g, s, b), v in rows:
        x = [(d, v["ad"], v["pd"]), (s, v["as"], v["ps"])]
        if d > s:
            x.reverse()
        q = par.setdefault((model, round(v["l"] * 1e9), x[0][0], x[1][0], g, b), [0.0] * 5)
        for i, e in enumerate((v["w"], *x[0][1:], *x[1][1:])):
            q[i] += e
    return [(m, l, round(q[0] * 1e8), g, b, ((n1, q[1], q[2]), (n2, q[3], q[4]))) for (m, l, n1, n2, g, b), q in par.items()]


def net_labels(groups: list[tuple], named: set[str]) -> dict[str, str]:
    """A name for every net that depends only on the circuit around it: ports keep theirs, others get a digest of the transistors on them, refined four times"""
    lab = {n: n if n in named else "?" for *_, g, b, e in groups for n in (g, b, e[0][0], e[1][0])}
    for _ in range(4):
        sig: dict[str, list[str]] = {n: [] for n in lab}
        for m, l, w, g, b, ((n1, *_), (n2, *_)) in groups:
            ends = sorted((lab[n1], lab[n2]))
            sig[g].append(f"g {m} {l} {w} {ends} {lab[b]}")
            sig[b].append(f"b {m} {l} {w} {ends} {lab[g]}")
            sig[n1].append(f"c {m} {l} {w} {lab[n2]} {lab[g]} {lab[b]}")
            sig[n2].append(f"c {m} {l} {w} {lab[n1]} {lab[g]} {lab[b]}")
        lab = {n: n if n in named else "?" + sha256("|".join(sorted(sig[n])).encode()).hexdigest()[:12] for n in lab}
    return lab


def extracted_mos(lay_cir_text: str) -> tuple[list[tuple[str, list[str], dict[str, float]]] | None, set[str]]:
    """Transistors of the netlist that the PDK's LVS deck writes, nodes in the order d g s b, and the names of its ports.  The deck writes s g d b
    (custom_writer.lvs: order of the terminal definitions of KLayout's MOS4 class)."""
    cir = re.sub(r"\n\+", " ", lay_cir_text).replace("\\", "").lower()
    head = re.search(r"(?m)^\.subckt\s+\S+\s+(.*)$", cir)
    rows = []
    for ln in cir.splitlines():
        k = ln.split()
        if ln.startswith("m") and len(k) > 6 and k[5] in pdk_config.MOS_MODELS_ALL:
            v = {a: _parse_plain_spice_number(b) for a, b in (q.split("=", 1) for q in k[6:] if "=" in q)}
            if any(v.get(q) is None for q in ("w", "l", "as", "ad", "ps", "pd")):
                return None, set()
            rows.append((k[5], [k[3], k[2], k[1], k[4]], v))
    return rows, set(head[1].split()) if head else set()


def simulated_mos(sp_text: str, top_subckt: str) -> list[tuple[str, list[str], dict[str, float]]]:
    """Transistors of the netlist with the diffusion that the simulation uses (stated, or the model's own formula), multiplied by m"""
    out = []
    for model, nodes, v in flat_devices(sp_text, top_subckt):
        if model in pdk_config.MOS_MODELS_ALL:
            m, a = v.get("m", 1.0), pdk_config.mos_diffusion(v["w"], v.get("ng", 1.0), tuple(v.get(k, 0.0) for k in ("as", "ad", "ps", "pd")))
            out.append((model, nodes, {"w": m * v["w"], "l": v["l"], **{k: m * x for k, x in zip(("as", "ad", "ps", "pd"), a)}}))
    return out


def compare_mos_diffusion(sp_text: str, lay_cir_text: str, top_subckt: str) -> tuple[bool, dict[str, int]]:
    """Junctions that the simulation used against those extracted from the layout; the PDK's LVS compares only w*m and l of a transistor.

    For every net the area and the perimeter of all source and drain diffusion on it are added up per transistor type and must agree within
    MOS_DIFFUSION_REL_TOL in both directions, whether the netlist states as/ad/ps/pd or leaves them to the model.  Diffusion on the net of its own bulk
    does not count: no voltage across the junction.  Unnamed nets are matched by the transistors around them; standard cells are left out."""
    sch = simulated_mos(sp_text, top_subckt)
    lay, named = extracted_mos(lay_cir_text)
    if not sch:
        return True, {}
    if lay is None:
        return False, {"mos_nets_compared": 0, "mos_diffusion_err_permille": 999999}
    g_s = mos_groups(sch)
    kinds = {g[:3] for g in g_s}
    g_l = [g for g in mos_groups(lay) if g[:3] in kinds]

    def totals(groups: list[tuple]) -> dict[tuple, list[tuple[float, float]]]:
        lab = net_labels(groups, named)
        net: dict[tuple, list[float]] = {}
        for m, _l, _w, _g, b, ends in groups:
            for n, a, q in ends:
                if n != b:
                    e = net.setdefault((n, b, m), [0.0, 0.0])
                    e[0] += a
                    e[1] += q
        out: dict[tuple, list[tuple[float, float]]] = {}
        for (n, b, m), e in net.items():
            out.setdefault((lab[n], lab[b], m), []).append((e[0], e[1]))
        return {k: sorted(v) for k, v in out.items()}

    t_s, t_l = totals(g_s), totals(g_l)
    if {k: len(v) for k, v in t_s.items()} != {k: len(v) for k, v in t_l.items()}:
        return False, {"mos_nets_compared": len(t_s), "mos_diffusion_err_permille": 999999}
    err = [abs(x - y) / y if y > 0.0 else 1.0 for k in t_s for r, q in zip(t_s[k], t_l[k]) for x, y in zip(r, q)]
    worst = max(err, default=0.0)
    return worst <= MOS_DIFFUSION_REL_TOL, {"mos_nets_compared": sum(map(len, t_s.values())), "mos_diffusion_err_permille": int(round(1000.0 * worst))}


def run_pdk_lvs(
    gds_path: Path,
    spice_text: str,
    pdk: Path | None,
    *,
    expected_subckt: str | None = None,
    include_stdcells: bool = False,
    ignore_top_ports_mismatch: bool = False,
    compare_diffusion: bool = False,
) -> tuple[bool, dict[str, int]]:
    """Run real PDK KLayout LVS deck + post-LVS MOM w/l/m area & unit comparison (Finding I2-11) + diffusion comparison (review finding 4).

    `ignore_top_ports_mismatch` is strictly False for all chip Works and True ONLY for the PDK
    `cap_cmomf_checks` L1 self-test cells in `verify/run_l1.py`.
    """
    if pdk is None or not gds_path.is_file() or not spice_text.strip():
        return False, {}
    if not pdk_config.lvs_runner_path(pdk).is_file():
        return False, {}
    top = topcell_name(gds_path)
    if not top:
        return False, {}

    rename = (expected_subckt, top) if (expected_subckt and expected_subckt != top) else None
    cdl_body = pdk_config.ngspice_to_lvs_cdl(spice_text, top_subckt_rename=rename)
    if include_stdcells:
        std_cdl = pdk_config.stdcell_cdl_path(pdk)
        if not std_cdl.is_file():
            return False, {}
        cdl_body = pdk_config.ngspice_to_lvs_cdl(std_cdl.read_text(encoding="utf-8")) + "\n" + cdl_body

    ok_s, sch_elems = _extract_mom_elements(cdl_body, top)
    mom_metrics: dict[str, int] = {
        "mom_units_schematic": sum(e[2] for e in sch_elems) if ok_s else 0,
        "mom_units_layout": 0,
        "mom_max_area_err_ppm": 0,
    }

    with tempfile.TemporaryDirectory(prefix="pdk_lvs_") as td:
        wd = Path(td)
        cdl_file = wd / "ref_netlist.cdl"
        cdl_file.write_text(cdl_body, encoding="utf-8")
        run_dir = wd / "lvs_out"
        env = pdk_config.klayout_env(pdk)
        try:
            r = subprocess.run(
                pdk_config.build_lvs_cmd(
                    pdk,
                    gds_path,
                    top,
                    cdl_file,
                    run_dir,
                    ignore_top_ports_mismatch=ignore_top_ports_mismatch,
                ),
                cwd=wd, env=env, capture_output=True, text=True, timeout=LAYOUT_TOOL_TIMEOUT_S,
            )
        except (OSError, subprocess.TimeoutExpired):
            return False, mom_metrics
        log_text = (r.stdout + "\n" + r.stderr).lower()
        lvsdbs = list(run_dir.rglob("*.lvsdb")) if run_dir.is_dir() else []
        cir_files = (
            sorted(run_dir.rglob("*_extracted.cir")) or sorted(run_dir.rglob("*.cir"))
            if run_dir.is_dir()
            else []
        )
        topo_matched = (
            r.returncode == 0
            and bool(lvsdbs)
            and ("congratulations" in log_text or "comparison mode: pass" in log_text)
            and "netlists don't match" not in log_text
            and "netlists do not match" not in log_text
        )
        mom_ok = diff_ok = False
        if cir_files:
            cir_text = cir_files[0].read_text(encoding="utf-8", errors="replace")
            mom_ok, mom_metrics = compare_mom_netlists(cdl_body, cir_text, top, spice_text if compare_diffusion and topo_matched and expected_subckt else None)
            diff_ok = True
            if compare_diffusion and expected_subckt and topo_matched:
                diff_ok, diff_metrics = compare_mos_diffusion(spice_text, cir_text, expected_subckt)
                mom_metrics.update(diff_metrics)
        matched = topo_matched and bool(cir_files) and mom_ok and diff_ok
    return matched, mom_metrics


def _magic_net_caps(gds_path: Path, pdk: Path | None) -> dict[tuple[str, str], float] | None:
    """Wiring capacitance between nets in fF, both directions, "substrate" included.  None if the extraction failed.

    Read from Magic's .ext file of the flattened layout.  The SPICE netlist (`ext2spice lvs`, `cthresh 0`) leaves out the capacitance to the substrate
    of labelled nets: 156 of 382 fF were missing on net p of the RF core (finding I5-18).  Coupling to vss and to the substrate are separate entries."""
    magic_exe = shutil.which("magic")
    if not magic_exe or pdk is None or not gds_path.is_file():
        return None
    rc = pdk_config.magic_rcfile_path(pdk)
    if not rc.is_file():
        return None
    with tempfile.TemporaryDirectory(prefix="magic_pex_") as td:
        wd = Path(td)
        flat = wd / "flat.gds"
        info = run_wiring_tool("flat", str(gds_path.resolve()), str(flat))
        if not info or not info.get("top"):
            return None
        top = str(info["top"])
        tcl = wd / "pex.tcl"
        tcl.write_text(
            f"gds read {flat}\n"
            f"load {top}\n"
            "select top cell\n"
            f"extract path {wd}\n"
            "extract all\n"
            "quit -noprompt\n",
            encoding="utf-8",
        )
        r = subprocess.run([magic_exe, "-dnull", "-noconsole", "-rcfile", str(rc), str(tcl)],
                           cwd=wd, capture_output=True, text=True, timeout=180)
        ext = wd / f"{top}.ext"
        if r.returncode != 0 or not ext.is_file():
            return None
        txt = ext.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"(?m)^scale\s+\S+\s+(\S+)", txt)
    unit = float(m[1]) * 1e-3 if m else 1e-3                     # file unit attofarad x scale -> fF
    norm = lambda s: re.sub(r"_uq\d+$", "", re.sub(r"_\d+$", "", s)).lower()   # noqa: E731
    alias = {norm(a): norm(b) for a, b in re.findall(r'(?m)^equiv "([^"]+)" "([^"]+)"', txt)}
    name = lambda s: alias.get(norm(s), norm(s))                 # noqa: E731
    caps: dict[tuple[str, str], float] = {}

    def add(a: str, b: str, v: float) -> None:
        if a != b and v > 0.0:
            caps[(a, b)] = caps.get((a, b), 0.0) + v
            caps[(b, a)] = caps.get((b, a), 0.0) + v

    for a, v in re.findall(r'(?m)^node "([^"]+)" \S+ (\S+) ', txt):
        add(name(a), "substrate", float(v) * unit)
    for a, b, v in re.findall(r'(?m)^cap "([^"]+)" "([^"]+)" (\S+)', txt):
        add(name(a), name(b), float(v) * unit)
    return caps


def run_magic_pex_couplings(gds_path: Path, pdk: Path | None, net: str, limits_ff: dict[str, int]) -> tuple[bool, int, dict[str, int]]:
    """Total wiring capacitance of `net` and its coupling to each net in `limits_ff`; ok when every coupling is within its limit."""
    caps = _magic_net_caps(gds_path, pdk)
    if not caps or not any(x == net.lower() for x, _ in caps):
        return False, -1, {}
    total = sum(v for (x, _), v in caps.items() if x == net.lower())
    by_net = {k: int(math.ceil(caps.get((net.lower(), k.lower()), 0.0) - 1e-9)) for k in limits_ff}
    return all(by_net[k] <= lim for k, lim in limits_ff.items()), int(math.ceil(total)), by_net


def run_wiring_tool(*args: str) -> dict | None:
    """verify/wiring.py in the Python that has KLayout (toolchain.json: pdk_python); None if it failed."""
    try:
        r = subprocess.run([pdk_config.pdk_python_exe(), str(Path(__file__).resolve().parent / "wiring.py"), *args], capture_output=True, text=True, timeout=300)
        return json.loads(r.stdout) if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return None


def run_drift_tool(cases: list[dict]) -> list[dict] | None:
    """verify/drift.py in the Python that has numpy (toolchain.json: pdk_python); None if it failed."""
    try:
        r = subprocess.run([pdk_config.pdk_python_exe(), str(Path(__file__).resolve().parent / "drift.py")], input=json.dumps({"cases": cases}), capture_output=True, text=True, timeout=300)
        return json.loads(r.stdout) if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return None


def run_magic_pex_cap(
    gds_path: Path,
    pdk: Path | None,
    *,
    diff_pair: tuple[str, str] | None = None,
    target_net: str | None = None,
    max_ff: int = 82,
) -> tuple[bool, int]:
    """Run real Magic parasitic extraction (`ext2spice cthresh 0`) and measure node/differential capacitance.

    Differential formula `C_diff = C_pn + C_p * C_n / (C_p + C_n)` from studies/trial_layout/tank_extract.py line 58.
    """
    caps = _magic_net_caps(gds_path, pdk)
    asked = [n.lower() for n in (diff_pair or (() if target_net is None else (target_net,)))]
    if not caps or any(not any(x == n for x, _ in caps) for n in asked):
        return False, -1                                         # a net that the extraction does not know was not measured

    if diff_pair is not None:
        pa, pb = diff_pair[0].lower(), diff_pair[1].lower()
        cpn = caps.get((pa, pb), 0.0)
        cp_gnd = sum(v for (x, y), v in caps.items() if x == pa and y != pb)
        cn_gnd = sum(v for (x, y), v in caps.items() if x == pb and y != pa)
        c_meas = cpn + (cp_gnd * cn_gnd / (cp_gnd + cn_gnd) if (cp_gnd + cn_gnd) > 0 else 0.0)
    elif target_net is not None:
        tn = target_net.lower()
        c_meas = sum(v for (x, _), v in caps.items() if x == tn)
    else:
        c_meas = sum(caps.values()) / 2.0

    c_ff_int = int(math.ceil(c_meas - 1e-9))
    return c_ff_int <= max_ff, max(0, c_ff_int)


def _ensure_spiceinit(pdk: Path, wd: Path) -> dict[str, str]:
    init_txt = pdk_config.spiceinit_content(pdk)
    (wd / ".spiceinit").write_text(init_txt, encoding="utf-8")
    home = os.environ.get("HOME")
    if home and Path(home).is_dir() and os.access(home, os.W_OK):
        spice_home = Path(home)
    else:
        spice_home = wd
    init_file = spice_home / ".spiceinit"
    if not init_file.is_file():
        init_file.write_text(init_txt, encoding="utf-8")
    return {**os.environ, "HOME": str(spice_home)}


def run_ngspice_stdout(pdk: Path | None, deck: str, timeout: int = 90) -> str | None:
    """Execute ngspice batch deck (e.g. .op / .ac / .noise) and return combined stdout/stderr."""
    exe = shutil.which("ngspice")
    if not exe or pdk is None:
        return None
    with tempfile.TemporaryDirectory(prefix="ng_op_") as td:
        wd = Path(td)
        env = _ensure_spiceinit(pdk, wd)
        sp_path = wd / "tb.sp"
        sp_path.write_text(deck.replace("__DIR__", str(wd)), encoding="utf-8")
        try:
            r = subprocess.run([exe, "-b", str(sp_path)], cwd=wd, env=env, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return None
        if r.returncode != 0:
            return None
        return r.stdout + "\n" + r.stderr


def run_ngspice_deck(pdk: Path | None, deck: str, out_name: str = "out.txt", timeout: int = 180) -> list[list[float]] | None:
    """Execute ngspice in batch mode with PDK OSDI models and parse wrdata table."""
    exe = shutil.which("ngspice")
    if not exe or pdk is None:
        return None
    with tempfile.TemporaryDirectory(prefix="ng_work_") as td:
        wd = Path(td)
        env = _ensure_spiceinit(pdk, wd)
        out_path = wd / out_name
        sp_path = wd / "tb.sp"
        sp_path.write_text(deck.replace("__OUT__", str(out_path)).replace("__DIR__", str(wd)), encoding="utf-8")
        try:
            r = subprocess.run([exe, "-b", str(sp_path)], cwd=wd, env=env, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return None
        if r.returncode != 0 or not out_path.is_file():
            return None
        rows: list[list[float]] = []
        for ln in out_path.read_text(encoding="utf-8", errors="replace").splitlines():
            parts = ln.split()
            if len(parts) >= 2:
                try:
                    rows.append([float(x) for x in parts])
                except ValueError:
                    continue
    return rows if rows else None


def measure_dco_waveform(rows: list[list[float]], tstop: float) -> dict[str, float | bool]:
    """Measure DCO frequency (LSQ fit over zero crossings), envelope ratio, oscillation flag, and mean I_DD.

    Source: studies/p0_inputs/sim/dco.py lines 211-237 (`zero_cross_freq`, `envelope`, `sim`).
    """
    # Envelope windows: [0.70*T, 0.80*T) and [0.90*T, 1.00*T] (studies/p0_inputs/sim/dco.py lines 230-231)
    mid_v = [r[1] - r[2] for r in rows if 0.70 * tstop <= r[0] < 0.80 * tstop]
    end_v = [r[1] - r[2] for r in rows if 0.90 * tstop <= r[0] <= tstop]
    a_mid = 0.5 * (max(mid_v) - min(mid_v)) if mid_v else 0.0
    a_end = 0.5 * (max(end_v) - min(end_v)) if end_v else 0.0
    # Sustained oscillation criterion: a_end > 50 mV and a_end >= 0.98 * a_mid (studies/p0_inputs/sim/dco.py line 235)
    osc = bool(a_end > 0.05 and a_end >= 0.98 * a_mid)

    late = [r for r in rows if r[0] > 0.5 * tstop]
    if not late:
        return {"f": 0.0, "amp": 0.0, "osc": False, "idd_a": 0.0}
    idd_a = sum(-r[3] for r in late) / len(late)

    ts: list[float] = []
    for i in range(len(late) - 1):
        v0 = late[i][1] - late[i][2]
        v1 = late[i + 1][1] - late[i + 1][2]
        if v0 < 0.0 <= v1 and v1 > v0:
            ts.append(late[i][0] - v0 * (late[i + 1][0] - late[i][0]) / (v1 - v0))
    if len(ts) < 4:
        return {"f": 0.0, "amp": a_end, "osc": False, "idd_a": idd_a}
    n = len(ts)
    mx = (n - 1) / 2.0
    my = sum(ts) / n
    denom = sum((k - mx) ** 2 for k in range(n))
    slope = sum((k - mx) * (ts[k] - my) for k in range(n)) / denom if denom > 0 else 0.0
    freq = (1.0 / slope) if slope > 0 else 0.0
    return {"f": freq, "amp": a_end, "osc": osc and freq > 0.0, "idd_a": idd_a}
