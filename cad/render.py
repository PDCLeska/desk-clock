"""Pictures of the clock (docs/): front, back 3/4, exploded, section. Flat-shaded z-buffer, as wave-machine/zrender.py."""
import math, os, sys
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from build123d import *
sys.path.insert(0, os.path.dirname(__file__))
import clock as C

COL = dict(display="#0b1320", face="#e3c9a0", foam="#151515", screen="#1d2b3a", pi="#2f7d4a", body="#3c3c3c", cover="#4b4b4b", foot="#c9a13b", screws="#b8b8b8", jack="#111111", footscrews="#b8b8b8")
UI = os.path.join(os.path.dirname(__file__), "..", "review", "screen_ui.png")
DOCS = os.path.join(os.path.dirname(__file__), "..", "docs")


def tris(shape, tol=0.05):
    v, t = shape.tessellate(tol, 0.3)
    v = np.array([tuple(p) for p in v]); return v[np.array(t)]


def render(named, fname, elev=20, azim=135, size=1000, title=None, pad=0.05, shift=(0, 0, 0), lines=None):
    e, a = math.radians(elev), math.radians(azim)
    fwd = -np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    right = np.cross(fwd, [0, 0, 1]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    light = -fwd * 0.6 + up * 0.6 + right * -0.35; light /= np.linalg.norm(light)
    data = []
    for pid, (name, shp) in enumerate(named.items()):
        T = tris(shp)
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        n[(n @ fwd) > 0] *= -1
        data.append((pid + 1, name.split(":")[0], T, n))
    allv = np.concatenate([d[2].reshape(-1, 3) for d in data])
    U, V = allv @ right, allv @ up
    span = max(U.max() - U.min(), V.max() - V.min()) * (1 + 2 * pad)
    cu, cv = (U.max() + U.min()) / 2, (V.max() + V.min()) / 2
    s = size / span
    zbuf = np.full((size, size), np.inf); img = np.ones((size, size, 3)); idb = np.zeros((size, size), int)
    nbuf = np.zeros((size, size, 3))
    for pid, name, T, n in data:
        base = np.array(matplotlib.colors.to_rgb(COL[name]))
        diff = np.clip(n @ light, 0, 1); spec = np.clip(n @ (light - fwd) / np.linalg.norm(light - fwd), 0, 1) ** 30
        cols = np.clip(base[None] * (0.45 + 0.55 * diff[:, None]) + 0.2 * spec[:, None], 0, 1)
        px = (T @ right - cu) * s + size / 2; py = size / 2 - (T @ up - cv) * s; pz = T @ fwd
        for i in range(len(T)):
            x, y, z = px[i], py[i], pz[i]
            x0, x1 = max(int(x.min()), 0), min(int(x.max()) + 1, size - 1)
            y0, y1 = max(int(y.min()), 0), min(int(y.max()) + 1, size - 1)
            if x0 > x1 or y0 > y1: continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(d) < 1e-12: continue
            w0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
            w1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
            w2 = 1 - w0 - w1
            m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not m.any(): continue
            zz = w0 * z[0] + w1 * z[1] + w2 * z[2]
            sub = zbuf[y0:y1 + 1, x0:x1 + 1]
            upd = m & (zz < sub)
            sub[upd] = zz[upd]
            img[y0:y1 + 1, x0:x1 + 1][upd] = cols[i]
            idb[y0:y1 + 1, x0:x1 + 1][upd] = pid
            nbuf[y0:y1 + 1, x0:x1 + 1][upd] = n[i]
    edge = np.zeros((size, size), bool)
    for dy, dx in ((0, 1), (1, 0)):
        a_, b_ = (slice(0, size - dy), slice(0, size - dx)), (slice(dy, size), slice(dx, size))
        e1 = idb[a_] != idb[b_]
        zA, zB = zbuf[a_], zbuf[b_]
        with np.errstate(invalid="ignore"):
            e2 = np.abs(np.where(np.isfinite(zA) & np.isfinite(zB), zA - zB, 0)) > 2.7 / s
        e3 = (nbuf[a_] * nbuf[b_]).sum(-1) < 0.8
        edge[a_] |= e1 | e2 | (e3 & (idb[a_] > 0))
    if "display" in named:                         # the screen's picture (review/screen_ui.png) where the disc shows
        pid = list(named).index("display") + 1
        m = idb == pid
        if m.any():
            c = np.array(C.to_world(0, 0, C.GLASS_D0 - 0.05)) + shift
            ex = np.array(C.to_world(1, 0, C.GLASS_D0 - 0.05)) + shift - c
            ey = np.array(C.to_world(0, 1, C.GLASS_D0 - 0.05)) + shift - c
            yy, xx = np.nonzero(m)
            U = (xx + 0.5 - size / 2) / s + cu - c @ right
            V = (size / 2 - (yy + 0.5)) / s + cv - c @ up
            M = np.array([[ex @ right, ey @ right], [ex @ up, ey @ up]])
            ab = np.linalg.solve(M, np.vstack([U, V]))
            ui = plt.imread(UI)[..., :3]; h, w = ui.shape[:2]
            col = np.clip(((ab[0] / C.DISP_R + 1) / 2 * w).astype(int), 0, w - 1)
            row = np.clip(((1 - ab[1] / C.DISP_R) / 2 * h).astype(int), 0, h - 1)
            img[yy, xx] = ui[row, col]
    dark = img.mean(-1) < 0.3
    img[edge & ~dark] *= 0.35
    img[edge & dark] = np.clip(img[edge & dark] + 0.35, 0, 1)
    fig = plt.figure(figsize=(size / 150, size / 150), dpi=150)
    ax = fig.add_axes([0, 0, 1, 1]); ax.imshow(img); ax.axis("off")
    for q in lines or []:                          # the engraved topography (0.3 wide, burnt-looking)
        q = np.array(q)
        ax.plot((q @ right - cu) * s + size / 2, size / 2 - (q @ up - cv) * s, color="#2a1708", lw=0.33 * s / 2.08, solid_capstyle="round")
    if title: ax.text(size / 2, 34, title, ha="center", fontsize=12, color="#222")
    fig.savefig(fname); plt.close(fig); print("wrote", fname, flush=True)


def world(shp):
    return Rot(90, 0, 0) * shp          # (x, y, z) -> (x, -z, y): front at y = 0, back +y, up = z


if __name__ == "__main__":
    P = C.parts()
    import topo
    TOPO = [[C.to_world(x, y, -0.02) for x, y in p] for _, p in topo.face_lines("pick")[1]]
    P["display"] = C.world(Pos(0, 0, -C.GLASS_D0 + 0.05) * Circle(C.DISP_R))   # the picture on the glass
    which = sys.argv[1:] or ["front", "back", "explode", "section"]
    if "front" in which:
        render({k: P[k] for k in ("face", "display", "screen")}, os.path.join(DOCS, "clock_front.png"), elev=C.TILT, azim=-90, lines=TOPO,
               title="Front, square to the glass: maple face, Ø95 window (134 across)")
        render({k: P[k] for k in ("face", "display", "screen", "body", "foot")}, os.path.join(DOCS, "clock_side.png"), elev=0, azim=0,
               title=f"Right side: the screen leans back {C.TILT:.0f} deg")
    if "back" in which:
        render({k: P[k] for k in ("face", "body", "cover", "foot")}, os.path.join(DOCS, "clock_back.png"), elev=18, azim=55,
               title=f"Back: black body + cover, brass foot")
    if "explode" in which:
        off = dict(display=-30, face=-60, foam=-45, screen=-30, pi=0, body=25, cover=70, foot=95, screws=45, jack=70, footscrews=25)
        E = {k: Pos(0, off[k], -40 if k == "foot" else 0) * P[k] for k in P}  # along world y
        render(E, os.path.join(DOCS, "clock_explode.png"), elev=16, azim=30, shift=(0, off["screen"], 0), title="Exploded (from the back)")
    if "section" in which:
        cut = Pos(C.FOOT_SCREWS_X[0] + 500, 0, 0) * Box(1000, 1000, 1000)
        S = {k: P[k] & cut for k in P if k != "display"}
        S = {k: v for k, v in S.items() if v.volume > 0.1}
        render(S, os.path.join(DOCS, "clock_section.png"), elev=0, azim=180, title="Section through a foot screw (x 19), seen from the left")
