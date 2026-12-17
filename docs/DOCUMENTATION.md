# Desk clock

## 1. Status (2026-11-18)
Project started from Amir's two concept renders (front view and the face alone). Decisions are in `CLAUDE.md`.
Nothing designed or bought yet. Code: https://github.com/PDCLeska/desk-clock

## 2. Still open
1. Measure: the glass body's thickness, the Pi 3A+'s tallest part and power socket, the screen's Pi posts (list in 6).
   The screen's 4 back-plate holes: M4 (Waveshare's drawing), depth (3.5 assumed) and centre spacing (75.0); the
   screen board's real size and position (scan 89 x 63 centred; Waveshare 85 x 65, set low).
   **The Pi's power plug (2026-11-29, the nightstand lesson, section 6): a straight micro-USB plug does not fit.**
2. The face's engraving (waves + swirls, concept in 6): not drawn yet.

## 2b. Before the first test print (checklist, 2026-11-29)
**A. Measure (Amir), each is one number in `clock.py`:**
1. Glass: diameter (115); **thickness 5.95 with its film (Amir, 2026-11-30)**: ~5.9 bare, the model keeps 6.0 (the back sits flush on the body, so the air in front of it is 0.25-0.3, not 0.2; the face files do not change).
2. Screen back: the 4 M4 holes' **depth (3.5)** and centre spacing (75.0).
3. Screen board: **width x height and where it sits** (scan 89 x 63 centred vs Waveshare 85 x 65 set low); its
   front / back behind the glass (7.5 / 16.6); anything sticking out past the board; the **DSI ribbon's connector**
   and the room for the ribbon's fold (not modelled).
4. The Pi's 4 posts: positions (58 x 49) and height (the Pi's board 17.1 behind the glass front).
5. Pi 3B+: **tallest part (16 assumed: the USB stack)**: is a GPIO header soldered, does anything plug onto it (screen power?);
   which edge the micro-USB ends up on (up / down cable); SD card reachable with the cover off.
6. The USB-C female end (for its bracket: section 6).
7. The brass: actual thickness (3) and size (>= 100 x 92; the sheet is 100 x 200). The maple blank's thickness: **19.25-19.33 measured (Amir, 2026-11-30)**, the face is 8.7: thin it first.

**B. Clearances in the model now:**
| Where | Gap | Note |
|---|---|---|
| Cover in the body, brass in its groove | 0.25 a side | the nightstand's `FIT` |
| Glass in the front wall's hole | 0.5 a side (r 58 / 57.5) | |
| Glass in the maple pocket | 0.3 a side (Ø115.6) | CNC, exact |
| Glass to the lip | 0.2 air | depends on the glass's thickness |
| Ledge to the board's corners / tabs to its edges / M4 heads | 3.0 / 2.2 / 2.5 | depends on A3 |
| Pi's parts to the cover | 4.3 | Amir, 2026-11-30: the display ribbon folds over its connector (depth 44) |
| Holes | M4 Ø4.5, M3 Ø3.4, inserts Ø4.0 upright | the nightstand's tested sizes |
| Screws | M4 x 6: 3.0 of 3.5; M3 x 8 / x 12: 4 of thread | |

**C. Printing (black PETG, P1S, body front-down, flat on the bed):**
- The front plate is the first layers: flat, no overhangs; the glue face is the bed side.
- The foot screws' 2 holes through the floor posts print on their side: **Ø3.4 + a teardrop** (2026-12-01: the screws
  come from the top now, no inserts there).
- The cover's 4 insert holes are upright (Ø4.0). Elephant foot on the front face only matters for the glue: fine.
- Cover: flat, outside down. Both fit the P1S (256).

**D. Test pieces before the full body (PETG, ~1 h each):**
1. **Front slice** (the body's front 15 mm: front wall, ledge, 1 tab with its M4 hole): the glass goes in, sits on
   the ledge, an M4 x 6 bites its hole; with a PLA stand-in lip ring, the glass's 0.2 air.
2. **Back slice** (the last 6 mm + the cover): the cover's fit (0.25), 2 bosses with inserts, M3 x 8 bite.
3. **Groove slice** (the bottom with the groove + one foot post): the brass slides in (0.25); with the thread test
   (`export/foot_cam/thread_test.dxf`), an M3 x 12 from the top bites the brass.
4. Done (2026-12-01): the USB-C jack (14.33 x 8.93 x 23.3, cable Ø4) in a printed sleeve on the back cover, low left, standing 3 proud; the body 3 deeper (47) so the cable runs 41 straight to the glass (needs 39, Amir); snug + epoxy (`JACK_*` in clock.py, docs/clock_jack_section.png).
5. **Power through the screen (Amir, 2026-12-02):** the micro-USB-to-USB-C cable gave nothing from a USB-C charger (no
   CC resistors in it); the screen board's own USB-C works and feeds the Pi through the 4-pin lead. So the **screen + Pi are
   turned 90 deg** (clockwise seen from the back: `SCREEN_ROT`): the screen's USB-C comes down to the bottom right (seen from
   the back) and the jack moves straight behind it, (-33.5, -28.2) in the model (the female end of Amir's 2.09 in / 53 mm
   90 deg USB-C cable, the nightstand's): 37 from the port to the jack's face. **Only the back cover changes; the body is the
   same** (the 4 screen bolts sit every 90 deg; the ledge is a full ring). The port's place is from Waveshare's STEP:
   measure it on the real screen. The Pi now sits over the left foot screw: **screw the foot on before the screen.** The
   picture and the touch are turned 90 deg in software (2026-12-08: `ROT=90` in `pi/kiosk.sh`, the page turns itself
   clockwise and turns each touch back; on the Pi). ![power via the screen](power_via_screen.png)
   2026-12-08, Amir's photo of the real fit (head 4 x 9): the plug's head sits on the model's cable line (within ~1), so
   the port's place holds; the jack hole is **turned too** (tall seen from the back, as the cable's female end lies; it
   was still flat). ![jack turned](jack_turned.jpg)

