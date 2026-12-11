#!/usr/bin/env python3
"""BBR-CUBIC-RANDOM step 1: the classifier's errors on LOSS, DEEP18 and JIT20 at RFC 9406's q*, by the rule in
docs/transport/bbr-cost.md §BBR-CUBIC-RANDOM. Rows from lab/loss-class/run.py; its attribution and unit, unchanged.

    python3 lab/bbr-cubic-random/classifier.py rows/classifier-1211.jsonl.gz [--mutate truth]
"""
import gzip
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../loss-class"))
from run import attribute, mutate, shares, tally_agrees  # noqa: E402

MIN_N, BAR = 10, 0.05


def read(rows):
    lines, misses, judged = [], [], 0
    for reading, keep in (("strict", lambda r: not r["void"]), ("all visits", lambda r: True)):
        kept = [r for r in rows if keep(r)]
        lines.append("== %s: %d of %d visits; drop log disagrees with the relay's tally in %d"
                     % (reading, len(kept), len(rows), sum(not tally_agrees(r) for r in kept)))
        lines.append("%-7s %-15s %6s %9s %6s %6s %9s %9s %s" % ("cell", "cc", "visits", "Mbit p50", "cong", "radio",
                                                              "C->R", "R->C", "bar"))
        for cell, cc in sorted({(r["cell"], r["cc"]) for r in kept}):
            rs = [r for r in kept if (r["cell"], r["cc"]) == (cell, cc)]
            ev = []
            for r in rs:
                e, _ = attribute([x for x in r["losses"] if not x["persistent"]], r["drops"])
                ev += [x for x in e if x["opens"]]
            cr, ncr, rc, nrc = shares(ev, "rfc9406")
            mbps = [r["mbps"] for r in rs if r["mbps"]]
            bar = "-" if ncr < MIN_N else ("ok" if cr / ncr <= BAR else "MISS")
            if reading == "strict" and bar != "-":
                judged += 1
                misses += [(cell, cc)] if bar == "MISS" else []
            lines.append("%-7s %-15s %6d %9s %6d %6d %9s %9s %s" % (
                cell, cc, len(rs), "%.1f" % statistics.median(mbps) if mbps else "-", ncr, nrc,
                "%d/%d %.0f%%" % (cr, ncr, 100 * cr / ncr) if ncr else "-",
                "%d/%d %.0f%%" % (rc, nrc, 100 * rc / nrc) if nrc else "-", bar))
    lines.append("bar (C->R <= 5 %% where >= %d congestive events, strict): %d judged, misses %s"
                 % (MIN_N, judged, misses or "none"))
    return "\n".join(lines)


if __name__ == "__main__":
    rows = [json.loads(l) for l in (gzip.open if sys.argv[1].endswith(".gz") else open)(sys.argv[1], "rt") if l.strip()]
    print(read(mutate(rows, "truth") if "--mutate" in sys.argv else rows))
