"""Build the review-app data for the clock (cad/clock.py): review/data/, as nightstand/review.

The opening slider takes it apart the way it is assembled: the back cover comes off the back and the foot down,
then the face comes off the front and the screen (with the Pi) slides out after it (0 -> 120 mm).
"""
import json, os, sys, time, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(HERE, "data")
sys.path[:0] = [os.path.join(ROOT, "cad"), ROOT]

STEP, OPEN = 5, 120.0
COLORS = dict(face="#e3c9a0", foam="#151515", screen="#1d2b3a", pi="#2f7a3b", body="#3a3a3e", cover="#2e2f34", foot="#c9a13b", screws="#b8b8b8", jack="#111111", footscrews="#b8b8b8")
LABELS = dict(face="Face (hard maple, Carvera)", screen="Screen: Waveshare 3.4\" DSI (C) (glass, board, Pi posts)", pi="Raspberry Pi 3B+ (on the screen's posts)",
              body="Body (black PETG)", cover="Back cover (black PETG)", foot="Brass foot (3 mm, Carvera; 2 M3 threads)",
              screws="Screen screws: 4 x M4x6 (ledge tabs into its back holes)",
              footscrews="Foot screws: 2 x M3x12 from the top into a thread in the brass")


def write(name, obj):
    tmp = os.path.join(DATA, name + ".tmp")
    with open(tmp, "w") as f:
        json.dump(obj, f)
    os.replace(tmp, os.path.join(DATA, name))


def mat(v):
    return [1, 0, 0, round(v.X, 4), 0, 1, 0, round(v.Y, 4), 0, 0, 1, round(v.Z, 4), 0, 0, 0, 1]


def main():
    os.makedirs(DATA, exist_ok=True)
    version = str(int(time.time() * 1000))
    t0 = time.time()
    write("status.json", dict(state="building", version=version, started=time.time()))
    try:
        import importlib, math, clock as C
        importlib.reload(C)
        from build123d import export_stl, Vector
        P = C.parts()
        info = {}
        for n, s in P.items():
            export_stl(s, os.path.join(DATA, f"{n}.stl"), tolerance=0.03, angular_tolerance=0.2)
            bb = s.bounding_box()
            info[n] = dict(label=LABELS.get(n, n), color=COLORS.get(n, "#999999"), volume=round(s.volume, 1),
                           valid=s.is_valid, hidden=False, size=[round(bb.size.X, 2), round(bb.size.Y, 2), round(bb.size.Z, 2)])
        t = math.radians(C.TILT)
        back = Vector(0, math.cos(t), -math.sin(t))      # square to the face, backwards (world)

        def offset(n, f):
            a, b = min(1.0, f * 2), max(0.0, f * 2 - 1)
            if n == "cover":
                return back * (OPEN * a)
            if n == "foot":
                return Vector(0, 0, -OPEN * 0.5 * a)
            if n in ("screen", "pi", "screws"):              # out the back (the face is glued on)
                return back * (OPEN * 0.5 * a + OPEN * 0.9 * b)
            if n == "foam":
                return back * -(OPEN * 0.45 * b)
            return Vector(0, 0, 0)
        steps = []
        for k in range(0, 1081, STEP):
            f = k / 1080
            steps.append(dict(k=k, lift=round(OPEN * f, 1), lid=0, mats={n: mat(offset(n, f)) for n in P}))
        bb = C.parts()["body"].bounding_box()
        model = dict(version=version, built=time.time(), build_seconds=round(time.time() - t0, 1), parts=info, steps=steps,
                     kind="handheld", housing=["face", "body", "cover"],
                     params=dict(kv=[["Size", f"134 wide, {C.D:.1f} deep square to the face; the screen leans back {C.TILT:.0f}°"],
                                     ["Screen", "Waveshare 3.4\" DSI LCD (C), round 800 × 800; Pi 3B+ on its back"],
                                     ["Make", "face: hard maple, Carvera (2D); body + cover: black PETG; foot: 10 mm brass"],
                                     ["Screws", "4 × M4×6 screen, 4 × M3×8 cover, 2 × M3×12 foot; face glued"]]))
        c0 = Vector(*C.to_world(0, 0, C.GLASS_D0 - 0.05))          # the screen's picture (review/screen_ui.png), on the glass
        model["screen"] = dict(c=[round(v, 3) for v in c0], r=C.DISP_R,
                               ex=[round(v, 5) for v in Vector(*C.to_world(1, 0, C.GLASS_D0 - 0.05)) - c0],
                               ey=[round(v, 5) for v in Vector(*C.to_world(0, 1, C.GLASS_D0 - 0.05)) - c0])
        import topo                                                      # the engraved topography (Amir's pick)
        model["topo"] = [[[round(v, 2) for v in C.to_world(x, y, -0.03)] for x, y in p[::2]] for _, p in topo.face_lines("pick")[1]]
        write("model.json", model)
        write("collisions.json", dict(version=version, state="running", steps={}))
        write("status.json", dict(state="ok", version=version, seconds=model["build_seconds"]))
        names = list(P)
        hits = []
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                v = (P[a] & P[b]).volume
                if v > 0.01:
                    hits.append(dict(a=a, b=b, volume=round(v, 2)))
        write("collisions.json", dict(version=version, state="done", steps={"0": hits}, step_deg=1080,
                                      seconds=round(time.time() - t0, 1)))
    except Exception:
        write("status.json", dict(state="error", version=version, error=traceback.format_exc()[-4000:]))
        raise


if __name__ == "__main__":
    main()
