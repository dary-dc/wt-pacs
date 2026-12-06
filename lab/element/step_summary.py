#!/usr/bin/env python3
"""Summarises step.mjs's rows by the verdict of docs/video-containers/evidence/element-step.md §1."""
import gzip
import json
import statistics
import sys
from collections import defaultdict

RATE, FRAMES = 32, 64
PERIOD = 1000 / RATE
SECOND_PERIOD_MS = 22


def p90(v):
    return sorted(v)[int(0.9 * (len(v) - 1))]


def loops(frames):
    """Splits a loop cell's callbacks where the frame read from the pixels goes back (Firefox's mediaTime runs on)."""
    out, cur = [], []
    for f in frames:
        if cur and f["read"] < cur[-1]["read"]:
            out.append(cur)
            cur = []
        cur.append(f)
    return out + [cur]


def summary(path):
    rows = [json.loads(line) for line in gzip.open(path, "rt")]
    browser = f'{rows[0]["browser"]} {rows[0]["version"]}'
    print(f"## {browser}: {len(rows)} opens")
    exact = defaultdict(lambda: [0, 0, 0])
    cost = defaultdict(list)
    per_open = defaultdict(list)
    for r in rows:
        for m in r["moves"]:
            e = exact[(r["g"], m["rule"])]
            e[0] += 1
            e[1] += m["read"] is None
            e[2] += m["read"] is not None and m["read"] != m["asked"]
            if m["kind"] in ("forward", "back", "random"):
                cost[(r["g"], m["kind"], "cb")].append(m["callbackMs"])
                cost[(r["g"], m["kind"], "seeked")].append(m["seekedMs"])
        for kind in ("forward", "back", "random"):
            per_open[(r["g"], kind)].append(statistics.median(m["callbackMs"] for m in r["moves"] if m["kind"] == kind))
    print("| G | rule | moves | unread | wrong |\n| --- | --- | --- | --- | --- |")
    for (g, rule), (n, unread, wrong) in sorted(exact.items()):
        print(f"| {g} | {rule} | {n} | {unread} | {wrong} |")
    print("\n| G | move | n | to `seeked`, median / p90 ms | to the callback, median / p90 ms | opens' medians, max − min ms "
          f"| callbacks over {SECOND_PERIOD_MS} ms |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    spread = {k: max(v) - min(v) for k, v in per_open.items()}
    for g in (1, 8, 16):
        for kind in ("forward", "back", "random"):
            s, c = cost[(g, kind, "seeked")], cost[(g, kind, "cb")]
            late = sum(x > SECOND_PERIOD_MS for x in c) / len(c)
            print(f"| {g} | {kind} | {len(c)} | {statistics.median(s):.1f} / {p90(s):.1f} | "
                  f"{statistics.median(c):.1f} / {p90(c):.1f} | {spread[(g, kind)]:.1f} | {100 * late:.1f} % |")
    print("\n§1's cost rule, unrounded: the callback medians' difference from G 1 against the larger of the two spreads.\n")
    print("| G | move | median − G 1's, ms | larger spread, ms | outcome |\n| --- | --- | --- | --- | --- |")
    for g in (8, 16):
        for kind in ("forward", "back", "random"):
            diff = statistics.median(cost[(g, kind, "cb")]) - statistics.median(cost[(1, kind, "cb")])
            bound = max(spread[(g, kind)], spread[(1, kind)])
            print(f"| {g} | {kind} | {diff:+.2f} | {bound:.2f} | {'differs' if abs(diff) > bound else 'same'} |")
    print("\n| G | loops | frames unseen a loop, median (max) | wrap: frame before → after | gap in periods, wrap (median, max) "
          "| gap in periods, inside a loop (median, max) | missed callbacks (largest `presentedFrames` step) "
          "| pixels ≠ mediaTime's frame | dropped / total |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for g in (1, 8, 16):
        unseen, wraps, inside, pairs, mismatch, seen, dq, steps = [], [], [], defaultdict(int), 0, 0, [], []
        for r in (r for r in rows if r["g"] == g):
            frames = r["loop"]["frames"]
            steps += [b["presentedFrames"] - a["presentedFrames"] for a, b in zip(frames, frames[1:])]
            parts = loops(frames)
            for i, part in enumerate(parts):
                if 0 < i < len(parts) - 1:
                    unseen.append(FRAMES - len({f["read"] for f in part}))
                if i:
                    a, b = parts[i - 1][-1], part[0]
                    pairs[(a["read"], b["read"])] += 1
                    wraps.append((b["expectedDisplayTime"] - a["expectedDisplayTime"]) / PERIOD)
                inside += [(b["expectedDisplayTime"] - a["expectedDisplayTime"]) / PERIOD for a, b in zip(part, part[1:])]
                for f in part:
                    seen += 1
                    mismatch += f["read"] != round(f["mediaTime"] * RATE) % FRAMES
            dq.append(f'{r["loop"]["dropped"]}/{r["loop"]["total"]}')
        top = ", ".join(f"{a}→{b} ×{n}" for (a, b), n in sorted(pairs.items(), key=lambda x: -x[1]))
        print(f"| {g} | {len(unseen)} whole | {statistics.median(unseen)} ({max(unseen)}) | {top} | "
              f"{statistics.median(wraps):.2f}, {max(wraps):.2f} | {statistics.median(inside):.2f}, {max(inside):.2f} | "
              f"{sum(d - 1 for d in steps)} ({max(steps)}) | "
              f"{mismatch}/{seen} | {', '.join(sorted(set(dq)))} |")
    print()

for p in sys.argv[1:]:
    summary(p)
