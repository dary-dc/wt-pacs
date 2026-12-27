#!/usr/bin/env python3
"""The protocol's verdict from lab/release-whole/run.mjs's rows: per cell and read, each arm's median, and each pair's
median difference and its count of worse rounds. docs/queue/RELEASE-NEXT-WHOLE/protocol.md §Verdict rule.

usage: summary.py ROWS.jsonl [--rounds FIRST LAST]
"""
import json
import statistics
import sys

# (cell, read, which way is worse, the read's floor for a loss)
READS = [("open", "firstMs", 1, 50), ("open", "fill", 1, 50), ("jump", "jumpMs", 1, 50), ("jump", "fill", 1, 50),
         ("scroll", "onTime", -1, 1), ("scroll", "stopMs", 1, 50), ("pause", "askMs", 1, 50),
         ("restart", "afterRestartMs", 1, 50), ("restart", "dials", 1, 1), ("refused", "afterCloseMs", 1, 50), ("refused", "dials", 1, 1)]
CELLS = ["open", "jump", "scroll", "pause", "restart", "refused"]
PAIRS = [("g13", "v0"), ("next", "v0"), ("next", "g13")]


def value(row, read):
    if read == "fill":
        return row.get("end", {}).get("fill")
    return row.get(read)


def main():
    rows = [json.loads(line) for line in open(sys.argv[1])]
    if "--rounds" in sys.argv:
        lo, hi = map(int, sys.argv[sys.argv.index("--rounds") + 1:][:2])
        rows = [r for r in rows if lo <= r["round"] < hi]
    counted = [r for r in rows if not r.get("void")]
    print(f"{len(rows)} visits, {len(rows) - len(counted)} void; relay p99 late max {max(r.get('lateP99') or 0 for r in rows):.2f} ms")
    by = {(r["arm"], r["cell"], r["round"]): r for r in counted}
    rounds = sorted({r["round"] for r in counted})
    print("\n| cell | read | v0 | g13 | next | g13−v0 (worse) | next−v0 (worse) | next−g13 (worse) |\n|---|---|---|---|---|---|---|---|")
    for cell, read, sign, floor in READS:
        def series(arm):
            return [value(by[(arm, cell, k)], read) if (arm, cell, k) in by else None for k in rounds]
        med = {}
        for arm in ("v0", "g13", "next"):
            v = [x for x in series(arm) if x is not None]
            med[arm] = f"{statistics.median(v):.0f}" if v else "—"
            nones = sum(x is None for x in series(arm))
            if nones:
                med[arm] += f" ({nones} none)"
        cells = []
        for a, b in PAIRS:
            d = [(x - y) for x, y in zip(series(a), series(b)) if x is not None and y is not None]
            worse = sum(sign * x > 0 for x in d)
            loss = d and sign * statistics.median(d) > floor and worse >= 4
            cells.append(f"{statistics.median(d):+.0f} ({worse}/{len(d)}){' **loss**' if loss else ''}" if d else "—")
        print(f"| {cell} | {read} | {med['v0']} | {med['g13']} | {med['next']} | " + " | ".join(cells) + " |")
    print("\n| cell | arm | not exact | errors shown | bytes sent ÷ needed (median) | dials (median) |\n|---|---|---|---|---|---|")
    for cell in CELLS:
        for arm in ("v0", "g13", "next"):
            rs = [r for r in counted if r["cell"] == cell and r["arm"] == arm]
            if not rs:
                continue
            inexact = sum((r.get("end", {}).get("inexact") or 0) for r in rs)
            errs = sorted({e for r in rs for e in r.get("end", {}).get("errors", []) + ([r["error"]] if r.get("error") else [])})
            spn = [r["sentPerNeeded"] for r in rs if r.get("sentPerNeeded")]
            print(f"| {cell} | {arm} | {inexact} | {'; '.join(e[:80] for e in errs) or '—'} | "
                  f"{statistics.median(spn):.2f} | {statistics.median(r.get('dials', 0) for r in rs):.0f} |")


if __name__ == "__main__":
    main()
