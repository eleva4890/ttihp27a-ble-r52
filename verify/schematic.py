"""Xschem drawings of the verified netlists, for reading.  Written from the same files that LVS compares with the layout, never by hand.

build(conn) -> {file name: text}: one sheet per block and one for the tile.  Pins are connected by net labels, not by drawn wires.  The digital core is
one symbol (its netlist gate.v has thousands of standard cells); the coil is one symbol with two pins.  No sheet refers to a file outside the set."""
from __future__ import annotations

from pathlib import Path
import re

HEAD = "v {xschem version=3.4.5 file_version=1.2}\nG {}\nK {%s}\nV {}\nS {}\nE {}\n"
TOP = "ttihp27a_ble"
MAX_PINS = 8


def _sym(name: str, pins: list[str], kind: str, note: str = "") -> str:
    """A box with its pins on the left and right side."""
    half = (len(pins) + 1) // 2
    h = max(20, 10 * half + 10)
    out = [HEAD % f'type={kind}\nformat="@name @pinlist @symname"\ntemplate="name=x1"\n']
    out.append(f"P 4 5 -60 {-h} 60 {-h} 60 {h} -60 {h} -60 {-h} {{}}\n")
    for k, p in enumerate(pins):
        left = k < half
        x, y = (-80 if left else 80), -h + 20 * (k if left else k - half) + 15
        out.append(f"L 4 {x} {y} {-60 if left else 60} {y} {{}}\nB 5 {x - 2.5} {y - 2.5} {x + 2.5} {y + 2.5} {{name={p} dir=inout}}\n")
        out.append(f"T {{{p}}} {-55 if left else 55} {y - 6} 0 {0 if left else 1} 0.2 0.2 {{}}\n")
    out.append(f"T {{@name}} -55 {-h - 18} 0 0 0.25 0.25 {{}}\nT {{{note or '@value'}}} -55 {h + 4} 0 0 0.18 0.18 {{}}\n")
    return "".join(out)


def _pin_xy(pins: int, k: int) -> tuple[int, int, bool]:
    half = (pins + 1) // 2
    h = max(20, 10 * half + 10)
    left = k < half
    return (-80 if left else 80), -h + 20 * (k if left else k - half) + 15, left


LAB = HEAD % 'type=label\nformat="*.alias @lab"\ntemplate="name=l1 lab=net"\n' + "B 5 -2.5 -2.5 2.5 2.5 {name=p dir=inout}\nT {@lab} 5 -6 0 0 0.2 0.2 {}\n"
LAB_L = HEAD % 'type=label\nformat="*.alias @lab"\ntemplate="name=l1 lab=net"\n' + "B 5 -2.5 -2.5 2.5 2.5 {name=p dir=inout}\nT {@lab} -5 -6 0 1 0.2 0.2 {}\n"


def _place(sym: str, name: str, x: int, y: int, nets: list[str], value: str) -> list[str]:
    safe = lambda s: re.sub(r"[{}\\\"]", "_", s)   # noqa: E731
    out = [f'C {{{sym}.sym}} {x} {y} 0 0 {{name={safe(name)} value="{safe(value)}"}}\n']
    for k, net in enumerate(nets):
        dx, dy, left = _pin_xy(len(nets), k)
        out.append(f"C {{{'lab_l' if left else 'lab_r'}.sym}} {x + dx} {y + dy} 0 0 {{name=l_{safe(name)}_{k} lab={safe(net)}}}\n")
    return out


def _subckts(text: str) -> dict[str, tuple[list[str], list[list[str]]]]:
    lines: list[str] = []
    for ln in text.splitlines():
        if ln.startswith("+") and lines:
            lines[-1] += " " + ln[1:]
        elif ln.strip() and not ln.lstrip().startswith("*"):
            lines.append(ln.strip())
    out: dict[str, tuple[list[str], list[list[str]]]] = {}
    cur = None
    for ln in lines:
        t = ln.split()
        if t[0].lower() == ".subckt":
            cur = t[1]
            out[cur] = ([x for x in t[2:] if "=" not in x], [])
        elif t[0].lower() == ".ends":
            cur = None
        elif cur and not t[0].startswith("."):
            out[cur][1].append(t)
    return out


