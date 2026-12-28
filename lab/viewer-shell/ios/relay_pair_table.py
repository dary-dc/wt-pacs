#!/usr/bin/env python3
"""Per arm of ARMS=relay-pair: visits, short visits, sessions, sessions closed with a frame in flight.
   relay_pair_table.py OUT    reads OUT/rows.jsonl and OUT/host/relay-<visit>-<arm>.log
docs/app/evidence/scheme-check-stops-short.md §The relay's rule."""
import json
import re
import sys
from pathlib import Path

LINE = re.compile(r"^\S+ session (\d+) (head of frame|from the server: frame|to the page: frame|ended:)\s*(\d*)")


def in_flight_at_end(log):
    """Sessions that ended while a frame had come from the server and had not all gone to the page."""
    open_frames, sessions, cut = {}, set(), 0
    for line in log.splitlines():
        m = LINE.match(line)
        if not m:
            continue
        session, what, frame = m.groups()
        sessions.add(session)
        frames = open_frames.setdefault(session, set())
        if what.startswith(("from", "head")):
            frames.add(frame)
        elif what.startswith("to"):
            frames.discard(frame)
        elif frames:
            cut += 1
    return len(sessions), cut


def table(out):
    arms = {}
    for row in map(json.loads, (out / "rows.jsonl").read_text().splitlines()):
        arm = row["visit"].rsplit("-", 1)[1]
        result = row["result"]
        received = (result.get("page") or {}).get("received") if isinstance(result, dict) else None
        log = out / "host" / f"relay-{row['round']}-{arm}.log"
        sessions, cut = in_flight_at_end(log.read_text() if log.exists() else "")
        a = arms.setdefault(arm, {"visits": 0, "short": 0, "sessions": 0, "closed_in_flight": 0, "received": []})
        a["visits"] += 1
        a["short"] += received != 56
        a["sessions"] += sessions
        a["closed_in_flight"] += cut
        a["received"].append(received)
    return arms


if __name__ == "__main__":
    print(json.dumps(table(Path(sys.argv[1])), indent=1))
