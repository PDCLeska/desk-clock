"""Desk clock (2026-11-28, v2): maple face, black printed body + back cover, brass foot, screen, Pi 3A+.
The screen leans back 15 deg, as on the nightstand; the body is cut flat underneath (a wedge at the bottom).

Built in a LOCAL frame, then tilted into the WORLD frame:
  local: X right, Y up along the face, the screen's centre at x = y = 0 (the bottom at y = -R); Z square to the face,
         the face's front at z = 0, the back negative. "d" = depth behind the front (z = -d).
  world: X right, Y back (horizontal), Z up; the table is z = 0. The face leans back TILT.

Face = the wave machine's ring (wave-machine/cad/v2.py RING_*, ringcam.py) in maple, with the clock's outline.
Screen mount (Amir, 2026-11-29): no holes in the wood. The screen goes into the body from the front and is bolted
from behind (4 x M4, Waveshare's drawing) through 4 tabs of the body's ledge into the 4 holes in its back plate
(45 deg, r 53); then the face is glued to the body's front wall (the screen stays in for good). The face's 2.5 mm lip only covers the glass's black band (0.2 air in front of the glass).
Machined 2D only.
"""
import math
import os
from build123d import *

TILT = 15.0                         # the screen leans back (nightstand)
_t = math.radians(TILT)

# ---------------------------------------------------------------- outline
R, CR = 67.0, 8.0                   # Ø134 (fits the 5.5 in blank); the square corner's radius ("slightly rounded")

# ---------------------------------------------------------------- face (maple, Carvera)
T = 8.7                             # face thickness (Amir, 2026-11-29): lip 2.5 + 0.2 + glass 6, the glass's back flush with the wood's back
LIP = 2.5                           # in front of the glass, only for the look (Amir, 2026-11-29: stays 2.5)
WIN_R = 46.5                        # Ø93 window (Amir, 2026-11-30: 1 more of wood over the glass's black ring; was Ø95)
GLASS_R, GLASS_T = 57.5, 6.0        # round glass body (STEP: Ø115 over 6 mm)
POCKET_R, POCKET_D = 57.8, T - LIP  # Ø115.6 x 6.2 (setup 2: Z zero on the MDF, floor at +2.5 = an exact lip)
INSERT_L = 4.0                      # Preciva M3 inserts: Ø4 hole; kit lengths 4 / 5 / 6: the 4 long (wave machine)
CH_OUT, CH_IN = 2.0, 1.5             # front chamfers, outside / window (45 deg V-bit; the CAD's R3 / R1.5 rounds)

# ---------------------------------------------------------------- screen (Waveshare 3.4" DSI (C))
GLASS_AIR = T - LIP - GLASS_T       # 0.2: the glass's back flush with the wood's back; it never touches the lip
GLASS_D0 = LIP + GLASS_AIR          # glass front at d 3.0, back at d 9.0 = the wood's back
DISP_R = 43.8                       # the picture: Ø87.6 active area (Waveshare), 800 x 800 px
SCREEN_HOLES = [(sx * 37.5, sy * 37.5) for sx in (1, -1) for sy in (1, -1)]   # back plate: M4 (Waveshare's drawing), 3.5 deep (STEP)
SCREEN_BOLT = 6                     # M4 x 6 socket head (Amir's 270 pcs M3/M4 304 kit, 2026-11-29) through the tab: 3 in
TAB_T = 3.0                         # the tab = the ledge (5 with an M4 x 8)
SCREEN_HOLE_D = 3.5
M4_R, HEAD_D_M4, HEAD_T_M4 = 2.25, 7.0, 4.0   # DIN 912 socket head
TAB_R = 4.5                         # the plate's lobe round each screen hole: 2.25 wall round the Ø4.5 (Amir: 3.75 would crack)
USB_TAB_WALL = 0.6                  # the lobe by the screen's USB-C (Amir, 2026-12-11: 0.6, was 1.0): only 0.6 round the M4 hole on the side facing the plug
                                    # (Amir, 2026-12-11: it got in the plug's way; elsewhere 2.25)
TAB_FIL = 2.0                       # the lobes blend into the plate's edge (no sharp notch to crack from)
BOARD = (89.0, 63.0, 50.0)          # driver board: Amir's scan, centred, corners at r ~50
BOARD_D = (GLASS_D0 + 7.5, GLASS_D0 + 16.6)   # STEP: board front / back (parts) behind the glass's front
PI_POSTS = [(18.75, 24.45), (18.75, -24.55), (-39.25, 24.45), (-39.25, -24.55)]   # STEP's 4 hex posts (58 x 49): measure
POST_D1 = GLASS_D0 + 17.1           # the posts' ends: the Pi's board sits here

