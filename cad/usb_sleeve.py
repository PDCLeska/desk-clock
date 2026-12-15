"""Sleeves that make the printed cover's USB hole smaller without a reprint (Amir, 2026-12-12): the sleeve goes into the
hole from outside, its base is glued on the cover's outside. Three sizes: the opening 0.4 / 0.5 / 0.6 smaller on each side.
Printed base down, no supports. 1 / 2 / 3 dots on the glue side of the base = 0.4 / 0.5 / 0.6.
usb_collar_*: Amir's own version (2026-12-12): nothing goes into the hole, the collar stands OUTSIDE on its glued base.
Run:  python cad/usb_sleeve.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clock as C
from build123d import *

SMALLER = (0.4, 0.5, 0.6)           # per side
FIT = 0.05                          # per side, the sleeve in the printed hole
BASE, BASE_T = 3.0, 1.5             # the base: 3 past the hole all round, 1.5 thick (the plug's face stands 3 out)
IN = 5.0                            # the sleeve goes this far into the hole (7.9 deep)
W, H = C.JACK_HOLE
OUT = os.path.join(HERE, "..", "export", "usb_sleeve")


def rr(e):
    """The hole's outline, e bigger on each side."""
    return RectangleRounded(W + 2 * e, H + 2 * e, C.JACK_R + min(e, BASE))


def sleeve(s, dots):
    p = extrude(rr(BASE), BASE_T) + extrude(rr(-FIT), BASE_T + IN)
    p = chamfer(p.faces().sort_by(Axis.Z)[0].edges(), 0.4)       # the outer rim, and no elephant foot
    p -= extrude(rr(-s), BASE_T + IN + 1)
    p = chamfer(p.faces().sort_by(Axis.Z)[0].inner_wires()[0].edges(), 0.3)   # lead-in for the plug
    for i in range(dots):
        p -= Pos((i - (dots - 1) / 2) * 2.5, H / 2 + BASE / 2, BASE_T - 0.6) * extrude(Circle(0.6), 1)
    return p


COLLAR_H, COLLAR_W = 12.0, 2.0          # it stands 12 out of the back, base included (Amir, 2026-12-12; was 3); the wall


def collar(s, dots):
    """Amir's: the base's flat side (on the bed) is glued on the cover's outside, the collar stands out."""
    p = extrude(rr(BASE), BASE_T) + extrude(rr(-s + COLLAR_W), COLLAR_H)
    p = chamfer(p.faces().sort_by(Axis.Z)[-1].edges(), 0.5)
    p -= extrude(rr(-s), COLLAR_H + 1)
    p = chamfer(p.faces().sort_by(Axis.Z)[0].inner_wires()[0].edges(), 0.3)
    for i in range(dots):
        p -= Pos((i - (dots - 1) / 2) * 2.5, H / 2 + BASE / 2, -0.4) * extrude(Circle(0.6), 1)
    return p


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    cover = C.cover_l()
    c0 = cover.volume
    allp = []
    for k, s in enumerate(SMALLER):
        p = sleeve(s, k + 1)
        # on the cover: the base on its outside (local z is minus the depth), the sleeve pointing in
        placed = Pos(C.JACK_C[0], C.JACK_C[1], -C.D - BASE_T) * Rot(0, 0, C.SCREEN_ROT) * p
        hit = (placed & cover).volume if (placed & cover) else 0.0
        bb = placed.bounding_box()
        w, h = W - 2 * s, H - 2 * s
        print(f"{s} per side: opening {w:.2f} x {h:.2f}, round the {C.JACK[0]} x {C.JACK[1]} plug {(w - C.JACK[0]) / 2:.2f} / "
              f"{(h - C.JACK[1]) / 2:.2f} per side, wall {s - FIT:.2f}; solids {len(p.solids())}, valid {p.is_valid}, "
              f"into the cover {hit:.3f} mm3; z {bb.min.Z:.2f}..{bb.max.Z:.2f}, cover {-C.D:.2f}..{-(C.D - C.CT):.2f}")
        export_stl(p, os.path.join(OUT, f"usb_sleeve_{s:.1f}.stl"))
        allp.append(Pos(0, k * 18, 0) * p)
    # what the base covers outside: the vents, the screw heads, the cover's edge
    foot = Pos(*C.JACK_C[:2]) * Rot(0, 0, C.SCREEN_ROT) * rr(BASE)
    print(f"base {W + 2 * BASE:.2f} x {H + 2 * BASE:.2f}; off the cover's edge {(foot - C.outline(C.WALL + C.FIT)).area if (foot - C.outline(C.WALL + C.FIT)) else 0:.2f} mm2")
    for a in C.BOSS_A:
        d = foot.distance_to(Pos(*C.polar(C.BOSS_PCD, a)) * Circle(C.COVER_CB_R))
        print(f"  to the screw head at {a}: {d:.2f}")
    print(f"  to the vents: {min(foot.distance_to(Pos(-10.25, -16.0 + i * 8.0) * SlotCenterToCenter(36.0, 3.0)) for i in range(5)):.2f}")
    export_stl(Compound(children=allp), os.path.join(OUT, "usb_sleeves_all3.stl"))
    six, allp = list(allp), []
    plug = C.jack_l()
    for k, s in enumerate(SMALLER):
        p = collar(s, k + 1)
        placed = Pos(C.JACK_C[0], C.JACK_C[1], -C.D) * Rot(0, 0, C.SCREEN_ROT) * Rot(180, 0, 0) * p
        hits = [(placed & q).volume if (placed & q) else 0.0 for q in (cover, plug)]
        bb, pb = placed.bounding_box(), p.bounding_box()
        print(f"collar {s}: opening {W - 2 * s:.2f} x {H - 2 * s:.2f}, {pb.size.X:.2f} x {pb.size.Y:.2f} x {pb.size.Z:.2f}; solids "
              f"{len(p.solids())}, valid {p.is_valid}; into the cover {hits[0]:.3f}, the plug {hits[1]:.3f} mm3; "
              f"z {bb.min.Z:.2f}..{bb.max.Z:.2f}, plug face {plug.bounding_box().min.Z:.2f}")
        export_stl(p, os.path.join(OUT, f"usb_collar_{s:.1f}.stl"))
        allp.append(Pos(0, k * 18, 0) * p)
    export_stl(Compound(children=allp), os.path.join(OUT, "usb_collars_all3.stl"))
    six += [Pos(25, 0, 0) * p for p in allp]
    plate = Compound(children=six)
    export_stl(plate, os.path.join(OUT, "usb_all6.stl"))       # one print: the push-in ones left, Amir's outside ones right
    b = plate.bounding_box()
    print(f"plate: {len(plate.solids())} parts, {b.size.X:.1f} x {b.size.Y:.1f} x {b.size.Z:.1f}, bottoms at z "
          f"{sorted({round(s.bounding_box().min.Z, 3) for s in plate.solids()})}")
