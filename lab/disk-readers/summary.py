#!/usr/bin/env python3
"""The asked-frame readers' rows, checked and paired: docs/disk-access/evidence/asked-frame-readers.md §Protocol.

    lab/disk-readers/summary.py ROWS.tsv forced|past-ram
"""
import csv
import statistics
import sys
from collections import defaultdict

RING = {"A4", "A5", "A5aa"}
# Each contrast answers one question; a pair differs in that factor alone.
CONTRASTS = [
    ("reads at once, pool: 4 against 1", "A3", "A1"),
    ("reads at once, ring: 4 against 1", "A5", "A4"),
    ("ring against pool, 1 at once", "A4", "A1"),
    ("ring against pool, 4 at once", "A5", "A3"),
    ("names advised against none, pool, 1 at once", "A2", "A1"),
    ("names advised (1 at once) against 4 slots, pool", "A2", "A3"),
]
METRICS = [("p50_ns", 1e-6, "p50 ms"), ("p99_ns", 1e-6, "p99 ms"), ("cpu_ns_per_ask", 1e-3, "CPU µs/frame"),
           ("threads_peak", 1, "threads"), ("rss_per_session", 1, "RSS KiB/session")]


def load(path):
    rows = list(csv.DictReader(open(path), delimiter="\t"))
    for r in rows:
        n = int(r["label"].lstrip("sfil"))
        r["sessions"] = n
        r["rss_per_session"] = str(float(r["rss_kib"]) / n) if r["rss_kib"] != "-" else "nan"
    return rows


def checks(rows, regime):
    """A row that is not cold, or whose arm took another path, is named and left out."""
    bad = []
    for r in rows:
        reads = int(r["hits"]) + int(r["misses"])
        cold = int(r["misses"]) / reads if reads else 0
        floor = 1.0 if regime == "forced" else 0.95
        rings = int(r["rings"])
        armed = rings == (r["sessions"] if r["arm"] in RING and not r["label"].startswith("fill") else 0)
        if cold < floor or not armed:
            bad.append((r, cold, rings))
    return bad


def by_round(rows, label, arm, key):
    return {r["round"]: float(r[key]) for r in rows if r["label"] == label and r["arm"] == arm}


def pair(rows, label, a, b, key):
    """Per-round ratio a/b, the A/A's per-round ratio, and the verdict under disk-access.md §2's rule."""
    x, y = by_round(rows, label, a, key), by_round(rows, label, b, key)
    ref, aa = by_round(rows, label, "A5", key), by_round(rows, label, "A5aa", key)
    ratios = [x[k] / y[k] for k in x if k in y and y[k]]
    noise = sorted(abs(aa[k] / ref[k] - 1) for k in aa if k in ref and ref[k])
    if len(ratios) < 3 or not noise:
        return ratios, None, "too few rounds"
    resolution = noise[min(len(noise) - 1, round(0.9 * (len(noise) - 1)))]
    med = statistics.median(ratios) - 1
    agree = max(sum(r > 1 for r in ratios), sum(r < 1 for r in ratios)) / len(ratios)
    verdict = "RESOLVED" if abs(med) > resolution and agree >= 0.8 else "tie"
    return ratios, resolution, f"{verdict} {med:+.1%} (resolution {resolution:.1%}, signs {agree:.0%})"


def main(path, regime):
    rows = load(path)
    bad = checks(rows, regime)
    for r, cold, rings in bad:
        print(f"LEFT OUT {r['label']} {r['arm']} r{r['round']}: miss share {cold:.2f}, rings {rings}")
    rows = [r for r in rows if all(r is not b[0] for b in bad)]
    labels = sorted({r["label"] for r in rows}, key=lambda l: (l.startswith("fill"), int(l.lstrip("sfil"))))
    arms = ["A1", "A2", "A3", "A4", "A5", "A5aa"]
    print(f"\nmedians over rounds ({regime})")
    print("cell\tarm\trounds\t" + "\t".join(m[2] for m in METRICS))
    for label in labels:
        for arm in arms:
            mine = [r for r in rows if r["label"] == label and r["arm"] == arm]
            if not mine:
                continue
            vals = [statistics.median(float(r[k]) for r in mine) * scale for k, scale, _ in METRICS]
            print(f"{label}\t{arm}\t{len(mine)}\t" + "\t".join(f"{v:.3g}" for v in vals))
    print("\ncontrasts, each round paired; the A/A (A5aa / A5) sets the resolution")
    for label in labels:
        if label.startswith("fill"):
            continue
        for name, a, b in CONTRASTS:
            for key, _, title in METRICS[:3]:
                _, _, verdict = pair(rows, label, a, b, key)
                print(f"{label}\t{name}\t{title}\t{verdict}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
