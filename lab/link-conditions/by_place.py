"""Readers' links by country borders, and the send window W each place of the server needs (docs/transport/link-conditions.md §By where the server is).

Usage: by_place.py [--options] <countries.geojson> <tiles.parquet>... ; --options compares the rules for W. per tile, test-weighted, as wneeded.py on the ledger:
W needed = R x (m + 25 ms) + 128 KiB, m = the tile's idle RTT + the path from the reader's country to the server's
place (out-atlas.txt, the anchors' mesh medians, rounded; beside each South American place, its pair p90). The wait
W adds under a controller that fills the network queue is (W - R x m) / R when positive.
"""
import json
import sys

import numpy as np
import pyarrow.parquet as pq
import shapely

READERS = ["UY", "AR", "BR", "PY", "BO", "CL", "PE", "CO", "EC"]
PATH_MS = {  # reader country: server place -> mesh median, ms; PY from ordinary probes, access included
    "UY": {"same city": 0, "in the country": 4, "Buenos Aires": 11, "Sao Paulo": 27, "Santiago": 45,
           "Ashburn": 133, "Frankfurt": 167},
    "AR": {"same city": 0, "in the country": 40, "Montevideo": 23, "Sao Paulo": 38, "Santiago": 36,
           "Ashburn": 153, "Frankfurt": 238},
    "BR": {"same city": 0, "in the country": 33, "Montevideo": 28, "Sao Paulo": 2, "Santiago": 51,
           "Ashburn": 118, "Frankfurt": 198},
    "PY": {"same city": 0, "in the country": None, "Montevideo": 51, "Sao Paulo": 20, "Santiago": 56,
           "Ashburn": None, "Frankfurt": None},
    "BO": {"same city": 0, "in the country": None, "Montevideo": 63, "Sao Paulo": 81, "Santiago": 94,
           "Ashburn": 115, "Frankfurt": 213},
    "CL": {"same city": 0, "in the country": 9, "Montevideo": 36, "Sao Paulo": 52, "Santiago": 1,
           "Ashburn": 132, "Frankfurt": 217},
    "PE": {"same city": 0, "in the country": None, "Montevideo": 100, "Sao Paulo": 94, "Santiago": 46,
           "Ashburn": 105, "Frankfurt": 196},
    "CO": {"same city": 0, "in the country": 22, "Montevideo": 132, "Sao Paulo": 159, "Santiago": 122,
           "Ashburn": 82, "Frankfurt": 163},
    "EC": {"same city": 0, "in the country": 22, "Montevideo": 130, "Sao Paulo": 162, "Santiago": 137,
           "Ashburn": 87, "Frankfurt": 175},
}
P90_MS = {  # reader country: South American server place -> the pair p90 of out-atlas.txt, ms; PY from ordinary probes
    "UY": {"Buenos Aires": 15, "Sao Paulo": 29, "Santiago": 79},
    "AR": {"Montevideo": 50, "Sao Paulo": 66, "Santiago": 129},
    "BR": {"Montevideo": 69, "Sao Paulo": 33, "Santiago": 83},
    "PY": {"Montevideo": 61, "Sao Paulo": 48, "Santiago": 63},
    "BO": {"Montevideo": 68, "Sao Paulo": 135, "Santiago": 158},
    "CL": {"Montevideo": 61, "Sao Paulo": 210, "Santiago": 9},
    "PE": {"Montevideo": 102, "Sao Paulo": 94, "Santiago": 46},
    "CO": {"Montevideo": 189, "Sao Paulo": 162, "Santiago": 175},
    "EC": {"Montevideo": 204, "Sao Paulo": 186, "Santiago": 177},
}
WORLD_PATHS = [0, 25, 50, 100, 150, 200]
W_MIB = [2, 4, 6, 8, 10]
MIB = 1024 * 1024


def wq(v, w, qs):
    o = np.argsort(v)
    cum = np.cumsum(w[o]) / w.sum()
    return [v[o][min(np.searchsorted(cum, q), len(v) - 1)] for q in qs]


def borders(path):
    parts = {}
    for f in json.load(open(path))["features"]:
        code = f["properties"]["ISO_A2_EH"]
        if code in READERS:
            parts.setdefault(code, []).append(shapely.from_geojson(json.dumps(f["geometry"])))
    shapes = {code: shapely.union_all(g) for code, g in parts.items()}
    for g in shapes.values():
        shapely.prepare(g)
    return shapes


