"""PLA test print (Amir, 2026-11-29): body, cover, face (a PLA stand-in for the maple) and foot (a stand-in for the
brass), each turned as it prints on the P1S, bottom at z = 0. -> export/test_pla/*.stl"""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import clock as C
from build123d import Pos, Rot, export_stl

OUT = os.path.join(os.path.dirname(__file__), "..", "export", "test_pla")


def to_local(shp):
    """The inverse of clock.world(): world -> the local frame (x right, y up the face, z = -depth)."""
    t = C.TILT
    s = Pos(0, 0, -(C.R + C.T * math.sin(math.radians(t)))) * shp
    s = Pos(0, 0, -C.R) * Rot(t, 0, 0) * Pos(0, 0, C.R) * s
    return Rot(-90, 0, 0) * s


def on_bed(shp):
    bb = shp.bounding_box()
    return Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * shp


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    P = C.parts()
    # the test body (Amir, 2026-11-29): only what meets the glass, the wood and the brass: the front plate (+2 of the
    # side wall) and the bottom (the foot's groove, housing, 2 screw bosses); the rest is cut away for a fast print
    from build123d import Box
    keep = C.world(C.prism(C.outline(0.0), C.T - 1, C.T + C.LEDGE_T + 2.0))
    keep += Pos(0, 50, (C.FOOT_H + 9.5 + 1.0) / 2 - 0.5) * Box(300, 300, C.FOOT_H + 9.5 + 1.0)   # world z 0..~20.5
    body_test = P["body"] & keep
    parts = {
        "body": on_bed(Rot(180, 0, 0) * to_local(body_test)),     # front-down: the flat front plate on the bed
        "face": on_bed(Rot(180, 0, 0) * to_local(P["face"])),     # front-down: the pocket opens upward
        "cover": on_bed(to_local(P["cover"])),                     # outside down
        "foot": on_bed(P["foot"]),                                 # as it stands
    }
    for n, s in parts.items():
        bb = s.bounding_box()
        f = os.path.join(OUT, f"clock_test_{n}.stl")
        export_stl(s, f, tolerance=0.01, angular_tolerance=0.1)
        print(f"{n:6s} {bb.size.X:6.1f} x {bb.size.Y:6.1f} x {bb.size.Z:5.1f}  {s.volume / 1000:5.1f} cm3  -> {os.path.basename(f)}")
