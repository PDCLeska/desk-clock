"""The brass foot's CAM file for Makera Studio (2D only), from the model. 2026-12-12 (Amir): 4 mm brass, GLUED: no holes. Four cuts.

export/foot_cam/foot_brass.dxf   the 100 x 200 x 4 sheet lying long side left-right, origin = its front-left corner, seen
                                 from above; Z zero on its top. One setup. Layers, in cutting order:
   text             POCKET 0 -> 0.35, as Amir's Shiri bookmark                     engraving 30 deg x 0.2 (metal)
                    Gveret Levin (handwriting), every letter GROW = 0.03 bolder (David needed 0.13) all round: Studio keeps the bit's centre 0.19 inside the
                    outline (half the tip + the V at 0.35 deep: Amir's screenshot, 2026-12-12) and skips strokes under 0.39
   chamfer          contour ON the line, 0.5 deep                                  V-bit 90 deg
   facing           pocket 0 -> 1.0: the part under the clock, 4 -> 3 (Amir)       3.175 x 12 flat (metal)
   outline          contour OUTSIDE 0 -> 4.1, 4 tabs (at the layer `tabs`)         3.175 x 12 flat (metal)
   sheet, tabs      not cut
Run: python cad/footcam.py      (writes the DXF, reads it back, cuts it on a 0.05 grid and compares with the model)
"""
import math, os, sys
import ezdxf
import numpy as np
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build123d import Axis, Pos, Rot
from matplotlib.path import Path
from skimage.measure import find_contours
import clock as C

OUT = os.path.join(HERE, "..", "export", "foot_cam")
SHEET = (200.0, 100.0)
MX, MY = 2.0, 2.0                   # the foot's bounding box from the sheet's corner (Amir, 2026-12-12: into the corner, to save brass):
#                                     less than the bit, so no thin strip stays there; 6 stays behind it. Turned 180 deg: its
#                                     2 straight sides in the corner, the curve's hollow open to the leftover
BIT = 3.175                         # the outline bit
TIP, HALF = 0.2, math.radians(15)   # the engraving bit
THROUGH = C.FOOT_T + 0.1
FACE = C.FOOT_T - C.FOOT_H
R_TXT = TIP / 2 + C.FOOT_ENGRAVE * math.tan(HALF)     # half the engraved line's width at its depth
GROW = 0.03
PX = 0.01                           # the text's grid


def pts(wire, step=0.1):
    n = max(8, int(wire.length / step))
    return np.array([((wire @ (i / n)).X, (wire @ (i / n)).Y) for i in range(n)])


def text_outlines(foot, shift):
    """The font's letters, GROW bolder all round, and a fine mask of the font's own for the check."""
    z = C.FOOT_T - C.FOOT_ENGRAVE
    faces = [f for f in foot.faces().filter_by(Axis.Z) if abs(f.center().Z - z) < 0.01]
    W = [pts(w, 0.05) + shift for f in faces for w in [f.outer_wire()] + list(f.inner_wires())]
    lo = np.vstack(W).min(0) - 0.5; hi = np.vstack(W).max(0) + 0.5
    nx, ny = np.ceil((hi - lo) / PX).astype(int)
    gx, gy = np.meshgrid(lo[0] + (np.arange(nx) + .5) * PX, lo[1] + (np.arange(ny) + .5) * PX)
    P = np.c_[gx.ravel(), gy.ravel()]
    m = np.zeros(nx * ny, bool)
    for w in W:
        k = np.where((P >= w.min(0)).all(1) & (P <= w.max(0)).all(1))[0]
        m[k] ^= Path(np.vstack([w, w[:1]])).contains_points(P[k])          # holes flip back
    m = m.reshape(ny, nx)
    far = ndi.gaussian_filter((ndi.distance_transform_edt(~m) - ndi.distance_transform_edt(m)) * PX, 1.5)     # + outside
    to = lambda c: np.c_[lo[0] + (c[:-1:3, 1] + .5) * PX, lo[1] + (c[:-1:3, 0] + .5) * PX]
    return [(to(c), True) for c in find_contours(far, GROW)], (lo, m)


