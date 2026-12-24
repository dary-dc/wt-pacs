#!/usr/bin/env python3
"""Reads first_version.py's runs of `--arms reconnect,native` against docs/native/evidence/shared-switch-parts.md §2:
each cell's paired rounds, native minus the harness's reconnect, and every native frame's check.

  shared_parts_rows.py OUT
"""
import sys
from pathlib import Path

from first_version_rows import by_round, load, ok, rows

LINE_S = 0.100
WAIT = {"W-jump": "jump_wait_s", "B-jump": "jump_wait_s"}  # elsewhere `late_s`, the late frames' summed lateness


def checks(out):
    """Over every native run: frames whole and exact, whole and not exact, and runs with a frame never whole."""
    exact = inexact = 0
    for d in sorted(out.glob("*/*-native")):
        rs = rows(d / "rows.tsv")
        whole = [r for r in rs if r[1] == "last_byte"]
        exact += sum("exact=true" in r[4] for r in whole)
        inexact += sum("exact=true" not in r[4] for r in whole)
    return exact, inexact


def summary(out):
    lines = load(out)
    misses = [m for m in lines if not ok(m)]
    say = [f"runs {len(lines)}, misses {len(misses)}: " + ", ".join(f"{m['cell']}/{m['round']}/{m['arm']} {m['end']}" for m in misses)]
    for cell in sorted({line["cell"] for line in lines}):
        key = WAIT.get(cell, "late_s")
        pairs = [r for r in by_round(lines, cell) if all(a in r and ok(r[a]) for a in ("reconnect", "native"))]
        d = [r["native"][key] - r["reconnect"][key] for r in pairs]
        say.append(f"{cell} native - reconnect {key} (s): {[round(x, 3) for x in d]}; beyond {LINE_S} s either way: "
                   f"{sum(abs(x) > LINE_S for x in d)} of {len(d)}")
    exact, inexact = checks(out)
    say.append(f"native frames whole: {exact} exact, {inexact} not")
    return say


if __name__ == "__main__":
    print("\n".join(summary(Path(sys.argv[1]))))
