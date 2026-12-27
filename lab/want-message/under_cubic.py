#!/usr/bin/env python3
"""The list in the product under `cubic-restart`: each link, cell and arm, and the stopping tests against T.
docs/design/evidence/list-under-cubic.md

  python3 lab/want-message/under_cubic.py lab/want-message/rows/under-cubic-*.jsonl
"""
import json
import re
import statistics
import sys
from collections import Counter, defaultdict

RTT_MS = {"r40": 40, "r150": 150, "c725": 26}
STOPS = {"RUN", "FLICK", "JUMPS"}
TIES = {"NORMAL", "TURN-CLOCK"}


def measure(row):
    """The visit's one number for its cell: the opening's first picture is kept apart."""
    steps = row.get("steps") or []
    if not steps or row.get("stepError"):
        return None
    if row["cell"] == "SMALL":
        return steps[0]
    if row["cell"] in ("BURST", "JUMPS"):
        return statistics.mean(steps)
    return steps[-1]


def handed_twice(row):
    """A frame's landings past its first: an ask after the frame left the memory window and not answered is not one."""
    seen = Counter(f["i"] for f in row.get("landed") or [] if f.get("lastByte"))
    return sum(n - 1 for n in seen.values())


def bytes_per_byte_needed(row):
    """The client's arrivals over the bytes needed: a small-frame fixture's whole series (`small-<frames>x<bytes>`),
    otherwise the distinct frames landed, since a gesture's visit ends before the series is whole."""
    size = re.fullmatch(r"small-\d+x(\d+)", row.get("fixture", ""))
    arrived = ((row.get("telemetry") or {}).get("arrivals") or {}).get("bytes")
    if size:
        needed = row["frames"] * int(size.group(1))
    else:
        needed = sum({f["i"]: f["bytes"] for f in row.get("landed") or [] if f.get("lastByte")}.values())
    return arrived / needed if arrived and needed else None


def listed(row):
    return any(op == "want" for _, _, op in row.get("up") or [])


def main():
    rows = [json.loads(line) for path in sys.argv[1:] for line in open(path)]
    cells = defaultdict(list)
    for r in rows:
        cells[(r["link"], r["cell"], r["arm"])].append(r)
    med = lambda xs: statistics.median(xs) if xs else None
    table = {}
    print("link cell arm | visits void error miss | measure ms median (range) | first picture ms | dials>1"
          " | handed twice | bytes per byte needed median (range) | listed")
    for (link, cell, arm), rs in sorted(cells.items()):
        counted = [r for r in rs if not r.get("void") and not r.get("error")]
        xs = [m for m in map(measure, counted) if m is not None]
        first = [r["firstPicture"] for r in counted if r.get("firstPicture") is not None and (r.get("dials") or 1) == 1]
        table[(link, cell, arm)] = (med(xs), med(first))
        redials = sum((r.get("dials") or 1) > 1 for r in rs if not r.get("error"))
        miss = sum(bool(r.get("stepError")) for r in counted)
        span = f"({min(xs):.0f}–{max(xs):.0f})" if xs else ""
        sent = [b for b in map(bytes_per_byte_needed, counted) if b is not None]
        sent_span = f"{med(sent):.3f} ({min(sent):.3f}–{max(sent):.3f})" if sent else "-"
        print(f"{link} {cell} {arm} | {len(rs)} {sum(bool(r.get('void')) for r in rs)} {sum(bool(r.get('error')) for r in rs)} {miss}"
              f" | {med(xs) or 0:.0f} {span} | {med(first) or 0:.0f} | {redials} | {sum(map(handed_twice, rs))} | {sent_span}"
              f" | {sum(map(listed, rs))}/{len(rs)}")
    print("\nratios to T (medians)")
    for (link, cell, arm), (m, first) in sorted(table.items()):
        t = table.get((link, cell, "T"))
        if arm == "T" or not t or t[0] is None or m is None:
            continue
        ratio = m / t[0] if t[0] else float("inf")
        notes = []
        if arm == "B" and ratio > 1.10:
            notes.append("step 1 fails: over 1.10")
        if arm == "L" and cell in STOPS and ratio >= 0.90:
            notes.append("step 3 fails: stop not under 0.90")
        if arm == "L" and cell in TIES and ratio > 1.05 and m - t[0] > 17:
            notes.append("step 3 fails: over 1.05 and 17 ms")
        if cell == "SMALL" and link == "r150" and arm in ("B", "L") and ratio > 1.0:
            notes.append("test 2 fails: over today's")
        if arm == "L" and first is not None and t[1] is not None and first - t[1] > RTT_MS[link]:
            notes.append(f"step 3 fails: first picture {first - t[1]:.0f} ms later")
        print(f"{link} {cell} {arm}/T {ratio:.3f} ({m:.0f} / {t[0]:.0f}) {'; '.join(notes)}")


if __name__ == "__main__":
    main()