def build():
    foot = C.bottom_parts()[3]
    foot = Rot(0, 0, 180) * Pos(0, 0, -foot.bounding_box().min.Z) * foot             # its bottom at 0
    bb = foot.bounding_box()
    shift = np.array([MX - bb.min.X, MY - bb.min.Y])
    bot = foot.faces().sort_by(Axis.Z)[0]
    fy0, fy1 = C.foot_y()
    # the outline, corner points exact
    ol = []
    for e in bot.outer_wire().order_edges():
        n = 1 if e.geom_type.name == "LINE" else max(8, int(e.length / 0.25))
        ol += [(e @ (i / n)) for i in range(n)]
    ol = np.array([(p.X, p.Y) for p in ol]) + shift
    txt, mask = text_outlines(foot, shift)
    top, hid = MY + bb.size.Y, MX + C.FOOT_X0 + C.FOOT_W - C.FOOT_XL             # the 2 hidden edges: the tabs go there,
    tabs = [(18.0, top), (62.0, top), (hid, top - 14.5), (MX + bb.size.X, MY + C.FOOT_TOE_R)]     # only the toe's is on a seen edge
    ys = -C.foot_step_y() + shift[1]                             # turned 180: the part under the clock is above this line
    facing = [(0, ys), (hid + 2, ys), (hid + 2, top + 2), (0, top + 2)]      # 2 past the foot, inside the blank: the bit's round corners fall outside
    dense = []                                                   # the chamfer: the outline behind the clock, 0.6 into the faced part
    for a, b in zip(ol, np.roll(ol, -1, 0)):
        n = max(1, int(np.hypot(*(b - a)) / 0.1))
        dense += [a + (b - a) * i / n for i in range(n)]
    dense = np.array(dense)
    keep = dense[:, 1] < ys + 0.6
    k = np.where(keep & ~np.roll(keep, 1))[0]
    assert len(k) == 1, k
    cham = np.roll(dense, -k[0], 0)[: keep.sum()]
    cham = cham[sorted(set(range(0, len(cham), 3)) | {len(cham) - 1})]
    return dict(foot=foot, shift=shift, facing=facing, ys=ys, chamfer=cham, outline=ol, text=txt, mask=mask, tabs=tabs)


def write(G):
    os.makedirs(OUT, exist_ok=True)
    doc = ezdxf.new("R2010"); doc.units = ezdxf.units.MM
    m = doc.modelspace()
    for i, n in enumerate(("sheet", "text", "chamfer", "facing", "outline", "tabs")):
        doc.layers.add(n, color=(8, 6, 4, 5, 7, 2)[i])
    poly = lambda p, l, c=True: m.add_lwpolyline([tuple(map(float, q)) for q in p], close=c, dxfattribs={"layer": l})
    poly([(0, 0), (SHEET[0], 0), SHEET, (0, SHEET[1])], "sheet")
    for p, c in G["text"]:
        poly(p, "text", c)
    poly(G["chamfer"], "chamfer", False)
    poly(G["facing"], "facing")
    poly(G["outline"], "outline")
    for t in G["tabs"]:
        m.add_circle(t, 2.0, dxfattribs={"layer": "tabs"})
    f = os.path.join(OUT, "foot_brass.dxf")
    doc.saveas(f)
    only = ezdxf.new("R2010"); only.units = ezdxf.units.MM       # the letters alone, at the same place on the sheet (Amir, 2026-12-12)
    only.layers.add("text", color=6)
    for p, c in G["text"]:
        only.modelspace().add_lwpolyline([tuple(map(float, q)) for q in p], close=c, dxfattribs={"layer": "text"})
    only.saveas(os.path.join(OUT, "foot_brass_text.dxf"))
    return f


