#!/usr/bin/env python3
"""The feel round's cloud rows read: release_read.py's read of cell C, then each view against itself under ?window=v0.

usage: lab/devices/feel/read.py ROWS.jsonl...      docs/phone-rows/view-feel.md §4
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import release_read as read  # noqa: E402

ARMS = read.ARMS["C"]


def main(files):
    read.main(files)
    for file in files:
        rows = [json.loads(line) for line in Path(file).read_text().splitlines()]
        both = read.pairs(rows, "C")
        for view in ("g1", "g8", "q24"):
            today, v0 = ARMS.index(view), ARMS.index(f"{view}-v0")
            print(f"\n== {file}: {view}, then {view}-v0; {len(both)} pairs")
            read.compare([p[today] for p in both], [p[v0] for p in both])


if __name__ == "__main__":
    main(sys.argv[1:] or sys.exit(__doc__))
