#!/usr/bin/env python3
"""The BDP cap's viewer cells read against the protocol's predictions: docs/transport/evidence/cubic-queue-cap.md.

    python3 lab/cubic-queue-cap/viewer_summary.py rows-viewer.jsonl
"""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "controller-tests"))
from summary import counted, loss, medians, ratio  # noqa: E402

QS = ("Q2", "Q3")
FIELDS = {"jump": "jumpMs", "fill": "fillMs", "pause": "afterPauseMs"}


def per_round(rows, link, arm, field):
    by = {}
    for r in rows:
        if r["link"] == link and r.get(FIELDS[field]) is not None:
            by.setdefault(r["round"], {})[r["arm"]] = r[FIELDS[field]]
    return [a[arm] / a["C"] for a in by.values() if "C" in a and arm in a]


def noise(xs):
    """The protocol's within the noise for a time; a range wholly under 1.00 is named, not merged into it."""
    if not xs:
        return "no rows"
    if statistics.median(xs) > 1.10:
        return "WORSE"
    return "within" if min(xs) <= 1.0 <= max(xs) else ("better" if max(xs) < 1.0 else "worse, median in bound")


def fmt(xs):
    return "median %.2f range %.2f-%.2f n %d" % (statistics.median(xs), min(xs), max(xs), len(xs)) if xs else "none"


def let_gos(rows, link, arm):
    return sum(1 for r in rows if r["link"] == link and r["arm"] == arm and any('verdict="let-go"' in d for d in r["drain"]))


def check(rows, link, arm, field):
    xs = per_round(rows, link, arm, field)
    return "%s %s/C %s: %s" % (field, arm, fmt(xs), noise(xs))


def main(path):
    rows = [json.loads(line) for line in open(path)]
    kept = counted(rows)
    print("%d rows, %d counted; left out: %s" % (len(rows), len(kept), [
        (r["round"], r["link"], r["arm"], r.get("error") or "VOID") for r in rows if r not in kept]))
    m = medians(kept)
    print("link arm n | jump fill pause ms | sent/needed | queue p50 p99 ms | loss % | let-gos")
    for (link, arm), c in sorted(m.items()):
        f = lambda x: "-" if x == [] else "%.0f" % x
        print("%s %s %d | %s %s %s | %.3f | %.0f %.0f | %.2f | %d" % (link, arm, c["n"], f(c["jump"]), f(c["fill"]), f(c["pause"]),
              c["ratio"], c["q50"], c["q99"], c["loss"] * 100, let_gos(kept, link, arm)))
    for arm in QS:
        print("\n" + arm)
        for link in ("R1D", "R2D"):
            q, b, c = m.get((link, arm)), m.get((link, "B")), m.get((link, "C"))
            if q and b and c:
                print("  P1 %s: jump %.0f against 1.2 x B's %.0f = %.0f: %s; sent/needed %.3f against C's %.3f: %s; %s; let-gos %d" % (
                    link, q["jump"], b["jump"], 1.2 * b["jump"], "holds" if q["jump"] <= 1.2 * b["jump"] else "REFUTED",
                    q["ratio"], c["ratio"], "holds" if q["ratio"] < c["ratio"] else "REFUTED", check(kept, link, arm, "fill"),
                    let_gos(kept, link, arm)))
        print("  P5 WIFI: %s; %s; let-gos %d" % (check(kept, "WIFI", arm, "jump"), check(kept, "WIFI", arm, "fill"), let_gos(kept, "WIFI", arm)))
        for link in ("R1I", "R2I"):
            print("  P5 %s: %s; %s" % (link, check(kept, link, arm, "pause"), check(kept, link, arm, "fill")))
        for link in ("K01", "K1"):
            print("  P5 %s: %s" % (link, check(kept, link, arm, "fill")))
        for link in ("P50", "P30"):
            q, c = m.get((link, arm)), m.get((link, "C"))
            if q and c:
                print("  P5 %s: loss %.2f %% against C's %.2f %% + 1: %s" % (
                    link, q["loss"] * 100, c["loss"] * 100, "holds" if q["loss"] <= c["loss"] + 0.01 else "REFUTED"))
        print("  K0 (not judged): %s" % check(kept, "K0", arm, "fill"))


if __name__ == "__main__":
    main(sys.argv[1])
