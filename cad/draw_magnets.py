"""Drawing (2D, no CAD change): the brass foot held by keyed magnet pairs instead of M3 screws (2026-12-01).
Two N52 pairs where the screws are now (Amir 2026-12-01: the brass one pops out, the body is recessed): Ø10x4 in a
Ø10.2 hole through the brass, flush below, 1 proud above; Ø10x3 in the body, 1 back from the groove's ceiling. The proud magnets drop into the brass pockets: the pull holds the foot up, the step stops it
sliding out of the groove's open back. Writes docs/foot_magnets.png."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from build123d import Axis
import clock as c

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "foot_magnets.png")
fy0, fy1 = c.foot_y()
yback = c.back_y_at(c.FOOT_H)
ym = (fy0 + min(fy1, yback)) / 2                   # where the screws are now
XS = c.FOOT_SCREWS_X
FH, FIT = c.FOOT_H, c.FOOT_FIT
CEIL = FH + FIT                                     # the groove's ceiling
MD = 10.0                                           # magnet Ø
BODY_MAG = (CEIL + 1.0, CEIL + 4.0)                 # Ø10x3: 1 back from the ceiling (the recess the brass one fits)
BRASS_MAG = (0.0, FH + 1.0)                         # Ø10x4: flush below, 1 proud above
BRASS_POCKET = (0.0, FH)                            # Ø10.2 through the 3 mm brass

BRASS, BODY, MAG, MAG2 = "#c9a35a", "#2b2b2b", "#8a9aa6", "#5d6d79"
INK, DIM = "#222222", "#555555"


def mag(ax, x0, w, z, n_up, col):
    ax.add_patch(Rectangle((x0, z[0]), w, z[1] - z[0], fc=col, ec=INK, lw=.8, zorder=5))
    hz = (z[0] + z[1]) / 2
    ax.plot([x0, x0 + w], [hz, hz], color=INK, lw=.5, zorder=6)
    ax.text(x0 + w / 2, z[1] - .45 if n_up else z[0] + .25, "N", ha="center", va="center", fontsize=6, color="w", zorder=7)
    ax.text(x0 + w / 2, z[0] + .25 if n_up else z[1] - .45, "S", ha="center", va="center", fontsize=6, color="w", zorder=7)


def section(ax, h0, h1, along, title):
    """along: True = a side section along the clock (y), False = across it (x)."""
    ax.set_title(title, fontsize=11, loc="left")
    ax.axhline(0, color=DIM, lw=1, ls=(0, (4, 3)))
    ax.text(h1 - 1, -.6, "table", ha="right", va="top", fontsize=8, color=DIM)
    if along:
        body = [(h0, yback)]                         # the body's bottom: housing over the groove, the boss at the magnet
        ax.add_patch(Rectangle((h0, 0), yback - h0, FH + 3.0, fc=BODY, ec="none"))
        ax.add_patch(Rectangle((ym - 6.5, 0), 13, FH + 9.5, fc=BODY, ec="none"))
        ax.add_patch(Rectangle((fy0 - FIT, -1), yback - fy0 + FIT + 1, CEIL + 1, fc="w", ec="none"))   # the groove
        ax.add_patch(Rectangle((fy0, 0), min(h1, fy1) - fy0, FH, fc=BRASS, ec=INK, lw=.8))
        centers = [ym]
        ax.text((h0 + fy0) / 2, FH + 4.5, "body (printed)", ha="center", fontsize=8, color="w")
        ax.annotate("groove open to the back", (yback + 1, FH + .3), (yback + 4, FH + 6), fontsize=8, color=DIM,
                    arrowprops=dict(arrowstyle="-", color=DIM, lw=.6))
    else:
        ax.add_patch(Rectangle((h0, 0), h1 - h0, FH + 3.0, fc=BODY, ec="none"))
        for x in XS:
            ax.add_patch(Rectangle((x - 6.5, 0), 13, FH + 9.5, fc=BODY, ec="none"))
        ax.add_patch(Rectangle((c.FOOT_XL - FIT, -1), c.FOOT_X0 + c.FOOT_W - c.FOOT_XL + 2 * FIT, CEIL + 1, fc="w", ec="none"))
        ax.add_patch(Rectangle((c.FOOT_XL, 0), c.FOOT_X0 + c.FOOT_W - c.FOOT_XL, FH, fc=BRASS, ec=INK, lw=.8))
        centers = XS
        ax.text(h0 + 1, FH + 4.5, "body", fontsize=8, color="w")
    for m in centers:
        ax.add_patch(Rectangle((m - 5.1, BRASS_POCKET[0]), 10.2, BRASS_POCKET[1] - BRASS_POCKET[0], fc="w", ec=INK, lw=.6, zorder=4))
        ax.add_patch(Rectangle((m - 5.1, CEIL), 10.2, 4.0, fc="w", ec="none", zorder=4))
        mag(ax, m - MD / 2, MD, BRASS_MAG, True, MAG)
        mag(ax, m - MD / 2, MD, BODY_MAG, True, MAG2)     # N up, S down: attracts the brass N
    ax.set_xlim(h0, h1)
    ax.set_ylim(-3, 14)
    ax.set_aspect("equal")
    ax.set_yticks([])
    ax.tick_params(labelsize=7)


fig = plt.figure(figsize=(13, 9.2))
gs = fig.add_gridspec(3, 2, height_ratios=[1, 1, 1.5], width_ratios=[1.15, 1])

# 1: along the clock, through one pair (detail)
a = fig.add_subplot(gs[0, :])
section(a, fy0 - 8, fy0 + 70, True, "1  Side section through a pair (along the clock), mm")
m = ym
a.annotate("Ø10×3 N52 in the body, 1 back from\nthe groove's ceiling: a Ø10.2 recess", (m + 5, BODY_MAG[1] - .5), (m + 13, 11.5), fontsize=8,
           arrowprops=dict(arrowstyle="-", lw=.6))
a.annotate("Ø10×4 N52 through the brass (hole Ø10.2):\nflush below, 1 proud above", (m + 5, BRASS_MAG[0] + .5), (m + 13, -2.6),
           fontsize=8, arrowprops=dict(arrowstyle="-", lw=.6))
a.annotate("the step: the brass magnet stands 1 into the\nbody's recess, so the foot can't slide back",
           (m - 5.1, FH + .5), (fy0 - 7, 10.5), fontsize=8, arrowprops=dict(arrowstyle="-", lw=.6))
a.text(fy0 + 50, FH / 2, "brass foot 3", ha="center", va="center", fontsize=8)

# 2: across the clock, both pairs
b = fig.add_subplot(gs[1, :])
section(b, c.FOOT_XL - 6, c.FOOT_X0 + c.FOOT_W + 8, False, "2  Section across, through both pairs (x 19 and 45)")
b.text(c.FOOT_XL + 2, FH / 2, "the groove's walls stop it sideways and forward",
       ha="left", va="center", fontsize=8)

# 3: from below (the foot's top face, magnets marked) + how it goes on
d = fig.add_subplot(gs[2, 0])
foot = c.bottom_parts()[3]
w = foot.faces().sort_by(Axis.Z)[0].outer_wire()
P = np.array([[(w @ t).X, (w @ t).Y] for t in np.linspace(0, 1, 400)])
d.fill(P[:, 0], P[:, 1], fc=BRASS, ec=INK, lw=.8)
d.axhline(yback, color=DIM, lw=.8, ls=(0, (4, 3)))
d.text(c.FOOT_XL - 24, yback - 1, "body's back:\nhidden above,\nseen below", fontsize=8, color=DIM, va="bottom")
for x in XS:
    d.add_patch(plt.Circle((x, ym), 5.1, fc="w", ec=INK, lw=.8))
    d.add_patch(plt.Circle((x, ym), 5.0, fc=MAG, ec="none"))
    d.text(x, ym, "N", ha="center", va="center", fontsize=8, color="w")
d.set_title("3  The foot from above: two holes through, where the screws were", fontsize=11, loc="left")
d.set_aspect("equal")
d.invert_yaxis()
d.tick_params(labelsize=7)

e = fig.add_subplot(gs[2, 1])
e.axis("off")
e.set_title("Fitting and strength", fontsize=11, loc="left")
txt = ("On:  hold the clock, bring the foot up into the groove\n"
       "       from below: the magnets pull it home with a click.\n\n"
       "Off:  pull the foot straight down (about 6 kg),\n"
       "        then it lifts out.\n\n"
       "Holds:  2 pairs ≈ 6 kg pull; the foot weighs ~0.18 kg.\n"
       "Sideways / forward: the groove's walls.\n"
       "Back (the groove's open side): the 1 mm step.\n"
       "Brass: a plain Ø10.2 hole through (cut like the outline).\n\n"
       "Poles: brass magnets N up, body magnets S down.\n"
       "Mark each magnet before gluing (epoxy).\n\n"
       "Gone: the 2 inserts, the 2 M3 screws,\n"
       "the heads 1.5 below the brass.")
e.text(0, .95, txt, va="top", fontsize=10, family="DejaVu Sans")
fig.tight_layout()
fig.savefig(OUT, dpi=130)
print("wrote", os.path.abspath(OUT))