def _device(t: list[str]) -> tuple[list[str], str, str]:
    """nets, model, value text of one netlist line"""
    plain = [x for x in t[1:] if "=" not in x]
    par = [x for x in t[1:] if "=" in x and x.split("=")[0].lower() in ("w", "l", "ng", "m", "r", "c")]
    return plain[:-1], plain[-1], " ".join([plain[-1], *par])


def build(conn: dict, read=lambda p: Path(p).read_text(encoding="utf-8", errors="replace")) -> dict[str, str]:
    files: dict[str, str] = {"lab_l.sym": LAB_L, "lab_r.sym": LAB}
    count: dict[str, int] = {}

    def sheet(cell: str, ports: list[str], devs: list[list[str]], subs: dict) -> None:
        out, x, y = [HEAD % ""], 0, 0
        out.append(f"T {{{cell}: {len(devs)} netlist lines, connected by net labels}} -80 -140 0 0 0.5 0.5 {{}}\n")
        for k, p in enumerate(ports):
            out.append(f"C {{port.sym}} {-420} {40 * k} 0 0 {{name=p{k} lab={p}}}\n")
        for t in devs:
            nets, model, value = _device(t)
            sym = model if model in subs else f"dev{len(nets)}"
            if sym.startswith("dev"):
                assert len(nets) <= MAX_PINS, t
                files.setdefault(sym + ".sym", _sym(sym, [f"{i + 1}" for i in range(len(nets))], "primitive"))
            out += _place(sym, t[0], x, y, nets, value)
            y += 120 + 10 * len(nets)
            if y > 2000:
                x, y = x + 520, 0
        files[cell + ".sch"] = "".join(out)
        count[cell] = len(devs)

    files["port.sym"] = HEAD % 'type=label\nformat="*.iopin @lab"\ntemplate="name=p1 lab=net"\n' \
        + "B 5 -2.5 -2.5 2.5 2.5 {name=p dir=inout}\nP 4 4 0 -8 40 -8 40 8 0 8 {}\nT {@lab} 45 -6 0 0 0.25 0.25 {}\n"
    top, x = [HEAD % "", f"T {{{conn['top_cell']}: the six blocks of the tile; nets as in governance/connections.json}} -200 -900 0 0 0.6 0.6 {{}}\n"], 0
    for name, b in conn["blocks"].items():
        cell, nets = b["cell"], conn["nets"][name]
        if "netlist" in b:
            subs = _subckts(read(b["netlist"]))
            ports = subs[cell][0]
            for sub, (sp, sd) in subs.items():
                files[sub + ".sym"] = _sym(sub, sp, "subcircuit")
                sheet(sub, sp, sd, subs)
        else:
            ports = list(nets)
            note = "standard-cell netlist gate.v, not drawn" if name == "dig" else "on-chip coil, metals 2 to 4"
            files[cell + ".sym"] = _sym(cell, [re.sub(r"\W", "_", p) for p in ports], "primitive", note)
        inst = re.sub(r"\W", "_", name)
        top += _place(cell, inst, x, 0, [nets[p] for p in ports], cell)
        x += 560
    for k, p in enumerate(conn["tile_pins"]):
        top.append(f"C {{port.sym}} {-600} {-600 + 40 * k} 0 0 {{name=t{k} lab={p}}}\n")
    dec = conn["decoupling"]
    for k, u in enumerate(dec["units"]):
        files.setdefault("dev4.sym", _sym("dev4", ["1", "2", "3", "4"], "primitive"))
        top += _place("dev4", f"decap{k}", x, 200 * k, [dec["others"], dec["gate"], dec["others"], dec["others"]],
                      f"{dec['device']} w={u['w_um']}u l={u['l_um']}u m={u['count']}")
    files[TOP + ".sch"] = "".join(top)
    return files
