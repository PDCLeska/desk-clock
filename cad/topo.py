"""Topography for the face: real sea-floor (and land) contour lines round the window, V-bit engraved.

As the backgammon coaster (backgammon/art/topo.py): GMRT depth data (gmrt.org GridServer, esri ascii), smoothed,
contoured. Here the place sits under the screen's centre and the lines fill the maple ring round the window.

Data: cad/topo/<place>.asc (fetched once, see PLACES). Run: C:/Users/leska/cadenv/Scripts/python cad/topo.py [place ...]
Out: docs/topo_options.png (the places side by side).
"""
import math, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle as MCircle, PathPatch
from matplotlib.path import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clock as C

DATA = os.path.join(HERE, "topo")
# name: (label, lat, lon of the centre, radius on the face's edge in km, number of lines)
PLACES = {
    "nazare": ("Nazaré: the canyon", 39.605, -9.17, 12.0, 30),
    "herzliya": ("Herzliya", 32.17, 34.78, 9.0, 30),
    "oahu": ("North Shore, Oahu", 21.62, -158.12, 12.0, 30),
    "saronic": ("Saronic Gulf: Aegina, Angistri, Moni", 37.70, 23.43, 14.0, 30, "C:/Users/leska/backgammon/art/gmrt_aegean.asc"),
}
PX = 0.25                 # mm per grid cell on the face
SMOOTH = 1.8              # mm (gaussian): calm lines
EDGE = 1.5                # lines stop this far inside the chamfers
MIN_LEN = 5.0             # drop bits shorter than this (mm)
MIN_GAP = 1.0             # mm between lines, centre to centre: the engraving bit (~0.3 wide, 0.4 deep, as the backgammon map; the 90 deg V-bit needed 1.8)
OCC = 0.1                 # mm: the spacing grid (fine, so 1.8 means 1.8)
KEEP_FRAC = 0.6           # a line trimmed at its ends is kept if this much of it is left
SMOOTH_LAND = 3.0         # mm: land (towns, fields) is noisier than the sea floor


def load(name):
    path = PLACES[name][5] if len(PLACES[name]) > 5 else os.path.join(DATA, name + ".asc")
    with open(path) as f:
        hdr = {k.lower(): float(v) for k, v in (next(f).split() for _ in range(6))}
    z = np.loadtxt(path, skiprows=6)[::-1]               # rows south -> north
    z[z == hdr["nodata_value"]] = np.nan
    lon0, lat0, cs = hdr["xllcorner"], hdr["yllcorner"], hdr["cellsize"]
    return z, lon0, lat0, cs


def inside(x, y, off):
    """Inside the clock's outline offset inward by `off` (mm, face coordinates, centre 0, 0)."""
    r, c = C.R - off, max(C.CR - off, 0.3)
    circ = np.hypot(x, y) <= r
    quad = (x >= 0) & (y <= 0) & (x <= r) & (y >= -r)
    corner = (x > r - c) & (y < -r + c) & (np.hypot(x - (r - c), y + r - c) > c)
    return circ | (quad & ~corner)


# designed "sea floors" (Amir liked the concept's eddies, 2026-11-28): waves across the face, bent round a few eddies
# of closed concentric ovals. eddies: (angle deg, radius mm, size mm, twist rad, loops); step = mm between lines
DESIGNS = {
    "eddies": dict(label="Designed: waves + 3 eddies (as the concept)", step=3.4, wave=(42.0, 4.0), tilt=12.0, aspect=1.6,
                   eddies=[(50, 57.0, 6.0, 2.6, 4), (-8, 57.0, 6.0, -2.2, 3), (226, 57.0, 6.0, 2.4, 4)]),
}


EDDY = -1.0e9            # level marker: eddy lines (kept first, the waves stop short of them)

