"""Series resistance that the drawn tank wiring adds to the coil (finding I5-13), from the GDS alone.

Square grid of cells on metals 1 to 4 with one resistor per via cut; the loads named in governance/rf_wiring.json (coarse bank, transistor pair, fine bank)
draw their share of the coil current, the coil lead is the reference.  Result: P / I^2 of both tank nets in ohm at 25 C.  numpy only.
Checked against a direct sparse solver on the same grid (0.2 um cells: 0.507 ohm, 0.1 um cells: 0.51 ohm).
"""
from __future__ import annotations

from pathlib import Path

import klayout.db as db
import numpy as np

import pdk_config


def _net_shapes(top, dbu: float, seed: list, metals: list[str], vias: list[tuple[str, str, str]]) -> dict[str, db.Region]:
    """Shapes of the net under the seed point, followed through the vias; the inside of capacitor markers does not count as wiring."""
    ly = top.layout()
    marker = db.Region()
    for lay in pdk_config.MOM_MARKER_LAYERS:
        marker += db.Region(top.begin_shapes_rec(ly.layer(*lay)))
    marker.merge()
    get = lambda n: db.Region(top.begin_shapes_rec(ly.layer(*pdk_config.WIRING_LAYERS[n]))).merged()   # noqa: E731
    reg = {m: get(m) - marker for m in metals}
    cut = {v: get(v) for _, v, _ in vias}
    got = {m: db.Region() for m in metals}
    lay, x, y = seed
    got[lay] = reg[lay].interacting(db.Region(db.DBox(x - 0.05, y - 0.05, x + 0.05, y + 0.05).to_itype(dbu)))
    area = -1
    while area != sum(r.area() for r in got.values()):
        area = sum(r.area() for r in got.values())
        for lo, v, hi in vias:
            for s, d in ((lo, hi), (hi, lo)):
                got[d] = (got[d] + reg[d].interacting(cut[v].interacting(got[s]))).merged()
    return got


def write_without_mom(gds: Path, out: Path) -> None:
    """Copy of the layout without the metal inside the capacitor markers (what is left is wiring)."""
    ly = db.Layout()
    ly.read(str(gds))
    top = ly.top_cell()
    top.flatten(-1, True)
    marker = db.Region()
    for lay in pdk_config.MOM_MARKER_LAYERS:
        marker += db.Region(top.begin_shapes_rec(ly.layer(*lay)))
    marker.merge()
    for lay in pdk_config.WIRING_LAYERS.values():
        li = ly.layer(*lay)
        left = db.Region(top.begin_shapes_rec(li)).merged() - marker
        texts = [s.text for s in top.shapes(li).each() if s.is_text()]
        top.shapes(li).clear()
        top.shapes(li).insert(left)
        for x in texts:
            top.shapes(li).insert(x)
    for lay in pdk_config.MOM_MARKER_LAYERS:
        top.shapes(ly.layer(*lay)).clear()
    ly.write(str(out))


