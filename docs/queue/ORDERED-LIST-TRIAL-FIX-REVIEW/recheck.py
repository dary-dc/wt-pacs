"""The Cubic check rerun's rows read afresh: VOID from the relay's own p99, counts, pairs, the stop rule, FLICK with VOID back."""
import json, re, statistics as st, sys
from collections import defaultdict
rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
def p99(r):
    m = re.search(r"late p50 [\d.]+ p99 ([\d.]+)", r.get("relay") or "")
    return float(m.group(1)) if m else None
mine = lambda r: bool(r.get("error")) or p99(r) is None or p99(r) > 1.0
print("rows", len(rows), "rounds", sorted({r["round"] for r in rows}))
print("first row", min(r["t"] for r in rows), "last", max(r["t"] for r in rows))
print("void field disagrees with p99>1 ms on", sum(mine(r) != bool(r.get("void")) for r in rows), "rows")
n, v, lat = defaultdict(int), defaultdict(int), defaultdict(list)
for r in rows:
    k = (r["link"], r["cell"], r["arm"]); n[k] += 1; v[k] += mine(r); lat[r["arm"], r["link"]].append(p99(r))
for k in sorted(n): print("  %-5s %-11s %-7s VOID %d/%d" % (*k, v[k], n[k]))
tc = [r for r in rows if r["arm"] == "T-cubic"]
rounds_done = len({r["round"] for r in rows})
print("T-cubic VOID %d/%d after %d rounds; stop rule (>1/4 after 6) fires: %s" % (sum(map(mine, tc)), len(tc), rounds_done, rounds_done >= 6 and 4 * sum(map(mine, tc)) > len(tc)))
for (a, l), xs in sorted(lat.items()): print("  p99 lateness %-7s %s median %.2f range %.2f-%.2f" % (a, l, st.median(xs), min(xs), max(xs)))
def pairs(link, cell, a, b, keep):
    by = defaultdict(dict)
    for r in rows:
        if r["link"] == link and r["cell"] == cell and keep(r): by[r["round"]][r["arm"]] = r
    return [(x[a], x[b]) for x in by.values() if a in x and b in x]
for link, cell, a, b in [("c725", c, "D-cubic", "T-cubic") for c in ("FLICK", "OPEN-SCROLL", "SMALL")] + [("f20", "SMALL", x, "T") for x in ("TS", "D")]:
    print("counted pairs %-5s %-11s %s-%s: %d" % (link, cell, a, b, len(pairs(link, cell, a, b, lambda r: not mine(r)))))
d = [x["steps"][0] - y["steps"][0] for x, y in pairs("c725", "FLICK", "D-cubic", "T-cubic", lambda r: not r.get("error"))]
m, s = st.mean(d), st.stdev(d); t = {5: 2.571}[len(d) - 1]
print("FLICK VOID back (derived): n %d median %.0f mean %.0f t95 [%.0f, %.0f]" % (len(d), st.median(d), m, m - t * s / len(d) ** .5, m + t * s / len(d) ** .5))
for a in ("T-cubic", "D-cubic"):
    xs = [r["steps"][0] for r in rows if r["cell"] == "FLICK" and r["arm"] == a]; print("  FLICK %s steps %d-%d" % (a, min(xs), max(xs)))
