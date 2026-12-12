#!/usr/bin/env python3
"""H2-ARM-BUILD-REVIEW's m1: W ÷ S and W ÷ H in cubic blocks by §8.1's rule, on h2_read.py's own placement, setup checks and voids.

  python3 w_ratios.py <path to lab/net-client> JOB_DIR,ROWS [JOB_DIR,ROWS ...]
"""
import json
import sys

sys.path.insert(0, sys.argv[1])
import h2_read  # noqa: E402

plain = h2_read.readings


def readings(rows, voids):
    out = plain(rows, voids)
    for name, (cell, key, field) in h2_read.READINGS.items():
        if name in voids:
            continue
        for base in ("S", "H"):
            ratios = h2_read.paired(h2_read.values(rows, cell, "W", key, field, ("cubic",)),
                                    h2_read.values(rows, cell, base, key, field, ("cubic",)))
            if ratios:
                med, lo, hi = h2_read.interval(ratios)
                void = h2_read.too_void(rows, cell, ("W", base), key, field, ("cubic",))
                out[f"{name} W÷{base}"] = {"n": len(ratios), "median": med, "lo": lo, "hi": hi,
                                           "verdict": h2_read.NO_VERDICT if void else h2_read.verdict(lo, hi, out["floor"], "W")}
    return out


h2_read.readings = readings
runs = []
for pair in sys.argv[2:]:
    job, rows = pair.split(",", 1)
    with open(rows) as f:
        runs.append(h2_read.read_run(h2_read.job_dir(job), f.read().splitlines(), 1000))
held = h2_read.held(runs)
print(json.dumps({k: v for k, v in held.items() if " W÷" in k}, indent=1))
for i, r in enumerate(runs, 1):
    for profile, seg in r["segments"].items():
        for k, v in seg.get("readings", {}).items():
            if " W÷" in k:
                print(f"run {i} {profile} {k}: {v['median']:+.3f} [{v['lo']:+.3f}, {v['hi']:+.3f}] n {v['n']} {v['verdict']}")
