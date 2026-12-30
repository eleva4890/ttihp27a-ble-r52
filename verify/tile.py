"""Geometry checks of the finished tile (runs in the Python that has KLayout, called by run_top.py).

    tile.py format  <top.gds> <top.lef> <governance/tile.json>          rules of the shuttle's official precheck on the submission version
    tile.py blocks  <top.gds> <governance/connections.json>             every verified block is contained unchanged, at its place; nothing but coil and
                                                                        feed inside the coil keep-out; the unused outputs are tied to ground
    tile.py coil    <coil.gds> <governance/connections.json>            the coil is the one whose L and Q were computed
    tile.py shield  <bias.gds> <overhang in um> <net>                   light shield over the junctions of the hold node
    tile.py analog  <top.gds> <governance/connections.json> <out.gds>   analog part with net names, for the extraction of the wiring
Every command prints one JSON object."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import klayout.db as db

import pdk_config
import wiring

DRAWN = [(1, 0), (5, 0), (6, 0), (7, 0), (8, 0), (10, 0), (14, 0), (19, 0), (28, 0), (29, 0), (30, 0), (31, 0), (44, 0), (49, 0), (50, 0), (111, 0), (128, 0)]


def _place(b: dict) -> db.DTrans:
    v = db.DVector(*b["at_um"])
    return db.DTrans(db.DTrans.M90, v) if b["mirror_x"] else db.DTrans(v)


def _load(path: str) -> tuple[db.Layout, db.Cell]:
    ly = db.Layout()
    ly.read(path)
    tops = ly.top_cells()
    if len(tops) != 1:
        raise ValueError(f"{path}: {len(tops)} top cells")
    return ly, tops[0]


def lef_pins(text: str, top: str) -> tuple[list[float] | None, dict[str, list[tuple[str, tuple[float, ...]]]]]:
    m = re.search(rf"(?ms)^MACRO {re.escape(top)}\s*$(.*?)^END {re.escape(top)}\s*$", text)
    if not m:
        return None, {}
    s = re.search(r"SIZE (\S+) BY (\S+) ;", m[1])
    out: dict[str, list] = {}
    for p in re.finditer(r"(?ms)^\s*PIN (\S+)\s*$(.*?)^\s*END \1\s*$", m[1]):
        lay = None
        for ln in p[2].splitlines():
            f = ln.split()
            if f[:1] == ["LAYER"]:
                lay = f[1]
            elif f[:1] == ["RECT"]:
                out.setdefault(p[1], []).append((lay, tuple(float(x) for x in f[1:5])))
    return ([float(s[1]), float(s[2])] if s else None), out


def tile_format(gds: str, lef: str, rules: str) -> dict:
    r = json.loads(Path(rules).read_text(encoding="utf-8"))
    bad: list[str] = []
    ly, top = _load(gds)
    d = ly.dbu
    if top.name != r["top_cell"]:
        bad.append(f"top_cell:{top.name}")
    if any(re.search(r"[^A-Za-z0-9_$-]", c.name) for c in ly.each_cell()):
        bad.append("cell_name_characters")
    w, h = r["die_um"]
    strip = {tuple(int(x) for x in k.split("/")) for k in r["strip_before_submission"]}
    valid = {tuple(x) for x in r["valid_layers"]}
    used = {(li.layer, li.datatype) for li in ly.layer_infos() if not top.bbox_per_layer(ly.layer(li)).empty()}
    for x in sorted(used - valid - strip):
        bad.append(f"invalid_layer:{x[0]}/{x[1]}")
    for x in r["forbidden_layers"]:
        if tuple(x) in used:
            bad.append(f"forbidden_layer:{x[0]}/{x[1]}")
    bb = top.dbbox()
    if (round(bb.left, 3), round(bb.bottom, 3), round(bb.right, 3), round(bb.top, 3)) != (0.0, 0.0, w, h):
        bad.append(f"bounding_box:{bb}")
    bl = top.shapes(ly.layer(*r["boundary_layer"]))
    if not any(s.is_box() and s.dbbox() == db.DBox(0, 0, w, h) for s in bl.each()):
        bad.append("boundary_rectangle_missing")
    pin = db.Region(top.shapes(ly.layer(*r["pin_layer"]))).merged()
    metal = db.Region(top.begin_shapes_rec(ly.layer(*r["pin_metal"]))).merged()
    if not (pin - metal).is_empty():
        bad.append("pin_without_metal")
    size, lp = lef_pins(Path(lef).read_text(encoding="utf-8"), r["top_cell"]) if Path(lef).is_file() else (None, {})
    if size != [w, h]:
        bad.append(f"lef_size:{size}")
    for n in sorted(set(lp) - set(r["pins_um"]) - set(r["power"]["pins"])):
        bad.append(f"lef_extra_pin:{n}")
    for n, box in r["pins_um"].items():
        if lp.get(n) != [("Metal4", tuple(box))]:
            bad.append(f"lef_pin:{n}")
        if not (db.Region(db.DBox(*box).to_itype(d)) - pin).is_empty():
            bad.append(f"gds_pin:{n}")
    rects = [(n, b) for n, q in lp.items() for _, b in q]
    for n in r["power"]["pins"]:
        q = lp.get(n, [])
        if not q:
            bad.append(f"power_pin_missing:{n}")
        for lay, (x0, y0, x1, y1) in q:
            if lay != "Metal4" or x1 - x0 < r["power"]["min_width_um"] - 1e-9:
                bad.append(f"power_pin_width:{n}")
            if y0 > r["power"]["max_edge_distance_um"] or h - y1 > r["power"]["max_edge_distance_um"] or x0 < 0 or x1 > w or y0 < 0 or y1 > h:
                bad.append(f"power_pin_span:{n}")
            if not (db.Region(db.DBox(x0, y0, x1, y1).to_itype(d)) - pin).is_empty():
                bad.append(f"gds_power_pin:{n}")
    for i, (a, p) in enumerate(rects):
        for b, q in rects[i + 1:]:
            if a != b and p[0] <= q[2] and q[0] <= p[2] and p[1] <= q[3] and q[1] <= p[3]:
                bad.append(f"pins_touch:{a}:{b}")
    # analog pins: used ones touch metal 4 beside the pin, unused ones have no metal 4 within 0.5 um and no via 3 below (rule "Analog pin check")
    cut = db.Region(top.begin_shapes_rec(ly.layer(49, 0)))
    for n, box in r["pins_um"].items():
        if n.startswith("ua["):
            p = db.Region(db.DBox(*box).to_itype(d))
            touched = not (metal & (p.sized(int(0.5 / d)) - p.sized(int(0.1 / d)))).is_empty() or not (cut & p).is_empty()
            if touched != (n in r["analog_pins_used"]):
                bad.append(f"analog_pin:{n}")
    tiny = 0
    for li in ly.layer_infos():
        for s in top.shapes(ly.layer(li)).each():
            if (s.is_box() and s.box.area() == 0) or (s.is_polygon() and s.polygon.area() == 0):
                tiny += 1
    if tiny:
        bad.append(f"zero_area_shapes:{tiny}")
    return {"ok": not bad, "reasons": bad[:40], "pins": len(lp), "layers": len(used), "outline_nm": [int(round(1000 * bb.width())), int(round(1000 * bb.height()))], "outline_um2": round(bb.area(), 4), "die_um2": round(w * h, 4)}


def _reg(ly: db.Layout, top: db.Cell, lay) -> db.Region:
    return db.Region(top.begin_shapes_rec(ly.layer(*lay))).merged()


def coil_match(gds: str, conn: str) -> dict:
    """The coil equals the input of the field simulation that gave L and Q (governance/connections.json: coil_reference), apart from the listed cuts.

    Metals: exclusive-or empty.  Vias: the simulation knows plates instead of cut arrays, so the cuts are closed to plates first; their number has to agree as well.
    Resistor markers: exactly the listed rectangle.  No other layer may carry anything."""
    k = json.loads(Path(conn).read_text(encoding="utf-8"))["coil_reference"]
    rl, rt = _load(k["gds"])
    ly, top = _load(gds)
    bad: list[str] = []
    box = lambda b: db.Region(db.DBox(*b).to_itype(ly.dbu))   # noqa: E731
    if abs(ly.dbu - rl.dbu) > 1e-12:
        return {"ok": False, "reasons": ["database_unit"], "xor_um2": -1.0}
    seen, diff = set(), 0.0
    for key in [*k["metals"], *k["via_cuts"]]:
        lay = tuple(int(x) for x in key.split("/"))
        seen.add(lay)
        want, have = _reg(rl, rt, lay), _reg(ly, top, lay)
        for c in k["cuts"]:
            if key in c["layers"]:
                want -= box(c["box_um"])
        if key in k["via_cuts"]:
            if have.count() != k["via_cuts"][key]:
                bad.append(f"via_count:{key}:{have.count()}")
            g = round(k["via_gap_um"] / ly.dbu)
            have = have.sized(g).merged().sized(-g).merged()
        x = (want ^ have).merged()
        if not x.is_empty():
            diff += x.area() * ly.dbu**2
            bad.append(f"differs:{key}:{x.bbox().to_dtype(ly.dbu)}")
    for key in k["marker_layers"]:
        lay = tuple(int(x) for x in key.split("/"))
        seen.add(lay)
        if not (_reg(ly, top, lay) ^ box(k["marker_um"])).is_empty():
            bad.append(f"marker:{key}")
    for li in ly.layer_infos():
        lay = (li.layer, li.datatype)
        if lay not in seen and li.datatype not in (2, 25) and lay != pdk_config.PRBOUNDARY_LAYER and not _reg(ly, top, lay).is_empty():
            bad.append(f"other_layer:{li.layer}/{li.datatype}")
    return {"ok": not bad, "reasons": bad[:20], "xor_um2": round(diff, 3)}


def shield(gds: str, overhang_um: str, net: str) -> dict:
    """Area without shield metal in the box that contains every junction of the hold node, enlarged by the overhang.  `over_junction_um2` is the part of
    that area straight above a junction of the node: light that needs no reflection."""
    ly, top = _load(gds)
    d = ly.dbu
    seed = None
    for ml, name in ((lay, n) for n, lay in pdk_config.WIRING_LAYERS.items() if n.startswith("m")):
        li = ly.find_layer(ml[0], 25) if isinstance(ml, tuple) else ly.find_layer(ml, 25)
        for s in top.shapes(li).each() if li is not None else ():
            if s.is_text() and s.text.string == net:
                seed = [name, s.dtext.x, s.dtext.y]
    if seed is None:
        return {"ok": False, "reasons": ["net_label"]}
    metal1 = wiring._net_shapes(top, d, seed, ["m1", "m2", "m3", "m4"], [("m1", "v1", "m2"), ("m2", "v2", "m3"), ("m3", "v3", "m4")])["m1"]
    diff = (_reg(ly, top, pdk_config.ACTIVE_LAYER) - _reg(ly, top, pdk_config.POLY_LAYER)).merged()
    junction = diff.interacting(_reg(ly, top, pdk_config.CONTACT_LAYER) & metal1)
    if junction.is_empty():
        return {"ok": False, "reasons": ["no_junction"]}
    area = db.Region(junction.bbox().enlarged(round(float(overhang_um) / d), round(float(overhang_um) / d)))
    for lay in pdk_config.SHIELD_LAYERS:
        area -= _reg(ly, top, lay)
    area.merge()
    return {"ok": True, "reasons": [], "junctions": junction.count(), "uncovered_um2": round(area.area() * d * d, 2), "over_junction_um2": round((area & junction).area() * d * d, 3),
            "open": [str(p.bbox().to_dtype(d)) for p in sorted(area.each(), key=lambda p: -p.area())][:6]}


def _tied_low(ly: db.Layout, top: db.Cell, pins: dict[str, list[float]], names: list[str], strip_um: float = 14.0) -> list[str]:
    """Tile pins among `names` without a connection to the ground stripe through metals 3 and 4 inside the top strip of the tile"""
    d = ly.dbu
    bb = top.bbox()
    m3, v3, m4 = (_reg(ly, top, pdk_config.WIRING_LAYERS[n]) for n in ("m3", "v3", "m4"))
    full = m4
    clip = db.Region(db.Box(bb.left, bb.top - round(strip_um / d), bb.right, bb.top))
    m3, v3, m4 = (m3 & clip).merged(), v3 & clip, (m4 & clip).merged()
    at = [s.text for s in top.shapes(ly.layer(pdk_config.WIRING_LAYERS["m4"][0], 25)).each() if s.is_text() and s.text.string == "VGND"]
    if not at:
        return ["no_ground_label"]
    probe = db.Region(db.Box(at[0].x - 5, at[0].y - 5, at[0].x + 5, at[0].y + 5))
    got4, got3, area = m4.interacting(full.interacting(probe)), db.Region(), -1
    while area != got4.area() + got3.area():
        area = got4.area() + got3.area()
        got3 = m3.interacting(v3.interacting(got4)) + got3
        got4 = m4.interacting(v3.interacting(got3)) + got4
        got3.merge()
        got4.merge()
    return [n for n in names if not (db.Region(db.DBox(*pins[n]).to_itype(d)) - got4).is_empty()]


def blocks_match(gds: str, conn: str, rules: str) -> dict:
    c = json.loads(Path(conn).read_text(encoding="utf-8"))
    ly, top = _load(gds)
    bad: list[str] = []
    for name, b in c["blocks"].items():
        if not Path(b["gds"]).is_file():
            bad.append(f"missing:{name}")
            continue
        bl, bt = _load(b["gds"])
        tr = _place(b).to_itype(bl.dbu)
        box = db.Region(db.Box(tr * bt.bbox()).enlarged(10, 10))
        for lay in DRAWN:
            li = bl.find_layer(*lay)
            if li is None or bt.bbox_per_layer(li).empty():
                continue
            want = db.Region(bt.begin_shapes_rec(li)).merged().transformed(tr)
            have = db.Region(top.begin_shapes_rec_touching(ly.layer(*lay), box.bbox())).merged()
            if not (want - have).is_empty():
                bad.append(f"changed:{name}:{lay[0]}/{lay[1]}")
            if lay in ((1, 0), (5, 0)):                          # nothing extra on active and poly inside a block
                if not ((have & db.Region(db.Box(tr * bt.bbox()))) - want).is_empty():
                    bad.append(f"added:{name}:{lay[0]}/{lay[1]}")
    # active and poly outside the blocks: only the listed decoupling capacitors, and only in their boxes
    known = db.Region()
    for u in c["decoupling"]["units"]:
        known += db.Region(db.DBox(*u["box_um"]).to_itype(ly.dbu))
    for b in c["blocks"].values():
        if Path(b["gds"]).is_file():
            bl, bt = _load(b["gds"])
            known += db.Region(_place(b).to_itype(bl.dbu) * bt.bbox())
    for lay in (pdk_config.ACTIVE_LAYER, pdk_config.POLY_LAYER):
        loose = _reg(ly, top, lay) - known
        if not loose.is_empty():
            bad.append(f"loose:{lay[0]}/{lay[1]}:{loose.bbox().to_dtype(ly.dbu)}")
    # keep-out of the coil: only the coil itself and its feed.  A closed ring or a plate there would change L and Q without changing the netlist.
    k = c["coil_keepout"]
    zone = db.Region(db.DBox(*k["box_um"]).to_itype(ly.dbu))
    cl, ct = _load(c["blocks"]["coil"]["gds"])
    tr = _place(c["blocks"]["coil"]).to_itype(ly.dbu)
    feed = db.Region()
    for b in k["feed_um"].values():
        feed += db.Region(db.DBox(*b).to_itype(ly.dbu))
    for li in ly.layer_infos():
        lay = (li.layer, li.datatype)
        if li.datatype in (2, 25) or lay == pdk_config.PRBOUNDARY_LAYER:
            continue
        have = _reg(ly, top, lay) & zone
        i = cl.find_layer(*lay)
        if i is not None:
            have -= db.Region(ct.begin_shapes_rec(i)).merged().transformed(tr)
        if f"{lay[0]}/{lay[1]}" in k["feed_layers"]:
            have -= feed
        if not have.is_empty():
            bad.append(f"keepout:{lay[0]}/{lay[1]}:{have.bbox().to_dtype(ly.dbu)}")
    # The Q of the coil models contains two feed lines of 12 um on metals 2 to 4 over the whole length.  The netlist comparison is blind to resistance, so the drawn
    # lines have to fill their boxes on all three metals, with at least the listed number of vias between them.
    for n, b in k["feed_um"].items():
        r = db.Region(db.DBox(*b).to_itype(ly.dbu))
        for lay in k["feed_metals"]:
            gap = r - _reg(ly, top, tuple(int(x) for x in lay.split("/")))
            if not gap.is_empty():
                bad.append(f"feed_narrow:{n}:{lay}:{gap.bbox().to_dtype(ly.dbu)}")
        for lay, least in k["feed_via_min"][n].items():
            have = (_reg(ly, top, tuple(int(x) for x in lay.split("/"))) & r).count()
            if have < least:
                bad.append(f"feed_vias:{n}:{lay}:{have}")
    # outputs that the design does not use (uio_out, uio_oe, the rest of uo_out): the netlist comparison does not see them, so follow the metal to the ground stripe
    pins = json.loads(Path(rules).read_text(encoding="utf-8"))["pins_um"]
    must_tie = {n for n in pins if n.startswith(("uio_out", "uio_oe", "uo_out"))} - set(c["tile_pins"])
    if must_tie != set(c["tied_low"]):
        bad.append(f"tied_low_list:{sorted(must_tie ^ set(c['tied_low']))[:4]}")
    bad += [f"not_tied_low:{n}" for n in _tied_low(ly, top, pins, sorted(must_tie))]
    return {"ok": not bad, "reasons": bad[:40], "blocks": len(c["blocks"])}


def analog_part(gds: str, conn: str, out: str) -> dict:
    c = json.loads(Path(conn).read_text(encoding="utf-8"))
    ly, top = _load(gds)
    d = ly.dbu
    # the digital core and the coil with its feed are not part of this extraction (the coil model has its own capacitance)
    dig = c["blocks"]["dig"]
    dl, dt = _load(dig["gds"])
    drop = db.Region(_place(dig).to_itype(dl.dbu) * dt.bbox()) + db.Region(db.DBox(float(c["coil_keepout"]["box_um"][0]), 0.0, 1000.0, 1000.0).to_itype(d))
    marker = db.Region()
    for lay in pdk_config.MOM_MARKER_LAYERS:
        marker += db.Region(top.begin_shapes_rec(ly.layer(*lay)))
    wires = set(pdk_config.WIRING_LAYERS.values())
    keep = {}
    for li in ly.layer_infos():
        if (li.layer, li.datatype) in DRAWN:
            q = db.Region(top.begin_shapes_rec(ly.layer(li))).merged() - drop
            keep[li.layer, li.datatype] = q - marker if (li.layer, li.datatype) in wires else q
    o = db.Layout()
    o.dbu = d
    t = o.create_cell("tile_analog")
    for lay, q in keep.items():
        t.shapes(o.layer(*lay)).insert(q)
    n = 0
    for name, b in c["blocks"].items():
        if name in ("dig", "coil"):
            continue
        bl, bt = _load(b["gds"])
        tr = _place(b)
        for lay in (8, 10, 30, 50):
            li = bl.find_layer(lay, 25)
            if li is None:
                continue
            for s in bt.shapes(li).each():
                if s.is_text() and s.text.string in c["nets"][name]:
                    p = tr * db.DPoint(s.dtext.x, s.dtext.y)
                    t.shapes(o.layer(lay, 25)).insert(db.DText(re.sub(r"\W", "", c["nets"][name][s.text.string]), p.x, p.y))
                    n += 1
    o.write(out)
    return {"ok": n > 0, "labels": n}


if __name__ == "__main__":
    a = sys.argv[1:]
    print(json.dumps({"format": tile_format, "blocks": blocks_match, "analog": analog_part, "coil": coil_match, "shield": shield}[a[0]](*a[1:])))