# ---------------------------------------------------------------- Pi 3B+ (on the screen's posts, parts facing back)
PI = (85.0, 56.0, 1.4)                # Pi 3 Model B+, the wave machine's (Amir, 2026-11-29); same 58 x 49 holes as the 3A+
PI_PARTS = 16.0                     # the USB-A stack (~16) and the network jack (~13.5): measure
PI_X0 = -39.25 - 3.5                # holes 3.5 from the edges
PI_D = (POST_D1, POST_D1 + PI[2])

# ---------------------------------------------------------------- body (black PETG, P1S) + back cover
FIT = 0.25                          # running clearance a side, as the nightstand (shell.py FIT)
WALL = 2.5
HOLE_R = 58.0                       # front wall: the glass body passes it
FRONT_T = GLASS_D0 + GLASS_T - T    # 0: the glass's back is flush with the wood's back (the body's flat front plate)
LEDGE_R, LEDGE_T = 53.0, 3.0        # the body's ledge: the glass's back rests on r 53.. (+ 4 tabs), clear of the board's corners (r ~50)
LEDGE_D = T + FRONT_T               # the ledge's front face
CLEAR = 7.3                         # Pi's parts to the cover: depth 47 (Amir, 2026-12-01: +3 for the power cable's straight run; 2026-11-30: 44, the display ribbon's fold)
COVER_PAD, COVER_CB_R, COVER_CB_D = 2.0, 3.1, 3.2   # the cover screws' heads (3 tall) hidden: 2 thicker round each
COVER_SCREW_L = 6                   # (the bosses 2 shorter), counterbored Ø6.2 x 3.2 from the back; M3 x 6 (Amir, 2026-12-11)
CT = 2.5                            # cover thickness
D = PI_D[1] + PI_PARTS + CLEAR + CT # depth square to the face (face front to cover back)
BOSS_R, BOSS_L, BOSS_PCD = 3.5, 10.0, 61.5   # r 58..65
BOSS_A = (0, 90, 180, 240)          # cover screws; 240 stays above the floor
INS_UP_R, INS_UP_D = 2.0, 6.0       # printed insert holes, Preciva M3 x 5 (Ø4.0 printed upright)
INS_SIDE_R = 2.05                   # the same printed on its side + a teardrop (the nightstand's INSERT_R)
M3_R = 1.7
HEAD_D_M3, HEAD_T_M3 = 5.5, 3.0     # M3 socket head
# power jack (Amir, 2026-12-01): the USB-C female end of the 90 deg cable, measured 14.33 x 8.93 x 23.3, cable Ø4.
# In the back cover, low left (moved up 6 from the placeholder), pointing straight back; the Pi's micro-USB is on
# its TOP edge (the posts fix it that way round), so nothing is in its way. The cable needs 39 straight from the
# jack's face before it bends (Amir): the jack stands 3 proud of the cover and the body is 3 deeper. Snug sleeve + epoxy.
JACK = (12.0, 6.33, 23.3)            # Amir, 2026-12-10: the cable's end is 12 x 6.33 (was 14.33 x 8.93, the old micro-USB
                                    # cable's female end); the length is still the old one
# Power through the SCREEN's USB-C (Amir, 2026-12-02): the micro-USB-to-USB-C cable gave nothing (no CC resistors for a
# USB-C charger); the screen board's own USB-C works and feeds the Pi through the 4-pin lead. So the screen + Pi are turned
# a quarter (SCREEN_ROT, clockwise seen from the back) to bring that port down to the bottom right (seen from the back), and
# the jack (the female end of Amir's 2.09 in = 53 mm 90 deg USB-C cable, the nightstand's) sits straight behind it.
SCREEN_ROT = 90.0                   # local (front view) degrees, counter-clockwise: the screen, its posts and the Pi
SCREEN_USBC = (-28.2, 25.2, 7.6)    # Waveshare STEP, before the turn: the port's x, y centre, its length (opening at y + 3.8, up)
PLUG_OUT = 4.5                      # the 90 deg plug's cable: ~4.5 out from the port's opening. Amir's head 4 x 9 (2026-12-08);
                                    # his photo puts the head's middle within ~1 of this
def turned(x, y, a=SCREEN_ROT):
    t = math.radians(a)
    return (x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t))
USBC_OPEN = turned(SCREEN_USBC[0], SCREEN_USBC[1] + SCREEN_USBC[2] / 2)          # the port's opening, turned: (-29.0, -28.2)
JACK_C = turned(SCREEN_USBC[0], SCREEN_USBC[1] + SCREEN_USBC[2] / 2 + PLUG_OUT)  # the jack straight behind the plug's cable
CABLE_L = 53.0                      # Amir's 90 deg cable, 2.09 in overall
JACK_R, JACK_OUT, JACK_WALL = 1.5, 3.0, 2.0
JACK_HOLE = (13.37, 7.75)           # the sleeve's hole: 0.5 bigger on each side (Amir, 2026-12-12; was 12.37 x 6.75), epoxy fills it
SLEEVE_H = 5.4                      # the sleeve's height inside the cover: 1/3 of the 16.2 it was (Amir, 2026-12-12)
JACK_RUN = 39.0                     # was: the micro-USB cable needed 39 straight from the face (Amir, 2026-12-01)
KEY_R = 2.0                         # a 2.5 hex key / ball driver along the screw, with room (Ø4)

