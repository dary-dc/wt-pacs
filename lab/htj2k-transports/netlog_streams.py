#!/usr/bin/env python3
"""Each media stream of a visit's WebTransport session, out of Chrome's net log: one TSV line a stream.

    python3 lab/htj2k-transports/netlog_streams.py NETLOG.json[.gz] [...] > streams.tsv

Times are ms from the session's READY; `bytes` is the stream's highest offset received, `reset_at` the size the
server's reset gave. docs/transport/evidence/a-jump-during-a-fill.md §7
"""
import collections
import gzip
import json
import sys
from pathlib import Path


def load(path):
    text = (gzip.open if path.endswith(".gz") else open)(path, "rt").read()
    try:
        return json.loads(text)
    except json.JSONDecodeError:  # a browser killed mid-write leaves the array open
        return json.loads(text.rstrip().rstrip(",") + "]}")


def streams(path):
    log = load(path)
    name = {v: k for k, v in log["constants"]["logEventTypes"].items()}
    by_source = collections.defaultdict(list)
    for e in log["events"]:
        by_source[e["source"]["id"]].append(e)
    received = "QUIC_SESSION_STREAM_FRAME_RECEIVED"
    session = max(by_source.values(), key=lambda events: sum(name[e["type"]] == received for e in events))
    t0 = next(int(e["time"]) for e in session if name[e["type"]] == "QUIC_SESSION_WEBTRANSPORT_SESSION_READY")
    out = {}
    for e in session:
        n, p, t = name[e["type"]], e.get("params", {}), int(e["time"]) - t0
        sid = p.get("stream_id")
        # Server-initiated unidirectional streams past HTTP/3's control and QPACK streams carry the media.
        if sid is None or sid % 4 != 3 or sid < 7:
            continue
        s = out.setdefault(sid, {"first": None, "last": None, "bytes": 0, "fin": False, "stop": None, "reset": None, "reset_at": None})
        if n == received:
            s["first"] = t if s["first"] is None else s["first"]
            s["last"] = t
            s["bytes"] = max(s["bytes"], p.get("offset", 0) + p.get("length", 0))
            s["fin"] = s["fin"] or bool(p.get("fin"))
        elif n == "QUIC_SESSION_STOP_SENDING_FRAME_SENT":
            s["stop"] = t
        elif n == "QUIC_SESSION_RST_STREAM_FRAME_RECEIVED":
            s["reset"], s["reset_at"] = t, p.get("offset")
    return out


def main(paths):
    cols = ["first", "last", "bytes", "fin", "stop", "reset", "reset_at"]
    print("\t".join(["visit", "stream", *cols]))
    for path in paths:
        visit = Path(path).name.split(".netlog")[0]
        for sid, s in sorted(streams(path).items()):
            print("\t".join([visit, str(sid), *("" if s[c] is None else str(s[c]) for c in cols)]))


if __name__ == "__main__":
    main(sys.argv[1:])
