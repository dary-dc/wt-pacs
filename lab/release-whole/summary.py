#!/usr/bin/env python3
"""The protocol's verdict from lab/release-whole/run.mjs's rows: per cell and read, each arm's median, and each pair's
median difference and its count of worse rounds. docs/queue/RELEASE-NEXT-WHOLE/protocol.md §Verdict rule.

usage: summary.py ROWS.jsonl [--rounds FIRST LAST] [--arms A,B,...] [--pairs A-B,...]
"""
import json
import statistics
import sys

# (cell, read, which way is worse, the read's floor for a loss)
READS = [("open", "firstMs", 1, 50), ("open", "fill", 1, 50), ("jump", "firstMs", 1, 50), ("jump", "jumpMs", 1, 50), ("jump", "fill", 1, 50),
         ("scroll", "firstMs", 1, 50), ("scroll", "onTime", -1, 1), ("scroll", "stopMs", 1, 50), ("pause", "firstMs", 1, 50),
         ("pause", "askMs", 1, 50), ("restart", "firstMs", 1, 50), ("restart", "afterRestartMs", 1, 50), ("restart", "dials", 1, 1), ("refused", "afterCloseMs", 1, 50), ("refused", "dials", 1, 1)]
CELLS = ["open", "jump", "scroll", "pause", "restart", "refused"]
ARMS = ["v0", "g13", "next"]
PAIRS = [("g13", "v0"), ("next", "v0"), ("next", "g13")]


def value(row, read):
    if read == "fill":
        return row.get("end", {}).get("fill")
    return row.get(read)


def option(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def main():
    arms = option("--arms", ",".join(ARMS)).split(",")
    pairs = [tuple(p.split("-")) for p in option("--pairs", ",".join(f"{a}-{b}" for a, b in PAIRS)).split(",")]
    rows = [json.loads(line) for line in open(sys.argv[1])]
    if "--rounds" in sys.argv:
        lo, hi = map(int, sys.argv[sys.argv.index("--rounds") + 1:][:2])
        rows = [r for r in rows if lo <= r["round"] < hi]
    counted = [r for r in rows if not r.get("void")]
    print(f"{len(rows)} visits, {len(rows) - len(counted)} void; relay p99 late max {max(r.get('lateP99') or 0 for r in rows):.2f} ms")
    by = {(r["arm"], r["cell"], r["round"]): r for r in counted}
    rounds = sorted({r["round"] for r in counted})
    print("\n| cell | read | " + " | ".join(arms) + " | " + " | ".join(f"{a}−{b} (worse)" for a, b in pairs) + " |")
    print("|---|---|" + "---|" * (len(arms) + len(pairs)))
    for cell, read, sign, floor in READS:
        def series(arm):
            return [value(by[(arm, cell, k)], read) if (arm, cell, k) in by else None for k in rounds]
        med = {}
        for arm in arms:
            v = [x for x in series(arm) if x is not None]
            med[arm] = f"{statistics.median(v):.0f}" if v else "—"
            nones = sum(x is None for x in series(arm))
            if nones:
                med[arm] += f" ({nones} none)"
        cells = []
        for a, b in pairs:
            d = [(x - y) for x, y in zip(series(a), series(b)) if x is not None and y is not None]
            worse = sum(sign * x > 0 for x in d)
            loss = d and sign * statistics.median(d) > floor and worse >= 4
            cells.append(f"{statistics.median(d):+.0f} ({worse}/{len(d)}){' **loss**' if loss else ''}" if d else "—")
        print(f"| {cell} | {read} | " + " | ".join(med[a] for a in arms) + " | " + " | ".join(cells) + " |")
    print("\n| cell | arm | not exact | errors shown | bytes delivered ÷ needed (median) | bytes sent ÷ needed (median) | dials (median) | packets overflowed (median) |\n|---|---|---|---|---|---|---|---|")
    for cell in CELLS:
        for arm in arms:
            rs = [r for r in counted if r["cell"] == cell and r["arm"] == arm]
            if not rs:
                continue
            inexact = sum((r.get("end", {}).get("inexact") or 0) for r in rs)
            errs = sorted({e for r in rs for e in r.get("end", {}).get("errors", []) + ([r["error"]] if r.get("error") else [])})
            # A row before `s2cBytes` holds delivered bytes under `sentPerNeeded`: docs/queue/RELAY-BYTES-BALANCE/page.md.
            dpn = [r.get("deliveredPerNeeded", r.get("sentPerNeeded")) for r in rs if r.get("deliveredPerNeeded", r.get("sentPerNeeded"))]
            spn = [r["sentPerNeeded"] for r in rs if "s2cBytes" in r and r.get("sentPerNeeded")]
            print(f"| {cell} | {arm} | {inexact} | {'; '.join(e[:80] for e in errs) or '—'} | "
                  f"{statistics.median(dpn):.2f} | {f'{statistics.median(spn):.2f}' if spn else '—'} | {statistics.median(r.get('dials', 0) for r in rs):.0f} | "
                  f"{statistics.median((r.get('s2c') or [0, 0, 0])[2] for r in rs):.0f} |")


if __name__ == "__main__":
    main()