# ---------------------------------------------------------------- brass foot (4 mm brass, Carvera), world frame
FOOT_W, FOOT_L, FOOT_H = 52.0, 92.0, 3.0   # FOOT_H: under the clock. Amir, 2026-11-30: his brass is a 100 x 200 x 3 sheet. The swept foot again (52 wide
#   behind the body, out to a toe), 92 long; under the body (not seen) it runs the sheet's full 100 to the left
FOOT_T = 4.0                         # his brass measures 4 (2026-12-12): the part under the clock is FACED down to FOOT_H = 3 (Amir's idea), so
#   it fits the printed groove (3.25) with no gap under the clock; GLUED, no holes (Amir, same day)
FOOT_STEP = 0.6                      # the full 4 starts this far behind the clock's back: the cover tilts out past it, and room for the glue-up
FOOT_XL = -20.0                      # the hidden part's left edge: the face's round edge is < 3 above the table only to x -20 (Amir's view: -42 showed)
FOOT_TOE_X = -42.0                   # Amir's "sweeping curve" (2026-11-29): behind the body the brass sweeps out left to a toe
FOOT_TOE_R = 7.0                     #   under the round side; the toe's round (5-8: GPT via Amir)
FOOT_X0 = 6.0                        # behind the body x 6..58
FOOT_FIT = FIT                       # the brass in its groove
FOOT_CR = 3.0                        # back-right corner rounded (Amir, 2026-11-29)
FOOT_CH = 0.5                        # 45 deg V-bit chamfer round the top edges (Amir, 2026-11-29)
# engraved on the part out behind (Amir, 2026-11-29), his layout: 2 quote lines right-aligned, the source small at
# the bottom left. (text, height, side, y): logical Hebrew; reversed when drawn (the CAD's text runs left to right)
FOOT_TEXT = (("יש גל אחד שהוא שלי", 5.4, 1, 4.0, False),  # Amir, 2026-12-12: upright, right-aligned, no dots (2026-12-07: slanted, centred),
             ("וחתיכת שמיים", 5.4, 1, -3.5, False))           # no source
FOOT_TEXT_A = (("״ואני יודעת שבים", 5.4, 1, 8.0, True),   # was (2026-11-29 .. 12-07): the quote right-aligned + the source
               ("יש גל אחד שהוא שלי״", 5.4, 1, 0.5, True),
               ("לאה שבת, חתיכת שמיים —", 2.55, -1, -12.0, False))
FOOT_TEXT_B = (("״קופצים במים כוכבים״", 4.8, 0, 5.0, True),   # option B (Amir, 2026-11-30): Alon Olearchik, "Galim Galim"
               ("אלון אולארצ׳יק · גלים גלים", 2.9, -1, -9.0, False))
FOOT_FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "GveretLevin-Regular.ttf")   # handwriting (Amir, 2026-12-12; was David), free: OFL
FOOT_TEXT_W = 42.5                   # the block's width (foot 52: chamfers + R3 + margins)
FOOT_TEXT_TOP = 17.0                 # the block's centre behind the body's back: the top line ~6 from it, seen only if you look (Amir, 2026-11-30)
FOOT_ENGRAVE = 0.35                  # deep: a pocket with the engraving bit, as his Shiri bookmark (Amir, 2026-12-12; was 0.15 on the line)
FOOT_SCREWS_X = (FOOT_X0 + 13.0, FOOT_X0 + FOOT_W - 13.0)
# NOT USED since 2026-12-12 (glued); kept because the printed body has the posts.
# foot screws FROM THE TOP (Amir, 2026-12-01; was: from below into inserts, the heads 1.5 under the brass): M3 x 12 socket
# heads on the floor posts inside the body, through the plastic, into an M3 thread milled in the brass (1 mm end mill
# to Ø2.5, then the M3 thread mill d2). Driven with a 2.5 L-key from the back, cover off: its short leg goes straight
# down (19 free above the left head, under the Pi; 27 above the right one), the long leg out the back.
FOOT_TAP_D = 2.5                     # the brass hole the thread mill threads (M3 x 0.5)
FOOT_SCREW_L = 12                    # M3 x 12: through the post (9.25, the brass pulled up to the groove's roof) + 2.75 into the 3 mm
FOOT_POST_TOP = FOOT_H + 9.5         # the floor post the head sits on
FOOT_FRONT_GAP = 10.0                # behind the face's back bottom edge: the glass's bottom edge (z ~8.5) is in front of the housing
FLOOR_T = 2.5                        # the body's flat bottom


