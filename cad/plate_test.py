"""One P1S plate (256 x 256) for the PLA test: body + face diagonal (square corners into opposite bed corners) and,
if it fits, the foot in a free corner. -> export/test_pla/clock_test_plate.stl (+ a picture)"""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import clock as C
from export_test import to_local, on_bed
from build123d import *
import numpy as np

BED, M, GAP = 256.0, 2.0, 3.0
P = C.parts()
from build123d import Box as _Box
_keep = C.world(C.prism(C.outline(0.0), C.T - 1, C.T + C.LEDGE_T + 2.0)) + Pos(0, 50, (C.FOOT_H + 10.5) / 2 - 0.5) * _Box(300, 300, C.FOOT_H + 10.5)
body = on_bed(Rot(180, 0, 0) * to_local(P["body"] & _keep))   # the test body: front plate + the foot's bottom only
face = on_bed(Rot(180, 0, 0) * to_local(P["face"]))
foot = on_bed(P["foot"])
fp = Rot(180, 0, 0) * C.outline()                      # their footprint (the square corner at +x +y)
r = C.R
A = (Pos(r + M, r + M) * Rot(0, 0, 180), Pos(r + M, r + M, 0) * Rot(0, 0, 180))
B = (Pos(BED - r - M, BED - r - M), Pos(BED - r - M, BED - r - M, 0))
taken = A[0] * fp + B[0] * fp
taken = offset(taken, GAP) if hasattr(taken, "faces") else taken
ff = foot.faces().sort_by(Axis.Z)[0]                   # the foot's bottom
fbb = foot.bounding_box()
ff2 = Pos(0, 0, 0) * Face(ff.outer_wire())
best = None
# raster check (1 mm): the taken area vs the foot's footprint, angles round 45 deg into the free corner (x high, y low)
from matplotlib.path import Path
g = np.mgrid[0:BED:1.0, 0:BED:1.0].reshape(2, -1).T + 0.5
def mask(f):
    f = f.faces()[0] if hasattr(f, "faces") and not hasattr(f, "outer_wire") else f
    pts = [(v.X, v.Y) for v in f.outer_wire().positions([i / 300 for i in range(300)])]
    return Path(pts).contains_points(g)
tk = mask(A[0] * offset(fp, GAP)) | mask(B[0] * offset(fp, GAP))
inb = (g[:, 0] > M) & (g[:, 0] < BED - M) & (g[:, 1] > M) & (g[:, 1] < BED - M)
for a in list(range(20, 75, 5)) + list(range(0, 180, 5)):
    fa = Rot(0, 0, a) * ff2
    bb = fa.bounding_box()
    for x in np.arange(BED - M - bb.max.X, M - bb.min.X, -3.0):
        for y in np.arange(M - bb.min.Y, BED - M - bb.max.Y, 3.0):
            m = mask(Pos(x, y) * fa)
            if not (m & tk).any() and not (m & ~inb).any():
                best = (a, x, y); break
        if best: break
    if best: break
print("foot:", best)
plate = A[1] * body + B[1] * face
if best:
    a, x, y = best
    plate += Pos(x, y, 0) * Rot(0, 0, a) * foot
bb = plate.bounding_box(); print("plate bbox", bb.min, bb.max)
objs = {"body": A[1] * body, "face": B[1] * face}
if best:
    objs["foot"] = Pos(x, y, 0) * Rot(0, 0, a) * foot
mesher = Mesher()                                        # one 3MF, 3 separate objects, in their places on the plate
for n, o in objs.items():
    o.label = f"clock_test_{n}"
    for ld in (0.01, 0.02, 0.05):                 # a fine mesh can come out invalid on the engraved text: try others
        try:
            mesher.add_shape(o, linear_deflection=ld, angular_deflection=0.1)
            break
        except RuntimeError:
            print(f"  {n}: mesh invalid at {ld}, retrying")
    else:
        raise RuntimeError(f"{n}: no valid mesh")
mesher.write(os.path.join(os.path.dirname(__file__), "..", "export", "test_pla", "clock_test_plate.3mf"))
print("3mf:", list(objs))
export_stl(plate, os.path.join(os.path.dirname(__file__), "..", "export", "test_pla", "clock_test_plate.stl"), tolerance=0.01, angular_tolerance=0.1)
import render as Rn
Rn.COL.update(plate="#c9c2b0")
Rn.render({"plate": plate, "bed": Pos(BED / 2, BED / 2, -0.6) * Box(BED, BED, 0.5)} if False else {"plate": plate},
          os.path.join(os.path.dirname(__file__), "..", "docs", "test_plate.png"), elev=90, azim=-90,
          title="PLA test plate, 256 x 256: body (front down), face (front down)" + (", foot" if best else ""))
