#!/usr/bin/env python3
"""The verdict of docs/transport/evidence/fill-frame-asked-in-the-page.md §Protocol from its rows: each arm's median and
range, and the median of the pairs' fix - base differences with a 95 % bootstrap interval.
   summary.py rows.jsonl SERIES_BYTES"""
import json
import random
import re
import statistics
import sys

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
series = int(sys.argv[2])


def link_bytes(r):
    for line in r.get("link_tally", []):
        m = re.match(r"flow client udp \S+ \S+ packets \d+ bytes (\d+)", line)
        if m:
            return int(m.group(1))
    return None


def void(r):
    return r.get("error") or not r.get("whole") or any("VOID" in l for l in r.get("link_tally", []))


COUNTS = {
    "frames written twice": lambda r: r["frames_twice"],
    "link bytes / series": lambda r: link_bytes(r) / series,
    "server sent_bytes / series": lambda r: r["sent_bytes"] / series,
    "frame 16's wait, ms": lambda r: r["hold"]["at16"],
    "asks ranked up": lambda r: r["ranked_up"],
    "asks answered after delivery": lambda r: r["answered"],
}
pairs = {}
for r in rows:
    pairs.setdefault(r["pair"], {})[r["arm"]] = r
voided = [(p, a) for p, arms in pairs.items() for a, r in arms.items() if void(r)]
whole = {p: arms for p, arms in pairs.items() if len(arms) == 2 and not any(void(r) for r in arms.values())}
print(f"pairs {len(pairs)}, whole {len(whole)}, voided visits {voided or 'none'}")
rng = random.Random(20261228)
for name, f in COUNTS.items():
    base = [f(a["base"]) for a in whole.values()]
    fix = [f(a["fix"]) for a in whole.values()]
    diffs = [x - y for x, y in zip(fix, base)]
    boot = sorted(statistics.median(rng.choices(diffs, k=len(diffs))) for _ in range(10_000))
    fmt = lambda v: f"{v:.3f}" if isinstance(v, float) else str(v)
    print(f"{name}: base {fmt(statistics.median(base))} [{fmt(min(base))}..{fmt(max(base))}], "
          f"fix {fmt(statistics.median(fix))} [{fmt(min(fix))}..{fmt(max(fix))}]; "
          f"fix - base median {fmt(statistics.median(diffs))} [{fmt(boot[249])}, {fmt(boot[9749])}]")
