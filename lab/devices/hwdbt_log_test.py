#!/usr/bin/env python3
"""hwdbt_log.py's claims on a synthetic log: each run is named by its own decoder's lines, a line on a shared bound or a
release logged after `close()` names no second run, and every rows file is read. Run: python3 lab/devices/hwdbt_log_test.py"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
HW, SW = "c2.qti.av1.decoder", "c2.android.av1.decoder"
failed = 0


def check(ok, what):
    global failed
    print(("ok: " if ok else "FAIL: ") + what)
    failed += not ok


def report(rows_files, log):
    out = subprocess.run([sys.executable, str(HERE / "hwdbt_log.py"), *rows_files, log], capture_output=True, text=True)
    return out.stdout + out.stderr


with tempfile.TemporaryDirectory() as d:
    # Four contiguous runs of 10 s, hardware and software alternating; each run's end is the next one's start.
    arms = ["prefer-hardware", "prefer-software"] * 2
    runs = [{"run": f"r{i}", "arm": a, "startEpochMs": 1e6 + 1e4 * i, "endEpochMs": 1e6 + 1e4 * (i + 1)} for i, a in enumerate(arms)]
    lines = []
    for i, r in enumerate(runs):
        name = HW if r["arm"] == "prefer-hardware" else SW
        start = r["startEpochMs"] / 1000
        lines += [f"{start + 0.5 + k:.3f}  1  2 I CCodec  : [{name}] line {k}" for k in range(3)]
        lines.append(f"{start + 10.2:.3f}  1  2 I CCodec  : [{name}] release")
        if i == 0:
            lines.append(f"{start + 10:.3f}  1  2 I CCodec  : [{name}] on the bound")
    log = Path(d, "logcat.txt")
    log.write_text("\n".join(lines) + "\n")
    rows = [Path(d, "rows-a.jsonl"), Path(d, "rows-b.jsonl")]
    rows[0].write_text(json.dumps({"kind": "round", "rows": runs[:2]}) + "\n")
    rows[1].write_text(json.dumps({"kind": "round", "rows": runs[2:]}) + "\n")

    out = report([rows[0]], log)
    check(f"prefer-hardware: {HW} in 1 runs" in out and f"prefer-software: {SW} in 1 runs" in out and "+" not in out,
          "one rows file: each run named by its own decoder alone, the bound's and the release's lines naming no second")
    out = report([str(p) for p in rows], log)
    check(f"prefer-hardware: {HW} in 2 runs" in out and f"prefer-software: {SW} in 2 runs" in out and "4 runs" in out,
          "two rows files and the log last: all four runs read")

sys.exit(1 if failed else 0)
