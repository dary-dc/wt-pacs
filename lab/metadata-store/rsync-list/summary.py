#!/usr/bin/env python3
"""M-R2's table and read (README.md) from measure.py's rows.

usage: summary.py ROWS   the table and the read on stdout
"""
import json
import sys
from collections import defaultdict

PREDICTED_RAW = {"ct": (40_000, 60_000), "2000": (300_000, 420_000)}
CONDITION_2 = {"ct": 34_000, "2000": 221_000}
SNAPSHOT = {"ct": 35_328, "2000": 116_224}
ITEM_LIST = {"ct": 7_000, "2000": 25_000}
ADSL_BPS, SATELLITE_BPS = {"0.5": 62_500, "1": 125_000}, {"1": 125_000, "2": 250_000}
BAR = {"ct": 1.0, "2000": 5.0}


def main() -> None:
    cells = defaultdict(list)
    for line in open(sys.argv[1]):
        r = json.loads(line)
        cells[r["fixture"], r["shape"], r["call"], r["compression"]].append(r)
    print("| fixture | shape | call | compression | to server, B | from server, B | runs | spread, B |")
    print("| --- | --- | --- | --- | ---: | ---: | ---: | ---: |")
    up = {}
    for key in sorted(cells):
        rows = cells[key]
        ups = [r["to_server"] for r in rows]
        up[key] = min(ups)
        print(f"| {' | '.join(key)} | {min(ups):,} | {min(r['from_server'] for r in rows):,} | {len(rows)} | "
              f"{max(ups) - min(ups)} |")
    print()
    for fx in ("ct", "2000"):
        for mt in ("written", "spread"):
            f = f"{fx}-{mt}"
            for shape in ("files-from", "tree"):
                raw = up[f, shape, "dry-run", "none"]
                lo, hi = PREDICTED_RAW[fx]
                ratios = {c: up[f, shape, "dry-run", c] / raw for c in ("zlib", "zstd-1", "z")}
                zstd = up[f, shape, "dry-run", "zstd-1"]
                print(f"{f} {shape}: listing raw {raw:,} B ({'inside' if lo <= raw <= hi else 'outside'} "
                      f"{lo:,}-{hi:,}); -z ratios {', '.join(f'{c} {v:.3f}' for c, v in ratios.items())} "
                      f"(predicted <= 0.6); condition (2) {zstd:,} <= {CONDITION_2[fx]:,}: "
                      f"{'holds' if zstd <= CONDITION_2[fx] else 'fails'}")
            whole = up[f, "files-from", "whole", "zstd-1"]
            beyond = whole - up[f, "files-from", "dry-run", "zstd-1"]
            print(f"{f} whole call, zstd-1: {whole:,} B; beyond the listing {beyond:,} B = "
                  f"{beyond / SNAPSHOT[fx]:.2f}x the snapshot (recorded only; M-R3 predicted <= 1.3x)")
            for link, rates in (("rural ADSL", ADSL_BPS), ("satellite", SATELLITE_BPS)):
                for mbit, bps in rates.items():
                    gap = (whole - ITEM_LIST[fx]) / bps
                    print(f"  P4 - P3 on {link} {mbit} Mbit/s up (derived): {gap:.2f} s against the bar {BAR[fx]} s: "
                          f"{'E (P4)' if gap <= BAR[fx] else 'P3'}")


if __name__ == "__main__":
    main()