def check(G, f):
    """Cut the DXF on a grid, then compare with the model."""
    g = 0.05
    m = ezdxf.readfile(f).modelspace()
    nx, ny = int(112 / g), int(100 / g)
    X, Y = np.meshgrid((np.arange(nx) + .5) * g, (np.arange(ny) + .5) * g)
    P = np.c_[X.ravel(), Y.ravel()]
    inside = lambda p: Path(np.vstack([p, p[:1]])).contains_points(P).reshape(ny, nx)
    dist = lambda b: ndi.distance_transform_edt(b) * g
    get = lambda l: [np.array(e.get_points("xy")) for e in m.query(f'LWPOLYLINE[layer=="{l}"]')]
    circ = lambda l: [(e.dxf.center.x, e.dxf.center.y, e.dxf.radius) for e in m.query(f'CIRCLE[layer=="{l}"]')]
    D = np.zeros((ny, nx))                                       # the depth cut

    reg = np.pad(inside(get("facing")[0]), 80)                   # walls all round
    c = dist(reg) >= BIT / 2
    cut = (dist(~c) <= BIT / 2)[80:-80, 80:-80]
    D[cut] = FACE
    V = np.ones((ny, nx), bool)
    c_ = get("chamfer")[0]
    q = np.vstack([a + (b - a) * np.linspace(0, 1, max(2, int(np.hypot(*(b - a)) / g * 2)))[:, None] for a, b in zip(c_[:-1], c_[1:])])
    V[np.clip((q[:, 1] / g).astype(int), 0, ny - 1), np.clip((q[:, 0] / g).astype(int), 0, nx - 1)] = False
    D = np.maximum(D, C.FOOT_CH - dist(V))
    o = inside(get("outline")[0])
    path = np.pad(dist(np.pad(~o, 80, constant_values=True)), 0)          # outside the part: the bit's centre at BIT / 2
    centre = path >= BIT / 2
    cut = (dist(~centre) <= BIT / 2)[80:-80, 80:-80]             # everywhere the bit can reach from outside
    out_left = ~o & ~cut                                         # corners the round bit leaves
    # the model
    M = np.where(Y > G["ys"], FACE, np.maximum(0, C.FOOT_CH - dist(o)))
    err = np.where(o, np.minimum(D, C.FOOT_T) - M, 0)
    edge = ndi.maximum_filter(M, 5) - ndi.minimum_filter(M, 5) > 0.15      # the grid's own blur on walls
    bad = (np.abs(err) > 0.08) & ~edge
    v = G["foot"].volume
    simv = ((C.FOOT_T - np.minimum(D, C.FOOT_T)) * o).sum() * g * g
    print(f"  cut on a grid vs the model: {bad.sum() * g * g:.2f} mm2 wrong; volume {simv:.0f} vs {v:.0f} mm3")
    ys_, xs_ = np.where(out_left)
    print(f"  the round bit leaves {out_left.sum() * g * g:.2f} mm2 outside the outline, at x {xs_.min() * g:.1f}..{xs_.max() * g:.1f}, "
          f"y {ys_.min() * g:.1f}..{ys_.max() * g:.1f}" if len(xs_) else "  outline corners all reached")
    b0, b1 = G["outline"].min(0), G["outline"].max(0)
    print(f"  foot on the sheet: x {b0[0]:.1f}..{b1[0]:.1f}, y {b0[1]:.1f}..{b1[1]:.1f} of {SHEET[0]:.0f} x {SHEET[1]:.0f}")
    # the text: what the bit cuts against the letters
    lo, mk = G["mask"]
    gx, gy = np.meshgrid(lo[0] + (np.arange(mk.shape[1]) + .5) * PX, lo[1] + (np.arange(mk.shape[0]) + .5) * PX)
    Q = np.c_[gx.ravel(), gy.ravel()]; reg = np.zeros(len(Q), bool)
    for p in get("text"):
        reg ^= Path(np.vstack([p, p[:1]])).contains_points(Q)
    reg = reg.reshape(mk.shape)
    centre = ndi.distance_transform_edt(reg) * PX >= R_TXT       # where Studio puts the bit's centre (the screenshot)
    cutt = ndi.distance_transform_edt(~centre) * PX <= R_TXT     # what the bit then takes at the top
    far = ndi.distance_transform_edt(~mk) * PX
    e8 = np.ones((3, 3)); n0, n1, n2 = (ndi.label(q, e8)[1] for q in (mk, cutt, centre))
    print(f"  text: {n0} pieces in the font, {n2} toolpaths, {n1} pieces after the cut (all three the same = whole letters, none run together); x {lo[0] + .5:.1f}..{lo[0] + mk.shape[1] * PX - .5:.1f}")
    print(f"  text: {len(get('text'))} outlines, the bit's cut {2 * R_TXT:.2f} wide; {100 * (cutt & mk).sum() / mk.sum():.0f} % of the "
          f"letters cut, at most {far[cutt].max():.2f} outside them")
    return bad.sum() * g * g < 1 and n0 == n1 == n2, cutt, centre