# made-up but natural terrain (Amir 2026-11-28: the eddies "do not look real"): one smooth surface, so the lines
# behave like a real map: smooth random relief at 2 scales + a gentle slope (the flow) + 3 rounded hills where the
# concept has its eddies; their rings come out of the same surface, irregular. hills: (angle, radius, size, height in
# steps, long/short); hills are cones (rings evenly spaced, size / height apart); step: one contour.
TERRAINS = {
    "terrain_a": dict(label="Terrain A", seed=3, step=1.0, slope=(0.22, 15.0), relief=(3.0, 24.0, 0.8, 8.0),
                      hills=[(50, 57.0, 6.2, 3.0, 1.5), (-6, 57.0, 6.0, 3.0, 1.35), (226, 57.0, 6.2, 3.0, 1.6)]),
    "terrain_b": dict(label="Terrain B", seed=11, step=1.0, slope=(0.20, -20.0), relief=(3.5, 26.0, 0.9, 9.0),
                      hills=[(55, 57.0, 6.2, 3.0, 1.6), (0, 57.0, 6.0, 3.0, 1.3), (222, 57.0, 6.2, 3.0, 1.5)]),
    "terrain_c": dict(label="Terrain C", seed=27, step=1.0, slope=(0.24, 35.0), relief=(3.2, 20.0, 0.8, 7.0),
                      hills=[(46, 57.0, 6.2, 3.0, 1.7), (-10, 57.0, 6.0, 3.0, 1.3), (230, 57.0, 6.2, 3.0, 1.5)]),
    "terrain_c_round": dict(label="Terrain C, lines round the window", seed=27, step=1.0, slope=(0.30, 0.0),
                            relief=(3.2, 20.0, 0.8, 7.0), around=True,
                            hills=[(46, 57.0, 6.2, 3.0, 1.7), (-10, 57.0, 6.0, 3.0, 1.3), (230, 57.0, 6.2, 3.0, 1.5)]),
}


def _noise(rng, shape, scale_mm):
    f = gaussian_filter(rng.standard_normal(shape), scale_mm / PX, mode="wrap")
    return f / f.std()


def terrain_field(d, X, Y):
    rng = np.random.default_rng(d["seed"])
    a1, s1, a2, s2 = d["relief"]
    z = a1 * _noise(rng, X.shape, s1) + a2 * _noise(rng, X.shape, s2)
    g, ang = d["slope"]
    t = math.radians(ang)
    if d.get("around"):
        z += g * np.hypot(X, Y)                                     # the flow runs round the window (ripples)
    else:
        z += g * (-X * math.sin(t) + Y * math.cos(t))              # the flow: lines run along `ang`
    wx, wy = 1.0 * _noise(rng, X.shape, 5.0), 1.0 * _noise(rng, X.shape, 5.0)   # hills not perfect ovals
    st = d["step"]
    for (a, r, size, h, asp) in d["hills"]:
        cx, cy = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        dx, dy = X + wx - cx, Y + wy - cy
        tg = math.radians(a + 90)                                    # long axis along the ring
        u, v = dx * math.cos(tg) + dy * math.sin(tg), -dx * math.sin(tg) + dy * math.cos(tg)
        rho = np.hypot(u / asp, v)
        # a small plateau under the hill (as a seamount), its level halfway between 2 contours, so the cone's
        # rings are closed and evenly spaced: at heights 0.5, 1.5, .. steps above it
        i0 = np.unravel_index(np.argmin((X - cx) ** 2 + (Y - cy) ** 2), X.shape)
        base = math.floor(z[i0] / st) * st
        w = gaussian_filter(np.clip((1.35 * size - rho) / (0.35 * size), 0, 1), 1.0 / PX)
        z = z * (1 - w) + base * w
        z += h * st * np.clip(1 - rho / size, 0, None)
    return z


# FLOWS (2026-11-28, after "does not look good"): evenly spaced straight lines (or rings round the window), the
# whole sheet bent by smooth natural warping (2 scales, seeded): lines stay evenly spaced and never end in the open.
# Then 3 hills (cone on a plateau, as TERRAINS) where the concept has its eddies: the lines curve round them and may
# end only at a hill's rings. spacing = mm between lines; warp = (amp, scale, amp, scale) mm.
FLOWS = {
    "flow_a": dict(label="Flow A", seed=5, spacing=2.7, angle=20.0, warp=(7.0, 32.0, 1.4, 11.0),
                   hills=[(50, 57.0, 6.2, 3.0, 1.5), (-6, 57.0, 6.0, 3.0, 1.35), (226, 57.0, 6.2, 3.0, 1.6)]),
    "flow_b": dict(label="Flow B", seed=8, spacing=2.7, angle=-25.0, warp=(8.0, 30.0, 1.6, 10.0),
                   hills=[(55, 57.0, 6.2, 3.0, 1.6), (0, 57.0, 6.0, 3.0, 1.3), (222, 57.0, 6.2, 3.0, 1.5)]),
    "flow_round": dict(label="Flow round the window", seed=5, spacing=2.7, around=True, warp=(6.0, 30.0, 1.4, 11.0),
                       hills=[(46, 57.0, 6.2, 3.0, 1.7), (-10, 57.0, 6.0, 3.0, 1.3), (230, 57.0, 6.2, 3.0, 1.5)]),
}
HILL_ZONES = []          # (cx, cy, r): a line may end inside these (set by face_lines for FLOWS)


