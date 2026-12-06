#!/usr/bin/env python3
"""The cold-read rows summed per round and over rounds: each arm's first read, the pairs and their A/A, the later reads,
the reads at once. docs/client/evidence/cache-options.md §7

    summary.py ROWS.jsonl     run.mjs's rows, or the kit's rows-DATE.jsonl from a phone
"""
import json
import statistics as st
import sys

def adopt(o):
    """A run.mjs round as written, or a phone's read phase from the kit's rows (lab/devices/coldread.js)."""
    if o.get("run") != "coldread":
        return o
    rows = o["read"]["rows"]
    return {"rows": rows, "together": o["together"], "bytes": rows[0]["first"]["bytes"], "frames": len(rows),
            "version": o["userAgent"], "host": {"cpus": "?", "memGiB": "?"}}


lines = (json.loads(line) for line in open(sys.argv[1]))
rounds = [adopt(o) for o in lines if o.get("run") != "coldread" or o.get("phase") == "read"]
mb = rounds[0]["bytes"] / 1e6
med = st.median


def spread(xs):
    xs = sorted(xs)
    return f"{med(xs):.1f} ({xs[0]:.1f}-{xs[-1]:.1f})"


def per_round(pick):
    return [med([pick(r) for r in rd["rows"] if pick(r) is not None]) for rd in rounds]


first = lambda arm: (lambda r: r["first"]["ms"] if r.get("arm") == arm else None)
arms = sorted({r.get("arm") for rd in rounds for r in rd["rows"]} - {None})
print(f"{len(rounds)} rounds, {rounds[0]['frames']} frames of {rounds[0]['bytes']} B, Chromium {rounds[0]['version']}; host {rounds[0]['host']['cpus']} cpus, {rounds[0]['host']['memGiB']} GiB")
whole = sum(r["first"]["bytes"] == rounds[0]["bytes"] and r["a"]["bytes"] == rounds[0]["bytes"] and r["b"]["bytes"] == rounds[0]["bytes"] for rd in rounds for r in rd["rows"])
print(f"reads whole and checked: {whole} of {sum(len(rd['rows']) for rd in rounds)}")
if arms:
    for arm in arms:
        rows = [r for rd in rounds for r in rd["rows"] if r["arm"] == arm]
        res = sorted({(r["resident_after"]) for r in rows})
        print(f"{arm}: first read, median of rounds' medians {spread(per_round(first(arm)))} ms; pages resident before the read {res[0]}-{res[-1]} of {rows[0]['pages']}")
    for x, y in (("D1", "D2"), ("P1", "P2")):
        d = [a - b for a, b in zip(per_round(first(x)), per_round(first(y)))]
        print(f"A/A {x}-{y}: {spread(d)} ms a round")
    d = [(a + b) / 2 - (c + e) / 2 for a, b, c, e in zip(per_round(first("D1")), per_round(first("D2")), per_round(first("P1")), per_round(first("P2")))]
    print(f"D - P (each the mean of its two twins): {spread(d)} ms a round, {sum(x > 0 for x in d)}/{len(d)} rounds positive")
    dmed = med([(a + b) / 2 for a, b in zip(per_round(first("D1")), per_round(first("D2")))])
    print(f"D's first read: {mb / dmed * 1000:.0f} MB/s with the check, median of rounds")
else:
    print(f"first read: {spread(per_round(lambda r: r['first']['ms']))} ms")
a, b = per_round(lambda r: r["a"]["ms"]), per_round(lambda r: r["b"]["ms"])
print(f"later read a {spread(a)}, b {spread(b)}; A/A a-b {spread([x - y for x, y in zip(a, b)])} ms a round")
p = per_round(lambda r: r["first"]["ms"] if r.get("arm", "P")[0] == "P" else None)
print(f"P first - later (a, b mean): {spread([x - (y + z) / 2 for x, y, z in zip(p, a, b)])} ms a round")
for n in sorted(rounds[0]["together"], key=int):
    rates = [med([t["bytes"] / t["ms"] / 1e3 for t in rd["together"][n]]) for rd in rounds]
    print(f"{n} at once: {spread(rates)} MB/s aggregate")
