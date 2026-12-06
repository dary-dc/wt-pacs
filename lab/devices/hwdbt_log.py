#!/usr/bin/env python3
"""Which AV1 decoder the phone's log names during each run of the DBT hardware view's probe.

  usage: hwdbt_log.py ROWS.jsonl LOGCAT.txt      LOGCAT from `adb logcat -v epoch -d`; docs/decode/hardware.md §23

A line is attributed to a run when its epoch time falls between the run's start and end on the page's clock; the two
clocks are the phone's own, so no offset is needed. Prints, per arm, how many runs named each decoder, and runs naming none.
"""
import json
import re
import sys
from collections import Counter, defaultdict

CODEC = re.compile(r"\b(c2\.[\w.]*av1[\w.]*decoder|OMX\.[\w.]*av1[\w.]*|c2\.android\.av1[\w.-]*)", re.IGNORECASE)


def runs(path):
    """Each run's arm and its start and end, in epoch seconds."""
    out = {}
    for line in open(path):
        row = json.loads(line)
        for r in row.get("rows", []):
            if "startEpochMs" in r:
                out[r["run"]] = (r["arm"], r["startEpochMs"] / 1000, r["endEpochMs"] / 1000)
    return out


def named(log):
    """(epoch seconds, decoder name) for each log line naming an AV1 decoder."""
    for line in open(log, errors="replace"):
        head = line.split(None, 1)
        m = CODEC.search(line)
        if m and head:
            try:
                yield float(head[0]), m.group(1)
            except ValueError:
                continue


def main():
    by_run = runs(sys.argv[1])
    lines = sorted(named(sys.argv[2]))
    names = defaultdict(set)
    for t, name in lines:
        for run, (_, start, end) in by_run.items():
            if start <= t <= end:
                names[run].add(name)
    tally = defaultdict(Counter)
    for run, (arm, _, _) in by_run.items():
        tally[arm][" + ".join(sorted(names[run])) or "none"] += 1
    for arm, c in sorted(tally.items()):
        print(f"{arm}: " + ", ".join(f"{name} in {n} runs" for name, n in c.most_common()))
    print(f"{len(lines)} log lines name an AV1 decoder; {len(by_run)} runs")


if __name__ == "__main__":
    main()
