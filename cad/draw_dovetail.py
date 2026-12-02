"""Drawing (2D, no CAD change): the brass foot on a dovetail slide + one magnet catch (2026-12-01).
The foot's two long edges under the body get a 45 deg bevel underneath (the 90 deg V-bit, the brass flipped); the
groove's side walls overhang them. The foot slides in from the back (the groove's open side) to the front stop: then
plastic and brass hold it down, sideways and forward. One magnet pair (Ø10x3 flush through the brass, Ø10x3 flush in
the groove's ceiling) snaps it home and keeps it from sliding back. Writes docs/foot_dovetail.png."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyArrowPatch
from build123d import Axis
import clock as c

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "foot_dovetail.png")
fy0, fy1 = c.foot_y()
yback = c.back_y_at(c.FOOT_H)
FH, FIT = c.FOOT_H, c.FOOT_FIT
CEIL = FH + FIT
XL, XR = c.FOOT_XL, c.FOOT_X0 + c.FOOT_W          # the foot's edges under the body
BV = 1.5                                           # the bevel: 45 deg, 1.5 x 1.5 (half the brass)
CX, CY = (XL + XR) / 2, fy0 + 9.0                  # the catch: near the front stop, mid-width
MD = 10.0
BRASS, BODY, MAG, MAG2, INK, DIM = "#c9a35a", "#2b2b2b", "#8a9aa6", "#5d6d79", "#222222", "#555555"


def magnet(ax, x0, z0, h, col, label):
    ax.add_patch(Rectangle((x0, z0), MD, h, fc=col, ec=INK, lw=.8, zorder=5))
    ax.plot([x0, x0 + MD], [z0 + h / 2] * 2, color=INK, lw=.5, zorder=6)
    ax.text(x0 + MD / 2, z0 + h - .5, label[0], ha="center", va="center", fontsize=6, color="w", zorder=7)
    ax.text(x0 + MD / 2, z0 + .45, label[1], ha="center", va="center", fontsize=6, color="w", zorder=7)


fig = plt.figure(figsize=(13, 10))
gs = fig.add_gridspec(3, 2, height_ratios=[1.05, 1, 1.45], width_ratios=[1.1, 1])

# 1: across the clock, through the catch: the dovetail
a = fig.add_subplot(gs[0, :])
a.set_title("1  Section across (looking from the back): the dovetail, mm", fontsize=11, loc="left")
h0, h1 = XL - 8, XR + 8
a.add_patch(Rectangle((h0, 0), h1 - h0, FH + 4.0, fc=BODY, ec="none"))
# the groove: vertical walls from the ceiling down to the bevel, then 45 deg in (overhanging the brass)
g = [(XL - FIT, CEIL), (XR + FIT, CEIL), (XR + FIT, BV), (XR + FIT - BV, 0), (XL - FIT + BV, 0), (XL - FIT, BV)]
a.add_patch(Polygon(g, closed=True, fc="w", ec="none"))
a.add_patch(Rectangle((h0, -1), h1 - h0, 1, fc="w", ec="none"))
foot = [(XL, FH), (XR, FH), (XR, BV), (XR - BV, 0), (XL + BV, 0), (XL, BV)]
a.add_patch(Polygon(foot, closed=True, fc=BRASS, ec=INK, lw=.8))
a.add_patch(Rectangle((CX - 5.1, 0), 10.2, FH, fc="w", ec=INK, lw=.6, zorder=4))
magnet(a, CX - 5, 0, 3.0, MAG, "NS")
a.add_patch(Rectangle((CX - 5.1, CEIL), 10.2, 3.0, fc="w", ec="none", zorder=4))
magnet(a, CX - 5, CEIL, 3.0, MAG2, "NS")
a.axhline(0, color=DIM, lw=1, ls=(0, (4, 3)))
a.text(h1 - 1, -.6, "table", ha="right", va="top", fontsize=8, color=DIM)
for x, s in ((XL, 1), (XR, -1)):
    a.annotate("45° bevel under the brass edge\n(V-bit, brass flipped)\nunder a 45° lip of the groove",
               (x + s * .8, .7), (x + s * 10, -2.8 if s > 0 else -2.8), fontsize=8, ha="left" if s > 0 else "right",
               arrowprops=dict(arrowstyle="-", lw=.6))
a.text(CX, 8.4, "magnet catch: Ø10×3 flush in the body, Ø10×3 flush through the brass (hole Ø10.2)",
       ha="center", fontsize=8, color="w")
a.text(XL + 14, FH / 2, "brass foot 3", ha="center", va="center", fontsize=8)
a.set_xlim(h0, h1)
a.set_ylim(-4, 11)
a.set_aspect("equal")
a.set_yticks([])
a.tick_params(labelsize=7)

# 2: along the clock, through the catch: sliding in, home
b = fig.add_subplot(gs[1, :])
b.set_title("2  Side section through the catch: slide in from the back to the front stop, it snaps", fontsize=11, loc="left")
h0, h1 = fy0 - 8, fy0 + 75
b.add_patch(Rectangle((h0, 0), yback - h0, FH + 4.0, fc=BODY, ec="none"))
b.add_patch(Rectangle((fy0 - FIT, -1), yback - fy0 + FIT + 1, CEIL + 1, fc="w", ec="none"))
b.add_patch(Rectangle((fy0, 0), h1 - fy0, FH, fc=BRASS, ec=INK, lw=.8))
b.add_patch(Rectangle((CY - 5.1, 0), 10.2, FH, fc="w", ec=INK, lw=.6, zorder=4))
magnet(b, CY - 5, 0, 3.0, MAG, "NS")
b.add_patch(Rectangle((CY - 5.1, CEIL), 10.2, 3.0, fc="w", ec="none", zorder=4))
magnet(b, CY - 5, CEIL, 3.0, MAG2, "NS")
b.axhline(0, color=DIM, lw=1, ls=(0, (4, 3)))
b.add_patch(FancyArrowPatch((fy0 + 62, -2.2), (fy0 + 40, -2.2), arrowstyle="-|>", mutation_scale=14, lw=1.4, color="#b04a2a"))
b.text(fy0 + 63, -2.2, "slides in", va="center", fontsize=9, color="#b04a2a")
b.annotate("front stop", (fy0 - FIT, 1.5), (fy0 - 7, 9.5), fontsize=8, arrowprops=dict(arrowstyle="-", lw=.6))
b.annotate("the groove opens to the back", (yback + .5, FH + .2), (yback + 5, 8), fontsize=8, color=DIM,
           arrowprops=dict(arrowstyle="-", color=DIM, lw=.6))
b.text(fy0 + 45, FH / 2, "brass foot", ha="center", va="center", fontsize=8)
b.set_xlim(h0, h1)
b.set_ylim(-4, 12)
b.set_aspect("equal")
b.set_yticks([])
b.tick_params(labelsize=7)

# 3: the foot from below: the bevels (red) and the catch
d = fig.add_subplot(gs[2, 0])
foot3 = c.bottom_parts()[3]
w = foot3.faces().sort_by(Axis.Z)[0].outer_wire()
P = np.array([[(w @ t).X, (w @ t).Y] for t in np.linspace(0, 1, 400)])
d.fill(P[:, 0], P[:, 1], fc=BRASS, ec=INK, lw=.8)
for x in (XL, XR):
    d.plot([x, x], [fy0, yback], color="#b04a2a", lw=4, solid_capstyle="butt")
d.add_patch(plt.Circle((CX, CY), 5.1, fc=MAG, ec=INK, lw=.8))
d.axhline(yback, color=DIM, lw=.8, ls=(0, (4, 3)))
d.text(XL - 24, yback - 1, "body's back", fontsize=8, color=DIM, va="bottom")
d.text(XR + 3, (fy0 + yback) / 2, "bevel", color="#b04a2a", fontsize=8, va="center")
d.text(XL - 3, (fy0 + yback) / 2, "bevel", color="#b04a2a", fontsize=8, va="center", ha="right")
d.text(CX, CY + 9, "catch", ha="center", fontsize=8)
d.set_title("3  The foot from above (bevels red, underneath)", fontsize=11, loc="left")
d.set_aspect("equal")
d.invert_yaxis()
d.set_xlim(XL - 28, XR + 14)
d.tick_params(labelsize=7)

e = fig.add_subplot(gs[2, 1])
e.axis("off")
e.set_title("How it holds", fontsize=11, loc="left")
txt = ("Down, sideways, forward:  the shape\n"
       "(45° brass bevels under 45° plastic lips,\n"
       "the groove's front wall). No magnet needed.\n\n"
       "Back (the groove's open side):  one magnet\n"
       "pair lines up at the stop and snaps; out\n"
       "takes a firm pull back by hand.\n\n"
       "If the magnet let go, the foot still can't\n"
       "fall: at worst it slides back a little.\n\n"
       "Brass:  2nd Carvera setup, flipped (pins, as\n"
       "the face): V-bit 2D contour on the two edges,\n"
       "1.5 deep; a Ø10.2 hole through for the magnet.\n"
       "Print:  the groove's lips are 45° overhangs.\n\n"
       "Gone:  the inserts and M3 screws.")
e.text(0, .95, txt, va="top", fontsize=10)
fig.tight_layout()
fig.savefig(OUT, dpi=130)
print("wrote", os.path.abspath(OUT))
