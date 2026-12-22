#!/usr/bin/env python3
"""Synthetic rows.tsv for lab/disk-readers/summary.py, each case built to fail one rule of the summary when that rule
is reverted (b1 to m5: docs/queue/DISK-READERS-PLAN-REVIEW/findings.md; b1warm, aawide: m4 of
docs/queue/DISK-READERS-PLAN-FIX-REVIEW/findings.md). Not measurements.
    synthetic.py b1|b1warm|m1|m2|m5|aawide > rows.tsv"""
import random, sys
case = sys.argv[1]
random.seed(1)
COLS = ("label arm round mode depth asks p50_ns p90_ns p99_ns wall_ns asks_per_s cpu_ns_per_ask rss_kib miss_pct named "
        "hits misses rings threads_peak threads_start client_cpu_ns server_cores client_cores").split()
print("\t".join(COLS))
ARMS = ["A1", "A1aa", "A2", "A3", "A4", "A5", "A5aa"]
RING = {"A4", "A5", "A5aa"}
SLOTS = {"A1": 1, "A1aa": 1, "A2": 1, "A3": 4, "A4": 1, "A5": 4, "A5aa": 4}
for rnd in range(1, 7):
    for s in (1, 16):
        asks = max(256 // s, 16)
        for arm in ARMS:
            if case == "m1" and arm in RING:
                rings = 0          # a host that refuses io_uring: ring arms ran the pool
            else:
                rings = s if arm in RING else 0
            n = s * asks
            misses, hits = n, 0
            if arm == "A2":        # advice landed: the probe hits
                hits = n * 10 // 16; misses = n - hits
            if case == "b1warm" and (s, arm, rnd) == (1, "A1", 1):
                hits = n // 2; misses = n - hits   # A1 half warm: its cell's A2 is not judged either
            p50 = 2e6 * (0.6 if arm in ("A2", "A3", "A5", "A5aa") else 1.0) * random.uniform(0.98, 1.02)
            if case == "aawide" and arm == "A4":
                p50 = 0.8 * 2e6          # ring·1 20 % under pool·1, inside the ring's A/A, outside the pool's
            if case == "aawide" and arm == "A5aa":
                p50 *= 1.3 if rnd % 2 else 0.7   # the ring's A/A 30 % wide
            wall = 1e9
            cpu = 30e3
            if case == "m2" and s == 16:
                cpu = 0.95 * wall / n   # the server's one core full
            named = SLOTS[arm]
            if case == "m5" and arm == "A1":
                named = 4          # --ask-slots never reached the reader
            print("\t".join(str(x) for x in [f"s{s}", arm, f"r{rnd}", "on-demand", 8, n, int(p50), int(p50 * 1.5),
                  int(p50 * 2), int(wall), n, int(cpu), 1000 * s, "-", named, hits, misses, rings, 10 + s, 8,
                  int(0.2e9), 1, 1]))
        if case in ("b1", "b1warm"):
            for arm in ("A5", "A5aa"):
                n = s * 16
                misses = max(1, n // 100)
                print("\t".join(str(x) for x in [f"fill{s}", arm, f"r{rnd}", "fill", 0, n, 1e6, 1e6, 2e6, int(1e9), n,
                      30000, 1000 * s, "-", 2, n - misses, misses, 0, 12, 8, int(0.2e9), 1, 1]))