def window_line(label, rate, idle, w, path_ms):
    m = idle + path_ms / 1000.0
    need = rate * (m + 0.025) + 128 * 1024
    p50, p90 = wq(need, w, [0.5, 0.9])
    cover = " ".join(f"{w[need <= x * MIB].sum() / w.sum():5.3f}" for x in W_MIB)
    wait = " ".join(f"{wq(np.maximum(x * MIB - rate * m, 0) / rate, w, [0.5])[0] * 1000:4.0f}" for x in W_MIB)
    print(f"    {label:16s} +{path_ms:3d} ms  W p50 {p50 / MIB:5.2f} p90 {p90 / MIB:5.2f} MiB | covered {cover}"
          f" | wait p50 ms {wait}")


def option_line(label, rate, idle, w, path_ms):
    m = idle + path_ms / 1000.0
    need = rate * (m + 0.025) + 128 * 1024
    rules = [(f"W {x} MiB", np.full_like(m, x * MIB)) for x in (4, 6, 8)]
    rules += [(f"W at {c} Mbit/s", c * 125000.0 * (m + 0.025) + 128 * 1024) for c in (200, 400)]
    cells = []
    for name, given in rules:
        cover = w[need <= given].sum() / w.sum()
        wait = wq(np.maximum(given - rate * m, 0) / rate, w, [0.5, 0.9])
        cells.append(f"{name}: {cover:5.3f} {wait[0] * 1000:4.0f} {wait[1] * 1000:5.0f}")
    print(f"    {label:16s} +{path_ms:3d} ms  " + " | ".join(cells))


def links(name, rate_mbit, up_mbit, idle_ms, loaded_ms, w):
    qs = [0.10, 0.25, 0.50, 0.75, 0.90]
    f = lambda v: " ".join(f"{x:6.1f}" for x in wq(v, w, qs))
    print(f"  {name}: {int(w.sum())} tests; p10 p25 p50 p75 p90")
    print(f"    down Mbit/s       {f(rate_mbit)}")
    print(f"    up Mbit/s         {f(up_mbit)}")
    print(f"    idle RTT ms       {f(idle_ms)}")
    print(f"    loaded RTT ms     {f(loaded_ms)}")
    print(f"    under 20 / 50 Mbit/s down: {w[rate_mbit < 20].sum() / w.sum():.3f} {w[rate_mbit < 50].sum() / w.sum():.3f}")


def summarize(path, shapes, options):
    t = pq.read_table(path, columns=["avg_d_kbps", "avg_u_kbps", "avg_lat_ms", "avg_lat_down_ms", "tests",
                                     "tile_x", "tile_y"])
    c = {k: t.column(k).to_numpy(zero_copy_only=False).astype(float) for k in t.column_names}
    ok = ~np.isnan(c["avg_lat_ms"]) & ~np.isnan(c["avg_lat_down_ms"]) & (c["avg_d_kbps"] > 0)
    print(path.rsplit("/", 1)[-1])
    if options:
        print("  per rule: share of tests it fills, wait it adds if the queue fills p50 p90 ms;"
              " 'at C Mbit/s' = C x (handshake RTT + 25 ms) + 128 KiB, the handshake RTT taken as m")
    else:
        print(f"  columns: covered = share of tests W {W_MIB} MiB fills; wait = median wait W adds if the queue fills")
    for code in ["world"] + READERS:
        keep = ok.copy()
        if code != "world":
            x0, y0, x1, y1 = shapely.bounds(shapes[code])
            keep &= (c["tile_x"] >= x0) & (c["tile_x"] <= x1) & (c["tile_y"] >= y0) & (c["tile_y"] <= y1)
            inside = shapely.contains_xy(shapes[code], c["tile_x"][keep], c["tile_y"][keep])
            keep[np.flatnonzero(keep)[~inside]] = False
        w, rate = c["tests"][keep], c["avg_d_kbps"][keep] * 125.0
        idle = c["avg_lat_ms"][keep] / 1000.0
        if options:
            print(f"  {code}: {int(w.sum())} tests")
        else:
            links(code, rate / 125000.0, c["avg_u_kbps"][keep] / 1000.0, c["avg_lat_ms"][keep], c["avg_lat_down_ms"][keep], w)
        paths = PATH_MS.get(code, {f"+{p} ms": p for p in WORLD_PATHS})
        for place, ms in paths.items():
            if ms is None:
                print(f"    {place:16s} path not known")
            else:
                (option_line if options else window_line)(place, rate, idle, w, ms)
            if place in P90_MS.get(code, {}):
                (option_line if options else window_line)(place + " p90", rate, idle, w, P90_MS[code][place])


if __name__ == "__main__":
    options = "--options" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--options"]
    shapes = borders(args[0])
    for p in args[1:]:
        summarize(p, shapes, options)
