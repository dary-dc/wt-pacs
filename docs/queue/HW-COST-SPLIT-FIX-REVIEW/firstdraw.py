"""If a timed draw still paid an allocation, a size's first timed draw of the page would stand out from its later ones."""
import json, statistics, sys
rows = [r for l in open(sys.argv[1]) for r in (json.loads(l).get("rows") or []) if json.loads(l).get("kind") == "round"]
draws = [r for r in rows if r.get("use") == "draw" and r["arm"] == "prefer-software" and "useMs" in r]
for size in sorted({(r["width"], r["height"]) for r in draws}, key=lambda s: s[0] * s[1]):
    d = sorted((r for r in draws if (r["width"], r["height"]) == size), key=lambda r: (r["run"], r["k"]))
    rest = [r["useMs"] for r in d[1:]]
    print(f"{size[0]}x{size[1]}: first timed draw {d[0]['useMs']:.2f} ms; the other {len(rest)} median {statistics.median(rest):.2f}, max {max(rest):.2f}")
