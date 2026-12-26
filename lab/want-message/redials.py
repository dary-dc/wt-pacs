"""Each session in a server log under quinn's STREAM trace: when the CONNECT came, when its 200 response was first sent, and
the media bytes sent between. docs/design/evidence/list-opening-redials.md"""
import re
import sys
from datetime import datetime, timezone

ANSI = re.compile(r"\x1b\[[0-9;]*m")


def at(line):
    return datetime.fromisoformat(line[:26]).timestamp()


def sessions(path):
    s = None
    for raw in open(path, errors="replace"):
        line = ANSI.sub("", raw)
        if "wtransport::driver::worker: Started" in line:
            if s:
                yield s
            s = {"start": at(line), "connect": None, "begun": None, "response": None, "before": 0}
        elif s is None:
            continue
        elif s["connect"] is None and "Headers: Head" in line:
            s["connect"] = at(line)
        elif s["begun"] is None and "frame begun" in line:
            s["begun"] = at(line)
        elif " STREAM id=" in line and s["connect"] and s["response"] is None:
            if "client bidirectional stream 0 " in line:
                s["response"] = at(line)
            elif "server unidirectional" in line:
                s["before"] += int(re.search(r" len=(\d+)", line).group(1))
    if s:
        yield s


for path in sys.argv[1:]:
    for s in sessions(path):
        ms = lambda k: None if s[k] is None or s["connect"] is None else round(1000 * (s[k] - s["connect"]))
        print(f"{path.split('/')[-1]} {datetime.fromtimestamp(s['start'], timezone.utc):%H:%M:%S} begun +{ms('begun')} ms"
              f" response +{ms('response')} ms, media before it {s['before']} B")
