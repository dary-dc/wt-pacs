"""Per size: median ms of each upload, the per-round medians of sub minus image, the fit a + b x MP, and the read-back value."""
import json, statistics, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
print("errors:", sum(1 for r in rows if r["error"]), "formats:", sorted({r["format"] for r in rows}))
fits = {}
for way in ("image", "sub"):
    pts = []
    for size in sorted({(r["width"], r["height"]) for r in rows}, key=lambda s: s[0] * s[1]):
        ms = [r["ms"] for r in rows if r["way"] == way and (r["width"], r["height"]) == size]
        pts.append((size[0] * size[1] / 1e6, statistics.median(ms), size))
    mx = statistics.fmean(p[0] for p in pts); my = statistics.fmean(p[1] for p in pts)
    b = sum((x - mx) * (y - my) for x, y, _ in pts) / sum((x - mx) ** 2 for x, _, _ in pts)
    fits[way] = (my - b * mx, b)
    print(f"{way:5s} " + " ".join(f"{s[0]}x{s[1]}={y:.1f}" for _, y, s in pts) + f" | a {my - b * mx:.2f} ms, b {b:.2f} ms/MP")
for size in sorted({(r["width"], r["height"]) for r in rows}, key=lambda s: s[0] * s[1]):
    d = []
    for rnd in sorted({r["round"] for r in rows}):
        m = {w: statistics.median([r["ms"] for r in rows if r["round"] == rnd and r["way"] == w and (r["width"], r["height"]) == size]) for w in ("image", "sub")}
        d.append(round(m["sub"] - m["image"], 1))
    print(f"sub - image {size[0]}x{size[1]} per round: {d}")
for way in ("image", "sub"):
    for first in (True, False):
        ms = [r["ms"] for r in rows if r["way"] == way and r["first"] == first and r["width"] == 2560]
        print(f"{way} {'first' if first else 'second'} at 2560x3328: median {statistics.median(ms):.1f} ms (n {len(ms)})")
print("read-back pixel equal between the two ways on each frame:", all(a["value"] == b["value"] for a, b in zip(rows[0::2], rows[1::2])))