# ---------------------------------------------------------------- frames
def world(shp):
    """local -> world: lean back TILT about the face's bottom edge, then set the table at z = 0."""
    s = Rot(90, 0, 0) * shp                        # (x, y, z) -> (x, -z, y): front at y = 0, back +y, up +z
    s = Pos(0, 0, -R) * Rot(-TILT, 0, 0) * Pos(0, 0, R) * s  # lean back about the bottom front edge (y 0, z -R)
    return Pos(0, 0, R + T * math.sin(_t)) * s     # the face's back bottom edge on the table


def unworld(shp):
    """world -> local (the inverse of world()): the face square to z, the front up (+z), the back down."""
    s = Pos(0, 0, -(R + T * math.sin(_t))) * shp
    s = Pos(0, 0, -R) * Rot(TILT, 0, 0) * Pos(0, 0, R) * s
    return Rot(-90, 0, 0) * s


def on_bed(shp, flip=False):
    """For printing (Amir, 2026-12-01): lying square on the bed, z 0 up. flip=True: front down (the body);
    flip=False: back down (the cover, its outside on the bed)."""
    s = unworld(shp)
    if flip:
        s = Rot(180, 0, 0) * s
    return Pos(0, 0, -s.bounding_box().min.Z) * s


def to_world(x, y, d):
    """A local point (x, y, depth d) in world coordinates."""
    yy, zz = d, y + R                              # after Rot(90): back = d, up from the bottom edge = y + R
    return (x, yy * math.cos(_t) + zz * math.sin(_t), -yy * math.sin(_t) + zz * math.cos(_t) + T * math.sin(_t))


# ---------------------------------------------------------------- helpers (local)
def outline(off=0.0):
    """The clock's shape, offset inward by `off`: a circle, the bottom-right quadrant squared off (corner rounded)."""
    r, c = R - off, max(CR - off, 0.3)
    s = Circle(r)
    s += Pos(0, -r + c) * Rectangle(r, r - c, align=(Align.MIN, Align.MIN))
    s += Pos(0, -r) * Rectangle(r - c, r, align=(Align.MIN, Align.MIN))
    s += Pos(r - c, -r + c) * Circle(c)
    return s


def prism(sk, d0, d1):
    """A 2D sketch on XY extruded from depth d0 to d1 (z = -d0 .. -d1)."""
    return Pos(0, 0, -d1) * extrude(sk, d1 - d0)


def polar(r, a):
    return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))


def rect(x0, x1, y0, y1):
    return Pos(x0, y0) * Rectangle(x1 - x0, y1 - y0, align=(Align.MIN, Align.MIN))


def wbox(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN, Align.MIN, Align.MIN))


# ---------------------------------------------------------------- parts (local)
def face_l():
    f = prism(outline(), 0, T)
    f -= prism(Circle(WIN_R), -1, T + 1)
    front = f.edges().filter_by_position(Axis.Z, -0.01, 0.01)
    win = [e for e in front if e.geom_type == GeomType.CIRCLE and abs(e.radius - WIN_R) < 0.01]
    f = chamfer([e for e in front if e not in win], CH_OUT)      # 45 deg V-bit chamfers on the front, sanded round
    front = f.edges().filter_by_position(Axis.Z, -0.01, 0.01)
    f = chamfer([e for e in front if e.geom_type == GeomType.CIRCLE and abs(e.radius - WIN_R) < 0.01], CH_IN)
    f -= prism(Circle(POCKET_R), T - POCKET_D, T + 1)          # no other holes: the face is glued to the body
    return f


def body_l():
    """Printed FRONT-DOWN, flat on the bed (Amir, 2026-11-29): one flat 3 mm front plate: the maple is glued to its
    outer part, the glass rests on its inner part (r 53.. + 4 tabs), the 4 M4 go through it. No overhangs."""
    b = prism(outline() - outline(WALL), T, D)
    plate = outline() - Circle(LEDGE_R)
    for (x, y) in SCREEN_HOLES:                                  # lobes round the screen's back holes
        plate += Pos(x, y) * Circle(TAB_R)
    plate = fillet([v for v in plate.vertices() if abs(math.hypot(v.X, v.Y) - LEDGE_R) < 0.5], TAB_FIL)
    hx, hy = min(SCREEN_HOLES, key=lambda h: math.hypot(h[0] - USBC_OPEN[0], h[1] - USBC_OPEN[1]))
    a = math.pi / 2                                 # the plug block stands straight ABOVE the hole (up the clock), its
                                                    # end 2 from the head (Amir's photos, 2026-12-11; the side was wrong)
    off = M4_R + USB_TAB_WALL
    plate -= Circle(LEDGE_R) & (Pos(hx + (off + 20) * math.cos(a), hy + (off + 20) * math.sin(a)) * Rot(0, 0, math.degrees(a)) * Rectangle(40, 60))
    bosses = None
    for a in BOSS_A:                                             # cover bosses, full length from the plate to the cover
        bb = Pos(*polar(BOSS_PCD, a)) * Circle(BOSS_R)
        bosses = bb if bosses is None else bosses + bb
    b += prism(plate, LEDGE_D, LEDGE_D + LEDGE_T) + prism(bosses & outline(WALL + 0.01), LEDGE_D + LEDGE_T - 0.5, D - CT - COVER_PAD)
    for (x, y) in SCREEN_HOLES:
        b -= Pos(x, y) * prism(Circle(M4_R), LEDGE_D - 1, LEDGE_D + TAB_T + 1)
    for a in BOSS_A:                                             # inserts from the back (upright in the print)
        b -= Pos(*polar(BOSS_PCD, a)) * prism(Circle(INS_UP_R), D - CT - COVER_PAD - INS_UP_D, D - CT - COVER_PAD + 0.1)
    return b


