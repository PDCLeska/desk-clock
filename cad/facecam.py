"""The maple face on the Carvera Air: two setups, flipped on the Carvera's 4 mm pins (the wave machine's ringcam.py).

  Setup 1, FRONT up (the full blank, Z zero on its top):  the topography (engraving bit), the window chamfer and the
                     outside chamfer (90 deg V-bit, 2D Contour ON the line), front witness squares, test lines on the
                     blank's end, the 2 pin holes (through + 2.5 into the MDF).
  Flip about the pin line (the blank's long centre line), pins in, front down on paper on the MDF.
  Setup 2, BACK up (Z zero on the MDF):  face the back down to 8.7 inside a circle (the wave machine's facing pocket),
                     back witness squares, the glass pocket (floor at Z 2.5 = an exact lip), the window through, the
                     outline through last with tabs at the blank's ends.

Face frame (u right, v up, seen from the front, the screen's centre at 0, 0) -> blank frame (x along the long side,
y across, centre 0): x = v, y = -u (the face stands along the blank: the grain runs up the clock).
Bed frame: origin at the blank's front-left corner, the XY zero of both setups (re-zero only Z after the flip).
Run:  python cad/facecam.py [check] [export]
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import clock as C

# ---------------------------------------------------------------- blank (maple, Amir 2026-11-30)
L, W = 254.0, 139.7                 # 10 x 5.5 in; the width measured 139.7
BT = 19.33                          # measured 19.25-19.33: the thickest, so the facing starts above the wood
T = C.T                             # 8.7
FACE_OFF = BT - T

# ---------------------------------------------------------------- tools, pins, cuts
TOOL_D = 3.175                      # Spiral 'O' single flute 3.175 x 25: setup 1 (pins, front witness)
BACK_D = 6.0                        # 6 mm flat, 22 flute: all of setup 2 (facing, back witness, pocket, window, outline; Amir 2026-11-30)
NUT_R = 8.0                         # the collet nut's radius: over the facing's wall when the outline is cut
STICKOUT = 24.0                     # each bit out of the collet: the pin holes go 21.8 deep; in setup 2 the nut passes over the
                                    # facing wall (full 19.3) while the outline cuts through, so the 6 mm needs 24 too
ENGRAVE_D = 0.4                     # the engraving bit, ~0.3 wide at 0.4 (the backgammon map)
PIN_D, PIN_FIT = 4.0, 0.1           # holes Ø4.1: as the wave machine's plywood test (Amir checked, 2026-11-30)
PIN_X = (-80.0, 90.0)               # on the flip line, not symmetric: only the right turn fits
PIN_INTO = 2.5
THROUGH = 0.3                       # through cuts go this far into the MDF
TAB_W, TAB_H = 3.0, 1.0             # Amir's ~3 x 1
TAB_A = (70.0, 110.0, 250.0, 290.0)  # face angles (deg): 2 at the top, 2 at the bottom = the blank's ends, never its thin sides
FACE_OUT = BACK_D + 1.5             # the facing follows the outline 7.5 outside it (covers the outline cut);
FACE_R = C.R + FACE_OUT             # its round part r 74.5. Was a circle: it missed the square corner (Amir, 2026-11-30)
ISLAND_R = C.WIN_R - BACK_D - 0.5  # the middle is never faced (Amir, 2026-11-30): green+orange ring, then orange+island ring to the
                                    # pocket floor (the band under the window cut too), the window 2.8 through: the disc drops out
WIT = [(-88.0, 45.0), (88.0, -45.0)]          # witness windows (blank frame), opposite corners outside the facing circle
WIT_FRONT, WIT_FRONT_D = 8.0, 10.0            # setup 1, from the front
WIT_BACK, WIT_BACK_D = 8.0, 12.3              # setup 2, from the blank's top (full thickness there): they meet 3 deep
TEST_X = -108.0                     # engraving test lines on the blank's left end (x), before the face: burn and width check


def blank_xy(u, v):
    return v, -u


def bed(x, y, setup):
    return (x + L / 2, (y if setup == 1 else -y) + W / 2)


def fbed(u, v, setup):
    return bed(*blank_xy(u, v), setup)


def outline_pts(off=0.0):
    """The clock's outline in the face frame as (u, v, bulge): circle 270 deg CCW from the right, the flat bottom,
    the rounded square corner, up the right side. off > 0: grown outward by off (the facing's edge)."""
    r, c, R = C.R, C.CR, C.R + off
    return [(R, 0.0, math.tan(math.radians(270) / 4)), (0.0, -R, 0.0), (r - c, -R, math.tan(math.radians(90) / 4)),
            (R, -r + c, 0.0)]


def rdp(p, eps):
    """Ramer-Douglas-Peucker: fewer points, same line within eps."""
    if len(p) < 3:
        return p
    a, b = p[0], p[-1]
    ab = b - a
    n = np.hypot(*ab)
    d = np.abs(ab[0] * (p - a)[:, 1] - ab[1] * (p - a)[:, 0]) / n if n > 1e-9 else np.hypot(*(p - a).T)
    i = int(np.argmax(d))
    if d[i] > eps:
        return np.vstack([rdp(p[:i + 1], eps)[:-1], rdp(p[i:], eps)])
    return np.array([a, b])


def topo_lines():
    import topo
    _, lines, *_ = topo.face_lines("pick")
    return [rdp(np.asarray(p), 0.02) for _, p in lines]


def tab_xy(a, setup):
    """A tab's centre on the outline's tool path (outside the outline by half the bit)."""
    rr = C.R + BACK_D / 2
    u, v = rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a))
    if u > 0 and v < 0:                     # the square corner: the flat bottom (or the straight right side)
        u, v = (u, -rr) if -v > u else (rr, v)
    return fbed(u, v, setup)


