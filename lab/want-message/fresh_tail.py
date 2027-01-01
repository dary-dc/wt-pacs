#!/usr/bin/env python3
"""The tail on fresh seeds: per loss, L's and S's stops a frame late and lists held, one-sided Fisher exact.
docs/transport/evidence/list-a-stream-each.md §The tail on fresh seeds.

    python3 lab/want-message/fresh_tail.py lab/want-message/rows/stream-each-fresh.jsonl
"""
import json, sys
from math import comb

from stream_each import LATE_MS, ONE_WAY_MS, last_list_up, loss_of

FRAME_LATE_MS = 502


def fisher_greater(a, n, b, m):
    """P(L's count >= a) given the margins: L a of n, S b of m."""
    k = a + b
    return sum(comb(n, x) * comb(m, k - x) for x in range(a, min(n, k) + 1)) / comb(n + m, k)


def tally(rows):
    late = sum(1 for r in rows if r["steps"][-1] > FRAME_LATE_MS)
    held = sum(1 for r in rows if (u := last_list_up(r)) is not None and u > ONE_WAY_MS["c725"] + LATE_MS)
    return late, held, len(rows)


def main(paths):
    rows = [r for r in (json.loads(l) for p in paths for l in open(p)) if (r["cell"], r["link"]) == ("FLICK", "c725")]
    failed = [r for r in rows if r.get("error") or not r.get("steps") or r.get("stepError")]
    rows = [r for r in rows if r not in failed]
    print("failed visits:", len(failed))
    for loss in sorted({loss_of(r) for r in rows}) + ["all"]:
        pick = [r for r in rows if loss in ("all", loss_of(r))]
        (la, lh, ln), (sa, sh, sn) = (tally([r for r in pick if r["arm"] == arm]) for arm in ("D", "DS"))
        print("loss %s: frame late L %d/%d S %d/%d p %.3f | held L %d/%d S %d/%d p %.3f" % (
            loss, la, ln, sa, sn, fisher_greater(la, ln, sa, sn), lh, ln, sh, sn, fisher_greater(lh, ln, sh, sn)))


if __name__ == "__main__":
    main(sys.argv[1:])