def cover_pads(e=0.0):
    """The cover's pads round its screws (e > 0: grown, the room the body leaves for them)."""
    p = None
    for a in BOSS_A:
        q = prism(Pos(*polar(BOSS_PCD, a)) * Circle(BOSS_R + 1.0 + e) & outline(WALL + FIT - e), D - CT - COVER_PAD - e, D - CT + 0.1)
        p = q if p is None else p + q
    return p


def cover_l():
    c = prism(outline(WALL + FIT), D - CT, D)
    c += cover_pads()                                            # pads on the bosses: the heads sink into them
    for a in BOSS_A:
        c -= Pos(*polar(BOSS_PCD, a)) * prism(Circle(M3_R), D - CT - COVER_PAD - 1, D + 1)
        c -= Pos(*polar(BOSS_PCD, a)) * prism(Circle(COVER_CB_R), D - COVER_CB_D, D + 1)
    for i in range(5):                                           # vents over the Pi
        c -= prism(Pos(-10.25, -16.0 + i * 8.0) * SlotCenterToCenter(36.0, 3.0), D - CT - 1, D + 1)
    d_end = D - CT - SLEEVE_H
    c += prism(jack_sk(JACK_WALL, JACK_HOLE), d_end, D - CT + 0.1)
    c -= prism(jack_sk(0, JACK_HOLE), d_end - 1, D + 1)
    return c


def jack_sk(e, size=JACK):
    w, h = size[:2]
    return Pos(*JACK_C) * Rot(0, 0, SCREEN_ROT) * RectangleRounded(w + 2 * e, h + 2 * e, JACK_R + e)   # turned with the
    # screen: its long side along the plug's width, as the cable lies (Amir's photo, 2026-12-08); was flat


def jack_l():
    return prism(jack_sk(0), D + JACK_OUT - JACK[2], D + JACK_OUT)


def screen_l():
    return Rot(0, 0, SCREEN_ROT) * screen_l0()


def screen_l0():
    g = prism(Circle(GLASS_R), GLASS_D0, GLASS_D0 + GLASS_T)
    bw, bh, br = BOARD
    g += prism(rect(-bw / 2, bw / 2, -bh / 2, bh / 2) & Circle(br), BOARD_D[0], BOARD_D[1])
    for (x, y) in PI_POSTS:
        g += prism(Pos(x, y) * RegularPolygon(2.75, 6), BOARD_D[0], POST_D1)
    back = GLASS_D0 + GLASS_T
    for (x, y) in SCREEN_HOLES:                                  # the 4 holes in its back plate (M4, Waveshare: Ø4 here)
        g -= Pos(x, y) * prism(Circle(2.0), back - SCREEN_HOLE_D, back + 0.1)
    return g


def screws_l():
    """The screen's 4 x M4 x 6 (ledge tabs -> its back holes), to see them."""
    head_d = LEDGE_D + TAB_T
    s = None
    for (x, y) in SCREEN_HOLES:
        b = Pos(x, y) * (prism(Circle(2.0), head_d - SCREEN_BOLT, head_d) + prism(Circle(HEAD_D_M4 / 2), head_d, head_d + HEAD_T_M4))
        s = b if s is None else s + b
    return s


def pi_l():
    return Rot(0, 0, SCREEN_ROT) * pi_l0()


def pi_l0():
    p = prism(rect(PI_X0, PI_X0 + PI[0], -PI[1] / 2, PI[1] / 2), *PI_D)
    p += prism(rect(PI_X0 + 4, PI_X0 + PI[0] - 4, -PI[1] / 2 + 4, PI[1] / 2 - 4), PI_D[1], PI_D[1] + PI_PARTS)
    return p


# ---------------------------------------------------------------- the bottom (world)
def foot_y():
    """World y range of the foot: from just behind the body's bottom front to FOOT_L long."""
    y0 = to_world(0, -R, T)[1] + FOOT_FRONT_GAP
    return y0, y0 + FOOT_L


