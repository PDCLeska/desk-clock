"""The brass foot as a plastic test print before the CNC (Amir, 2026-12-12): the latest model as it is (4 thick, 3 under the clock, no holes), lying on its bottom; only the text is a little deeper (0.4, not 0.35: whole 0.2 layers).
Run:  python cad/foot_test.py   ->  export/foot_test/foot_test_print.stl      (the CNC file is checked in footcam.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clock as C
from build123d import Pos, export_stl

OUT = os.path.join(HERE, "..", "export", "foot_test")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    C.FOOT_ENGRAVE = 0.4
    P = C.parts()
    foot = P["foot"]
    for k, v in P.items():
        if k != "foot":
            x = foot & v
            print(f"  foot into {k}: {x.volume if x else 0:.3f} mm3")
    bb = foot.bounding_box()
    print(f"foot {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f}, solids {len(foot.solids())}, valid {foot.is_valid}")
    export_stl(Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * foot,
               os.path.join(OUT, "foot_test_print.stl"), tolerance=0.01, angular_tolerance=0.1)
