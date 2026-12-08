#!/usr/bin/env python3
"""Tables of docs/video-containers/evidence/element-step.md §3 from decodes.mjs's rows: python3 decodes_summary.py ROWS."""
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

LAST, PERIOD_US = 63, 31250
READ_AHEAD = {"chromium": 3, "firefox": 10}
KINDS = ("forward", "back", "jump", "again")


def key(k, g):
    return g * (k // g)


def predicted(k, g, ahead):
    return min(k + ahead, LAST) - key(k, g) + 1


def frames(traced):
    """The frames handed to the decoder; an end-of-stream decode carries no timestamp and is not a frame."""
    return [round(us / PERIOD_US) for us in traced if us is not None]


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def table(browser, opens):
    cells = defaultdict(list)
    for o in opens:
        for m in o["moves"]:
            if m["kind"] in KINDS:
                cells[(o["g"], m["kind"])].append(m)
    traced = browser == "chromium"
    print(f"\n{browser} {opens[0]['version']}: {len(opens)} opens, A = {READ_AHEAD[browser]} as predicted\n")
    head = "| G | move | n | counted, mean | predicted, mean | counted − predicted, median | within ±1 |"
    if traced:
        head += " up to the target = k − key + 1 | read ahead, median (min–max) | page counter, median |"
    else:
        head += " counted = k − key + 1 | parsed, mean |"
    print(head)
    print("|" + " --- |" * (head.count("|") - 1))
    whole = True
    for (g, kind), ms in sorted(cells.items(), key=lambda c: (c[0][0], KINDS.index(c[0][1]))):
        count = [len(frames(m["traced"])) if traced else m["decoded"] for m in ms]
        pred = [predicted(m["asked"], g, READ_AHEAD[browser]) for m in ms]
        diff = [c - p for c, p in zip(count, pred)]
        within = sum(abs(d) <= 1 for d in diff) / len(diff)
        line = (f"| {g} | {kind} | {len(ms)} | {statistics.mean(count):.2f} | {statistics.mean(pred):.2f} | "
                f"{statistics.median(diff):+.0f} | {100 * within:.0f} % |")
        if traced:
            exact = sum(sum(f <= m["asked"] for f in frames(m["traced"])) == m["asked"] - key(m["asked"], g) + 1 for m in ms)
            ahead = [sum(f > m["asked"] for f in frames(m["traced"])) for m in ms if m["asked"] + 6 <= LAST]
            whole &= exact == len(ms)
            line += (f" {exact}/{len(ms)} | {statistics.median(ahead):.0f} ({min(ahead)}–{max(ahead)}) |"
                     f" {statistics.median(m['decoded'] for m in ms):.0f} |")
        else:
            exact = sum(m["decoded"] == m["asked"] - key(m["asked"], g) + 1 for m in ms)
            whole &= exact == len(ms)
            line += f" {exact}/{len(ms)} | {statistics.mean(m['parsed'] for m in ms):.2f} |"
        print(line)
    same = [(a["decoded"], b["decoded"]) if not traced else (len(frames(a["traced"])), len(frames(b["traced"])))
            for o in opens for a, b in zip(o["moves"], o["moves"][1:]) if a["kind"] == "jump" and b["kind"] == "again"]
    print(f"\nthe count's check, up to the target = k − key + 1 on every move: {'PASS' if whole else 'FAIL'}")
    print(f"\nThe same time again against the jump before it: equal on {sum(x == y for x, y in same)} of {len(same)}.")


def mutant(path):
    for o in rows(path):
        if o["g"] != 1:
            continue
        ms = [m for m in o["moves"] if m["kind"] in KINDS]
        if "traced" in ms[0]:
            ok = sum(sum(f <= m["asked"] for f in frames(m["traced"])) == 1 for m in ms)
            print(f"\nmutant, {o['browser']}: G 8's clip served as G 1; one frame up to the target on {ok} of {len(ms)} moves:"
                  f" {'caught' if ok < len(ms) else 'NOT CAUGHT'}")
        else:
            ok = sum(m["decoded"] == 1 for m in ms)
            print(f"\nmutant, {o['browser']}: G 8's clip served as G 1; one frame decoded on {ok} of {len(ms)} moves:"
                  f" {'caught' if ok < len(ms) else 'NOT CAUGHT'}")


def main():
    root = Path(sys.argv[1])
    for browser in ("chromium", "firefox"):
        path = root / f"{browser}.jsonl"
        if path.exists():
            table(browser, rows(path))
        if (root / f"{browser}-mutant.jsonl").exists():
            mutant(root / f"{browser}-mutant.jsonl")


if __name__ == "__main__":
    main()