def check():
    ok = True
    flag = lambda cnd: "ok" if cnd else "PROBLEM"
    reach = C.R + BACK_D
    print(f"Blank {L:.0f} x {W:.1f} x {BT:.2f}; face Ø{2 * C.R:.0f} x {T}, window Ø{2 * C.WIN_R:.0f}, "
          f"pocket Ø{2 * C.POCKET_R:.1f} x {C.POCKET_D:.1f} (floor at Z {T - C.POCKET_D:.1f})")
    print(f"  sides: the face {(W - 2 * C.R) / 2:.2f} in from them, the outline cut {reach - W / 2:.2f} past: tabs at the ends only  "
          f"{flag(W - 2 * C.R >= 2)}"); ok &= W - 2 * C.R >= 2
    print(f"  facing: {FACE_OFF:.2f} off the back inside r {FACE_R:.1f} ({FACE_R - W / 2:.1f} past the sides), "
          f"~{math.pi * FACE_R ** 2 * FACE_OFF / 1000 * 0.95:.0f} cm3  {flag(FACE_OFF >= 0)}")
    t_min = math.pi * FACE_R ** 2 * 0.95 * FACE_OFF / (2.5 * 1.5 * 1500)
    print(f"    ~{t_min:.0f} min with the 6 mm at 2.5 stepover x 1.5 per pass x 1500 mm/min (Studio's hardwood preset may differ)")
    pr = (PIN_D + PIN_FIT) / 2
    out = min(abs(p) for p in PIN_X) - pr - FACE_R
    edge = L / 2 - max(abs(p) for p in PIN_X) - pr
    wrong = min(abs(-a - b) for a in PIN_X for b in PIN_X)
    print(f"Pins Ø{PIN_D + PIN_FIT:.1f} at bed X {bed(PIN_X[0], 0, 1)[0]:.1f} / {bed(PIN_X[1], 0, 1)[0]:.1f}, Y {W / 2:.2f}, "
          f"{BT + PIN_INTO:.1f} deep: to the facing {out:.1f}, blank end {edge:.1f}, wrong turn {wrong:.0f} off  "
          f"{flag(out >= 3 and edge >= 5 and wrong >= 3)}"); ok &= out >= 3 and edge >= 5 and wrong >= 3
    print(f"  stick-out {STICKOUT:.0f}: the collet {STICKOUT - BT - PIN_INTO:.1f} above the blank at the pins' bottom, "
          f"{STICKOUT - BT - THROUGH:.1f} at the outline's  {flag(STICKOUT - BT - PIN_INTO >= 1.5)}")
    ok &= STICKOUT - BT - PIN_INTO >= 1.5
    nut = STICKOUT - THROUGH - BT
    print(f"  setup 2, 6 mm: the nut (r {NUT_R:.0f}) reaches r {C.R + BACK_D / 2 + NUT_R:.1f} past the facing r {FACE_R:.1f}; "
          f"it rides {nut:.1f} above the full blank at the outline's bottom  {flag(nut >= 2)}"); ok &= nut >= 2
    wo = min(max(abs(x), abs(y)) for x, y in WIT) - WIT_FRONT / 2 - FACE_R
    we = min(min(L / 2 - abs(x), W / 2 - abs(y)) for x, y in WIT) - WIT_FRONT / 2
    wp = min(math.hypot(x - p, y) for x, y in WIT for p in PIN_X) - WIT_FRONT / 2 * 1.42 - pr
    ov = WIT_FRONT_D + WIT_BACK_D - BT
    print(f"Witness: front {WIT_FRONT:.0f} sq x {WIT_FRONT_D:.0f}, back {WIT_BACK:.0f} sq x {WIT_BACK_D}: meet {ov:.1f}; "
          f"to the facing {wo:.1f}, blank edge {we:.1f}, pins {wp:.1f}  {flag(ov > 1 and wo >= 3 and we >= 3 and wp >= 3)}")
    ok &= ov > 1 and wo >= 3 and we >= 3 and wp >= 3
    tst = TEST_X - 12, TEST_X + 12
    print(f"Test lines x {tst[0]:.0f}..{tst[1]:.0f}: blank end {L / 2 + tst[0]:.0f}, pin {abs(PIN_X[0] - tst[1]) - pr:.1f}, "
          f"witness {abs(WIT[0][0] - tst[1]) - WIT_FRONT / 2:.1f}  {flag(L / 2 + tst[0] >= 5 and abs(PIN_X[0] - tst[1]) - pr >= 3)}")
    lines = topo_lines()
    n_pts = sum(len(p) for p in lines)
    lmm = sum(float(np.sum(np.hypot(*np.diff(p, axis=0).T))) for p in lines)
    print(f"Topography: {len(lines)} lines, {lmm / 1000:.2f} m, {n_pts} points; engraving bit {ENGRAVE_D} deep")
    print("ALL OK" if ok else "PROBLEMS")
    return ok


