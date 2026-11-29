# Desk clock: project context

A thin desk clock that shows the sea: a round 800 x 800 screen in a wooden face, a black printed body behind it,
standing on a brass foot seen only from the back. Side project of the wave machine (`C:\Users\leska\wave-machine`):
same screen page, data and Carvera workflow. Same way of working as there and in `C:\Users\leska\nightstand`: Amir gives
the specs and tests; Claude writes, runs and verifies everything. Keep replies short and plain, with pictures.
"draw" means a 2D picture, not a CAD change. Ask before changing anything Amir said to hold.

## Decisions (Amir, 2026-11-18, from his two concept renders)
- Shape: a round face with one square (slightly rounded) corner at the bottom right; it stands on its flat bottom.
- Board (Amir, 2026-11-18): **Pi 3A+ + the round DSI screen**, as on the wave machine (proven); body ~30 deep. (The thinner
  option was a Zero 2 W + the HDMI version of the screen, ~22 deep: the Zero has no DSI port.)
- Face: maple or cherry, with an inner ring of walnut round the window (inlay). Waves (and the swirls) engraved with
  the 90 deg V-bit (2D Contour on line: Studio's 2D Chamfer writes no feed, Studio has no V-carve).
- Topography pattern (depth lines, as on the backgammon coaster) engraved on the maple face, with the waves.
- Body: black, printed, behind the face.
- Foot: brass, seen only from the back: 2 bolts into a groove in the plastic base, so only the outside shows.

## Decisions (Amir, 2026-11-18, second message)
- Size: made like the wave machine's walnut ring (Carvera, 2 setups, pin flip); must fit his 5.5 in board
  (139.7 wide): the face is at most ~134 across.
- Topography: engraved on the maple face (with the waves).
- Brass foot (2026-11-28): a **10 mm brass block** for weight, milled on the Carvera; Preciva M3 socket heads from
  below into heat-set inserts, no threads in the brass (Amir: keep it simple). Details: docs section 3.
- Walnut inner ring: about 3 mm wide (the 3.175 bit can't cut a 3.0 groove: see docs).
- Calendar: not now. Later, like the nightstand (`C:\Users\leska\nightstand`): Spotify, Google, maybe lights.
  Note: the nightstand runs on a Pi 4 (2 GB); a Zero 2 W / 3A+ has 512 MB.
- Code on GitHub (Amir, 2026-11-18).

## Reused
- Screen page: `wave-machine/pi/screen.html` (sea page + clock page, Open-Meteo Marine + Forecast, no key).
- Ring CAM: `wave-machine/cad/ringcam.py` (pocket + inserts in setup 1, window + outline in setup 2, 4 mm Carvera pins
  in Ø4.1 holes 2.5 into 2 x 2 mm MDF, asymmetric on the flip line, same XY zero, re-zero Z only).
- Engraving: `backgammon/cad/pintest.py` (V-bit lines, DXF layers per setup, witness windows).
- CAD env: `C:\Users\leska\cadenv` (build123d).

## Machines and bits
- Carvera Air (300 x 200), Essential bit set: Spiral 'O' Single Flute 3.175 x 25 (wood), Chamfering Bit 90 deg,
  Two Flute Ball Nose 3.175 x 22. Bambu P1S (256 x 256).

Start here: `docs/DOCUMENTATION.md` (status and open questions first).