def series_resistance(gds: Path, spec: dict, h: float = 0.2) -> tuple[float, dict[str, float]] | None:
    """(total ohm, ohm per net), or None if a load or the coil lead is not connected to its net."""
    ly = db.Layout()
    ly.read(str(gds))
    tops = ly.top_cells()
    if len(tops) != 1:
        return None
    top, dbu = tops[0], ly.dbu
    metals = ["m1", "m2", "m3", "m4"]
    vias = [("m1", "v1", "m2"), ("m2", "v2", "m3"), ("m3", "v3", "m4")]
    bb = top.dbbox()
    nx, ny = int(np.ceil(bb.width() / h)), int(np.ceil(bb.height() / h))
    out: dict[str, float] = {}
    for net, s in spec["nets"].items():
        got = _net_shapes(top, dbu, s["seed"], metals, vias)
        on = np.zeros((len(metals), nx, ny), bool)
        lim = lambda v, o, n: min(n, max(0, int(np.ceil((v * dbu - o) / h - 0.5 - 1e-6))))   # noqa: E731
        for k, m in enumerate(metals):
            for t in got[m].decompose_trapezoids_to_region().each():
                b = t.bbox()
                on[k, lim(b.left, bb.left, nx):lim(b.right, bb.left, nx), lim(b.bottom, bb.bottom, ny):lim(b.top, bb.bottom, ny)] = True
        idx = np.full(on.shape, -1)
        idx[on] = np.arange(int(on.sum()))
        ea, eb, eg = [], [], []
        for k, m in enumerate(metals):
            for a, b in ((idx[k, :-1], idx[k, 1:]), (idx[k, :, :-1], idx[k, :, 1:])):
                q = (a >= 0) & (b >= 0)
                ea.append(a[q])
                eb.append(b[q])
                eg.append(np.full(int(q.sum()), 1.0 / pdk_config.SHEET_OHM[m]))
        for k, (lo, v, hi) in enumerate(vias):
            c = db.Region(top.begin_shapes_rec(ly.layer(*pdk_config.WIRING_LAYERS[v]))).merged() & got[lo] & got[hi]
            pts = np.array([(p.bbox().center().x, p.bbox().center().y) for p in c.each()], float).reshape(-1, 2) * dbu
            ix = np.clip(((pts[:, 0] - bb.left) / h).astype(int), 0, nx - 1)
            iy = np.clip(((pts[:, 1] - bb.bottom) / h).astype(int), 0, ny - 1)
            a, b = idx[k][ix, iy], idx[k + 1][ix, iy]
            q = (a >= 0) & (b >= 0)
            ea.append(a[q])
            eb.append(b[q])
            eg.append(np.full(int(q.sum()), 1.0 / pdk_config.VIA_OHM))
        ea, eb, eg = np.concatenate(ea), np.concatenate(eb), np.concatenate(eg)
        n = int(on.sum())

        def cells(port: list) -> np.ndarray:
            lay, x0, y0, x1, y1 = port[:5]
            q = idx[metals.index(lay)][max(0, round((x0 - bb.left) / h)):round((x1 - bb.left) / h), max(0, round((y0 - bb.bottom) / h)):round((y1 - bb.bottom) / h)]
            return q[q >= 0]

        b = np.zeros(n)
        w_sum = sum(p[5] for p in s["loads"])
        for p in s["loads"]:
            c = cells(p)
            if not len(c):
                return None
            np.add.at(b, c, p[5] / w_sum / len(c))
        lead = np.concatenate([cells(p) for p in s["lead"]])
        if not len(lead):
            return None
        ref = np.zeros(n)
        ref[lead] = 1e4
        diag = ref + np.bincount(ea, eg, n) + np.bincount(eb, eg, n)
        inv = 1.0 / np.maximum(diag, 1e-9)

        # conjugate gradients; preconditioner = diagonal + exact solution on aggregates of 2 x 2 um per metal
        q3, qx, qy = np.nonzero(on)
        f_ = max(1, int(round(2.0 / h)))
        _, agg = np.unique(((q3 * (nx // f_ + 1)) + qx // f_) * (ny // f_ + 1) + qy // f_, return_inverse=True)
        nc = int(agg.max()) + 1
        A = np.zeros((nc, nc))
        np.add.at(A, (agg[ea], agg[ea]), eg)
        np.add.at(A, (agg[eb], agg[eb]), eg)
        np.add.at(A, (agg[ea], agg[eb]), -eg)
        np.add.at(A, (agg[eb], agg[ea]), -eg)
        A[np.arange(nc), np.arange(nc)] += np.bincount(agg, ref, nc) + 1e-9
        Ai = np.linalg.inv(A)

        def pre(x: np.ndarray) -> np.ndarray:
            return inv * x + (Ai @ np.bincount(agg, x, nc))[agg]

        v, r = np.zeros(n), b.copy()
        z = pre(r)
        d, rz, last = z.copy(), float(r @ z), 0.0
        for it in range(1, 4001):
            f = eg * (d[ea] - d[eb])
            q = ref * d + np.bincount(ea, f, n) - np.bincount(eb, f, n)
            a = rz / float(d @ q)
            v += a * d
            r -= a * q
            z = pre(r)
            rz, old = float(r @ z), rz
            d = z + (rz / old) * d
            if it % 20 == 0:
                now = float(b @ v)
                if abs(now - last) < 2e-4 * now and float(np.abs(r).sum()) < 0.02:
                    break
                last = now
        else:
            return None                                          # a load without a path to the lead never converges
        out[net] = float(b @ v)
    return sum(out.values()), out


def main() -> None:
    import json
    import sys

    if sys.argv[1] == "flat":
        ly = db.Layout()
        ly.read(sys.argv[2])
        tops = ly.top_cells()
        if len(tops) == 1:
            tops[0].flatten(-1, True)
            ly.write(sys.argv[3])
        print(json.dumps({"top": tops[0].name if len(tops) == 1 else None}))
    elif sys.argv[1] == "strip":
        write_without_mom(Path(sys.argv[2]), Path(sys.argv[3]))
        print(json.dumps({"ok": True}))
    else:
        got = series_resistance(Path(sys.argv[2]), json.loads(Path(sys.argv[3]).read_text(encoding="utf-8")))
        print(json.dumps({"ohm": got[0] if got else None, "nets": got[1] if got else {}}))


if __name__ == "__main__":
    main()
