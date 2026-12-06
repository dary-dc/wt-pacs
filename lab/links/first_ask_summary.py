#!/usr/bin/env python3
"""Summarises first_ask_cells.sh forms rows: per form and size, each arm's median first ask and its
median paired difference against its base of the same round (fresh arms against `fresh iw 12000`,
push arms against `push iw 12000`), with a bootstrap 95 % interval and wins. FIELD is the time read
(`ms`, the first ask; `session_ms`, the connect's start to the ask's last byte, in `phase` rows).

usage: first_ask_summary.py rows.jsonl [FIELD]
"""
import json
import random
import statistics
import sys


def interval(diffs, n=4000):
    rng = random.Random(1)
    meds = sorted(statistics.median(rng.choices(diffs, k=len(diffs))) for _ in range(n))
    return meds[int(0.025 * n)], meds[int(0.975 * n)]


def main():
    rows = [json.loads(line) for line in open(sys.argv[1])]
    field = sys.argv[2] if len(sys.argv) > 2 else "ms"
    cells = {}
    for r in rows:
        cells.setdefault((r["form"], r["kb"]), []).append(r)
    print("form       kB  arm             n void  median ms  paired ms [95 %]          %    wins  lost/sess")
    for (form, kb), rs in cells.items():
        arms = list(dict.fromkeys(r["arm"] for r in rs))
        by = {a: {r["round"]: r for r in rs if r["arm"] == a and r[field] is not None and not r["void"]} for a in arms}
        for a in arms:
            base = by.get("push iw 12000" if a.startswith("push") else "fresh iw 12000", {})
            got = by[a]
            ms = [r[field] for r in got.values()]
            voids = sum(r["void"] for r in rs if r["arm"] == a)
            lost = statistics.mean(r["lost"] for r in got.values() if r["lost"] is not None) if got else 0
            line = "%-10s %3d  %-14s %2d %4d  %9.1f" % (form, kb, a, len(ms), voids, statistics.median(ms) if ms else 0)
            diffs = [got[k][field] - base[k][field] for k in got if k in base]
            if base is not got and diffs and base:
                lo, hi = interval(diffs)
                line += "  %+8.1f [%+7.1f, %+7.1f] %+5.0f %%  %d/%d" % (
                    statistics.median(diffs), lo, hi, 100 * statistics.median(diffs) / statistics.median(base[k][field] for k in base),
                    sum(d < 0 for d in diffs), len(diffs))
            else:
                line += " " * 42
            print(line + "  %9.2f" % lost)


if __name__ == "__main__":
    main()
