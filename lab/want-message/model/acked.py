#!/usr/bin/env python3
"""Acknowledged against `again`: frames landed twice by arm, for each lag of the page's sight and of the browser's
acknowledgement (ms), and every cell where the acknowledged rule moves a stop or a count. docs/design/evidence/list-two-gains.md §5

  python3 lab/want-message/model/acked.py lab/want-message/model/acked.jsonl
"""
import json
import sys
from collections import defaultdict


def main():
    rows = [json.loads(line) for line in open(sys.argv[1])]
    by = {(r["seen"], r["ackDelay"], r["link"], r["cell"], r["arm"]): r for r in rows}
    twice, stuck = defaultdict(lambda: defaultdict(int)), defaultdict(list)
    for r in rows:
        k = (r["seen"], r["ackDelay"])
        twice[k][r["arm"]] += r["twice"]
        if r["stuck"] is not None:
            stuck[k].append((r["link"], r["cell"], r["arm"]))
    print("(seen ms, ack delay ms) frames landed twice, all cells and links, by arm | visits with a frame never come")
    for k in sorted(twice):
        print(k, dict(twice[k]), "| never come:", stuck[k] or "none")
    print("seen ackDelay link cell arm | stop: again -> acked | twice: again -> acked")
    for r in rows:
        if not r["arm"].endswith("+acked"):
            continue
        b = by[(r["seen"], r["ackDelay"], r["link"], r["cell"], r["arm"].removesuffix("+acked"))]
        if r["twice"] != b["twice"] or abs(r["stop"] - b["stop"]) > 1:
            print(r["seen"], r["ackDelay"], r["link"], r["cell"], r["arm"], "|", round(b["stop"]), "->", round(r["stop"]), "|", b["twice"], "->", r["twice"])


if __name__ == "__main__":
    main()
