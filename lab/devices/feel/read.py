#!/usr/bin/env python3
"""The feel round's cloud rows read as one table: per measure, g8's median, and each arm's paired ratio to g8 [interval] and
release_read.py's verdict on the difference; then each view against itself under ?window=v0.

usage: lab/devices/feel/read.py ROWS.jsonl...      docs/phone-rows/view-feel.md §4
"""
import json
import sys
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import release_read as read  # noqa: E402

ARMS = read.ARMS["C"]
SHORT = {"lower": "LOWER", "higher": "HIGHER", "tie": "tie", "not decided": "n.d."}


def cell(a, b, matters):
    """b against a, paired: the median ratio [its interval] and the verdict on the difference."""
    differences = [y - x for x, y in zip(a, b)]
    matters = read.TENTH * median(a) if matters is None else matters
    verdict = SHORT[read.verdict(read.interval(differences), matters)]
    if not all(x > 0 for x in a):
        return f"{median(differences):+.0f} {verdict}"
    ratios = [y / x for x, y in zip(a, b)]
    of = read.interval(ratios)
    return f"×{median(ratios):.2f}" + (f" [{of[0]:.2f}–{of[1]:.2f}]" if of else "") + f" {verdict}"


def table(both, base, others):
    m = [{arm: read.measures(r) for arm, r in zip(ARMS, p)} for p in both]
    names = list(m[0][base])
    print(f"| measure | {base}, median | " + " | ".join(f"{o} ÷ {base}" for o in others) + " |")
    print("| --- | --: | " + " | ".join("---" for _ in others) + " |")
    for name in names:
        a = [x[base][name][0] for x in m]
        row = [cell(a, [x[o][name][0] for x in m], m[0][base][name][1]) for o in others]
        print(f"| {name} | {median(a):.0f} | " + " | ".join(row) + " |")


def main(files):
    for file in files:
        rows = [json.loads(line) for line in Path(file).read_text().splitlines()]
        opens = [r for r in rows if r.get("kind") == "open" and r["cell"] == "C"]
        both = read.pairs(rows, "C")
        print(f"\n## {file}: {len(both)} rounds, {sum(not r['ok'] for r in opens)} of {len(opens)} opens failed\n")
        table(both, "g8", ["g8-again", "g1", "q24"])
        print()
        for view in ("g1", "g8", "q24"):
            print(f"\n{view} against {view}-v0:\n")
            table(both, view, [f"{view}-v0"])


if __name__ == "__main__":
    main(sys.argv[1:] or sys.exit(__doc__))
