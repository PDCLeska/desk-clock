"""The brass foot's top as seen standing behind the clock (docs/foot_engrave.png): the engraving, flat."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import clock as C, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from build123d import Axis

P = C.parts()
top = P["foot"].faces().filter_by(Axis.Z).group_by(Axis.Z)[-1]
fy0, fy1 = C.foot_y(); yb = C.back_y_at(C.FOOT_H)
fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
for f in top:                                                   # standing behind: right = -x, away = -y
    for k, w in enumerate([f.outer_wire()] + list(f.inner_wires())):
        pts = [(-v.X, -v.Y) for v in w.positions([i / 400 for i in range(401)])]
        ax.fill(*zip(*pts), color="#c9a13b" if k == 0 else "#3a2a10", lw=0)
ax.plot([C.R, -C.R], [-yb, -yb], color="#222", lw=3)
ax.text(0, -yb + 1.0, "the body's back", ha="center", va="bottom", fontsize=9, color="#222")
bb = P["foot"].bounding_box()
ax.set_aspect("equal"); ax.set_xlim(-bb.max.X - 4, -bb.min.X + 4); ax.set_ylim(-fy1 - 3, -yb + 6)
ax.axis("off"); ax.set_title(f"Brass foot top, seen standing behind ({bb.size.X:.0f} x {bb.size.Y:.0f}, {fy1 - yb:.0f} out behind)", fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(os.path.dirname(__file__), "..", "docs", "foot_engrave.png")); print("wrote foot_engrave.png")
