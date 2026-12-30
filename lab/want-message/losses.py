#!/usr/bin/env python3
"""Where the list lost to today, from the rows alone: each kept visit's stops, the frames that landed between a stop's
input and its frame, and the bytes that came twice. docs/design/evidence/list-losses-traced.md §1

  python3 lab/want-message/losses.py lab/want-message/rows/fixed-tip-gestures.jsonl lab/want-message/rows/fixed-tip-small.jsonl
"""
import json
import statistics
import sys
from collections import defaultdict

from under_cubic import bytes_per_byte_needed, measure

# The rows record a wait in whole ms, and a held frame shows in 4 or 5: a difference this small is a tie.
RESOLUTION_MS = 2


def stops(row):
    """Each measured step: its frame, its input (ms from the gesture's start) and its wait."""
    path = row["gestures"] if row["cell"] != "SMALL" else row["gestures"][:1]
    for k, (step, wait) in enumerate(zip(path, row["steps"])):
        frame = step[-1] if isinstance(step, list) else step
        yield k, frame, row["stepAt"][k] - row["gesturesAt"], wait


def ahead(row, at, frame, wait):
    """Frames that landed after the stop's input and no later than its frame was shown, its own not counted."""
    t0 = row["gesturesAt"] + at
    return [(f["i"], f["lastByte"] - t0) for f in sorted(row["landed"], key=lambda f: f["lastByte"] or 0)
            if f.get("lastByte") and t0 <= f["lastByte"] <= t0 + wait and f["i"] != frame]


def losing_cells(rows):
    """(link, cell) where L's median measure is over T's by more than the rows resolve."""
    by = defaultdict(list)
    for r in rows:
        if not r.get("void") and measure(r) is not None:
            by[(r["link"], r["cell"], r["arm"])].append(measure(r))
    med = lambda k: statistics.median(by[k]) if by.get(k) else None
    return sorted({(l, c) for (l, c, a) in by if a == "L" and med((l, c, "L")) > (med((l, c, "T")) or 0) + RESOLUTION_MS})


def main():
    rows = [json.loads(line) for path in sys.argv[1:] for line in open(path)]
    print("VOID visits by link, cell: T / B / L of each cell's visits")
    void = defaultdict(lambda: defaultdict(int))
    count = defaultdict(int)
    for r in rows:
        count[(r["link"], r["cell"])] += 1
        void[(r["link"], r["cell"])][r["arm"]] += bool(r.get("void"))
    for k in sorted(void):
        if any(void[k].values()):
            print(f"  {k[0]} {k[1]}: {void[k]['T']} / {void[k]['B']} / {void[k]['L']} of {count[k] // 3} each")
    for link, cell in losing_cells(rows):
        print(f"\n{link} {cell}: per kept visit, each stop's frame, input ms, wait ms; the frames ahead of it as frame@ms after the input")
        for r in sorted((r for r in rows if r["link"] == link and r["cell"] == cell and r["arm"] in "TL" and not r.get("void")),
                        key=lambda r: (r["arm"], r["round"])):
            twice = bytes_per_byte_needed(r)
            for k, frame, at, wait in stops(r):
                a = ahead(r, at, frame, wait)
                print(f"  {r['arm']} r{r['round']} stop {k} {frame} at {at} wait {wait}: {len(a)} ahead "
                      + " ".join(f"{i}@{t}" for i, t in a) + (f"  | bytes per byte needed {twice:.3f}" if k == 0 else ""))
    print("\nVisits with bytes arrived over bytes needed (L only; T and B are 1.000 except SMALL r150 and r40):")
    for r in rows:
        twice = bytes_per_byte_needed(r)
        if r["arm"] == "L" and twice and abs(twice - 1) > 0.001:
            a = r["telemetry"]["arrivals"]
            print(f"  {r['link']} {r['cell']} r{r['round']}{' VOID' if r.get('void') else ''}: {twice:.3f}, arrivals {a['frames']} frames,"
                  f" {len({f['i'] for f in r['landed'] if f.get('lastByte')})} distinct landed, owed {a['owed']}, lists sent {len(r['up'])}")


if __name__ == "__main__":
    main()
