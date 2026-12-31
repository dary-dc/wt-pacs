"""W needed per tile, R x (idle RTT + path + 25 ms) + 128 KB, test-weighted; and the share of tests a W covers.

Usage: wneeded.py <tiles.parquet>... ; R and the idle RTT are the tile's own means (LIST-DESIGN/page.md §4's formula).
"""
import sys

import numpy as np
import pyarrow.parquet as pq

REGIONS = {
    "world": None,
    "US (contiguous box)": (-125.0, -66.0, 24.0, 50.0),
    "Europe (box)": (-11.0, 30.0, 36.0, 71.0),
    "Spain, mainland (box)": (-9.5, 3.4, 36.0, 43.8),
    "South America (box)": (-82.0, -34.0, -56.0, 12.5),
    "Mexico, Central America, Caribbean (box)": (-117.0, -59.0, 7.0, 25.5),
}
PATHS_MS = [0, 20, 50, 100]
QS = [0.50, 0.90, 0.95, 0.99]
MIB = 1024 * 1024


def wq(v, w, qs):
    o = np.argsort(v)
    cum = np.cumsum(w[o]) / w.sum()
    return [v[o][min(np.searchsorted(cum, q), len(v) - 1)] for q in qs]


def summarize(path):
    t = pq.read_table(path, columns=["avg_d_kbps", "avg_lat_ms", "tests", "tile_x", "tile_y"])
    c = {k: t.column(k).to_numpy(zero_copy_only=False).astype(float) for k in t.column_names}
    ok = ~np.isnan(c["avg_lat_ms"])
    for name, box in REGIONS.items():
        keep = ok.copy()
        if box:
            x0, x1, y0, y1 = box
            keep &= (c["tile_x"] >= x0) & (c["tile_x"] <= x1) & (c["tile_y"] >= y0) & (c["tile_y"] <= y1)
        w, bytes_per_s, idle = c["tests"][keep], c["avg_d_kbps"][keep] * 125.0, c["avg_lat_ms"][keep] / 1000.0
        print(f"{name}: {int(w.sum())} tests")
        for p in PATHS_MS:
            need = bytes_per_s * (idle + p / 1000.0 + 0.025) + 128 * 1024
            qs = wq(need, w, QS)
            cover = [w[need <= m * MIB].sum() / w.sum() for m in (2, 4, 8)]
            print(f"  path +{p:3d} ms: W needed p50 {qs[0]/MIB:5.2f} p90 {qs[1]/MIB:5.2f} p95 {qs[2]/MIB:5.2f}"
                  f" p99 {qs[3]/MIB:5.2f} MiB; tests covered by 2/4/8 MiB: {cover[0]:.3f} {cover[1]:.3f} {cover[2]:.3f}")


if __name__ == "__main__":
    for f in sys.argv[1:]:
        print(f.rsplit("/", 1)[-1])
        summarize(f)
