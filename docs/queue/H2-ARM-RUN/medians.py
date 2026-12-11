#!/usr/bin/env python3
"""Each arm's median reading by segment, block kind and cell, on h2_read.py's placement (1 s margin) and K2 stall:
the raw numbers behind the rule's ratios.   python3 medians.py <path to lab/net-client> JOB_DIR,ROWS [...]"""
import statistics
import sys

sys.path.insert(0, sys.argv[1])
import h2_read  # noqa: E402

for i, pair in enumerate(sys.argv[2:], 1):
    job_path, rows_path = pair.split(",", 1)
    job = h2_read.job_dir(job_path)
    rows, _ = h2_read.checks(open(rows_path).read().splitlines())
    rows = h2_read.placed(rows, job["blocks"], 1000)
    for seg in sorted({(b["segment"], b["profile"]) for b in job["blocks"]}):
        blocks = [b for b in job["blocks"] if b["segment"] == seg[0]]
        rtt = h2_read.rtt_ms(job["ss"], min(b["start"] for b in blocks), max(b["end"] for b in blocks))
        mine = [r for r in rows if r["segment"] == seg[0]]
        for r in mine:
            if r["cell"] == "K2" and "arrivals" in r.get("K2", {}) and rtt:
                r["K2"]["stallMs"] = h2_read.stall_ms(r["K2"]["arrivals"], rtt / 2)
        print(f"run {i} {seg[1]} (H minrtt median {rtt} ms)")
        for name, (cell, key, field) in h2_read.READINGS.items():
            for kind in ("cubic", "bbr", "stock"):
                line = []
                for arm in ("S", "H", "HH", "W"):
                    v = [x for x in h2_read.values(mine, cell, arm, key, field, (kind,)).values() if x is not None]
                    if v:
                        line.append(f"{arm} {statistics.median(v):.0f} (n {len(v)})")
                if line:
                    print(f"  {name:11} {kind:5} " + "  ".join(line))
