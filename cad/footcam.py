"""The brass foot's CAM files for Makera Studio (2D only), from the model (2026-12-01).

export/foot_cam/foot_top.dxf     the foot seen from above, origin at its bounding box's front-left corner (x right, y away
                                 from the clock's face, as in the model); layers:
                                   outline     the cut-out (3 mm through, the 1/8" O-bit outside the line)
                                   tap_2.5     the 2 thread holes: Ø2.5 through with the 1 mm end mill (helix / pocket),
                                               then the M3 thread mill (d2, pitch 0.5) through the 3 mm
export/foot_cam/thread_test.dxf  a 30 x 15 offcut test: 2 holes Ø2.5 at 10 apart, the same two operations: try an M3
                                 screw by hand before the real foot
Run: python footcam.py
"""
import os
import ezdxf
from build123d import Axis
import clock as C

OUT = os.path.join(os.path.dirname(__file__), "..", "export", "foot_cam")


def top_wire_points(face, n=600):
    w = face.outer_wire()
    return [((w @ (i / n)).X, (w @ (i / n)).Y) for i in range(n + 1)]


def main():
    os.makedirs(OUT, exist_ok=True)
    P = C.parts()
    foot = P["foot"]
    bot = foot.faces().sort_by(Axis.Z)[0]                 # the bottom face: the full outline, the holes as inner wires
    bb = foot.bounding_box()
    ox, oy = bb.min.X, bb.min.Y
    fy0, fy1 = C.foot_y()
    yb = (fy0 + min(fy1, C.back_y_at(C.FOOT_H))) / 2

    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    doc.layers.add("outline", color=7)
    doc.layers.add("tap_2.5", color=1)
    msp.add_lwpolyline([(x - ox, y - oy) for x, y in top_wire_points(bot)], close=True, dxfattribs={"layer": "outline"})
    holes = []
    for x in C.FOOT_SCREWS_X:
        msp.add_circle((x - ox, yb - oy), C.FOOT_TAP_D / 2, dxfattribs={"layer": "tap_2.5"})
        holes.append((x - ox, yb - oy))
    doc.saveas(os.path.join(OUT, "foot_top.dxf"))

    t = ezdxf.new("R2010")
    t.units = ezdxf.units.MM
    m = t.modelspace()
    t.layers.add("outline", color=7)
    t.layers.add("tap_2.5", color=1)
    m.add_lwpolyline([(0, 0), (30, 0), (30, 15), (0, 15)], close=True, dxfattribs={"layer": "outline"})
    for x in (10, 20):
        m.add_circle((x, 7.5), C.FOOT_TAP_D / 2, dxfattribs={"layer": "tap_2.5"})
    t.saveas(os.path.join(OUT, "thread_test.dxf"))

    print(f"foot {bb.size.X:.1f} x {bb.size.Y:.1f}; thread holes Ø{C.FOOT_TAP_D} at "
          + ", ".join(f"({x:.2f}, {y:.2f})" for x, y in holes) + " from the front-left corner")
    print("wrote", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
