#!/usr/bin/env python3
"""Reads the stream-for-each-list rows: per cell, link, loss and arm, the stop's wait and the gesture's last list's
lateness up. docs/transport/evidence/list-a-stream-each.md §2.

    python3 lab/want-message/stream_each.py lab/want-message/rows/stream-each.jsonl
"""
import json, math, statistics, sys
from collections import defaultdict

ARM = {"TS": "A", "D": "L", "DS": "S"}
LATE_MS = 30
# A link with no row at 0 %: its one-way delay, which every 0 % cell's median matched to 1 ms.
ONE_WAY_MS = {"r40": 20, "r150": 75, "c725": 13}


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, max(0, math.ceil(q * len(xs)) - 1))] if xs else None


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def loss_of(r):
    if r.get("droppedUp"):
        return "one dropped"
    f = r.get("loss", "").split()
    if not f:
        return "0"
    pc = f[f.index("--loss") + 1]
    return pc + (" ge" if "ge" in f else "")


def last_list_up(r):
    """ms from the page's write of the stop's list to the server's read of it, or None."""
    if not r.get("steps") or not r.get("stepAt"):
        return None
    stop_at = r["stepAt"][-1] + r["steps"][-1]
    wants = [u for u in r.get("up", []) if u[2] == "want" and r["gesturesAt"] <= u[0] < stop_at]
    if not wants:
        return None
    w = wants[-1]
    reads = r.get("listsRead", [])
    if len(w) > 3 and w[3] is not None:
        m = [t for t, first in reads if t >= w[0] - 2 and first == w[3]]
    else:
        m = [t for t, _ in reads if w[0] - 2 <= t <= stop_at]
        m = m[-1:]
    return m[0] - w[0] if m else None


def main(paths):
    rows = [json.loads(l) for p in paths for l in open(p)]
    rows = [r for r in rows if not r.get("error")]
    cells = defaultdict(list)
    for r in rows:
        cells[(r["cell"], r["link"], r.get("fixture", "dbts_b1"), loss_of(r), ARM.get(r["arm"], r["arm"]))].append(r)
    base = {}
    for (cell, link, fx, loss, arm), rs in cells.items():
        if loss == "0" and cell != "TWO":
            ups = [u for u in map(last_list_up, rs) if u is not None]
            if ups:
                base[(link, arm)] = statistics.median(ups)
    print("cell link fixture loss arm | n | stop p50 p75 p90 max (ms) | last list up: base, p50 p90 max (ms), late k/n (95 %)")
    for key in sorted(cells):
        cell, link, fx, loss, arm = key
        rs = cells[key]
        stops = [r["steps"][-1] for r in rs if r.get("steps") and not r.get("stepError")]
        missed = sum(1 for r in rs if r.get("stepError"))
        ups = [u for u in map(last_list_up, rs) if u is not None]
        b = base.get((link, arm), ONE_WAY_MS.get(link) if loss != "one dropped" else None)
        up = ""
        if ups and b is not None:
            late = sum(1 for u in ups if u > b + LATE_MS)
            lo, hi = wilson(late, len(ups))
            up = "%.0f, %.0f %.0f %.0f, late %d/%d (%.0f–%.0f %%)" % (b, pct(ups, .5), pct(ups, .9), max(ups), late, len(ups), 100 * lo, 100 * hi)
        elif ups:
            up = "no base, %.0f %.0f %.0f" % (pct(ups, .5), pct(ups, .9), max(ups))
        stop = " ".join("%d" % pct(stops, q) for q in (.5, .75, .9, 1)) if stops else "–"
        print("%s %s %s %s %s | %d%s | %s | %s" % (cell, link, fx, loss, arm, len(rs), " (%d never shown)" % missed if missed else "", stop, up))


def relay_loss(paths):
    """Per loss setting: the relay's client->server and server->client datagrams lost, of those sent."""
    tally = defaultdict(lambda: [0, 0, 0, 0])
    for r in (json.loads(l) for p in paths for l in open(p)):
        t = (r.get("relayTally") or "").split()
        if "client->server" in t:
            k = tally[loss_of(r)]
            up, down = t.index("client->server"), t.index("server->client")
            k[0] += int(t[up + 2]); k[1] += int(t[up + 4]); k[2] += int(t[down + 2]); k[3] += int(t[down + 4])
    for loss, (us, ul, ds, dl) in sorted(tally.items()):
        print("loss %s: up lost %d of %d (%.2f %%), down lost %d of %d" % (loss, ul, us, 100 * ul / max(1, us), dl, ds))


if __name__ == "__main__":
    relay_loss(sys.argv[1:])
    main(sys.argv[1:])
