"""The relay's p99 lateness median and VOID count (p99 over 1 ms) by link and arm, for any rows file."""
import json, re, statistics as st, sys
from collections import defaultdict
lat, void = defaultdict(list), defaultdict(int)
for l in open(sys.argv[1]):
    if not l.strip(): continue
    r = json.loads(l); m = re.search(r"late p50 [\d.]+ p99 ([\d.]+)", r.get("relay") or "")
    p = float(m.group(1)) if m else float("inf"); k = (r["link"], r["arm"]); lat[k].append(p); void[k] += p > 1.0
for k in sorted(lat): print("%-5s %-7s p99 median %.2f ms VOID %d/%d" % (*k, st.median(lat[k]), void[k], len(lat[k])))