def hill_xy(a, r):
    return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))


def flow_field(d, X, Y):
    rng = np.random.default_rng(d["seed"])
    a1, s1, a2, s2 = d["warp"]
    wx = a1 * _noise(rng, X.shape, s1) + a2 * _noise(rng, X.shape, s2)
    wy = a1 * _noise(rng, X.shape, s1) + a2 * _noise(rng, X.shape, s2)
    PX_, PY_ = X + wx, Y + wy
    if d.get("around"):
        z = np.hypot(PX_, PY_) / d["spacing"]
    else:
        t = math.radians(d["angle"])
        z = (-PX_ * math.sin(t) + PY_ * math.cos(t)) / d["spacing"]
    hx, hy = 0.8 * _noise(rng, X.shape, 5.0), 0.8 * _noise(rng, X.shape, 5.0)   # hills not perfect ovals
    for (a, r, size, h, asp) in d["hills"]:
        cx, cy = hill_xy(a, r)
        dx, dy = X + hx - cx, Y + hy - cy
        tg = math.radians(a + 90)
        u, v = dx * math.cos(tg) + dy * math.sin(tg), -dx * math.sin(tg) + dy * math.cos(tg)
        rho = np.hypot(u / asp, v)
        i0 = np.unravel_index(np.argmin((X - cx) ** 2 + (Y - cy) ** 2), X.shape)
        base = math.floor(z[i0])
        w = gaussian_filter(np.clip((1.35 * size - rho) / (0.35 * size), 0, 1), 1.0 / PX)
        z = z * (1 - w) + base * w
        z += h * np.clip(1 - rho / size, 0, None)
    return z


def eddy_lines(d):
    """Each eddy: closed concentric ovals (Amir: closed loops, not a spiral), the long axis along the ring (tangent),
    MIN_GAP + a little apart on the short axis; the innermost a small oval."""
    out = []
    gap = MIN_GAP + 0.25
    for (a, r, size, twist, loops) in d["eddies"]:
        cx, cy = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        ang = math.radians(a + 90)                                   # the long axis along the ring
        asp = d.get("aspect", 1.6)
        def put(u, v):
            return np.column_stack([cx + u * math.cos(ang) - v * math.sin(ang), cy + u * math.sin(ang) + v * math.cos(ang)])
        tt = np.linspace(0, 2 * math.pi, 240)
        for k in range(loops):
            bb = 0.7 + k * gap
            out.append((EDDY, put(asp * bb * np.cos(tt), bb * np.sin(tt))))
    return out


def design_field(d, X, Y):
    """A smooth field whose contours are waves across the face, twisted round each eddy, rings at its centre."""
    U, V = X.copy(), Y.copy()
    bumps = np.zeros_like(X)
    for (a, r, size, twist, rings) in d["eddies"]:
        cx, cy = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        dx, dy = X - cx, Y - cy
        w = twist * np.exp(-(dx ** 2 + dy ** 2) / (2 * (1.6 * size) ** 2))       # the waves swirl round the eddy
        U += dx * np.cos(w) - dy * np.sin(w) - dx
        V += dx * np.sin(w) + dy * np.cos(w) - dy
        bumps += rings * d["step"] * np.exp(-(dx ** 2 + dy ** 2) / (2 * size ** 2))   # rings at the centre
    t = math.radians(d["tilt"])
    u, v = U * math.cos(t) + V * math.sin(t), -U * math.sin(t) + V * math.cos(t)
    lam, amp = d["wave"]
    return v + amp * np.sin(2 * math.pi * u / lam + 0.6 * np.sin(2 * math.pi * v / (1.7 * lam))) + bumps


