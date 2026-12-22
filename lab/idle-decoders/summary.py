"""The rows of lab/idle-decoders/run.sh against docs/client/evidence/idle-decoders.md §Predictions and §Option 1.

    python3 lab/idle-decoders/summary.py rows.jsonl
"""
import json
import statistics
import sys
from collections import defaultdict

rows = [json.loads(line) for line in open(sys.argv[1])]
ASK = "askMs" in rows[0]
WAIT, BEFORE, AFTER = ("askMs", "beforeAsk", "afterAsk") if ASK else ("jumpMs", "afterIdle", "afterJump")
OTHER = "on-ask" if ASK else "idle"
missed = [r["label"] for r in rows if not (r["firstPicture"] and r["filled"] and r[WAIT] is not None)]
kept = [r for r in rows if r["label"] not in missed]
cells = defaultdict(dict)
for r in kept:
    name, arm, rnd = r["label"].split("/")
    cells[name, arm][rnd] = r


def spread(xs):
    return f"{statistics.median(xs):.1f} ({min(xs):.1f}–{max(xs):.1f})"


print("misses:", ", ".join(missed) or "none")
for name in sorted({n for n, _ in cells}):
    for arm in ("today", OTHER):
        c = cells[name, arm].values()
        if not c:
            continue
        mb = lambda k: [r[k]["wasmBytes"] / 1e6 for r in c]
        alive = lambda k: sorted({r[k]["alive"] for r in c})
        if ASK:
            print(f"{name} {arm} n={len(c)}: before the ask {alive(BEFORE)} exact decoders, {spread(mb(BEFORE))} MB;"
                  f" ask to exact frame {spread([r[WAIT] for r in c])} ms; after it {alive(AFTER)} exact decoders, {spread(mb(AFTER))} MB")
        else:
            print(f"{name} {arm} n={len(c)}: after idle {alive(BEFORE)} decoders, {spread(mb(BEFORE))} MB;"
                  f" jump {spread([r[WAIT] for r in c])} ms; after the jump {alive(AFTER)} decoders, {spread(mb(AFTER))} MB")
    today, other = cells[name, "today"], cells[name, OTHER]
    paired = sorted(set(today) & set(other))
    if not paired:
        continue
    diffs = [other[k][WAIT] - today[k][WAIT] for k in paired]
    waits = [today[k][WAIT] for k in today]
    slower = sum(d > 0 for d in diffs)
    half = (max(waits) - min(waits)) / 2
    beyond = slower >= len(paired) - 1 and statistics.median(diffs) > half
    print(f"{name} {OTHER} − today by round: {', '.join(f'{d:+.0f}' for d in diffs)} ms; median {statistics.median(diffs):+.1f};"
          f" slower in {slower} of {len(paired)}; half today's range {half:.1f}; beyond noise: {'yes' if beyond else 'no'}")
