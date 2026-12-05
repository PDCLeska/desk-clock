# Desk clock

## 1. Status (2026-11-18)
Project started from Amir's two concept renders (front view and the face alone). Decisions are in `CLAUDE.md`.
Nothing designed or bought yet. Code: https://github.com/PDCLeska/desk-clock

## 2. Still open
1. Walnut inner ring: 3 mm asked, but the 3.175 bit can't cut a 3.0 groove: make it 3.5, or cut the groove with the
   set's 2 mm bit.
2. Wood: maple or cherry.

## 3. The brass foot (Amir, 2026-11-28)
- **10 mm brass block**: it is the clock's weight, so a tap on the screen doesn't tip or slide it. First size:
  **60 wide x 40 deep, ~200 g**: half in a groove under the body, ~30 mm out behind (seen only from the back).
  Rough check (clock ~250 g, body 30 deep): takes a ~2.3 N tap at screen height (none: ~0.6 N). Felt / rubber pads under.
- Milled on the Carvera (accurate): Spiral 'O' Single Flute **for Metal 3.175 x 12**, step-down 0.3-0.5, 300-500
  mm/min at 10,000 rpm, no coolant.
- **No threads** (Amir): 2 plain Ø3.4 holes, a **Ø6.2 x 3.3** recess underneath for each head (as the nightstand's
  bottom plate, `nightstand/shell/shell.py` HEAD_POCKET_*), **Preciva M3 socket heads (5.5 x 3) x 10 or 12** up into
  **M3 heat-set inserts** in the plastic base. All from the Preciva kit he has.

## 4. Lesson from the wave machine: the screen's back (2026-11-14)
The wave machine's hood holds the glass on a ledge (inner edge r 48). In CAD, Waveshare's 3D model of the screen
(`wave-machine/cad/parts/waveshare_3.4_dsi_c.stp`) has everything behind the glass inside r 45 (posts r 44.6), so
3 mm clear; **on the real screen the board touched the ledge**. The real screen differs from Waveshare's model (or
sits off-centre). Before drawing any seat for the glass here: **measure the real screen's back** (board size, how far
each edge is from the glass edge, posts, connectors) and design from those numbers, not from the STEP.

**Measured (2026-11-29, Amir's flatbed scan, scale checked on the Ø115 back plate):** board ~89 x 63, centred on the
glass within 1 mm; Amir: ~8 mm from a board corner to the glass edge, so the corners are at r ~50. Cause found: the STEP
*does* have the board (85.6 x 65, corners r 50); the wave machine's CAD had dropped it as if it were a Pi. The hood's
ledge now starts at r 53. Here: anything that touches the screen's back stays outside r 53, except at the board itself.
Still to measure: the board's height off the black plate, and the 4 holes in the black plate (at 45 deg, r ~52).

## 5. Parts to buy
- Raspberry Pi 3A+ (a second one: the wave machine keeps its own).
- Waveshare 3.4inch DSI LCD (C), round 800 x 800 (the one on the wave machine) + its DSI ribbon.
- 10 mm brass (at least 60 x 40); maple or cherry and walnut blanks. Screws + inserts: the Preciva M3 kit (in hand).

## 6. Epoxy test on the leftover maple disc (Amir, 2026-12-03)
- The Ø80 maple disc cut out of the face's window: a test before epoxy on real pieces. TotalBoat epoxy + Black Diamond
  pigment, blue. A volleyball with 2 mm wood seams (panels filled) + 4 grooves 1 / 1.5 / 2 / 3 wide, all 1.8 deep, 1 mm end
  mill, one setup (disc in the L bracket corner, centre at 40, 40).
- Files live in the backgammon repo (the ball is the walnut opener's): `cad/epoxy_test.py`,
  `export/epoxy_test/epoxy_test.dxf` (branch `opener`). Thickness not measured yet.
