#!/usr/bin/env python3
"""The rows against the predictions, per arm: docs/client/evidence/nearby-small-window.md §Results

  python3 lab/viewer/small-window/summary.py ROWS.jsonl
"""
import json
import sys
from collections import defaultdict

rows = [json.loads(line) for line in open(sys.argv[1])]
arms = defaultdict(list)
for r in rows:
    arms[(r["label"].split(" run ")[0], r["client"], r["held"])].append(r)

print("| arm | client | window | runs | held = decoded part | coming | failed | link frames a run | from cache a run | lossless kept | loop skipped | steps > 50 ms | slowest step ms |")
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for (arm, client, held), rs in sorted(arms.items()):
    runs = sorted({r["label"] for r in rs})
    gestures = [r for r in rs if "held_is_expected" in r]
    per_run = lambda k: sorted(sum(r.get(k, 0) for r in rs if r["label"] == run) for run in runs)
    steps = [r for r in gestures if r.get("steps")]
    print(f"| {arm} | {client} | {held} | {len(runs)} | {sum(r['held_is_expected'] for r in gestures)} of {len(gestures)} "
          f"| {sum(r.get('coming', 0) for r in rs)} | {sum(r.get('failed', 0) + r.get('errors', 0) + bool(r.get('run_failed')) for r in rs)} "
          f"| {per_run('link_frames')} | {per_run('from_cache')} "
          f"| {sum(r.get('quality') == 'lossless' for r in rs)} of {sum('quality' in r for r in rs)} "
          f"| {sum(r.get('skipped_near_loop', 0) for r in rs)} "
          f"| {sum(r['steps_over_50ms'] for r in steps)} of {sum(r['steps_painted'] for r in steps)} | {max((r['slowest_step_ms'] or 0) for r in steps)} |")
