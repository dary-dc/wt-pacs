"""CLIENT 23 recomputed from lab/dav1d-fetch/rows/2026-12-22.jsonl at 9c7399ff8: (c) - (a) paired by round, per route and series,
first picture and fill; the failed route's frames unshown and dav1d's bytes.
    python3 c23.py <release-v0 tree>"""
import json, statistics as st, sys, collections
rows = [json.loads(l) for l in open(sys.argv[1] + "/lab/dav1d-fetch/rows/2026-12-22.jsonl") if l.strip()]
print("loads", len(rows), "missing first picture", sum(1 for r in rows if not r["run"].get("firstPictureMs")))
by = {(r["run"]["route"], r["run"]["id"], r["arm"], r["round"]): r["run"] for r in rows}
for route in ("accepted", "refused", "failed"):
    for sid in sorted({k[1] for k in by}):
        for key in ("firstPictureMs", "fillMs"):
            d = [by[(route, sid, "c", n)][key] - by[(route, sid, "a", n)][key] for n in range(1, 10)
                 if (route, sid, "c", n) in by and (route, sid, "a", n) in by and by[(route, sid, "c", n)].get(key) and by[(route, sid, "a", n)].get(key)]
            aa = [by[(route, sid, "aa", n)][key] - by[(route, sid, "a", n)][key] for n in range(1, 10)
                 if (route, sid, "aa", n) in by and (route, sid, "a", n) in by and by[(route, sid, "aa", n)].get(key) and by[(route, sid, "a", n)].get(key)]
            if d: print(route, sid, key, "c-a n", len(d), "median", st.median(d), "range", min(d), max(d), "| aa-a median", st.median(aa) if aa else None)
        cb = collections.Counter(by[k].get("dav1dBytes") for k in by if k[0] == route and k[1] == sid and k[2] == "c")
        print("   c dav1dBytes", dict(cb))
print("keys in a failed row:", sorted(next(r["run"] for r in rows if r["run"]["route"] == "failed").keys()))
