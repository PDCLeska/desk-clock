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

## 4. Parts to buy
- Raspberry Pi 3A+ (a second one: the wave machine keeps its own).
- Waveshare 3.4inch DSI LCD (C), round 800 x 800 (the one on the wave machine) + its DSI ribbon.
- 10 mm brass (at least 60 x 40); maple or cherry and walnut blanks. Screws + inserts: the Preciva M3 kit (in hand).
