"""Each visit's connections as the server counts them, from its session log: one JSON line per visit.
  sessions.py OUT      OUT/host/server.out and OUT/<visit number>-<visit>/changes.jsonl, as compose_change.sh leaves them
The server logs a connection when it ends: `packets` is its datagrams sent, `frames` the frames it read for it. A
connection that times out in a visit's first FORCE_STOP_S was left by that visit's force-stop: it is the visit before's."""
import bisect
import datetime
import json
import re
import sys
from pathlib import Path

FORCE_STOP_S = 35
ANSI = re.compile(r"\x1b\[[0-9;]*m")
LINE = re.compile(r"(\S+Z)\s+\w+\s+\S+: (session reads|session path|session ended|session closed by peer) (.*)")


def ended(log):
    frames, sessions = None, []
    for line in open(log):
        m = LINE.match(ANSI.sub("", line))
        if not m:
            continue
        at, what, rest = m.groups()
        fields = dict(re.findall(r"(\w+)=(\S+)", rest))
        if what == "session reads":
            frames = int(fields["hits"]) + int(fields["misses"])
        elif what == "session path":
            ms = datetime.datetime.fromisoformat(at.replace("Z", "+00:00")).timestamp() * 1000
            sessions.append({"at_ms": ms, "packets": int(fields["datagrams_tx"]), "frames": frames, "end": None})
            frames = None
        elif sessions:
            sessions[-1]["end"] = f"{what}: {rest.removeprefix('err=').strip()}"
    return sessions


def main(out):
    visits = sorted(Path(out).glob("*-*/"), key=lambda d: int(d.name.split("-")[0]))
    opens = [next(m["at_ms"] for m in map(json.loads, open(d / "changes.jsonl")) if m["event"] == "open") for d in visits]
    rows = {d.name: [] for d in visits}
    for s in ended(Path(out) / "host/server.out"):
        i = bisect.bisect_right(opens, s["at_ms"]) - 1
        if i > 0 and s["at_ms"] - opens[i] < FORCE_STOP_S * 1000 and "timed out" in (s["end"] or ""):
            i -= 1
        if i >= 0:
            rows[visits[i].name].append({**s, "at_ms": None, "at_s": round((s["at_ms"] - opens[i]) / 1e3, 1)})
    for name, sessions in rows.items():
        sessions = [{k: v for k, v in s.items() if v is not None} for s in sessions]
        print(json.dumps({"visit": name, "packets": sum(s["packets"] for s in sessions), "connections": sessions}))


if __name__ == "__main__":
    main(sys.argv[1])