def export():
    import ezdxf
    out = os.path.join(ROOT, "export", "face_cam")
    os.makedirs(out, exist_ok=True)
    blank = [(0, 0), (L, 0), (L, W), (0, W)]

    def new(layers):
        doc = ezdxf.new(units=ezdxf.units.MM); msp = doc.modelspace()
        for n in layers:
            doc.layers.add(n)
        msp.add_lwpolyline(blank, close=True, dxfattribs={"layer": "blank"})
        return doc, msp

    def circle(msp, xy, r, layer):
        msp.add_circle(xy, r, dxfattribs={"layer": layer})

    def sq(msp, x, y, a, s, layer):
        msp.add_lwpolyline([bed(x + dx * a / 2, y + dy * a / 2, s) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                           close=True, dxfattribs={"layer": layer})

    def outline(msp, s, layer, off=0.0):
        sign = 1 if s == 1 else -1          # setup 1 is a turn, setup 2 a mirror: the arcs run the other way
        pts = [(*fbed(u, v, s), 0, 0, sign * b) for u, v, b in outline_pts(off)]
        msp.add_lwpolyline(pts, format="xyseb", close=True, dxfattribs={"layer": layer})

    def pins(msp, s):
        for p in PIN_X:
            circle(msp, bed(p, 0, s), (PIN_D + PIN_FIT) / 2, "pins")

    # ---- setup 1: front up
    doc, msp = new(("blank", "pins", "witness", "test_engrave", "test_chamfer", "topo", "chamfer_window", "chamfer_outline"))
    pins(msp, 1)
    for x, y in WIT:
        sq(msp, x, y, WIT_FRONT, 1, "witness")
    for k in range(5):                     # 5 lines 1.0 apart (the topography's closest), then one V-bit line
        y = -10 + k * 1.0
        msp.add_lwpolyline([bed(TEST_X - 12, y, 1), bed(TEST_X + 12, y, 1)], dxfattribs={"layer": "test_engrave"})
    msp.add_lwpolyline([bed(TEST_X - 12, 8, 1), bed(TEST_X + 12, 8, 1)], dxfattribs={"layer": "test_chamfer"})
    for p in topo_lines():
        msp.add_lwpolyline([fbed(u, v, 1) for u, v in p], dxfattribs={"layer": "topo"})
    circle(msp, fbed(0, 0, 1), C.WIN_R, "chamfer_window")
    outline(msp, 1, "chamfer_outline")
    doc.saveas(os.path.join(out, "face_1_front.dxf"))

    doc, msp = new(("blank", "pins")); pins(msp, 1)
    doc.saveas(os.path.join(out, "face_pins.dxf"))

    # ---- setup 2: back up
    doc, msp = new(("blank", "pins", "facing", "witness", "pocket", "island", "window", "outline", "tabs"))
    pins(msp, 2)
    outline(msp, 2, "facing", FACE_OUT)
    for x, y in WIT:
        sq(msp, x, y, WIT_BACK, 2, "witness")
    circle(msp, fbed(0, 0, 2), C.POCKET_R, "pocket")
    circle(msp, fbed(0, 0, 2), ISLAND_R, "island")
    circle(msp, fbed(0, 0, 2), C.WIN_R, "window")
    outline(msp, 2, "outline")
    for a in TAB_A:                         # where to put the tabs in Studio (marks only)
        x, y = tab_xy(a, 2)
        msp.add_circle((x, y), TAB_W / 2, dxfattribs={"layer": "tabs"})
    doc.saveas(os.path.join(out, "face_2_back.dxf"))
    preview(out)
    print("  export/face_cam/: face_1_front.dxf, face_2_back.dxf, face_pins.dxf, face_cam.png")


def preview(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle as Re, Circle as Ci, Polygon as Po
    lines = topo_lines()

    def outline_poly(s, off=0.0):
        r, c, R, k = C.R, C.CR, C.R + off, C.CR + off      # off > 0: grown outward (the facing)
        a = np.linspace(0, 1.5 * np.pi, 200)
        pts = [(R * np.cos(t), R * np.sin(t)) for t in a] + [(r - c + k * np.cos(t), -r + c + k * np.sin(t))
                                                           for t in np.linspace(-np.pi / 2, 0, 20)]
        return [fbed(u, v, s) for u, v in pts]

    fig, axs = plt.subplots(2, 1, figsize=(11, 12.5), dpi=120)
    for ax, s in zip(axs, (1, 2)):
        ax.add_patch(Re((0, 0), L, W, fc="#ecdcc0", ec="k"))
        if s == 1:
            ax.add_patch(Po(outline_poly(1), closed=True, fc="#e5cfa8", ec="#7a5a30", lw=1.2))
            for p in lines:
                q = np.array([fbed(u, v, 1) for u, v in p])
                ax.plot(q[:, 0], q[:, 1], color="#5a3d20", lw=0.5)
            ax.add_patch(Ci(fbed(0, 0, 1), C.WIN_R, fc="#ecdcc0", ec="#b03030", lw=1.2, ls="--"))
            ax.add_patch(Po(outline_poly(1), closed=True, fc="none", ec="#b03030", lw=1.2, ls="--"))
            for k in range(5):
                y = -10 + k
                ax.plot(*zip(bed(TEST_X - 12, y, 1), bed(TEST_X + 12, y, 1)), color="#5a3d20", lw=0.5)
            ax.plot(*zip(bed(TEST_X - 12, 8, 1), bed(TEST_X + 12, 8, 1)), color="#b03030", lw=1, ls="--")
            ax.text(*bed(TEST_X, 14, 1), "test lines", ha="center", fontsize=7)
            ax.text(*fbed(0, 0, 1), f"topography: {len(lines)} lines\nengraving bit, {ENGRAVE_D} deep\n\nred dashed: V-bit ON the line\n"
                    f"window {C.CH_IN} deep, outline {C.CH_OUT} deep", ha="center", va="center", fontsize=8)
            a = WIT_FRONT
            title = f"Setup 1: FRONT up, the full {BT:.1f} blank, Z zero on its top"
        else:
            ax.add_patch(Po(outline_poly(2, FACE_OUT), closed=True, fc="#dcc6a0", ec="#777", ls=":", lw=1))
            ax.add_patch(Po(outline_poly(2), closed=True, fc="#e5cfa8", ec="#7a5a30", lw=1.2))
            ax.add_patch(Ci(fbed(0, 0, 2), C.POCKET_R, fc="#c9ad7d", ec="#7a5a30"))
            ax.add_patch(Ci(fbed(0, 0, 2), C.WIN_R, fc="#ecdcc0", ec="#123"))
            ax.text(*fbed(0, 0, 2), f"1 facing (outline + {FACE_OUT:.1f}): Z {BT:.1f} -> {T}\n2 pocket Ø{2 * C.POCKET_R:.1f} to Z {T - C.POCKET_D:.1f}\n"
                    f"3 window through\n4 outline through, tabs", ha="center", va="center", fontsize=8)
            for an in TAB_A:
                x, y = tab_xy(an, 2)
                ax.add_patch(Re((x - 2, y - 2), 4, 4, fc="#e60", alpha=0.9))
            a = WIT_BACK
            title = f"Setup 2: BACK up (flipped about the red pin line), Z zero on the MDF; orange = tabs"
        for p in PIN_X:
            ax.add_patch(Ci(bed(p, 0, s), (PIN_D + PIN_FIT) / 2, fc="#c33"))
            ax.text(bed(p, 0, s)[0], W / 2 + 5, f"X {bed(p, 0, s)[0]:.1f}", ha="center", fontsize=7, color="#c33")
        ax.axhline(W / 2, color="#c33", lw=0.6, ls=":")
        for x, y in WIT:
            x, y = bed(x, y, s)
            ax.add_patch(Re((x - a / 2, y - a / 2), a, a, fc="#555"))
        ax.annotate("face top", fbed(0, C.R + 6, s), fbed(0, C.R - 8, s), fontsize=7, ha="center",
                    arrowprops=dict(arrowstyle="<-", lw=0.6))
        ax.plot(0, 0, "k+", ms=12); ax.text(2, -7, "XY zero (both setups)", fontsize=7)
        ax.set_title(title, fontsize=10); ax.set_xlim(-5, L + 5); ax.set_ylim(-12, W + 10); ax.set_aspect("equal")
    fig.suptitle(f"Maple face Ø{2 * C.R:.0f} x {T} from the {L:.0f} x {W} x {BT:.1f} blank", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "face_cam.png"), bbox_inches="tight")
    fig.savefig(os.path.join(ROOT, "docs", "face_cam.png"), bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    args = sys.argv[1:] or ["check"]
    if "check" in args:
        check()
    if "export" in args:
        export()
