#!/usr/bin/env python3
"""Which AV1 decoder the phone's log names during each run of the DBT hardware view's probe.

  usage: hwdbt_log.py ROWS.jsonl [ROWS.jsonl ...] LOGCAT.txt      LOGCAT from `adb logcat -v epoch -d`; docs/decode/hardware.md §23

A line belongs to the run whose [start, end) holds its epoch time on the page's clock (both clocks the phone's); a run's
decoder is the name on most of its lines, so a line left from the run before (a release after `close()`) does not name it.
Prints, per arm, how many runs named each decoder, and runs naming none.
"""
import json
import re
import sys
from collections import Counter, defaultdict

CODEC = re.compile(r"\b(c2\.[\w.]*av1[\w.]*decoder|OMX\.[\w.]*av1[\w.]*|c2\.android\.av1[\w.-]*)", re.IGNORECASE)


def runs(paths):
    """Each run's arm and its start and end, in epoch seconds."""
    out = {}
    for path in paths:
        for line in open(path):
            for r in json.loads(line).get("rows", []):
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


def decoders(by_run, lines):
    """Each run's decoder: the name on most of the lines inside it, or none."""
    counts = defaultdict(Counter)
    for t, name in lines:
        for run, (_, start, end) in by_run.items():
            if start <= t < end:
                counts[run][name] += 1
    return {run: counts[run].most_common(1)[0][0] if counts[run] else "none" for run in by_run}


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    by_run = runs(sys.argv[1:-1])
    lines = sorted(named(sys.argv[-1]))
    tally = defaultdict(Counter)
    for run, name in decoders(by_run, lines).items():
        tally[by_run[run][0]][name] += 1
    for arm, c in sorted(tally.items()):
        print(f"{arm}: " + ", ".join(f"{name} in {n} runs" for name, n in c.most_common()))
    print(f"{len(lines)} log lines name an AV1 decoder; {len(by_run)} runs")


if __name__ == "__main__":
    main()
