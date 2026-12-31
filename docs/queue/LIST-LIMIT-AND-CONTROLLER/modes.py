#!/usr/bin/env python3
"""Summarise modes.tsv: per BBR run, the mode when W first holds the sender, at 10 s and at 30 s, and what sets the window."""
import sys
from collections import defaultdict
rows = defaultdict(dict)
for line in open(sys.argv[1] if len(sys.argv) > 1 else "modes.tsv"):
    c = line.rstrip("\n").split("\t")
    kv = dict(f.split("=", 1) for f in c[6:])
    rows[(c[1], c[3], c[4])][c[5]] = kv
mb = lambda kb: f"{int(kb) / 1000:.1f}"
print("run\tW\tsession\tfirst held\tat 10 s\tbw estimate Mbit/s\tgain x BDP MB\tack height MB\twindow MB\tlast phase's mode")
for (name, w, s), ph in rows.items():
    p0, last = ph["ph0"], ph[max(ph)]
    held = next((p["first_held"] for p in ph.values() if p["first_held"] != "-"), "-")
    print(f"{name}\t{w}\t{s}\t{held}\t{p0['mode_end']}\t{p0['bw_Mbit']}\t{mb(p0['gain_bdp_kB'])}\t{mb(p0['ack_height_end_kB'])}\t{mb(p0['cwnd_end_kB'])}\t{max(ph)}:{last['mode_end'] or '(no acknowledgement)'}")
