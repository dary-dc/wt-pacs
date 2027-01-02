"""SMALL's visits on file, by link and arm: the jump, every frame viewable, and what the model may have left out.

python3 -I rows.py ROWS.jsonl [...]   (the trials' `against-today.jsonl`, `lists-only-against-today.jsonl`)
"""
import json
import re
import statistics
import sys
from collections import defaultdict


def visit(r):
    at = r["gesturesAt"]
    landed = sorted((f["lastByte"], f["i"]) for f in r["landed"] if f.get("lastByte"))
    first = min(t for t, _ in landed)
    got = next((t for t, i in landed if i == 599 and t >= at), None)
    ahead = sum(1 for t, i in landed if at <= t < (got or 0))
    before = sum(1 for t, i in landed if t < at)
    over = re.search(r"server->client sent (\d+) lost \d+ overflowed (\d+)", r["relayTally"])
    end = at + r["allViewableMs"] - (at - r["pageAt"]) if r.get("allViewableMs") else None
    idle = sum(b - a for a, b in r.get("idle", []) if end is None or a < end)
    return {
        "jump": r["steps"][0],
        "all": r.get("allViewableMs"),
        "jumpAfterFirst": at - first,
        "before": before,
        "ahead": ahead,
        "sent": int(over.group(1)) if over else None,
        "overflow": int(over.group(2)) if over else None,
        "cwnd": r["path"].get("cwnd"),
        "rtt": r["path"].get("rtt_us", 0) / 1000,
        "bytes": r["telemetry"]["arrivals"]["bytes"] / 30_000_000,
        "idle": idle,
        "ups": len(r.get("up", [])),
        "lastFrame": max(t for t, _ in landed) - first,
    }


def main(paths):
    cells = defaultdict(list)
    for p in paths:
        for line in open(p):
            r = json.loads(line)
            if r.get("cell") != "SMALL" or r.get("void"):
                continue
            cells[(p.split("/")[-1], r["link"], r["arm"])].append(visit(r))
    keys = ["jump", "all", "lastFrame", "jumpAfterFirst", "before", "ahead", "overflow", "sent", "cwnd", "rtt", "bytes", "idle", "ups"]
    print("file link arm n " + " ".join(keys) + "   (medians; jump ms with min-max)")
    for (f, link, arm), vs in sorted(cells.items()):
        med = lambda k: statistics.median(v[k] for v in vs if v[k] is not None) if any(v[k] is not None for v in vs) else None
        js = sorted(v["jump"] for v in vs)
        row = " ".join(f"{k}={med(k):.3g}" if med(k) is not None else f"{k}=-" for k in keys)
        print(f"{f} {link} {arm} n={len(vs)} {row} jumps[{js[0]:.0f}..{js[-1]:.0f}]")


if __name__ == "__main__":
    main(sys.argv[1:])
