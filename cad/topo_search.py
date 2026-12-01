"""Search real places for a face like the concept: 2-4 round hills with nested closed rings, long flowing lines.

For each place (cad/topo/<name>.asc, GMRT), tries centres on a grid and a few scales, contours the ring (as topo.py,
evenly spaced levels) on a coarse grid, and scores: hills = clusters of nested closed rings inside the band (more
rings better, 2-4 hills best), minus short open pieces. Prints the best; writes cad/topo/search.json.
Run: C:/Users/leska/cadenv/Scripts/python cad/topo_search.py
"""
import json, math, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clock as C
import topo as T

PLACES = ["puys", "auckland", "maunakea", "aeolian", "santorini", "galapagos", "saronic_s"]
RADII = [3.5, 5.0, 7.0, 10.0, 14.0]          # km on the face's edge
PXS = 0.5                                     # mm, coarse grid for the search
NLINES = 26


def load(name):
    path = "C:/Users/leska/backgammon/art/gmrt_aegean.asc" if name == "saronic_s" else os.path.join(HERE, "topo", name + ".asc")
    with open(path) as f:
        hdr = {k.lower(): float(v) for k, v in (next(f).split() for _ in range(6))}
    z = np.loadtxt(path, skiprows=6)[::-1]
    z[z == hdr["nodata_value"]] = np.nan
    z = np.where(np.isnan(z), np.nanmean(z), z)
    if name == "saronic_s":                                   # only the Saronic part of the big Aegean grid
        lon = hdr["xllcorner"] + hdr["cellsize"] * np.arange(z.shape[1]); lat = hdr["yllcorner"] + hdr["cellsize"] * np.arange(z.shape[0])
        jx = (lon >= 23.25) & (lon <= 23.75); iy = (lat >= 37.45) & (lat <= 37.95)
        z = z[np.ix_(iy, jx)]; hdr["xllcorner"] = lon[jx][0]; hdr["yllcorner"] = lat[iy][0]
    return z, hdr["xllcorner"], hdr["yllcorner"], hdr["cellsize"]


n = int(2 * C.R / PXS) + 1
xs = np.linspace(-C.R, C.R, n)
X, Y = np.meshgrid(xs, xs)
RING = T.inside(X, Y, C.CH_OUT + T.EDGE) & (np.hypot(X, Y) >= C.WIN_R + C.CH_IN + T.EDGE)


def field(z, lon0, lat0, cs, la, lo, rad):
    k = rad / C.R
    lat = la + Y * k / 111.32
    lon = lo + X * k / (111.32 * math.cos(math.radians(la)))
    zz = map_coordinates(z, [(lat - lat0) / cs, (lon - lon0) / cs], order=1, mode="nearest")
    return np.where(zz > 0, gaussian_filter(zz, T.SMOOTH_LAND / PXS), gaussian_filter(zz, T.SMOOTH / PXS))


def score(zz):
    v = zz[RING]
    if np.nanstd(v) < 1.0:
        return -99, {}
    q = np.unique(np.round(np.quantile(v, np.linspace(0, 1, NLINES + 2)[1:-1]), 2))
    fig = plt.figure(); cs_ = fig.gca().contour(X, Y, np.where(RING, zz, np.nan), levels=q); plt.close(fig)
    closed, short, longl = [], 0, 0
    for segs in cs_.allsegs:
        for p in segs:
            if len(p) < 3:
                continue
            L = T.length(p)
            if np.hypot(*(p[0] - p[-1])) < 0.6 and L >= 6.0:
                closed.append((p.mean(axis=0), L))
            elif L < 15.0:
                short += 1
            else:
                longl += 1
    hills = []                                                  # clusters of nested rings (centres within 3.5 mm)
    for c, L in sorted(closed, key=lambda cl: cl[1]):
        for h in hills:
            if np.hypot(*(h["c"] - c)) < 3.5:
                h["n"] += 1; break
        else:
            hills.append(dict(c=c, n=1))
    hills.sort(key=lambda h: -h["n"])
    top = [h["n"] for h in hills[:4]]
    nh = sum(1 for t in top if t >= 2)
    s = sum(min(t, 4) for t in top) + (4 if 2 <= nh <= 4 else 0) - 0.35 * short + 0.05 * longl
    return s, dict(hills=top, short=short, long=longl)


def main():
    res = []
    for name in PLACES:
        z, lon0, lat0, cs = load(name)
        H, W = z.shape
        la_c, lo_c = lat0 + cs * H / 2, lon0 + cs * W / 2
        best = []
        for rad in RADII:
            step_km = rad * 0.6
            dla = step_km / 111.32; dlo = step_km / (111.32 * math.cos(math.radians(la_c)))
            mla = rad / 111.32; mlo = rad / (111.32 * math.cos(math.radians(la_c)))
            for la in np.arange(lat0 + mla, lat0 + cs * H - mla, dla):
                for lo in np.arange(lon0 + mlo, lon0 + cs * W - mlo, dlo):
                    s, info = score(field(z, lon0, lat0, cs, la, lo, rad))
                    best.append((s, name, round(float(la), 4), round(float(lo), 4), rad, info))
        best.sort(key=lambda b: -b[0])
        print(name, len(best), "tried; best:", *[f"{b[0]:.1f} {b[2:5]} {b[5]}" for b in best[:3]], sep="\n  ", flush=True)
        res += best[:5]
    res.sort(key=lambda b: -b[0])
    json.dump(res[:20], open(os.path.join(HERE, "topo", "search.json"), "w"), indent=1, default=str)
    print("TOP:", *[f"{b[0]:.1f} {b[1]} {b[2:5]} {b[5]}" for b in res[:10]], sep="\n  ")


if __name__ == "__main__":
    main()