if __name__ == "__main__":
    G = build()
    f = write(G)
    print("wrote", os.path.abspath(f))
    ok, cutt, centre = check(G, f)
    print("ALL OK" if ok else "PROBLEM")
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    m = ezdxf.readfile(f).modelspace()
    col = dict(sheet="#888", facing="#2667c9", text="#b02a9d",
               chamfer="#0aa", outline="#111", tabs="#e09a00")
    fig, (a, b) = plt.subplots(1, 2, figsize=(15, 5.6), width_ratios=(1.7, 1))
    for e in m:
        l = e.dxf.layer
        for x in (a, b):
            if e.dxftype() == "CIRCLE":
                x.add_patch(plt.Circle((e.dxf.center.x, e.dxf.center.y), e.dxf.radius, fill=l == "tabs", color=col[l], lw=1.2))
            else:
                p = np.array(e.get_points("xy")); p = np.vstack([p, p[:1]]) if e.closed else p
                x.plot(p[:, 0], p[:, 1], color=col[l], lw=2.2 if l == "chamfer" else .8 if l == "text" else 1.3)
    a.set_xlim(-3, 203); a.set_ylim(-4, 103); a.set_aspect("equal")
    f_ = np.array(G["facing"]); a.fill(np.clip(f_[:, 0], 0, 200), f_[:, 1], color="#2667c9", alpha=.28, zorder=2)
    o = [q for q in G["outline"]]
    a.fill([0, 200, 200, 0], [0, 0, 100, 100], color="#e8c76a", alpha=.35, zorder=0); a.fill(*zip(*o), color="#c9a13b", alpha=.6, zorder=1)
    a.text(40, 80, "FACE 1 mm off\n(under the clock, glue)", ha="center", fontsize=10); a.text(150, 50, "left for the next project", ha="center", fontsize=11)
    a.text(96, 88, "clamp", ha="center", fontsize=10, color="#777"); a.text(125, 12, "clamp", ha="center", fontsize=10, color="#777")
    a.axvline(MX + 100 + BIT, color="#2a9d5c", ls="--", lw=1)
    a.set_title("The 100 x 200 sheet from above; zero = front-left corner. Yellow = tabs")
    lo, mk = G["mask"]
    ext = (lo[0], lo[0] + mk.shape[1] * PX, lo[1], lo[1] + mk.shape[0] * PX)
    b.clear(); b.imshow(np.where(cutt, np.where(mk, .35, .6), 1.0), extent=ext, origin="lower", cmap="copper", vmin=0, vmax=1.25)
    b.set_title("The text as the bit will cut it (seen from behind the clock)"); b.contour(mk, [.5], extent=ext, origin="lower", colors="w", linewidths=.5); b.axis("off")
    fig.savefig(os.path.join(HERE, "..", "docs", "foot_brass_cam.png"), dpi=95, bbox_inches="tight")
    fig, a = plt.subplots(figsize=(13, 4.6))                     # the letters large: the cut and the bit's path
    a.imshow(np.where(cutt, .3, 1.0), extent=ext, origin="lower", cmap="copper", vmin=0, vmax=1.25)
    a.contour(centre, [.5], extent=ext, origin="lower", colors="#8cf", linewidths=.7)
    a.axis("off"); a.set_title("Dark = cut in the brass. Blue = the bit's path, whole in every letter")
    fig.savefig(os.path.join(HERE, "..", "docs", "foot_text_pocket.png"), dpi=85, bbox_inches="tight")
