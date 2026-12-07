#!/usr/bin/env python3
"""range_cost.mjs's rows as docs/video-containers/evidence/element-colour-match.md §6.2's tables.

usage: range_cost_summary.py ROWS
"""
import glob
import json
import statistics
import sys

PATHS = ["decode", "copy", "upload", "paint", "draw"]
UNITS = ["y8-full", "y8-full-again", "y8-limited", "y10-limited"]

for path in sorted(p for p in glob.glob(f"{sys.argv[1]}/*.jsonl") if not p.endswith("-decoders.jsonl")):  # those are load_decoders.py's, not rows
    rows = [json.loads(line) for line in open(path)]
    cost = [r for r in rows if r["kind"] == "cost"]
    if not cost:
        continue
    print(f"## {cost[0]['browser']} {cost[0]['version']}, {len({r['round'] for r in cost})} rounds, ms a frame: median of the "
          "rounds' means (min-max of the rounds)")
    errors = [r for r in cost if "error" in r]
    if errors:
        print("errors:", {r["unit"]: r["error"] for r in errors})
    print("| unit | format | bytes a frame | " + " | ".join(PATHS) + " |")
    print("| --- " * (3 + len(PATHS)) + "|")
    per = {}
    for unit in UNITS:
        mine = [r for r in cost if r["unit"] == unit and "rows" in r]
        if not mine:
            continue
        by_round = {p: [statistics.mean(x[p] for x in r["rows"]) for r in mine] for p in PATHS}
        per[unit] = {p: statistics.median(v) for p, v in by_round.items()}
        cells = [f"{statistics.median(v):.3f} ({min(v):.3f}-{max(v):.3f})" for v in by_round.values()]
        first = mine[0]["rows"][0]
        print(f"| {unit} | {first['format']} | {first['allocation']} | " + " | ".join(cells) + " |")
    paired = {}
    for unit in UNITS[1:]:
        pairs = [(a, b) for a in cost for b in cost if a["unit"] == "y8-full" and b["unit"] == unit and a["round"] == b["round"]
                 and "rows" in a and "rows" in b]
        if pairs:
            paired[unit] = {p: sum(statistics.mean(x[p] for x in b["rows"]) > statistics.mean(x[p] for x in a["rows"])
                                   for a, b in pairs) for p in PATHS}
            paired[unit]["of"] = len(pairs)
    print("\nrounds in which the unit took longer than y8-full: " + "; ".join(
        f"{u}: " + ", ".join(f"{p} {v[p]}/{v['of']}" for p in PATHS) for u, v in paired.items()))
    means = {(r["unit"], r["round"]): {p: statistics.mean(x[p] for x in r["rows"]) for p in PATHS} for r in cost if "rows" in r}
    rounds = sorted({k[1] for k in means})
    print("\npaired by round against y8-full, ms a frame; 'shown' = outside the A/A's paired range in every round:")
    for p in PATHS:
        aa = [means[("y8-full-again", r)][p] - means[("y8-full", r)][p] for r in rounds]
        for unit in UNITS[1:]:
            d = [means[(unit, r)][p] - means[("y8-full", r)][p] for r in rounds]
            out = sum(x > max(aa) for x in d), sum(x < min(aa) for x in d)
            verdict = "shown" if len(rounds) in out and unit != "y8-full-again" else "not shown"
            print(f"- {p} {unit}: " + " ".join(f"{x:+.3f}" for x in d) + f"; outside {out[0]} above, {out[1]} below; {verdict}")
    base = per.get("y8-full")
    if base:
        print("\nagainst y8-full, median of the rounds (A/A first): " + "; ".join(
            f"{u}: " + ", ".join(f"{p} {per[u][p] - base[p]:+.3f}" for p in PATHS) for u in UNITS[1:] if u in per))
    ramp = [r for r in rows if r["kind"] == "ramp"]
    print("\n| ramp form | path | round | format | distinct levels | levels off (level -> shown) |")
    print("| --- | --- | --- | --- | --- | --- |")
    for r in sorted(ramp, key=lambda r: (r["form"], r["path"], r["round"])):
        if "error" in r:
            print(f"| {r['form']} | {r['path']} | {r['round']} | | | error: {r['error']} |")
            continue
        off = r["off"]
        shown = ", ".join(f"{a}->{b}" for a, b in off[:6]) + (f", ... ({len(off)})" if len(off) > 6 else "")
        print(f"| {r['form']} | {r['path']} | {r['round']} | {r.get('format', '')} | {r['distinct']} | {shown or 'none'} |")
    print()
