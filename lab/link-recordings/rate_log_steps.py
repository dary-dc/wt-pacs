#!/usr/bin/env python3
"""A 5G dataset's one-second rate log (`DL_bitrate` in kbit/s, one row a second, Raca et al. 2020) as
`lab/scripts/gen_step_trace.py` steps, one KBIT:1000 a second, from its first second downloading to its last.
A second logged twice keeps its first row; a second not logged holds the second before it.
--events prints instead, one line each, the seconds where `NetworkMode` or `CellID` changes, with the 2 s mean rate
either side in kbit/s.

usage: rate_log_steps.py LOG.csv [--events]
"""
import csv
import sys
from datetime import datetime


def seconds(path):
    rows = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            t = datetime.strptime(r["Timestamp"], "%Y.%m.%d_%H.%M.%S")
            rows.setdefault(t, r)
    start, end = min(rows), max(rows)
    out, held, last = [], 0, None
    for s in range(int((end - start).total_seconds()) + 1):
        r = rows.get(datetime.fromtimestamp(start.timestamp() + s))
        if r is None:
            held += 1
            r = last
        out.append(r)
        last = r
    while out and int(out[-1]["DL_bitrate"]) == 0:
        out.pop()
    while out and int(out[0]["DL_bitrate"]) == 0:
        out.pop(0)
    return out, held


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    rows, held = seconds(sys.argv[1])
    if "--events" not in sys.argv:
        print(" ".join(f"{int(r['DL_bitrate'])}:1000" for r in rows))
        print(f"{len(rows)} s, {held} not logged and held", file=sys.stderr)
        return
    kbit = [int(r["DL_bitrate"]) for r in rows]
    for s in range(2, len(rows) - 1):
        a, b = rows[s - 1], rows[s]
        what = [k for k in ("NetworkMode", "CellID") if a[k] != b[k]]
        if what:
            print(s, "+".join(what), f"{a['NetworkMode']}->{b['NetworkMode']}",
                  sum(kbit[s - 2:s]) // 2, sum(kbit[s:s + 2]) // 2)


if __name__ == "__main__":
    main()
