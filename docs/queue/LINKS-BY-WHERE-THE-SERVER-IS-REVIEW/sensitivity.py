"""Usage: sensitivity.py <lab/link-conditions of claude/link-data-audit at 999c6df38> <dir fetched by its fetch.sh>.
Coverage at 4 6 8 MiB with the path at the pair p90 of out-atlas.txt, all tiles and single-test tiles; the wait capped by the tile's loaded-idle queue."""
import sys
sys.path.insert(0, sys.argv[1])
import numpy as np, pyarrow.parquet as pq, shapely
import by_place as b
L = sys.argv[2].rstrip("/") + "/"
shapes = b.borders(L + "ne_10m_admin_0_countries.geojson")
MIB = b.MIB
cases = {"UY": [("Santiago med", 45), ("Santiago p90", 79), ("Sao Paulo p90", 29)],
         "BR": [("Santiago med", 51), ("Santiago p90", 83), ("SP p90=in country", 33)],
         "AR": [("Sao Paulo p90", 66), ("Santiago p90", 129)],
         "BO": [("Sao Paulo p90", 135)]}
for kind in ("mobile", "fixed"):
    t = pq.read_table(L + f"2026-07-01_performance_{kind}_tiles.parquet",
                      columns=["avg_d_kbps", "avg_lat_ms", "avg_lat_down_ms", "tests", "tile_x", "tile_y"])
    c = {k: t.column(k).to_numpy(zero_copy_only=False).astype(float) for k in t.column_names}
    ok = ~np.isnan(c["avg_lat_ms"]) & ~np.isnan(c["avg_lat_down_ms"]) & (c["avg_d_kbps"] > 0)
    for code, cs in cases.items():
        keep = ok.copy()
        x0, y0, x1, y1 = shapely.bounds(shapes[code])
        keep &= (c["tile_x"] >= x0) & (c["tile_x"] <= x1) & (c["tile_y"] >= y0) & (c["tile_y"] <= y1)
        inside = shapely.contains_xy(shapes[code], c["tile_x"][keep], c["tile_y"][keep])
        keep[np.flatnonzero(keep)[~inside]] = False
        w, rate, idle = c["tests"][keep], c["avg_d_kbps"][keep] * 125.0, c["avg_lat_ms"][keep] / 1000
        one = w == 1
        loaded = c["avg_lat_down_ms"][keep] / 1000
        for name, ms in cs:
            need = rate * (idle + ms / 1000 + 0.025) + 128 * 1024
            cov = lambda sel: " ".join(f"{w[sel][need[sel] <= x * MIB].sum() / w[sel].sum():.3f}" for x in (4, 6, 8))
            print(f"{kind:6s} {code} {name:20s} all {cov(np.ones_like(one))} | single-test tiles ({int(one.sum())}) {cov(one)}")
        # wait capped by the tile's loaded-idle queue, server in city
        for x in (4, 6):
            raw = np.maximum(x * MIB - rate * idle, 0) / rate
            cap = np.minimum(raw, np.maximum(loaded - idle, 0))
            print(f"{kind:6s} {code} wait same city {x} MiB p50 raw {b.wq(raw, w, [.5])[0]*1000:.0f} capped by loaded {b.wq(cap, w, [.5])[0]*1000:.0f} ms")