def bottom_parts():
    """World: the body's shell volume, the floor slab, the housing round the groove, the groove, the foot."""
    # all of it stops at the cover's front face (Amir, 2026-11-29): the cover is a plain plate, no notches
    shell = world(prism(outline(), T, D - CT))
    inner = world(prism(outline(WALL), T, D - CT))
    fy0, fy1 = foot_y()
    floor = wbox(-R - 5, R + 5, -10, 100, 0, FLOOR_T) & inner
    x0, x1 = FOOT_XL - 2.0, FOOT_X0 + FOOT_W + 2.0
    # the housing and the foot screws' bosses run forward to the front plate: printed front-down, nothing floats
    housing = wbox(x0, x1, -10, 100, 0, FOOT_H + 3.0) & shell
    for x in FOOT_SCREWS_X:
        housing += wbox(x - 4.5, x + 4.5, -10, 100, 0, FOOT_H + 9.5) & inner
    # ... but they keep off the screen's back: inside r 53 (the ledge's rule), a 45 deg cone from just behind the glass,
    # so they start 1+ mm behind it and still print without anything floating
    d0 = T - 0.5
    d1 = T + 1.0                                                 # r 53 kept clear to 1 behind the glass, then 45 deg
    keep = world(revolve(Plane.XZ * Polygon((0, -d0), (LEDGE_R, -d0), (LEDGE_R, -d1), (0, -d1 - LEDGE_R), align=None), Axis.Z))
    housing -= keep
    floor -= keep
    groove = wbox(FOOT_XL - FOOT_FIT, FOOT_X0 + FOOT_W + FOOT_FIT, fy0 - FOOT_FIT, 200, -1, FOOT_H + FOOT_FIT)
    x0f, x1f, yb0 = FOOT_X0, FOOT_X0 + FOOT_W, back_y_at(FOOT_H) - 1.0   # yb0: 1 inside the body's back, so the step is hidden
    cx, cy, rt = FOOT_TOE_X + FOOT_TOE_R, fy1 - FOOT_TOE_R, FOOT_TOE_R
    a1 = math.radians(215)                                       # where the inner curve leaves the toe's round
    p0 = (cx + rt * math.cos(a1), cy + rt * math.sin(a1))
    t0 = (-math.sin(a1), math.cos(a1))                           # the round's direction there
    L0, L1 = 22.0, 20.0
    with BuildSketch() as fs:                                    # from above: full width under the body, then one curve out to the toe
        with BuildLine():
            Polyline((x0f, yb0), (FOOT_XL, yb0), (FOOT_XL, fy0), (x1f, fy0), (x1f, fy1), (cx, fy1))
            CenterArc((cx, cy), rt, 90, 125)
            Bezier(p0, (p0[0] + L0 * t0[0], p0[1] + L0 * t0[1]), (x0f, yb0 + L1), (x0f, yb0))   # tangent at both ends
        make_face()
    foot = extrude(fs.sketch, FOOT_T)
    vz = foot.edges().filter_by(Axis.Z)
    foot = fillet(vz.filter_by_position(Axis.Y, fy1 - 0.01, fy1 + 0.01).filter_by_position(Axis.X, x1f - 0.01, x1f + 0.01), FOOT_CR)
    foot = chamfer(foot.edges().group_by(Axis.Z)[-1], FOOT_CH)  # top edges: the part seen from the back
    foot -= wbox(-200, 200, -100, foot_step_y(), FOOT_H, FOOT_T + 1)   # faced under the clock
    yc = back_y_at(FOOT_H) + FOOT_TEXT_TOP                       # close behind the body
    xc = FOOT_X0 + FOOT_W / 2
    for txt, h, side, y, it in FOOT_TEXT:                             # turned 180: reads standing behind the clock
        sk = Text(txt[::-1], font_size=h, font_path=FOOT_FONT, font_style=FontStyle.ITALIC if it else FontStyle.REGULAR,
                  align=(Align.MAX if side > 0 else Align.MIN if side < 0 else Align.CENTER, Align.CENTER))   # side 0: centred
        sk = Pos(side * FOOT_TEXT_W / 2, y) * sk
        foot -= Pos(xc, yc, FOOT_T - FOOT_ENGRAVE) * Rot(0, 0, 180) * extrude(sk, FOOT_ENGRAVE + 0.1)
    yb = (fy0 + min(fy1, back_y_at(FOOT_H))) / 2                 # foot screws: mid-way along the part under the body
    holes_b = None                                               # (the printed body keeps its 2 posts and holes, unused now)
    for x in FOOT_SCREWS_X:
        tr = M3_R                                                # clearance through the post; on its side in the print: teardrop, tip up (to the back)
        td = Circle(tr) + Polygon((-tr * 0.7071, tr * 0.7071), (0, tr * 1.4142), (tr * 0.7071, tr * 0.7071), (0, 0), align=None)
        hb = Pos(x, yb, FOOT_H - 0.1) * extrude(td, FOOT_POST_TOP - FOOT_H + 1)
        holes_b = hb if holes_b is None else holes_b + hb
    return floor, housing, groove, foot, holes_b, yb


