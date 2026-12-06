"""Recompute §22.4's table and the mutants' shifts from the raw round rows, independent of hwcost.mjs."""
import json, statistics, sys
from pathlib import Path

D = Path(sys.argv[1])
SIZES = [(256, 256), (512, 512), (1024, 1024), (1280, 1664), (1920, 2496), (2560, 3328)]


def rows(name):
    out = []
    for line in open(D / f"hwcost-{name}.jsonl"):
        o = json.loads(line)
        if o.get("kind") == "round":
            out += o["rows"]
    return out


def value(r, part):
    if part == "first":
        return r.get("output") if r.get("first") else None
    if r.get("first"):
        return None
    return r.get("output") if part == "output" else (r.get("useMs") if r.get("use") == part else None)


def line(points):
    xs = [w * h / 1e6 for w, h in SIZES if (w, h) in points]
    ys = [statistics.median(points[s]) for s in SIZES if s in points]
    if len(xs) < 2:
        return None
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return my - b * mx, b, ys


def fit(rs, arm, part, rnd=None):
    pts = {}
    for r in rs:
        if r.get("arm") != arm or r.get("error") or (rnd is not None and r["round"] != rnd):
            continue
        v = value(r, part)
        if isinstance(v, (int, float)):
            pts.setdefault((r["width"], r["height"]), []).append(v)
    return line(pts), {s: len(v) for s, v in pts.items()}


sw = "prefer-software"
base = rows("as-written")
print("software arm (as written)")
for part in ["first", "output", "native", "rgba", "draw"]:
    (a, b, ys), n = fit(base, sw, part)
    per = [fit(base, sw, part, k)[0] for k in sorted({r["round"] for r in base})]
    ia = (min(p[0] for p in per), max(p[0] for p in per)); ib = (min(p[1] for p in per), max(p[1] for p in per))
    print(f"  {part:7s} {' '.join(f'{y:6.1f}' for y in ys)} | a {a:6.2f} b {b:6.2f} | rounds a {ia[0]:.2f}..{ia[1]:.2f} b {ib[0]:.2f}..{ib[1]:.2f} | n {sorted(set(n.values()))}")
print("hardware rows:", sum(1 for r in base if r["arm"] == "prefer-hardware"), "errors:", sum(1 for r in base if r["arm"] == "prefer-hardware" and r.get("error")))
print("formats sw:", {f: sum(1 for r in base if r["arm"] == sw and r.get("format") == f) for f in {r.get("format") for r in base if r["arm"] == sw}})
ex = [r["exact"] for r in base if r["arm"] == sw and isinstance(r.get("exact"), bool)]
print(f"exact sw: {sum(ex)}/{len(ex)}")
for m, part in [("fixed", "output"), ("pixels", "output"), ("use", "native"), ("use", "output")]:
    rs = rows(m)
    (a0, b0, _), _ = fit(rs, sw, part); (a1, b1, _), _ = fit(rs, f"{sw}~{m}", part)
    print(f"mutant {m:6s} {part:6s}: a {a1 - a0:+.1f} ms, b {b1 - b0:+.2f} ms/MP")
rs = rows("plane")
for arm in (sw, f"{sw}~plane"):
    ex = [r["exact"] for r in rs if r["arm"] == arm and isinstance(r.get("exact"), bool)]
    print(f"plane {arm}: exact {sum(ex)}/{len(ex)}")