**E. Not modelled yet:** the DSI ribbon's path; the screen's power wires (if any); the power cable inside; the Pi's
heat (5 vents: check its temperature closed up).

## 2a. The face: one piece of hard maple (Amir, 2026-11-28)
Simplified: the face is **all hard maple**, one piece, no second wood and no inner ring (a stepped walnut ring in a
cherry face was tried first and dropped). Maple over walnut: the V-bit engraving reads clearly on it; over cherry:
cherry burns easily and darkens to red-brown, fading the engraving (Janka: hard maple ~1450, walnut ~1010, cherry ~950).
Made like the wave machine's walnut ring: Carvera, 2 setups, pin flip; a pocket in the back for the glass, a lip in
front hiding the glass's black band (glass Ø115).
- ~~Glass 4 mm behind the wood~~ (2026-11-28): now a **2.5 lip**, see the change below.
- **The wave machine's ring, as is** (`wave-machine/cad/v2.py` RING_*, `ringcam.py`; branch
  `claude/wave-machine-assembly-procedure-8bf508`): **Ø134 x 8**, 4 mm lip, **Ø95 window**, back pocket **Ø115.6 x 4**
  (1 mm black foam + the glass body's front 3). **Front edges: a 45 deg V-bit chamfer, sanded round afterwards**
  (we machine 2D only: the CAD's R3 / R1.5 rounds are not cut).
- **Screen mount, solved there:** the glass body (Ø115 x 6) is clamped between the ring's lip (foam in between) and a
  **2 mm printed ledge r 53..66** on the body's inside (open 60 deg at the bottom for the ribbon); **4 x M3 x 8** from
  inside, through the ledge and wall (2 + 3 = 5 mm of body), into **Ø4.0 x 5 deep epoxied inserts at r 62.4, 45 deg**
  in the ring's back: as actually cut on the wave machine (its model still says 6 deep). Screw and hole depth must
  match: M3 x 10 needs 6 deep holes (a 10 in a 5 deep hole bottoms out and pushes on the front). 5 deep keeps 3 mm of
  maple over the inserts, under the engraving. The glass
  rests on r 53..57.5, clear of the board's corners (r ~50). So the board's height and the black plate's 4 holes are
  not needed.
- **Change (Amir, 2026-11-29): a 2.5 mm lip, only for the look; the screen is bolted from the back** (in `clock.py`).
  The wood still covers the glass's wide black band (flush was tried in a sketch, `docs/flush_option.png`: too much
  black, the maple only 9 wide). Pocket **Ø115.6 x 5.5**; the glass stands 0.2 behind the lip (does not touch it);
  **no foam**. The screen is held by its **4 back-plate holes** (Waveshare STEP: 45 deg, x/y +-37.5 = r 53, Ø3.3 slots
  6.5 long, 3.5 deep, blind): **4 x M3 x 6** through 4 tabs (r 4) on the ledge, 3 into the holes, 0.5 short. The ledge
  is now **3 thick** so the face screws keep M3 x 8 with 4 of thread. To check: the holes' thread and depth (does a kit
  M3 bite?); M3 x 6 is from the kit if it does. ![screen bolts](clock_screen_bolts.png)
