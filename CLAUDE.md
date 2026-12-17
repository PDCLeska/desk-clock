# Desk clock: project context

A thin desk clock that shows the sea: a round 800 x 800 screen in a wooden face, a black printed body behind it,
standing on a brass foot seen only from the back. Side project of the wave machine (`C:\Users\leska\wave-machine`):
same screen page, data and Carvera workflow. Same way of working as there and in `C:\Users\leska\nightstand`: Amir gives
the specs and tests; Claude writes, runs and verifies everything. Keep replies short and plain, with pictures.
"draw" means a 2D picture, not a CAD change. Ask before changing anything Amir said to hold.

## Decisions (Amir, 2026-11-18, from his two concept renders)
- Shape: a round face with one square (slightly rounded) corner at the bottom right; it stands on its flat bottom.
- Board (Amir, 2026-11-29: the 3A+ is not sold; the **Pi 3 Model B+ from the wave machine**) + the round DSI screen; body
  ~44 deep (its USB / network ports are ~16 tall; 2026-11-30: +3 for the display ribbon's fold). Was (2026-11-18): **Pi 3A+ + the round DSI screen**, as on the wave machine (proven); body ~30 deep. (The thinner
  option was a Zero 2 W + the HDMI version of the screen, ~22 deep: the Zero has no DSI port.)
- Face: **one piece of hard maple** (Amir, 2026-11-28: simplified to one wood; walnut and cherry weighed: maple
  shows the engraving best and stays light; cherry burns and darkens). No walnut ring. Topography lines engraved with the set's
  fine **engraving bit** (~0.3 wide, 0.4 deep, as the backgammon map; Amir 2026-11-28, was the 90 deg V-bit), lines
  >= 1.0 mm apart. The V-bit still cuts the edge chamfers (2D Contour on line: Studio's 2D Chamfer writes no feed).
- Topography (real contour lines, as on the backgammon map): picked in the map app `review/topo.html`
  (`cad/topo/pick.json`, docs section 7).
- Body: black, printed, behind the face.
- Foot: brass, seen only from the back: 2 bolts into a groove in the plastic base, so only the outside shows.

## Decisions (Amir, 2026-11-18, second message)
- Size: made like the wave machine's walnut ring (Carvera, 2 setups, pin flip); must fit his 5.5 in board
  (139.7 wide): the face is at most ~134 across.
- Topography: engraved on the face (with the waves).
- Brass foot (2026-11-30): **3 mm brass, the swept foot 100 x 92** (his 100 x 200 x 3 sheet), widened under the
  body only where not seen (to x -20); was (2026-11-28) a 10 mm block. **2 x M3 x 12 from the top** (Amir,
  2026-12-01): heads on the floor posts inside the body, into an M3 thread milled in the brass (1 mm end mill to
  Ø2.5, then his M3 thread mill d2); a 2.5 L-key from the back, cover off. Was (2026-11-30): from below into heat-set
  inserts, no threads in the brass. Magnets / a dovetail slide were looked at and dropped. Details: docs section 3.
- Calendar: not now. Later, like the nightstand (`C:\Users\leska\nightstand`): Spotify, Google, maybe lights.
  Note: the nightstand runs on a Pi 4 (2 GB); a Zero 2 W / 3A+ has 512 MB.
- Code on GitHub (Amir, 2026-11-18).
- Screen page (Amir, 2026-11-29): the desk clock's own copy, `pi/screen.html`, in **warm nautical** colours (navy,
  ivory time, champagne accents like the brass, no thick seconds band); the wave machine's page stays blue.

## Reused
- Screen page: `wave-machine/pi/screen.html` (sea page + clock page, Open-Meteo Marine + Forecast, no key).
- Ring CAM: `wave-machine/cad/ringcam.py` (pocket + inserts in setup 1, window + outline in setup 2, 4 mm Carvera pins
  in Ø4.1 holes 2.5 into 2 x 2 mm MDF, asymmetric on the flip line, same XY zero, re-zero Z only).
- Engraving: `backgammon/cad/pintest.py` (V-bit lines, DXF layers per setup, witness windows).
- CAD env: `C:\Users\leska\cadenv` (build123d).

## Machines and bits
- **2D machining only** (Amir, 2026-11-28): pockets, contours, drilling, V-bit lines and chamfers in Makera Studio;
  no 3D toolpaths (no 3D rounds: edges are V-bit chamfered, then sanded round).
- Carvera Air (300 x 200), Essential bit set: Spiral 'O' Single Flute 3.175 x 25 (wood), Chamfering Bit 90 deg,
  Two Flute Ball Nose 3.175 x 22. Bambu P1S (256 x 256).

**The clock updates itself from GitHub main** (2026-12-17, docs section 10): a push to main with `pi/update.json`
"auto": true is installed on the clock within an hour, wherever it is. Push to main only what is ready.
**Amir decides `auto` for each version** (2026-12-17): ask him "auto or not?" before every push to main.

Start here: `docs/DOCUMENTATION.md` (status and open questions first).
