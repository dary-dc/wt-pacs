"""The tiles' joint figures, their single-test tiles, and the regions the first summary left out.

Usage: joint.py <tiles.parquet>... ; prints test-weighted percentiles (p10 p25 p50 p75 p90 p95 p99).
"""
import sys

import numpy as np
import pyarrow.parquet as pq

REGIONS = {
    "world": None,
    "Spain, mainland (box)": (-9.5, 3.4, 36.0, 43.8),
    "South America (box)": (-82.0, -34.0, -56.0, 12.5),
    "Mexico, Central America, Caribbean (box)": (-117.0, -59.0, 7.0, 25.5),
}
QS = [0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99]


def wq(v, w):
    ok = ~np.isnan(v)
    v, w = v[ok], w[ok]
    o = np.argsort(v)
    cum = np.cumsum(w[o]) / w.sum()
    return [v[o][min(np.searchsorted(cum, q), len(v) - 1)] for q in QS]


def row(label, v, w, unit):
    print(f"  {label:34s} " + " ".join(f"{x:8.1f}" for x in wq(v, w)) + f"  {unit}")


def summarize(path):
    t = pq.read_table(path, columns=["avg_d_kbps", "avg_lat_ms", "avg_lat_down_ms", "tests", "tile_x", "tile_y"])
    c = {k: t.column(k).to_numpy(zero_copy_only=False).astype(float) for k in t.column_names}
    for name, box in REGIONS.items():
        keep = np.ones(len(c["tests"]), bool)
        if box:
            x0, x1, y0, y1 = box
            keep = (c["tile_x"] >= x0) & (c["tile_x"] <= x1) & (c["tile_y"] >= y0) & (c["tile_y"] <= y1)
        w, mbit = c["tests"][keep], c["avg_d_kbps"][keep] / 1000.0
        idle, loaded = c["avg_lat_ms"][keep], c["avg_lat_down_ms"][keep]
        print(f"{name}: {int(w.sum())} tests, {int(keep.sum())} tiles; quantiles {' '.join(f'p{int(q*100)}' for q in QS)}")
        row("rate down, tile means", mbit, w, "Mbit/s")
        row("idle RTT, tile means", idle, w, "ms")
        row("loaded RTT (down phase), tile means", loaded, w, "ms")
        row("idle BDP, per tile", mbit * idle / 8.0, w, "kB")
        row("queue under load, per tile", mbit * np.maximum(loaded - idle, 0) / 8.0, w, "kB")
        one = w == 1
        print(f"  single-test tiles: {int(one.sum())} ({w[one].sum() / w.sum():.3f} of tests)")
        row("  rate down, one test each", mbit[one], w[one], "Mbit/s")
        row("  idle RTT, one test each", idle[one], w[one], "ms")
        row("  loaded RTT, one test each", loaded[one], w[one], "ms")
        lo_r, hi_i = wq(mbit, w)[0], wq(idle, w)[4]
        both = (mbit <= lo_r) & (idle >= hi_i)
        print(f"  tests in tiles at or below the p10 rate ({lo_r:.1f}) and at or above the p90 idle RTT ({hi_i:.0f}):"
              f" {w[both].sum() / w.sum():.4f} (0.0100 if independent)")
        for bar in (5, 20, 50):
            print(f"  tests in tiles under {bar:2d} Mbit/s down: {w[mbit < bar].sum() / w.sum():.3f}")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p.rsplit("/", 1)[-1])
        summarize(p)
