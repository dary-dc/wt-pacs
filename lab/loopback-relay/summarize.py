#!/usr/bin/env python3
"""The verdict table of docs/native/evidence/relayed-page-cost.md from run.sh's rows.
usage: summarize.py ROWS.jsonl [MORE_ROWS.jsonl ...], the link logs beside the first"""
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path


def interval(values):
    """The median's distribution-free 95 % interval: the order statistics a binomial(n, 1/2) puts 2.5 % outside."""
    v, n = sorted(values), len(values)
    k = 0
    while sum(math.comb(n, i) for i in range(k + 1)) / 2**n <= 0.025:
        k += 1
    return (v[k - 1], v[n - k]) if k >= 1 else (v[0], v[-1])


def verdict(lo, hi, bound):
    return "loses" if lo > bound else "ties" if hi < bound else "undecided"


def main():
    rows = [dict(json.loads(line), run=n) for n, path in enumerate(sys.argv[1:]) for line in open(path)]
    logs = Path(sys.argv[1]).parent
    by = defaultdict(dict)
    for r in rows:
        by[(r["cell"], r["run"], r["round"])][(r["unit"], r["load"])] = r
    cells = sorted({r["cell"] for r in rows}, key=lambda c: [float(x) for x in c.split(":")])
    for cell in cells:
        fill, ask, first, bad = [], [], [], 0
        for (c, *_), arm in sorted(by.items()):
            if c != cell or len(arm) < 4:
                continue
            if any(r.get("error") for r in arm.values()) or any(
                arm[("wt", k)]["checksum"] != arm[("ws", k)]["checksum"] for k in ("fill", "asks")
            ):
                bad += 1
                continue
            fill.append(arm[("ws", "fill")]["fill_ms"] / arm[("wt", "fill")]["fill_ms"])
            ask.append(statistics.median(arm[("ws", "asks")]["ask_ms"]) - statistics.median(arm[("wt", "asks")]["ask_ms"]))
            first.append(arm[("ws", "fill")]["first_frame_ms"] - arm[("wt", "fill")]["first_frame_ms"])
        med = lambda unit, load, key: statistics.median(
            (statistics.median(r[key]) if isinstance(r[key], list) else r[key])
            for (c, *_), arm in by.items() if c == cell and (unit, load) in arm and not arm[(unit, load)].get("error")
            for r in [arm[(unit, load)]]
        )
        name = f"link-{cell.replace(':', '-')}"
        timing = [l for log in [logs / f"{name}.log", *sorted(logs.glob(f"{name}-*.log"))] if log.exists()
                  for l in log.read_text().splitlines() if l.startswith("self-timing")]
        void = any("VOID" in l for l in timing)
        f_lo, f_hi = interval(fill)
        a_lo, a_hi = interval(ask)
        p_lo, p_hi = interval(first)
        fv, av = verdict(f_lo, f_hi, 1.05), verdict(a_lo, a_hi, 10)
        overall = "void (host)" if void else "loses" if "loses" in (fv, av) else "ties" if fv == av == "ties" else "undecided"
        print(f"cell {cell} (kbit:one-way ms:loss %): {len(fill)} rounds, {bad} dropped; link {'; '.join(timing) or 'no tally'}")
        print(f"  fill ms, median: wt {med('wt', 'fill', 'fill_ms'):.0f}  ws {med('ws', 'fill', 'fill_ms'):.0f}"
              f"  ratio ws/wt {statistics.median(fill):.3f} [{f_lo:.3f}, {f_hi:.3f}]  {fv}")
        print(f"  ask ms, median of medians: wt {med('wt', 'asks', 'ask_ms'):.1f}  ws {med('ws', 'asks', 'ask_ms'):.1f}"
              f"  diff ws-wt {statistics.median(ask):+.1f} [{a_lo:+.1f}, {a_hi:+.1f}]  {av}")
        print(f"  first frame ms: wt {med('wt', 'fill', 'first_frame_ms'):.0f}  ws {med('ws', 'fill', 'first_frame_ms'):.0f}"
              f"  diff ws-wt {statistics.median(first):+.0f} [{p_lo:+.0f}, {p_hi:+.0f}]")
        print(f"  verdict: {overall}")


if __name__ == "__main__":
    main()
