"""Ratios between variants on one machine, per round then median [range] over rounds: README.md.

python3 -I summary.py RAW_DIR...      each holds run.py's rows.tsv, exact.tsv and machine.json
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

RATIOS = [("a1", "b"), ("c", "b"), ("c", "a1"), ("a2", "a1")]


def per_round(rows):
    """ms a frame: each frame's median over the counted passes, averaged over the set's frames."""
    times = defaultdict(list)
    for r in rows:
        if int(r["pass"]) > 0:
            times[(int(r["round"]), r["variant"], r["set"], int(r["frame"]))].append(float(r["us"]))
    frames = defaultdict(list)
    for (rnd, variant, s, _), us in times.items():
        frames[(rnd, variant, s)].append(median(us) / 1000)
    return {k: sum(v) / len(v) for k, v in frames.items()}


def main():
    for d in map(Path, sys.argv[1:]):
        m = json.loads((d / "machine.json").read_text())
        with open(d / "rows.tsv") as f:
            ms = per_round(list(csv.DictReader(f, delimiter="\t")))
        with open(d / "exact.tsv") as f:
            ex = list(csv.DictReader(f, delimiter="\t"))
        rounds = sorted({k[0] for k in ms})
        sets = list(dict.fromkeys(k[2] for k in ms))
        good = sum(int(e["exact"]) for e in ex)
        total = sum(int(e["frames"]) for e in ex)
        print(f"\n{d}: {m['system']}, node {m['node']}, {len(rounds)} rounds; {good}/{total} frames exact\n")
        print("| set | " + " | ".join(f"{a} ms" for a in ("a1", "a2", "b", "c")) + " | "
              + " | ".join(f"{x}/{y}" for x, y in RATIOS) + " |")
        print("| --- |" + " ---: |" * (4 + len(RATIOS)))
        for s in sets:
            cells = [f"{median(ms[(r, a, s)] for r in rounds):.2f}" for a in ("a1", "a2", "b", "c")]
            for x, y in RATIOS:
                v = [ms[(r, x, s)] / ms[(r, y, s)] for r in rounds]
                cells.append(f"{median(v):.2f} [{min(v):.2f}–{max(v):.2f}]")
            print(f"| {s} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