# ---------------------------------------------------------------- Amir's pick from the map app (review/topo.html)
PICK = os.path.join(DATA, "pick.json")
TILE_Z = 13                                   # terrarium zoom for the engraving (the app shows 11-13)


def terrarium_tile(z, x, y):
    """AWS Terrain Tiles (Terrarium PNG, land + some sea floor), cached in cad/topo/tiles/."""
    import urllib.request
    from matplotlib.image import imread
    d = os.path.join(DATA, "tiles", str(z), str(x)); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, f"{y}.png")
    if not os.path.exists(f):
        urllib.request.urlretrieve(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png", f)
    a = imread(f)[..., :3] * 255.0
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


def pick_field(pk, X, Y):
    """Heights on the face grid for the pick: the same mapping as the app (map turned by -rot under the face)."""
    la0, lo0, km, rot = pk["lat"], pk["lon"], pk["km"], math.radians(pk.get("rot", 0))
    ux, uy = X * math.cos(rot) - Y * math.sin(rot), X * math.sin(rot) + Y * math.cos(rot)
    lat = la0 + uy * km / C.R / 111.32
    lon = lo0 + ux * km / C.R / (111.32 * math.cos(math.radians(la0)))
    z = TILE_Z
    gx = (lon + 180) / 360 * 2 ** z * 256
    sl = np.sin(np.radians(lat))
    gy = (0.5 - np.log((1 + sl) / (1 - sl)) / (4 * math.pi)) * 2 ** z * 256
    tx0, tx1, ty0, ty1 = int(gx.min() // 256), int(gx.max() // 256), int(gy.min() // 256), int(gy.max() // 256)
    mos = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256))
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            mos[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = terrarium_tile(z, tx, ty)
    return map_coordinates(mos, [gy - ty0 * 256 - 0.5, gx - tx0 * 256 - 0.5], order=1, mode="nearest")


def face_lines(name):
    n = int(2 * C.R / PX) + 1
    xs = np.linspace(-C.R, C.R, n)
    X, Y = np.meshgrid(xs, xs)
    ring = inside(X, Y, C.CH_OUT + EDGE) & (np.hypot(X, Y) >= C.WIN_R + C.CH_IN + EDGE)
    if name == "pick":
        import json
        pk = json.load(open(PICK))
        zz = gaussian_filter(pick_field(pk, X, Y), pk.get("smooth_mm", SMOOTH) / PX)
        lo_z, hi_z = np.nanmin(zz[ring]), np.nanmax(zz[ring])
        if pk.get("even", True):
            q = np.quantile(zz[ring], np.linspace(0, 1, pk.get("n", 26) + 2)[1:-1])
            levels = sorted(set(np.round(q, 1)))
        else:
            st = pk["step_m"]; levels = list(np.arange(math.ceil(lo_z / st) * st, hi_z, st))
        zm = np.where(ring, zz, np.nan)
        fig = plt.figure(); cs_ = fig.gca().contour(X, Y, zm, levels=levels); plt.close(fig)
        raw = [(float(lev) + 1e-3, p) for lev, segs in zip(cs_.levels, cs_.allsegs) for p in segs if len(p) > 1]
        allraw = len(raw)
        out = spaced(raw)
        return (f"Amir's pick: {pk['lat']:.4f}, {pk['lon']:.4f}, ±{pk['km']:g} km, rot {pk.get('rot', 0)}°, "
                f"smoothing {pk.get('smooth_mm')}"), out, (lo_z, hi_z), None, pk["km"]
    if name in FLOWS:
        d = FLOWS[name]
        zz = flow_field(d, X, Y)
        HILL_ZONES[:] = [(*hill_xy(a, r), 1.35 * size * asp + 2.5) for (a, r, size, h, asp) in d["hills"]]
        lo_z, hi_z = np.nanmin(zz[ring]), np.nanmax(zz[ring])
        levels = np.arange(math.floor(lo_z) + 0.5, hi_z, 1.0)
        zm = np.where(ring, zz, np.nan)
        fig = plt.figure(); cs_ = fig.gca().contour(X, Y, zm, levels=levels); plt.close(fig)
        raw = [(float(lev) + 1e-3, p) for lev, segs in zip(cs_.levels, cs_.allsegs) for p in segs if len(p) > 1]
        out = spaced(raw)
        HILL_ZONES[:] = []
        return d["label"], out, None, None, None
    if name in TERRAINS:
        d = TERRAINS[name]
        zz = terrain_field(d, X, Y)
        lo_z, hi_z = np.nanmin(zz[ring]), np.nanmax(zz[ring])
        levels = np.arange(math.floor(lo_z / d["step"]) * d["step"] + d["step"] / 2, hi_z, d["step"])
        zm = np.where(ring, zz, np.nan)
        fig = plt.figure(); cs_ = fig.gca().contour(X, Y, zm, levels=levels); plt.close(fig)
        raw = [(float(lev) + 1e-3, p) for lev, segs in zip(cs_.levels, cs_.allsegs) for p in segs if len(p) > 1]
        return d["label"], spaced(raw), None, None, None
    if name in DESIGNS:
        d = DESIGNS[name]
        zz = design_field(d, X, Y)
        lo_z, hi_z = np.nanmin(zz[ring]), np.nanmax(zz[ring])
        levels = np.arange(math.floor(lo_z / d["step"]) * d["step"] + d["step"] / 2, hi_z, d["step"])
        zm = np.where(ring, zz, np.nan)
        fig = plt.figure(); cs_ = fig.gca().contour(X, Y, zm, levels=levels); plt.close(fig)
        raw = [(float(lev) + 1e-3, p) for lev, segs in zip(cs_.levels, cs_.allsegs) for p in segs if len(p) > 1]
        return d["label"], spaced(eddy_lines(d) + raw), None, None, None
    label, la, lo, rad_km, nlines = PLACES[name][:5]
    z, lon0, lat0, cs = load(name)
    km_per_mm = rad_km / C.R
    lat = la + Y * km_per_mm / 111.32
    lon = lo + X * km_per_mm / (111.32 * math.cos(math.radians(la)))
    zz = map_coordinates(z, [(lat - lat0) / cs, (lon - lon0) / cs], order=1, mode="nearest")
    zz = np.where(zz > 0, gaussian_filter(zz, SMOOTH_LAND / PX), gaussian_filter(zz, SMOOTH / PX))   # land is noisier
    lo_z, hi_z = np.nanmin(zz[ring]), np.nanmax(zz[ring])
    # even lines: each level holds an equal share of the ring's area (not every N m), so the lines fill the ring
    q = np.quantile(zz[ring], np.linspace(0, 1, nlines + 2)[1:-1])
    levels = sorted(set(np.round(q, 1)) | ({0.0} if lo_z < 0 < hi_z else set()))
    sea, land = "even", "even"
    zm = np.where(ring, zz, np.nan)
    fig = plt.figure(); cs_ = fig.gca().contour(X, Y, zm, levels=levels); plt.close(fig)
    raw = [(float(lev), p) for lev, segs in zip(cs_.levels, cs_.allsegs) for p in segs if len(p) > 1]
    return label, spaced(raw), (lo_z, hi_z), (sea, land), rad_km


def length(p):
    return float(np.sum(np.hypot(*np.diff(p, axis=0).T)))


def spaced(raw, whole=True):
    """Keep a MIN_GAP between lines (centre to centre), as maps break off contours on steep slopes: the coast first,
    then the longest lines; a later line loses the bits that come too close to a kept one."""
    n = int(2 * (C.R + 2) / OCC) + 1
    occ = np.zeros((n, n), bool)
    g = int(round(MIN_GAP / OCC))
    yy, xx = np.mgrid[-g:g + 1, -g:g + 1]
    disk = (xx ** 2 + yy ** 2) <= g * g
    idx = lambda p: np.clip(np.round((p + C.R + 2) / OCC).astype(int), g, n - g - 1)
    out = []
    closed = lambda p: len(p) > 2 and np.hypot(*(p[0] - p[-1])) < 0.01
    for lev, p in sorted(raw, key=lambda lp: (lp[0] != EDDY, not closed(lp[1]), lp[0] != 0.0, -length(lp[1]))):
        # resample to ~PX steps so no point skips a cell
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        t = np.arange(0, d[-1] + 1e-9, PX)
        q = np.column_stack([np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])])
        ij = idx(q)
        free = ~occ[ij[:, 1], ij[:, 0]]
        runs, cur = [], []
        for k, f in enumerate(free):
            if f:
                cur.append(q[k])
            elif cur:
                runs.append(np.array(cur)); cur = []
        if cur:
            runs.append(np.array(cur))
        if whole and HILL_ZONES and len(runs) > 1:
            # a line may end where it meets a hill: every gap between runs must lie in a hill's zone
            gaps_ok = all(any(math.hypot(*(0.5 * (runs[k][-1] + runs[k + 1][0]) - (hx, hy))) < hr for (hx, hy, hr) in HILL_ZONES)
                          for k in range(len(runs) - 1))
            if gaps_ok:
                whole_ok = True
            else:
                whole_ok = False
        else:
            whole_ok = None
        if whole and whole_ok:
            pass
        elif whole:
            # never a gap in the middle (Amir 2026-11-28: "lines cut in the middle"): the line is kept whole, or
            # trimmed at its ends, or dropped
            if free.all():
                runs = [q]
            elif len(runs) == 1 and length(runs[0]) >= KEEP_FRAC * length(q):
                pass                                                    # one run: only the ends were cut
            else:
                runs = []
        for r in runs:
            if len(r) > 1 and length(r) >= MIN_LEN:
                out.append((lev, r))
                for (i, j) in idx(r):
                    occ[j - g:j + g + 1, i - g:i + g + 1] |= disk
    return out


