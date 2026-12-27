#!/usr/bin/env python3
"""NB500 in the round model over 24 seeds: each rule's share median and range (seeds are not paired across rules)."""
import importlib.util, statistics, sys
spec = importlib.util.spec_from_file_location("m", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
for rule in ("cubic", "built", "A", "B"):
    s = [m.shared(rule, seed, buf_s=0.96)["share %"] for seed in range(24)]
    print(rule, len(s), "median", statistics.median(s), "range", min(s), max(s))
