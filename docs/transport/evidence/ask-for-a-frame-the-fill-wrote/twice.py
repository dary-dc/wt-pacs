"""Frames the loopback relay passed twice, read from its log: docs/transport/evidence/ask-for-a-frame-the-fill-wrote.md
  twice.py relay.log server.out              by relay session, beside the frames the server's fill wrote
  twice.py relay.log path.jsonl visits.txt   by visit of the count rerun: arm, frames twice, bytes over the series
"""
import collections
import json
import re
import sys

SERIES_BYTES = 67_812_443


def sessions(log):
    by = collections.defaultdict(lambda: {"whole": collections.Counter(), "asks": set(), "span": [None, None]})
    for line in open(log):
        m = re.match(r"(\d+\.\d+) session (\d+) (.*)", line.strip())
        if not m:
            continue
        t, s = float(m[1]), by[int(m[2])]
        s["span"] = [s["span"][0] or t, t]
        if frame := re.match(r"from the server: frame (\d+)", m[3]):
            s["whole"][int(frame[1])] += 1
        elif "request_frame" in m[3]:
            s["asks"].add(json.loads(m[3][m[3].index("{"):])["frame"])
    return by


def twice(s):
    return sorted(f for f, n in s["whole"].items() if n > 1)


def by_session(log, server_out):
    wrote = [int(k) for k in re.findall(r"fill_misses=(\d+)", open(server_out).read())]
    for (n, s), k in zip(sorted(sessions(log).items()), wrote):
        asked = sorted(f for f in s["asks"] if f < k)
        print(n, "fill wrote", k, "twice", twice(s), "asked under k", asked)


def by_visit(log, path_jsonl, visits_txt):
    by = sessions(log)
    samples = [json.loads(l) for l in open(path_jsonl) if l.strip()]
    for line in open(visits_txt):
        n, arm, first, last, ranked = line.split()
        mine = [by[i] for i in range(int(first), int(last) + 1) if i in by]
        frames = sum(len(twice(s)) for s in mine)
        sent = {}
        for s in mine:
            lo, hi = s["span"][0] * 1000 - 1000, s["span"][1] * 1000 + 1000
            for p in samples:
                if lo <= p["unix_ms"] <= hi:
                    sent[p["session_id"]] = max(sent.get(p["session_id"], 0), p["sent_bytes"])
        print(n, arm, "sessions", len(mine), "twice", frames, "bytes %.3f" % (sum(sent.values()) / SERIES_BYTES), "ranked up", ranked)


if __name__ == "__main__":
    (by_visit if len(sys.argv) == 4 else by_session)(*sys.argv[1:])
