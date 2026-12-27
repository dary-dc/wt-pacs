#!/usr/bin/env python3
"""The BDP cap's long cells read against the protocol's predictions: docs/transport/evidence/cubic-queue-cap.md.

    python3 lab/cubic-queue-cap/long_summary.py rows-long.jsonl
"""
import json
import re
import statistics
import sys
from collections import defaultdict

C, QS = "cubic-restart", ("cubic-bdp2", "cubic-bdp3")
LINK_MBIT = 30.0
STEP_S = 10.0
DRAIN = re.compile(r"at_ms=(\d+) cause=(\w+) least_ms=([\d.]+) rate_mbit_s=([\d.]+) read_least_ms=([\d.]+) verdict=\"([\w-]+)\"")


def drains(row):
    return [dict(zip(("at_ms", "cause", "least", "rate", "read", "verdict"), m.groups()))
            for m in map(DRAIN.search, row["drain"]) if m]


def let_gos(row):
    return [int(d["at_ms"]) / 1000 for d in drains(row) if d["verdict"] == "let-go"]


def mean_after(windows, skip_s=2.0):
    kept = [m for end, m in windows if end - 0.25 >= skip_s - 1e-3]
    return sum(kept) / len(kept) if kept else 0.0


def share(row):
    ours, theirs = row["mean_mbit_after_2s"], mean_after(row["neighbour_windows_mbit"])
    return 100 * ours / (ours + theirs) if ours + theirs else 0.0


def recovered_s(row):
    """Seconds from the step to the start of the first 250 ms window at >= 90 % of the link."""
    for end, m in row["windows_mbit"]:
        if end - 0.25 >= STEP_S - 1e-3 and m >= 0.9 * LINK_MBIT:
            return round(end - 0.25 - STEP_S, 2)
    return None


def ratios(by, cell, arm, value):
    out = []
    for rnd, arms in sorted(by[cell].items()):
        if C in arms and arm in arms and value(arms[C]):
            out.append(value(arms[arm]) / value(arms[C]))
    return out


def fmt(xs):
    if not xs:
        return "none"
    return "median %.3f range %.3f-%.3f (n %d)" % (statistics.median(xs), min(xs), max(xs), len(xs))


def within_rate(xs):
    return bool(xs) and statistics.median(xs) >= 0.95 and min(xs) <= 1.0 <= max(xs)


def main(path):
    by = defaultdict(lambda: defaultdict(dict))
    voids = []
    for line in open(path):
        r = json.loads(line)
        if r["void"] or None in r["harness_mbit"]:
            voids.append((r["round"], r["cell"], r["arm"]))
            continue
        by[r["cell"]][r["round"]][r["arm"]] = r
    print("kept out (VOID or no fill):", voids or "none")
    for cell in sorted(by):
        print("\n" + cell)
        for arm in (C, *QS):
            rows = [a[arm] for a in by[cell].values() if arm in a]
            if not rows:
                continue
            means = [r["mean_mbit_after_2s"] for r in rows]
            p50 = [r["sojourn_p50_ms"] for r in rows if r["sojourn_p50_ms"] is not None]
            p99 = [r["sojourn_p99_ms"] for r in rows if r["sojourn_p99_ms"] is not None]
            line = "  %-13s n %d mean %.2f Mbit/s (%.2f-%.2f) sojourn p50 %.1f p99 %.1f ms" % (
                arm, len(rows), statistics.median(means), min(means), max(means),
                statistics.median(p50), statistics.median(p99))
            if "neighbour_windows_mbit" in rows[0]:
                line += " share %s" % ", ".join("%.1f" % share(r) for r in rows)
            if arm != C:
                gone = [let_gos(r) for r in rows]
                line += " let-gos %d/%d runs at %s s" % (sum(1 for g in gone if g), len(rows), [g[0] if g else None for g in gone])
                line += " drain rounds %s" % [len(drains(r)) for r in rows]
            if cell == "STEP-RTT":
                line += " recovered %s s" % [recovered_s(r) for r in rows]
            print(line)
        for arm in QS:
            xs = ratios(by, cell, arm, lambda r: r["mean_mbit_after_2s"])
            print("  %s / C rate %s within the noise: %s" % (arm, fmt(xs), within_rate(xs)))
            if "neighbour_windows_mbit" in next(iter(by[cell].values()))[C]:
                d = [a[arm] and share(a[arm]) - share(a[C]) for a in by[cell].values() if C in a and arm in a]
                print("  %s share - C share, points: %s" % (arm, [round(x, 1) for x in d]))


if __name__ == "__main__":
    main(sys.argv[1])