def foot_step_y():
    """World y where the brass goes from 3 (under the clock) to its full 4."""
    return back_y_at(FOOT_T) + FOOT_STEP


def back_y_at(z):
    """World y of the body's back face (local d = D) at height z, near the bottom."""
    # the back plane: points to_world(x, y, D); solve z for y_local, return its world y
    yl = (z - T * math.sin(_t) + D * math.sin(_t)) / math.cos(_t) - R
    return to_world(0, yl, D)[1]


def foot_screws_l(yb):
    """World: the foot's 2 M3 x 12 socket heads FROM THE TOP: the head on the floor post inside the body, the shaft
    down through the plastic into the thread in the brass."""
    out = None
    for x in FOOT_SCREWS_X:
        sc = Pos(x, yb, FOOT_POST_TOP) * Cylinder(HEAD_D_M3 / 2, HEAD_T_M3, align=(Align.CENTER, Align.CENTER, Align.MIN))
        sc += Pos(x, yb, FOOT_POST_TOP - FOOT_SCREW_L) * Cylinder(1.25, FOOT_SCREW_L, align=(Align.CENTER, Align.CENTER, Align.MIN))
        out = sc if out is None else out + sc
    return out


def parts():
    below = wbox(-200, 200, -200, 200, -100, 0)
    floor, housing, groove, foot, holes_b, yb = bottom_parts()
    body = world(body_l()) + floor + housing
    body = body - groove - holes_b - below - world(cover_pads(FIT))   # the low pad (240) sinks into the foot's housing
    cover = world(cover_l()) - groove - below                  # one notch: the brass foot passes under it
    return {"face": world(face_l()), "screen": world(screen_l()), "screws": world(screws_l()), "pi": world(pi_l()), "jack": world(jack_l()),
            "body": body, "cover": cover, "foot": foot}


