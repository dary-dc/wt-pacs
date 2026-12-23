#!/usr/bin/env python3
"""Each visit's shaper drops against the packets quinn sent that never crossed it.
docs/transport/evidence/late-quic-start.md §18

    python3 lab/wt-start-mode/shaper_drops.py ROWS.jsonl TRACE_DIR   # markdown on stdout
"""
import gzip
import json
import statistics
import sys
from pathlib import Path

GSO_SEND_MAX = 24


def visit(row, samples):
    """quinn's sent and lost at its last sample before the counters' read (the page's end), and the shaper's count."""
    read_at = row["dial"] + row["end"]
    before = [s for s in samples if s["unix_ms"] <= read_at] or [{"sent_packets": 0}]
    shaper = row["counters"]["server->client"]
    crossed = shaper[-1]["packets"]
    sends_dropped = shaper[-1]["dropped"]
    never_crossed = before[-1]["sent_packets"] - crossed
    return {"arm": row["arm"], "sends_dropped": sends_dropped, "never_crossed": never_crossed,
            "lost": samples[-1]["lost_packets"], "sent": before[-1]["sent_packets"],
            "per_send": never_crossed / sends_dropped if sends_dropped else None}


def trace_of(row, trace_dir):
    name = f"{row['cell']}-{row['run']}-r{row['round']}-{row['arm']}-{row['kind']}.path.jsonl.gz"
    with gzip.open(Path(trace_dir) / name, "rt") as f:
        return [json.loads(line) for line in f]


def table(visits):
    out = ["| arm | visits with a drop | sends dropped, median | packets never crossed, median (range) | "
           "of those sent | a dropped send, packets: median (range) | over 24 | quinn's lost − never crossed, median |",
           "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for arm in sorted({v["arm"] for v in visits}):
        mine = [v for v in visits if v["arm"] == arm and v["sends_dropped"]]
        if not mine:
            continue
        nc = [v["never_crossed"] for v in mine]
        per = [v["per_send"] for v in mine]
        share = statistics.median(v["never_crossed"] / v["sent"] for v in mine)
        out.append(f"| {arm} | {len(mine)} | {statistics.median(v['sends_dropped'] for v in mine):g} | "
                   f"{statistics.median(nc):g} ({min(nc)}–{max(nc)}) | {share:.1%} | "
                   f"{statistics.median(per):.1f} ({min(per):.1f}–{max(per):.1f}) | {sum(p > GSO_SEND_MAX for p in per)} | "
                   f"{statistics.median(v['lost'] - v['never_crossed'] for v in mine):g} |")
    return "\n".join(out)


def main(rows_path, trace_dir):
    rows = [json.loads(line) for line in open(rows_path)]
    print(table([visit(r, trace_of(r, trace_dir)) for r in rows]))


if __name__ == "__main__":
    main(*sys.argv[1:3])
