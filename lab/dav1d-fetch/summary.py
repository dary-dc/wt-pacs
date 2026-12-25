#!/usr/bin/env python3
"""The rules of docs/client/evidence/dav1d-fetched-on-need.md §2026-12-22, read off run.sh's rows.

    python3 lab/dav1d-fetch/summary.py ROWS.jsonl
"""
import json, statistics, sys
from collections import defaultdict

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
by = {(r["round"], r["run"].get("route"), r["run"].get("id"), r["arm"]): r["run"] for r in rows}
misses = [(r["round"], r["arm"], r["run"].get("route"), r["run"].get("id"), r["run"].get("error")) for r in rows
          if r["run"].get("error") or not r["run"].get("firstPictureMs")]
print(f"{len(rows)} loads, {len(misses)} missed: {misses}")
series = sorted({k[2] for k in by})
rounds = sorted({k[0] for k in by})


def p90(xs):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(0.9 * len(xs)))] if xs else None


def first(rnd, route, s, arm):
    r = by.get((rnd, route, s, arm))
    return r.get("firstPictureMs") if r else None


for route, floor in (("accepted", 10), ("refused", 50)):
    aa = [abs(first(k, route, s, "aa") - first(k, route, s, "a")) for k in rounds for s in series
          if first(k, route, s, "aa") and first(k, route, s, "a")]
    t = max(floor, p90(aa) or 0)
    print(f"\n{route}: A/A spread p90 |aa - a| = {p90(aa)} ms over {len(aa)} pairs; T = {t} ms")
    for s in series:
        d = [first(k, route, s, "c") - first(k, route, s, "a") for k in rounds if first(k, route, s, "c") and first(k, route, s, "a")]
        d0 = [first(k, route, s, "aa") - first(k, route, s, "a") for k in rounds if first(k, route, s, "aa") and first(k, route, s, "a")]
        med = {arm: statistics.median([v for k in rounds if (v := first(k, route, s, arm))]) for arm in ("a", "aa", "c")}
        asks = {arm: sorted({len(by[(k, route, s, arm)].get("dav1dRequests", [])) for k in rounds if (k, route, s, arm) in by}) for arm in ("a", "aa", "c")}
        byts = {arm: sorted({by[(k, route, s, arm)].get("dav1dBytes") for k in rounds if (k, route, s, arm) in by}) for arm in ("a", "aa", "c")}
        routes = sorted({by[(k, route, s, arm)].get("firstRoute") for k in rounds for arm in ("a", "aa", "c") if (k, route, s, arm) in by})
        print(f"  {s}: first picture median a {med['a']}, aa {med['aa']}, c {med['c']} ms; "
              f"c - a median {statistics.median(d):+} ms ({len(d)} pairs, {sum(x > t for x in d)} over T), "
              f"aa - a median {statistics.median(d0):+} ms; dav1d asks a load {asks}; bytes {byts}; first routes {routes}")
        print(f"    rule {'1' if route == 'accepted' else '2'}: {'holds' if statistics.median(d) <= t and (route != 'accepted' or asks['c'] == [0]) else 'FAILS'}")

print("\nfailed:")
for s in series:
    def unshown(k, arm):
        r = by.get((k, "failed", s, arm))
        return set(r["unshown"]) if r and "unshown" in r else None
    sym = lambda x, y: len(x ^ y)
    ca = [sym(unshown(k, "c"), unshown(k, "a")) for k in rounds if unshown(k, "c") is not None and unshown(k, "a") is not None]
    aa = [sym(unshown(k, "aa"), unshown(k, "a")) for k in rounds if unshown(k, "aa") is not None and unshown(k, "a") is not None]
    sets = {arm: [sorted(unshown(k, arm)) if unshown(k, arm) is not None else None for k in rounds] for arm in ("a", "aa", "c")}
    print(f"  {s}: |F(c)^F(a)| median {statistics.median(ca)} {ca}; |F(aa)^F(a)| median {statistics.median(aa)} {aa}")
    for arm, v in sets.items():
        print(f"    {arm}: {v}")
    print(f"    rule 3: {'holds' if statistics.median(ca) <= statistics.median(aa) + 1 else 'FAILS'}")
