"""The rows of lab/idle-decoders/run.sh against docs/client/evidence/idle-decoders.md §Predictions.

    python3 lab/idle-decoders/summary.py rows.jsonl
"""
import json
import statistics
import sys
from collections import defaultdict

rows = [json.loads(line) for line in open(sys.argv[1])]
missed = [r["label"] for r in rows if not (r["firstPicture"] and r["filled"] and r["jumpMs"] is not None)]
kept = [r for r in rows if r["label"] not in missed]
cells = defaultdict(dict)
for r in kept:
    name, arm, rnd = r["label"].split("/")
    cells[name, arm][rnd] = r


def spread(xs):
    return f"{statistics.median(xs):.1f} ({min(xs):.1f}–{max(xs):.1f})"


print("misses:", ", ".join(missed) or "none")
for name in sorted({n for n, _ in cells}):
    for arm in ("today", "idle"):
        c = cells[name, arm].values()
        if not c:
            continue
        mb = lambda k: [r[k]["wasmBytes"] / 1e6 for r in c]
        alive = lambda k: sorted({r[k]["alive"] for r in c})
        print(f"{name} {arm} n={len(c)}: after idle {alive('afterIdle')} decoders, {spread(mb('afterIdle'))} MB;"
              f" jump {spread([r['jumpMs'] for r in c])} ms; after the jump {alive('afterJump')} decoders, {spread(mb('afterJump'))} MB")
    today, idle = cells[name, "today"], cells[name, "idle"]
    paired = sorted(set(today) & set(idle))
    if not paired:
        continue
    diffs = [idle[k]["jumpMs"] - today[k]["jumpMs"] for k in paired]
    waits = [today[k]["jumpMs"] for k in today]
    slower = sum(d > 0 for d in diffs)
    half = (max(waits) - min(waits)) / 2
    beyond = slower >= len(paired) - 1 and statistics.median(diffs) > half
    print(f"{name} idle − today by round: {', '.join(f'{d:+.0f}' for d in diffs)} ms; median {statistics.median(diffs):+.1f};"
          f" slower in {slower} of {len(paired)}; half today's range {half:.1f}; beyond noise: {'yes' if beyond else 'no'}")
