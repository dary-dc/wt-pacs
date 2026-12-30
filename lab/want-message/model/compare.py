#!/usr/bin/env python3
"""The model's landing orders against the rows', each link, cell and arm: the rows' commonest order of the frames landed
after the gesture began, its share of the kept visits, the model's order, and the stop's wait in both.
docs/design/evidence/list-losses-traced.md §2

  node lab/want-message/model/run.mjs ARMS=T,L | python3 lab/want-message/model/compare.py lab/want-message/rows/fixed-tip-*.jsonl
"""
import json
import statistics
import sys
from collections import Counter, defaultdict

sys.path.insert(0, __file__.rsplit("/", 2)[0])
from under_cubic import measure  # noqa: E402

SHOWN = 8


def row_order(row):
    late = sorted((f for f in row["landed"] if f.get("lastByte") and f["lastByte"] >= row["gesturesAt"]), key=lambda f: f["lastByte"])
    return tuple(f["i"] for f in late[:SHOWN])


def agree(a, b):
    """How many of the first frames are in the same order: the length of the common head."""
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return n


def main():
    rows = [json.loads(line) for path in sys.argv[1:] for line in open(path)]
    seen = defaultdict(list)
    for r in rows:
        if not r.get("void") and r["cell"] != "SMALL":
            seen[(r["link"], r["cell"], r["arm"])].append(r)
    print(f"link cell arm | rows' commonest first {SHOWN} (share) | model's | same head | stop ms rows median / model")
    total = []
    for line in sys.stdin:
        m = json.loads(line)
        rs = seen.get((m["link"], m["cell"], m["arm"]))
        if not rs:
            continue
        orders = Counter(row_order(r) for r in rs)
        common, n = orders.most_common(1)[0]
        model = tuple(i for i, _ in m["landed"][:SHOWN])
        head = agree(common, model)
        total.append(head == SHOWN or head == len(common))
        stop = statistics.median(measure(r) for r in rs)
        print(f"{m['link']} {m['cell']} {m['arm']} | {' '.join(map(str, common))} ({n}/{len(rs)}) | {' '.join(map(str, model))} | {head}"
              f" | {stop:.0f} / {m['stop']:.0f}")
    print(f"orders the model gives whole: {sum(total)} of {len(total)}")


if __name__ == "__main__":
    main()
