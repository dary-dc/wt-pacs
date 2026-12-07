#!/usr/bin/env python3
"""A device log made for the dry run from DIR/chromium.jsonl's real spans: what a phone that took the hardware decoder for every
load but prefer-software's would print, and between each two loads a planted software line that must count for neither.

usage: record_log.py DIR   writes DIR/logcat.txt and DIR/expected.json (each load's decoder as made, and the planted lines)
"""
import json
import sys
from pathlib import Path


def line(ms, text):
    return f"  {ms / 1000:.3f}  4321  4400 I CCodec  : {text}"


folder = Path(sys.argv[1])
rows = [json.loads(r) for r in (folder / "chromium.jsonl").read_text().splitlines()]
lines, expected, planted = [], [], 0
for i, row in enumerate(rows):
    software = row.get("accel") == "prefer-software"
    mid = (row["wallStart"] + row["wallEnd"]) / 2
    lines.append(line(mid, "unrelated: buffer pool resized"))
    if not software:
        lines.append(line(mid, "setting up 'c2.qti.av1.decoder'"))
    expected.append("none named" if software else "hardware")
    if i + 1 < len(rows):
        gap = (row["wallEnd"], rows[i + 1]["wallStart"])
        assert gap[1] - gap[0] >= 2, f"no gap between loads {i} and {i + 1}: {gap}"
        lines.append(line(sum(gap) / 2, "Created component [c2.android.av1.decoder]"))
        planted += 1
(folder / "logcat.txt").write_text("\n".join(lines) + "\n")
(folder / "expected.json").write_text(json.dumps({"decoders": expected, "planted": planted}) + "\n")
