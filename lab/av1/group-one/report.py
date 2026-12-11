#!/usr/bin/env python3
"""The checks and tables of docs/av1/groups.md's last section, from run.sh's rows.

usage: report.py [ROWS_DIR]   prints the checks, then Markdown tables; exits 1 if a check fails
"""
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

GROUPS = (1, 2, 4, 8, 16)
RELEASE_G = 8
# rate bit/s and random loss: claude/link-ceiling:lab/link-ceiling/floor.py's RELAY and PROFILES at a2e8e167a
LINKS = {"CLEAN": (90e6, 0.0), "LTE": (50e6, 0.001), "LOSS": (20e6, 0.01), "DEEP18": (18e6, 0.0),
         "clean-40": (40e6, 0.0), "loss3-40": (40e6, 0.03), "policer-10": (10e6, 0.0)}
GROUPS_1_ROWS = {("usb_cine", 1): 1_452_140, ("usb_cine", 16): 403_348}  # this file's groups shard 1, O at Q 8


def rows(path):
    return [json.loads(line) for line in open(path)] if path.exists() else []


def predicted(n, g, key, inter):
    keys = math.ceil(n / g)
    return keys * key + (n - keys) * inter


def fit(n, b1, b8):
    """K and P from G 1 and G 8's bytes under the model bytes = keys x K + (n - keys) x P."""
    key = b1 / n
    keys = math.ceil(n / 8)
    return key, (b8 - keys * key) / (n - keys)


def seconds(size, link):
    rate, loss = LINKS[link]
    return size * 8 / ((1 - loss) * rate)


def checks(timed, ladder):
    failed = []
    for r in timed + ladder:
        if r["keyframes"] != list(range(0, r["n"], r["g"])) or not set(r["types"]) <= {0, 1}:
            failed.append(f"keyframes {r['set']} G {r['g']} Q {r['q']}: {r['keyframes'][:6]}…, types {r['types']}")
    by_cell = defaultdict(set)
    for r in timed:
        by_cell[(r["set"], r["g"])].add(r["bytes"])
    failed += [f"bytes differ across repeats {k}: {v}" for k, v in by_cell.items() if len(v) > 1]
    for (name, g), want in GROUPS_1_ROWS.items():
        got = by_cell.get((name, g))
        if got and abs(min(got) / want - 1) > 0.005:
            failed.append(f"{name} G {g} Q 8: {min(got)} B against the groups rows' {want}")
    return failed


def main():
    here = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "rows")
    timed, ladder = rows(here / "timed.jsonl"), rows(here / "ladder.jsonl")
    failed = checks(timed, ladder)
    print("checks:", "all hold" if not failed else "\n  " + "\n  ".join(failed))

    cells = {(r["set"], r["g"], 8): r for r in timed if r["repeat"] == 0}
    cells.update({(r["set"], r["g"], r["q"]): r for r in ladder})
    cpu = defaultdict(list)
    for r in timed:
        cpu[(r["set"], r["g"])].append(r["encode_cpu_s"] / r["n"])
    names = list(dict.fromkeys(r["set"] for r in timed))

    print("\n| set | G | bytes | ÷ G 8 | per frame | keyframe · inter, mean | model | PSNR mean | SSIM mean | encode CPU / frame |")
    print("| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: |")
    for name in names:
        if not all((name, g, 8) in cells for g in GROUPS):
            continue
        n = cells[(name, 1, 8)]["n"]
        key, inter = fit(n, cells[(name, 1, 8)]["bytes"], cells[(name, 8, 8)]["bytes"])
        for g in GROUPS:
            r = cells[(name, g, 8)]
            keys = len(r["keyframes"])
            inter_mean = (r["bytes"] - r["key_bytes"]) / (n - keys) if n > keys else float("nan")
            model = r["bytes"] / predicted(n, g, key, inter) - 1
            print(f"| `{name}` | {g} | {r['bytes']:,} | ×{r['bytes'] / cells[(name, RELEASE_G, 8)]['bytes']:.2f} | "
                  f"{r['bytes'] / n:,.0f} | {r['key_bytes'] / keys:,.0f} · {inter_mean:,.0f} | {model:+.1%} | "
                  f"{statistics.mean(r['psnr']):.2f} | {statistics.mean(r['ssim']):.4f} | "
                  f"{statistics.median(cpu[(name, g)]) * 1000:.0f} ms |".replace(",", " "))

    print("\nAt G 1's Q 8 PSNR (log-bytes interpolated in PSNR between the two nearest Q), ÷ G 1's bytes:\n")
    print("| set | " + " | ".join(f"G {g}" for g in GROUPS) + " |")
    print("| --- |" + " --: |" * len(GROUPS))
    for name in names:
        if not all((name, g, q) in cells for g in GROUPS for q in (4, 8, 12)):
            continue
        target = statistics.mean(cells[(name, 1, 8)]["psnr"])
        out = []
        for g in GROUPS:
            pts = sorted((statistics.mean(cells[(name, g, q)]["psnr"]), math.log(cells[(name, g, q)]["bytes"]))
                         for q in (4, 8, 12))
            lo, hi = (pts[0], pts[1]) if target <= pts[1][0] else (pts[1], pts[2])
            at = lo[1] + (hi[1] - lo[1]) * (target - lo[0]) / (hi[0] - lo[0])
            out.append(f"{math.exp(at) / cells[(name, 1, 8)]['bytes']:.2f}")
        print(f"| `{name}` | " + " | ".join(out) + " |")

    print("\nSeconds of download, the whole series at Q 8, G 1 · G 8 (bytes ÷ ((1 − loss) × rate), round trip left out):\n")
    print("| set | " + " | ".join(LINKS) + " |")
    print("| --- |" + " --: |" * len(LINKS))
    for name in names:
        if (name, 1, 8) in cells and (name, 8, 8) in cells:
            b1, b8 = cells[(name, 1, 8)]["bytes"], cells[(name, 8, 8)]["bytes"]
            print(f"| `{name}` | " + " | ".join(f"{seconds(b1, k):.2f} · {seconds(b8, k):.2f}" for k in LINKS) + " |")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