- **Change (Amir, 2026-11-29): no holes in the wood; the face is glued** to the body's front wall, and the screen's
  holes are **M4** (Waveshare's drawing), not M3: **4 x M4 x 6 socket head** (DIN 912) through Ø4.5 holes in the ledge's 3 mm tabs: 3.0 into the 3.5 deep holes (an M4 x 8 needs the tabs 5 thick: `TAB_T`).
  The screen goes in from the front, is bolted, then the face is glued over it: **the screen stays in for good** (the
  Pi and its cable stay reachable from the back). No insert holes in setup 2. Magnet pins were weighed (Amir: printing
  them is a nightmare) and a printed carrier from the back (the glass can't pass the floor and the foot's housing).
- **Change (Amir, 2026-11-29): maple 8.7 thick, lip 2.5, 0.2 gap, the glass's back flush with the wood's back.** The body's front
  is then **one flat 3 mm plate**: the maple is glued to its outer part, the glass rests on its inner part (r 53.. +
  4 tabs), the 4 M4 x 6 go through it. The body prints **front-down, flat on the bed**: no step, no cone, no
  overhangs. The glass sits 0.2 behind the lip (it never touches the wood). Pocket Ø115.6 x 6.2. From a thicker blank:
  face the back down to 8.7 in setup 2 (a 2D facing pocket inside a circle r 74.5, as the wave machine; 2026-11-30).
  **Window Ø93 (Amir, 2026-11-30):** was Ø95; the wood covers 1 more of the glass's black ring, ~2.7 of it still
  shows round the picture (~Ø87.6, Waveshare's: hard to measure on the real screen). ![black ring](black_band.png)
  ![edge](edge_section.png)
  The screen's 4 holes sit at r 53, the plate's edge, so each has a **lobe**: Ø9 (2.25 of plastic round the Ø4.5
  hole; Ø7.5 left 1.5 and would crack, Amir), blended into the plate with R2 (no sharp notch). 1.5 clear of the
  board's edges in the model: check on the real screen (Waveshare draws its board lower, nearer the bottom holes).
  The foot's housing and bosses run forward to the plate (nothing floats when printed) but keep off the screen's
  back: r 53 clear to 1 behind the glass, then 45 deg. ![lobe](screen_lobe.png)
- **Cutting order (Amir, 2026-11-29), so the thin lip is always on the MDF:**
  - *Setup 1, front up* (the full 19.3 blank): the topography (engraving bit), the window chamfer (V-bit line at
    r 46.5, the Ø93 window; half falls in the window), the outside chamfer (V-bit line on the outline), the 2 pin holes.
  - *Setup 2, flipped, front down on the MDF:* **Z zero on the MDF**; first **face the back from 19.3 to 8.7 inside
    r 74.5** (Amir, 2026-11-30: the wave machine's facing circle, the blank's ends stay full for the clamps), then
    the pocket's floor at Z +2.5 (an exact lip whatever the blank's thickness); the pocket, the window through, the
    outline through last.
  - **Files: `cad/facecam.py check export`** -> `export/face_cam/`: `face_pins.dxf`, `face_1_front.dxf`,
    `face_2_back.dxf`, one layer per operation (DXF origin = the blank's front-left corner = XY zero, both setups).
    | Setup | Layer | Bit | Studio operation |
    |---|---|---|---|
    | 1 | pins | 3.175 flat | pocket Ø4.1, 21.8 deep (through + 2.5 into the MDF) |
    | 1 | test_engrave / test_chamfer | engraving / V-bit | first, on the blank's left end: burn and width check |
    | 1 | topo (73 lines) | engraving | 2D Contour ON line, 0.4 deep |
    | 1 | chamfer_window / chamfer_outline | 90 deg V-bit | 2D Contour ON line, 1.5 / 2.0 deep |
    | 1 | witness | 3.175 flat | pocket, 10 deep |
    | 2 | facing | 6 flat | pocket **facing + pocket circles** (a ring: the middle is never faced), 0 -> 10.6 |
    | 2 | witness | 6 flat | pocket 8 sq, 12.3 deep (meets the front's: the flip check) |
    | 2 | pocket | 6 flat | pocket **pocket + island circles** (r 40: the band under the window cut too), 0 -> 16.8 (Z 2.5) |
    | 2 | window | 6 flat | contour inside, 16.8 -> 19.6: the Ø80 disc drops out (double-sided tape under it) |
    | 2 | outline | 6 flat | contour outside, through, 4 tabs at the orange marks (`tabs` layer) |
    Setup 2 is all the **6 mm flat (22 flute)** (Amir, 2026-11-30): one bit, the facing ~30 min instead of ~72. Both bits
    stick out **>= 24** from the collet: the pin holes are 21.8 deep, and in setup 2 the collet nut passes over the
    facing's wall (full 19.3) while the outline cuts through. Pins no more than ~4 proud of the blank in setup 2. ![face cam](face_cam.png)
  - Holding in setup 2: **no tape under the face** (it would leave glue in the engraving): pins, clamps on the blank's
    scrap ends, **3-4 tabs** on the outline (~3 wide x 1 high, cut and sanded after), **at the blank's ends only**: the
    blank measured 139.7 (Amir, 2026-11-30), so the sides keep only ~2.85 and the bit cuts ~0.3 past them (edge_margin.png), tape only in the middle of the
    window disc (scrap). Paper under the face against scratches. If more grip is ever needed: painter's tape + CA.
  - The chamfers and the through cuts are on opposite sides of the flip: a 0.1-0.2 pin error shows as an uneven
    chamfer, gone when sanded round.
- **Blanks: maple 5.5 x 10 in (139.7 x 254)**, in hand. The face (<= 134) leaves ~60 mm at each end, round the pins
  (x -80 / +90) and witness windows (x +-88): **test cuts go there**, on the real blank: V-bit lines and a pocket
  corner, to check for burning (maple scorches if the bit rubs: sharp bit, brisk feed, Makera Studio's hardwood preset
  to start).

## 3. The brass foot (Amir, 2026-11-28)
- **Now (Amir, 2026-11-30): 3 mm brass, the swept foot, 100 x 92**, cut from his 100 x 200 x 3 sheet (no 10 mm
  block; room for a second try). Behind the body as planned: 52 wide (x 6..58), one curve out to the toe (R7) at
  x -42, R3 back-right, 65 out behind, text unchanged. Under the body (not seen) it widens to x -20: the face's round
  edge is < 3 above the table only that far (at -42 it showed under the round side, Amir's view). 179 g, total 366 g:
  sideways 2.0 N, back 2.5 N (Amir took 92; 110: 2.2 / 3.0, 130: 2.5 / 3.6; the 10 mm block: 3.0 / 2.6).
  Tried and dropped the same day: a plain 100 x 130 plate (R30 / R8 corners): 3.4 / 4.3 N.
  **Screws from the top (Amir, 2026-12-01):** 2 x M3 x 12 socket heads on the floor posts inside the body (Ø3.4 through
  the post), into an M3 thread in the brass: 9.5 through the post, 2.5 into the brass (5 threads), the tip 0.5 above
  its bottom. In the brass: Ø2.5 through with the 1 mm end mill (from the bookmark), then the M3 thread mill (d2,
  pitch 0.5); test first on an offcut (`cad/footcam.py` -> `export/foot_cam/foot_top.dxf` (layers outline, tap_2.5;
  holes at (61.0, 15.2) and (87.0, 15.2) from the foot's front-left corner) and `thread_test.dxf`). Fitting: cover
  off, a 2.5 L-key, the short leg straight down (19 free above the left head under the Pi, 27 above the right), the
  long leg out the back (`clock.py check`). The underside is flat now: no heads, no counterbores. Was (2026-11-30):
  M3 x 6 from below into heat-set inserts, the heads 1.5 below the brass. Looked at the same day and dropped: magnet
  pairs (keyed, then a dovetail slide with a magnet catch: the printed lips would break). 0.5 chamfer round the top. The rest of this section is the
  10 mm history.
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
Not needed for the ledge mount (2a): the board's height off the black plate and the plate's 4 holes (45 deg, r ~52).

## 5. Parts (Amir, 2026-11-28: screen, Pi, wood and the rest in hand from the nightstand and the wave machine)
- In hand: the **Pi 3 Model B+ from the wave machine** (Amir, 2026-11-29: a new 3A+ is not sold; 85 x 56, the same
  58 x 49 holes, ports ~16 tall: the body is 44 deep (Amir, 2026-11-30: room for the ribbon's fold), was 41.2, 34.2; 1 GB RAM), the Waveshare 3.4inch DSI LCD (C) (round 800 x 800) and its DSI ribbon (the OSOYOO 150 / 300 /
  500 set), maple and walnut, the Preciva M3 kit (socket heads + inserts), 1 mm black EVA foam, black PETG matte, black PLA,
  stick-on rubber feet, **3 mm brass sheet 100 x 200** (Amir, 2026-11-30; the foot is 100 x 92, the rest to clamp or a second try).
- **To buy (2026-11-29):**
  - **Fgruh 535 pcs M4 socket head kit, 304 (A2-70)** (Amazon; M4 x 6 / 8 / 10 / 12 / 16 / 20 / 25, nuts, washers):
    the screen takes 4 x **M4 x 6** (the M4 x 8 spare: `TAB_T` = 5).
  - **Slow epoxy (30 min)** for the face.
  - **Power (was, until 2026-12-02: now through the screen's USB-C, D.5): micro-USB (Pi) to USB-C female, 90 deg, up + down 2-pack** (zdyCGTime, 30 cm, Amazon): one of the 2
    fits whichever way the Pi's socket ends up; the USB-C female end held in the back cover as the power jack (a
    printed pocket, measured when it arrives), so any USB-C charger >= 5 V 2.5 A powers it. Check
    `vcgencmd get_throttled` with the screen on (the nightstand showed under-voltage once).
  - A microSD card if none is spare. Optional: black paint / lacquer stick for the engraving, felt for under the foot.

## 6. Design (2026-11-28, v2): `cad/clock.py`, pictures `cad/render.py`, 3D viewer `review/`
Run: `C:\Users\leska\cadenv\Scripts\python.exe cad/clock.py` (checks + export/), then `cad/render.py`.
**3D viewer:** `review/serve.py` (port 8771, `.claude/launch.json` "review"): rebuilds when `cad/*.py` is saved; the
nightstand's viewer (opening slider, section cut, parts list, collision check).

![front](clock_front.png) ![side](clock_side.png)
![back](clock_back.png) ![section](clock_section.png) ![exploded](clock_explode.png)

Concept for the face's engraving (Amir, 2026-11-28): waves across the whole face, 3 swirls (top right, right, bottom
left), a step round the window: ![concept](concept_face.webp)

**The screen leans back 15 deg** (as the nightstand): the face and body are built square to the screen, then tilted;
the body is cut flat underneath (a wedge at the bottom, with a 2.5 floor). The clock stands on the face's back bottom
edge (its front edge is 2.1 above the table) and on the brass foot.

**Screen bolted to the ledge, face glued (2026-11-29):** the screen's back plate sits on the ledge, 4 x M4 x 6
through the ledge's tabs into its back-plate holes; the glass stands 0.2 behind the maple lip. The face is glued to
the front wall (~45 cm2 of glue ring): **slow epoxy (30 min)**, the PETG sanded (120) first; not super glue (no time to
line it up, brittle, holds PETG poorly).

Stack square to the face (depth d): face 0..8 (lip 0..2.5, air 0.2, glass 2.7..8.7) | body front wall 8..8.7
(hole r 58) | ledge 8.7..11.7 (r 53.., tabs to r 49) | screen board 10.2..19.3 | Pi 3A+ on the screen's 4 posts, board
19.8..21.2, parts to ~30.2 | 1.5 clear | back cover 31.7..34.2. **34.2 deep square to the face** (face 8 + body 26.2).

- **Outline:** Ø134 round, the bottom-right quadrant square, corner R8 ("slightly rounded": to confirm).
- **Face front edges chamfered 45 deg** (V-bit, then sanded round): **2.0 outside, 1.5 round the window**.
- **Order:** screen into the body from the front, onto the ledge; 4 x M4 x 6 from behind (cover, Pi and foot off; a
  straight key reaches all 4: checked); face glued on (clamped evenly, glass not touching the lip); foot; the Pi onto
  the screen's posts, ribbon, **power plug**; the cover.
- **The Pi's power plug (the nightstand lesson):** there, a straight USB-C plug did not fit (~27 out of the Pi + ~14 for
  the cable's turn = 43 > 35 of room); fixed with an **L-shaped (90 deg up/down) cable**. Here the Pi 3A+ takes
  **micro-USB** on a long edge, 10.6 from a short edge. Room from the Pi's edge in the model (plug 11 x 7): power edge
  down 21 (or 14), up 24 (or 34). A straight micro-USB plug needs ~20 + ~10 for the turn = ~30: **it fits only in one
  corner, and the placeholder cable slot (low left) does not**. Fix: a **90 deg micro-USB cable, the plug pointing
  back**, straight out through a slot in the cover (no turn inside). Also from the nightstand: a proper **5.1 V 2.5 A**
  supply (the nightstand showed under-voltage with its screen), and check `vcgencmd get_throttled` with the screen on.
  To decide once the Pi is measured: which way the Pi sits on the posts (power edge up or down).
- **Chamfers OK** (Amir, 2026-11-28).
- **Body (black PETG):** 2.5 wall, front wall + ledge in one print, open back; 4 cover bosses at 0/90/180/240 deg
  (r 61, inserts 6 deep): off the 45 deg face screws' axes, and 240 stays above the slanted floor.
- **Back cover:** 2.5 thick, sits inside the wall on the bosses, 4 x M3 x 8; 5 vent slots over the Pi; a cable slot
  low left (placeholder). **A plain plate** (Amir, 2026-11-29: too many details at the back): the floor, the foot's
  housing and its 2 screw bosses stop at the cover's front face, so the cover's only notch is where the brass foot
  passes under it.
- **Swept foot (Amir's sketch, 2026-11-29; refined with GPT's notes):** behind the body the brass sweeps out to the
  left in **one smooth curve** (a Bezier, tangent to the straight edge under the body, so no kink at the PETG, and
  tangent to the toe) to a **round toe R7** at x -45, under the round side. The outer edge stays straight, parallel to
  the flat side. Still 10 thick (Amir's, for the weight; GPT said 8), 1.0 chamfer round the top. The clock tipped
  sideways at only **1.2 N**, now **2.9 N** (tipping back 2.5 N). 103 x 70 x 10 (Amir, 2026-11-30: was 66; room for the text behind the deeper body), **402 g**, total ~590 g; sideways 3.0 N, back 2.6 N.
  Under the body unchanged (x 6..58, the groove). Checked in `clock.py` (the support outline: the face's flat + the
  foot's bottom). ![foot](foot_engrave.png)
- **Fits: 0.25 a side, the nightstand's standard** (`FIT`, Amir 2026-11-29): the cover in the body, the brass in its
  groove and the cover's notch. Holes as the nightstand: M3 clear Ø3.4, inserts Ø4.0 printed upright (its test).
- **Brass foot: 52 x 66 x 10 (~290 g)** (was 60 x 40): the flat is only 59 long, so 60 wide does not fit; leaning
  back 15 deg moves the weight back, so the foot is longer behind. x 6..58, starts 10 behind the face's back bottom
  edge (the glass's bottom edge is in front of it), ~21 under the body, **~45 out behind**. 2 x M3 x 12 from below
  (Ø6.2 x 3.3 recesses) into inserts in bosses above the groove. **Back corners rounded R3** (part of the outline cut) and **top edges chamfered 1.0** (Amir, 2026-11-29):
  the 90 deg V-bit on the top setup (with the outline cut), light passes in brass; the chamfer under the body is
  hidden by the groove.
- **Engraved (Amir, 2026-11-29):** his quote on the part out behind, turned to read standing behind the clock, his
  layout, font **David** (Windows' david.ttf): 2 lines slanted, 5.4 tall, right-aligned; the source upright, **2.55 tall** (15 %
  smaller, more space above: GPT via Amir), at the bottom left; block 42.5 wide. **Cutting check:** the quote's
  strokes are ~0.37 wide, the source's ~0.17. The engraving bit (a fine V: ~0.3 wide at 0.4 deep) cuts ~0.18 wide at
  0.15 deep: the quote comes out true; the source's letters about twice as bold, small counters may close. Test the
  source line on the brass's scrap first; if it blurs: 0.08 deep (~0.14 wide), or back to 3.0 tall. Plan: `cad/foot_plan.py`.
  **2026-12-07 (Amir): new text**, 2 lines centred, slanted, no source: "…יש גל אחד שהוא שלי" (the dots on the right) / "וחתיכת שמיים" (5.4 high,
  4.5 from the foot's edge at the closest); the old one kept as FOOT_TEXT_A. ![foot text](foot_text.png)
  Text in `clock.py` FOOT_TEXT (Hebrew stored in reading order, reversed only when drawn). The set's **engraving bit,
  0.15 deep**, on the top setup with the chamfer (Makera Studio: import the letters from the CAD as a DXF/SVG, or its
  text tool with a Hebrew font; brass: slow feed, light passes, lube). Leave bright, or wipe black paint in and sand
  the top flat. ![foot top](foot_engrave.png)
  **2026-11-30 (Amir):** the text block sits close behind the body (centre 17 behind its back, FOOT_TEXT_TOP), seen
  only if you look for it, not at the tip. **Phrase A kept** (Lea Shabat). Option B (Alon Olearchik, "Galim Galim",
  one centred line + source) was drawn and passed over; it stays in `clock.py` as FOOT_TEXT_B.
  ![brass A](foot_brass_a.png)
- **Balance:** ~470 g (screen and Pi estimated). Side to side: centre of mass 20 mm in from the left tipping point.
  Front to back: 35 behind the front edge, 40 in front of the foot's back. **A push square to the screen's centre
  needs 2.3 N to tip it back** (a tap is 0.5-1.5; with the 46 long foot it was 1.2 N).
- Checks in `clock.py`: no overlaps; ledge 3.0 clear of the board's corners; tabs 2.2 and M4 heads 2.5 clear of the
  board's edges; a key reaches all 4 screen bolts from the back; screw lengths: screen M4 x 6 3.0 into its 3.5 holes,
  cover M3 x 8 a full 4 of thread (0.5 short); foot M3 x 12 from the top 2.5 into the brass, 0.5 above its bottom;
  the foot screws' L-key room (19 / 27 above the heads, the long leg out the back).
- **The screen's picture** in the renders and the viewer: the clock page of `wave-machine/pi/screen.html?clock`
  (`review/screen_ui.png`, 800 x 800 on the Ø87.6 active area).
- **Screen colours: "warm nautical" (Amir, 2026-11-29: keep it; GPT's suggestion):** `pi/screen.html` is the desk clock's own
  copy of the wave machine's page (that one is unchanged), recoloured: navy #101D25, ivory #EDE4D3 time, champagne
  #C5A16A (the brass) for the date, icons and the seconds needle, muted #728F98 fine ticks; no thick seconds band.
  Side by side: ![themes](screen_themes.png) (the blue one is kept as `review/screen_ui_blue.png`). The sea page: ![sea](screen_sea_warm.png)

**To measure / decide:**
0. **Glass body thickness** (Amir will measure, 2026-11-28): only Waveshare's 6 so far (drawing + STEP), never
   measured (the wave machine used the same 6). The ledge is set from the glass's back: a glass 0.2 thicker than
   GLASS_T touches the lip, thinner leaves more air. One number in `clock.py` (GLASS_T); the front wall follows.
1. Pi 3A+: its tallest part above the board (9 assumed) sets the depth; which edge the power socket is on (cable slot).
2. The screen's 4 posts: positions and height on the real screen (STEP used: 58 x 49, Pi board 17.1 behind the glass).
3. ~~The ledge prints as an overhang~~ (Amir, 2026-11-29: "the holes for the back bolts are hanging"): front-down, the
   ledge and its tabs hang over the glass's space, where no support can go. Now **printed back-down** (open back on the
   bed) with a **45 deg cone behind the ledge** (r 53 at the ledge out to the wall) carrying it; a Ø9 bore round each M4
   for its head and the key (checked). The glue face is then the print's top. +14 g.
   The 4 cover bosses now run **full length**, from the ledge's cone to the cover (Amir, 2026-11-29: they were 10
   long, short only so the carrier could pass). ![open back](clock_open_back.png)
4. The foot: right of centre (under the flat only) and 45 out behind: OK from the back? Felt under the foot and the
   face's bottom.

## 7. Topography on the face (2026-11-28): `cad/topo.py`
**Amir's pick (2026-11-28, `cad/topo/pick.json`)**: Chaîne des Puys just south of the Puy de Dôme (under the
screen), 45.7644, 2.9596, ±5 km, 19 lines, smoothing 2.7; drawn from the same AWS tiles as the app (`topo.py pick`,
zoom 13, cached in `cad/topo/tiles/`). **Bit: the engraving bit, as the backgammon map (~0.3 wide, 0.4 deep), so
lines need only ~1.0 mm apart** (the 90 deg V-bit's 1.2 wide grooves needed 1.8 and dropped 38 % of the pick: it
looked thin and broken). At 1.0 almost all of the pick survives (75 lines). **Engraving bit confirmed (Amir, 2026-11-28).**
![pick](topo_pick.png)

**Map app (Amir's idea, 2026-11-28): http://localhost:8771/review/topo.html** (the review server). The face template
on top of a live map of the real world (AWS Terrain Tiles, land + sea floor, free, no key): drag to move, scroll to
zoom, rotation / number of lines / smoothing sliders, even or every-N-metres spacing; lines shown only in the maple
band. **"Show the cut" (on by default): only the lines that will be engraved**, by the same rule as `topo.py` (>= 1.0 mm
apart; closed rings first, then the longest; a line kept whole, end-trimmed or dropped); "Show the dropped lines in red";
the info line gives lines cut and % dropped (the pick: 75 lines, 11 % dropped, the same as `topo.py pick`). It opens at
the last saved pick. Places: the best spots of `cad/topo_search.py` (scores real places for ring hills + long lines; Saronic coast,
Galápagos, Auckland, Chaîne des Puys, Aeolian) and the screen page's places. **"Use this"** saves
`cad/topo/pick.json`; the engraving is then made from that pick. GMRT grids for the search: `cad/topo/*.asc` (not in
git: fetched from gmrt.org).

**Direction (Amir): the concept's look** (lines flowing across, a few round "eddies"), **but looking real**.
Now: a **made-up natural terrain** (`TERRAINS`): ONE smooth surface, so the lines behave like a real map: smooth
random relief at 2 scales (seeded) + a gentle slope (the flow) + 3 hills where the concept has its eddies (top right,
right, bottom left). Each hill is a cone on a small plateau (as a seamount), its base halfway between 2 contours, so
it makes **3 closed, evenly spaced rings**; the band is only ~13 wide, so 3 is the most that fit at 1.8 apart.
Lines keep **1.8 mm** apart (90 deg V-bit ~0.6 deep is ~1.2 wide; checked on a 0.1 mm grid); closed rings are kept
first, then the longest lines; the rest break off near them, as contours do on steep ground.
![terrains](topo_terrain.png)

**Flows** (`FLOWS`, 2026-11-28, after "does not look good"): evenly spaced lines (2.7 mm) bent by smooth natural
warping, so they stay evenly spaced and never end in the open; 3 hills (cone on a plateau) the lines curve round,
where a line may end only at a hill. Straight flows (A, B) are cut into short dashes by the window; **the flow round
the window** keeps the lines long and following the ring:
![flows](topo_flow.png)

Lines keep whole: a line is kept whole, trimmed at an end, or dropped, never cut in the middle (Amir). Where the
flow runs nearly along the band (C, top left) the lines meet the window at a shallow angle and vanish under the glass,
which reads as lines stopping and restarting; `terrain_c_round` lets the flow run round the window instead (ripples):
![C and C round](topo_c_round.png)

Tried before: drawn waves + oval eddies (`DESIGNS`, Amir: "does not look real"):
![eddies](topo_eddies.png)
and real places (GMRT depth data, as the backgammon coaster; `PLACES`): real, but no rings:
![real places](topo_options.png)
Next: Amir picks A / B / C (or a new seed); then the V-bit 2D Contour paths (DXF, setup 2) and a test on the
blank's ends.

**2026-12-11 (Amir): body reprint.** The jack's end is **12 x 6.33** (hole 12.37 x 6.75, his clearance; the 4 x 9 was the
plug head at the screen). The ledge lobe by the screen's USB-C keeps only **1.0 round the M4 hole on the plug's side**
(`USB_TAB_WALL`). The cover screws' heads (3 tall) are **hidden**: the bosses are 2 shorter, the cover 2 thicker round
each screw (pads), counterbored Ø6.2 x 3.2; **M3 x 6** now. ![lobe and heads](usb_lobe_cover_heads.png)

**2026-12-12 (Amir):** jack hole 0.5 bigger on each side: **13.37 x 7.75** (was 12.37 x 6.75). The lobe's flat is
**0.6** past the M4 hole and on its **top**, under the plug (a first version had it on the inner side: wrong). With the
plug at the jack's place in the CAD it clears the flat by only 0.45, and its corner just meets the M4 head (3.4 from the
bolt's centre, the head's radius is 3.5). ![lobe](usb_lobe_square.png)
The jack's sleeve is **5.4** tall inside the cover (`SLEEVE_H`), 1/3 of the 16.2 it was (Amir, 2026-12-12).

**2026-12-12 (Amir): the printed cover's hole came out too large; no reprint.** `cad/usb_sleeve.py`: a sleeve that goes 5
into the hole from outside, with a base (3 past the hole, 1.5 thick) glued on the cover's outside. Three openings, 0.4 / 0.5
/ 0.6 smaller on each side: 12.57 x 6.95, 12.37 x 6.75, 12.17 x 6.55 (1 / 2 / 3 dots on the glue side). STLs in
`export/usb_sleeve/`. ![sleeve](usb_sleeve.png)
Amir's own version (2026-12-12): **nothing goes into the hole** (he expects only ~0.2 round the plug); a collar stands 12 out (was 3)
of the back, on the same glued base (the plug must be pushed out 9 more to be flush): `usb_collar_*.stl`; all six in one print: `usb_all6.stl`, same three openings. ![collar](usb_collar.png)

**2026-12-12 (Amir): the brass measures 4.0; the part under the clock is FACED to 3 (his idea), and it is GLUED: no holes.**
It fits the printed body's groove (3.25) with no gap under the clock. The full 4 starts 0.6 behind the back cover. The body keeps
its 2 screw posts, unused. Foot 220 g, total 410 g.
**CNC: four cuts, one setup, `cad/footcam.py` -> `export/foot_cam/foot_brass.dxf`** (replaces foot_top.dxf and thread_test.dxf).
The 100 x 200 sheet, zero at its front-left corner, Z zero on the brass. The foot is turned 180 deg into that corner (2 from
both edges; Amir: save the brass): from x 105.2 on the sheet stays whole, and the curve's hollow is open to it. Settings:
Makera Studio's own for brass, 12000 rpm:
| # | Layer | Path | Depth | Bit | feed / plunge / per pass |
|---|---|---|---|---|---|
| 1 | text | **2D Pocket**, as his Shiri bookmark (Amir); **Gveret Levin** handwriting (Amir, 2026-12-12; `cad/fonts/`, Google Fonts, OFL), right-aligned, no dots | 0 -> 0.35 | engraving 30 deg x 0.2 (metal) | 300 / 100 / 0.1, step-over 0.1 |
| 2 | chamfer | 2D Contour ON the line | 0.5 | V-bit 90 deg | 500 / 200 / 0.1 |
| 3 | facing | 2D Pocket | 0 -> 1.0 | 3.175 x 12 flat (metal) | 300 / 100 / 0.1, step-over 2 |
| 4 | outline | 2D Contour OUTSIDE, 4 tabs at `tabs` | 0 -> 4.1 | 3.175 x 12 | 300 / 100 / 0.1 |

The left and front edges are cut open, so nothing holds the foot there: tape + CA (or double-sided tape) under it on the MDF,
clamps on the leftover. Checked by cutting the file on a 0.05 grid against the model. ![brass CAM](foot_brass_cam.png)
**Glue:** only to the body, never the back cover. With the brass in, the cover does not come straight back: **its top comes out
first**, then it lifts off (checked in the CAD). Plastic test print: `cad/foot_test.py` -> `export/foot_test/foot_test_print.stl`.
Studio keeps the engraving bit's centre 0.19 inside the outline at 0.35 deep (half the tip + the V; Amir's screenshot) and
skips strokes under 0.39, so the letters are drawn 0.03 bolder all round (`GROW`; David needed 0.13). The text alone, same place on the sheet:
`export/foot_cam/foot_brass_text.dxf`. The letters as the pocket cuts them: ![text pocket](foot_text_pocket.png)

## 8. Lights on the clock (Amir, 2026-12-15): `pi/lights.py`
**Philips WiZ** bulbs (sold in Israel; buy them there: US bulbs are 120 V), on the home Wi-Fi: no account, no key, no cloud
(UDP 38899). Chosen over Govee (cloud key, slow) and Hue (needs the bridge).
- **Clock:** swipe right on the clock = the lights page. 1st tap on a light chooses it, 2nd tap = on / off; a finger along the
  rim dims the chosen one; **All off** = everything, then back to the clock. A bulb not answering is grey ("is its wall switch off?").
  ![lights page](lights_ux.svg)
- **Demo:** no lights saved = 3 pretend ones ("LIGHTS · DEMO"), to try the page. Settings -> Lights -> **Lights page** off = no swipe.
- **Phone page, Lights:** Find lights (a broadcast), Blink (flashes it twice), Add (max 4), name, order. Kept by MAC in
  `config.lights.list`; a bulb that moved IP (after a power cut) is found again by itself. ![setup flow](lights_setup_flow.svg)
- **Before:** each bulb set up in the WiZ app on that Wi-Fi, with **"Allow local communication"** on.
- Tested on the PC with a pretend bulb (on, off, dim, not answering); **not yet with a real WiZ bulb**.

## 9. Place and time zone (Amir, 2026-12-17: on a new network in Tel Aviv it stayed on Cary)
- Was: the clock's name was typed by hand and the time was the Pi's own time zone (America/New_York), so a move
  changed nothing.
- Now (`pi/clockapp.py`, config `clock {home, auto, tz}`):
  - **Automatic** (on by default): on each new network, and every 6 h, the clock looks up its public address
    (ip-api.com, then ipapi.co as a fallback; both free, no key). If the time zone changed, it takes the city name
    and the zone. Within the same zone the name stays: the city from an address is often a nearby one (Cary showed
    as Winston-Salem).
  - **On the phone** (Setup → Clock): pick a place by name (Open-Meteo geocoding gives its time zone), use the
    phone's own zone, or just rename. Any of these turns automatic off.
- The zone reaches the page without sudo: clockapp writes `~/clock/tz`, and `kiosk.sh` starts Chromium with
  `TZ=<that>`. On a change clockapp stops Chromium, and kiosk.sh (now a loop) starts it again with the new zone.
  The night-mode schedule follows, since it runs in the page.
- The new kiosk.sh takes effect after one reboot.

## 10. Updates from GitHub (Amir, 2026-12-17: fixes reach his sister's clock without her)
- `pi/update.py` + `pi/update.json`:
  - The clock looks at GitHub's main every hour (the first look 3 min after start).
  - If `update.json` says `"auto": true` and main has a newer commit, it installs it by itself.
  - With `"auto": false`, only **Update now** installs it: on the clock (Settings → Updates, "New" in
    champagne when there is one) or on the phone page (Setup → Updates).
  - Amir decides `auto` for each version (2026-12-17).
- **How an update runs:**
  1. All the files listed in `update.json` are downloaded from that one commit.
  2. Each is checked: Python must compile, pages must be whole. One bad file and nothing is installed.
  3. The old files go to `~/clock/.prev/`, the new ones in, and the page server restarts.
  4. If the new server doesn't answer within a minute, the old files go back and that commit is marked bad
     (`update.bad`): it is never tried again by itself.
  5. Then Chromium restarts; kiosk.sh starts it again. A changed kiosk.sh takes effect only at the next reboot.
- **On the clock:** `version` (the installed commit), `update.state` (shown on the phone), `update.log`.
- **So: a push to main with auto true reaches the clock within an hour.** To keep a change off the clock, push it
  with `"auto": false`, or keep it on a branch.
- Tested on the PC with a pretend GitHub: a good update, a cut file (refused), and a server that dies at start
  (rolled back by itself).
