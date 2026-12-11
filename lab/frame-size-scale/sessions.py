#!/usr/bin/env python3
"""Each visit's server sessions and their bytes, read again from the servers' logs by time: run.mjs reads only the first
session's end, so a visit the client resumed on a new session (its stall, 3 s of silence) undercounts its bytes. A session
the peer closed ends inside its visit; one the client left ends at the idle timeout, IDLE_S later, in a later visit's time.

    python3 sessions.py rows.jsonl RUN_DIR > rows-sessions.jsonl
"""
import json, re, sys
from datetime import datetime, timedelta

IDLE_S = 30

LOGS = {"P": "parent-4433.log", "AA": "parent-4433.log", "AB": "afbbr-4453.log"}
ends = {}
for name in set(LOGS.values()):
    lines = [re.sub(r"\x1b\[[0-9;]*m", "", l) for l in open(f"{sys.argv[2]}/{name}", errors="replace")]
    for line, after in zip(lines, lines[1:] + [""]):
        if "session path" in line:
            t = datetime.fromisoformat(line.split()[0].rstrip("Z"))
            f = {k: int(v) for k, v in re.findall(r"\b(udp_tx_bytes|lost_bytes)=(\d+)", line)}
            f["left"] = "closed by peer" not in after
            ends.setdefault(name, []).append((t - timedelta(seconds=IDLE_S) if f["left"] else t, f))
rows = [json.loads(l) for l in open(sys.argv[1])]
starts = [datetime.fromisoformat(r["t"].rstrip("Z")) for r in rows] + [datetime.max]
for r, a, b in zip(rows, starts, starts[1:]):
    s = [f for t, f in ends[LOGS[r["label"]]] if a <= t < b]
    print(json.dumps({"round": r["round"], "id": r["id"], "form": r["form"], "cell": r["cell"], "label": r["label"], "sessions": len(s), "left": sum(f["left"] for f in s),
                      "tx": sum(f.get("udp_tx_bytes", 0) for f in s), "lost": sum(f.get("lost_bytes", 0) for f in s)}))
