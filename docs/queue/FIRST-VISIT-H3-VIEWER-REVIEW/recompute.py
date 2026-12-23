"""Recompute PR 704's slopes, paired medians and wins from its raw rows. Usage: python3 -I recompute.py ROWS.json"""
import json, sys
R = json.load(open(sys.argv[1]))
med = lambda a: sorted(a)[len(a) // 2]
def slope(v, k):
    xs = [40, 80, 160]; ys = [med([r[k] for r in R if r["variant"] == v and r["rtt"] == x and r.get(k) is not None]) for x in xs]
    mx, my = sum(xs) / 3, sum(ys) / 3
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
for v in ["reader-today", "reader-h3-record", "viewer-today", "viewer-h3-record"]:
    print(v, " ".join(f"{k} {slope(v, k):.2f}" for k in ["tls", "page", "config", "frame", "fill"]))
for pair in ["reader", "viewer"]:
    for k in ["page", "config", "frame", "fill"]:
        cells = []
        for x in [40, 80, 160]:
            a = {r["round"]: r[k] for r in R if r["variant"] == f"{pair}-h3-record" and r["rtt"] == x}
            b = {r["round"]: r[k] for r in R if r["variant"] == f"{pair}-today" and r["rtt"] == x}
            d = sorted(a[i] - b[i] for i in a if i in b)
            cells.append(f"{med(d):+.0f} {sum(e < 0 for e in d)}/{len(d)} {[round(e) for e in d] if x == 160 and k == 'frame' else ''}")
        print(pair, k, " | ".join(cells), f"slope diff {slope(pair + '-h3-record', k) - slope(pair + '-today', k):+.2f}")
for pair in ["reader"]:
    for x in [160]:
        for v in [f"{pair}-today", f"{pair}-h3-record"]:
            print(v, x, sorted((r["round"], round(r["frame"]), r["config"]) for r in R if r["variant"] == v and r["rtt"] == x))
hook = lambda p: slope(f"viewer-{p}", "config") - slope(f"reader-{p}", "config")
print("hook config gap today", round(hook("today"), 2), "h3", round(hook("h3-record"), 2))
print("protos", {(r["variant"], r["proto"]) for r in R})