def outline_path(off):
    r, c = C.R - off, max(C.CR - off, 0.3)
    t = np.linspace(math.pi * 1.5, math.pi * 3.0, 200)                 # from the bottom, round the left, top, to the right
    pts = [(r * math.cos(a), r * math.sin(a)) for a in t[::-1]][::-1]
    pts = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, -0.5 * math.pi, 1)]   # placeholder (replaced below)
    a = np.linspace(0.0, 1.5 * math.pi, 240)                              # right (0) up, round the left, to the bottom (-90)
    pts = [(r * math.cos(v), r * math.sin(v)) for v in a]               # ends at (0, -r)
    pts += [(r - c, -r)] + [(r - c + c * math.cos(v), -r + c + c * math.sin(v)) for v in np.linspace(-0.5 * math.pi, 0, 12)]
    pts += [(r, 0.0)]
    return Path(pts + [pts[0]], closed=True)


def draw(names, fname):
    fig, axs = plt.subplots(1, len(names), figsize=(5.2 * len(names), 6.3))
    axs = np.atleast_1d(axs)
    for ax, name in zip(axs, names):
        label, lines, zr, _, rad = face_lines(name)
        ax.add_patch(PathPatch(outline_path(0), fc="#e3c9a0", ec="#8a6d45", lw=1.0))
        ax.add_patch(PathPatch(outline_path(C.CH_OUT), fc="none", ec="#c9ab7c", lw=0.6))
        ax.add_patch(MCircle((0, 0), C.WIN_R + C.CH_IN, fc="none", ec="#c9ab7c", lw=0.6))
        ax.add_patch(MCircle((0, 0), C.WIN_R, fc="#1d2b3a", ec="#8a6d45", lw=1.0))
        for lev, p in lines:
            ax.plot(p[:, 0], p[:, 1], color="#4a3320", lw=1.5 if lev == 0 else 0.9, solid_capstyle="round")
        ax.set_aspect("equal"); ax.set_xlim(-C.R - 2, C.R + 2); ax.set_ylim(-C.R - 2, C.R + 2); ax.axis("off")
        sub = f"{len(lines)} lines, >= {MIN_GAP} mm apart" + (f", ±{rad:.0f} km, {max(-zr[0], 0):.0f} m deep to {max(zr[1], 0):.0f} m up" if zr else "")
        ax.set_title(label + chr(10) + sub, fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(fname, dpi=130); plt.close(fig); print("wrote", fname)


if __name__ == "__main__":
    names = sys.argv[1:] or list(PLACES)
    draw(names, os.path.join(HERE, "..", "docs", "topo_options.png"))