def check(P):
    ok = True
    flag = lambda c: "ok" if c else "PROBLEM"
    fy0, fy1 = foot_y()
    by = back_y_at(FOOT_H)
    names = list(P)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            v = (P[a] & P[b]).volume
            if v > 0.01:
                print(f"  overlap {a} / {b}: {v:.2f} mm3  PROBLEM"); ok = False
    zf = min(P["face"].bounding_box().min.Z, 99)
    print(f"Tilt {TILT:.0f} deg; depth square to the face {D:.1f} (face {T:.1f} + body {D - T:.1f}); "
          f"face front edge {to_world(0, -R, 0)[2]:.1f} above the table, lowest face point z {zf:.2f}")
    print(f"  foot y {fy0:.1f}..{fy1:.1f}: {by - fy0:.1f} under the body (at its top), {fy1 - by:.1f} out behind")
    print(f"  face {T:.1f}: lip {LIP} (glass {GLASS_AIR:.1f} behind it), the glass's back flush with the wood's back ({FRONT_T:+.1f})")
    pd = GLASS_D0 + 3.95 + 6.4                                    # the screen's USB-C: its centre's depth (STEP: 10.35 behind the glass's front)
    run = D + JACK_OUT - pd
    print(f"  power: screen USB-C opening at ({USBC_OPEN[0]:.1f}, {USBC_OPEN[1]:.1f}), the jack straight behind its plug at "
          f"({JACK_C[0]:.1f}, {JACK_C[1]:.1f}); {run:.1f} from the port to the jack's face, the cable is {CABLE_L:.0f} overall  "
          f"{flag(run + PLUG_OUT <= CABLE_L)}")
    print(f"  ledge r {LEDGE_R} vs board corners r {BOARD[2]}: {LEDGE_R - BOARD[2]:.1f} clear  {flag(LEDGE_R - BOARD[2] >= 2)}")
    bw, bh = BOARD[0] / 2, BOARD[1] / 2                          # tabs vs the board's edges (board behind the glass)
    gap = min(math.hypot(max(abs(x) - bw, 0), max(abs(y) - bh, 0)) for x, y in SCREEN_HOLES) - TAB_R
    print(f"  ledge tabs (r {TAB_R}) vs the board's edges: {gap:.1f} clear  {flag(gap >= 1.5)}")
    gh = gap + TAB_R - HEAD_D_M4 / 2
    print(f"  M4 heads (Ø{HEAD_D_M4:.1f}) vs the board's edges: {gh:.1f} clear  {flag(gh >= 1.0)}")
    reach = SCREEN_BOLT - TAB_T
    print(f"  screen bolts M4 x {SCREEN_BOLT}: {reach:.1f} into the screen's {SCREEN_HOLE_D} deep holes, "
          f"{SCREEN_HOLE_D - reach:.1f} short of the bottom  {flag(2.5 <= reach <= SCREEN_HOLE_D - 0.3)}")
    # screen bolts: a straight hex key (3 mm) from the back, before the cover, Pi and foot go on
    for (x, y) in SCREEN_HOLES:
        key = world(Pos(x, y) * prism(Circle(1.6), LEDGE_D + TAB_T + HEAD_T_M4, D + 40))
        hit = (key & P["body"]).volume + (key & P["pi"]).volume
        ok &= hit < 0.01
        print(f"  M4 at ({x:+.1f}, {y:+.1f}): key from the back {'clear' if hit < 0.01 else f'hits {hit:.1f} mm3'}  {flag(hit < 0.01)}")
    # screw lengths: each must reach into its insert (4 long) and stop short of the hole's bottom
    for name, L, through, hole in (("cover", COVER_SCREW_L, CT + COVER_PAD - COVER_CB_D, INS_UP_D),):
        reach = L - through
        good = min(reach, INSERT_L) >= 3.0 and reach <= hole - 0.3
        ok &= good
        print(f"  {name} screws M3 x {L}: {reach:.1f} past the part, {min(reach, INSERT_L):.1f} of thread in the {INSERT_L:.0f} long "
              f"insert, {hole - reach:.1f} short of the {hole:.0f} deep hole's bottom  {flag(good)}")
    print(f"  foot glued: {FOOT_T} brass, {FOOT_H} under the clock in the {FOOT_H + FOOT_FIT} groove; the full {FOOT_T} starts {FOOT_STEP} behind the cover")
    rho = {"face": 0.70e-3, "body": 1.27e-3 * 0.45, "cover": 1.27e-3 * 0.45, "foot": 8.5e-3}   # maple, PETG (~45 % solid), brass
    extra = {"screen": 75.0, "pi": 25.0}                                                       # g, estimates
    m = {k: P[k].volume * v for k, v in rho.items()} | extra
    c = {k: P[k].center(CenterOf.MASS) for k in m}
    M = sum(m.values())
    X = sum(m[k] * c[k].X for k in m) / M
    Y = sum(m[k] * c[k].Y for k in m) / M
    Zc = sum(m[k] * c[k].Z for k in m) / M
    print("  mass: " + ", ".join(f"{k} {m[k]:.0f} g" for k in m) + f"; total {M:.0f} g")
    print(f"  centre of mass x {X:.1f}, y {Y:.1f}, z {Zc:.1f}: {Y - fy0:.1f} behind the brass's front edge (y {fy0:.1f}), "
          f"{fy1 - Y:.1f} in front of its back  {flag(Y - fy0 >= 10)}")
    # a push on the screen's centre, square to the glass, tips it back over the foot's back edge
    top = to_world(0, 0, 0)
    g = 9.81e-3
    F = M * g * (fy1 - Y) / (top[2] * math.cos(_t) + (fy1 - top[1]) * math.sin(_t))
    # sideways: the support outline = the face's flat on the table + the foot's bottom (convex hull)
    from scipy.spatial import ConvexHull
    import numpy as np
    bot = P["foot"].faces().sort_by(Axis.Z)[0].outer_wire()
    pts = [(v.X, v.Y) for v in bot.positions([i / 200 for i in range(200)])] + [(0, to_world(0, -R, T)[1]), (R - CR, to_world(0, -R, T)[1])]
    pts = np.array(pts); hv = pts[ConvexHull(pts).vertices]
    side = min(abs((X - a[0]) * (b[1] - a[1]) - (Y - a[1]) * (b[0] - a[0])) / np.hypot(*(b - a))
               for a, b in zip(hv, np.roll(hv, -1, axis=0)))
    Fs = M * 9.81e-3 * side / to_world(0, 0, 0)[2]
    print(f"  sideways: the centre of mass {side:.1f} inside the support outline; a sideways push at the screen's centre needs {Fs:.1f} N  {flag(Fs >= 2.0)}")
    print(f"  tipping back: a push square to the screen's centre (z {top[2]:.0f}) needs {F:.1f} N (a tap is 0.5-1.5)")
    return ok


if __name__ == "__main__":
    import os
    P = parts()
    check(P)
    out = os.path.join(os.path.dirname(__file__), "..", "export")
    os.makedirs(out, exist_ok=True)
    for k, flip in (("body", True), ("cover", False)):         # printing: the body front down, the cover outside down
        export_stl(on_bed(P[k], flip), os.path.join(out, f"clock_{k}.stl"))
    for k in ("face", "foot"):
        export_step(P[k], os.path.join(out, f"clock_{k}.step"))
    print("exported to", os.path.abspath(out))
