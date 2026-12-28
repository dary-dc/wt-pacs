#!/usr/bin/env python3
"""Cell C's read: per server controller the fill, the jump's wait and the bytes its server sent, from viewer_cells.py's
rows and each server's path rows; each controller against `bbr` pair by pair, by the sign rule the cell's page fixes.
lab/phone/README.md §Cell C. Standard library only.

  controllers.py ROWS --path bbr=PATH --path cubic-restart=PATH --path bbr-bound=PATH [--offset SECONDS]
"""
import argparse
import json
import math
import statistics

BASE = "bbr"
HEADER_B = {4: 28, 6: 48}  # IP and UDP headers a datagram by `client_family`: sent-bytes.md's count of a server's IP bytes
KEYS = ("fill, ms", "jump, ms", "sent, MB", "sent / received", "lost / sent")
EARLY_S, LATE_S = 2.0, 10.0  # the host's clock against the laptop's, and the tab's close after the open's end
DELTA = 0.05  # the most a median F or J ratio may exceed 1: the page's §Sitting C rule


def sessions(lines):
    """Each session's start (unix ms) and its last row, from one server process's path rows."""
    out = {}
    for line in lines:
        r = json.loads(line)
        s = out.setdefault(r["session_id"], {"start": r["unix_ms"], "last": r})
        s["start"] = min(s["start"], r["unix_ms"])
        if r["t_ms"] >= s["last"]["t_ms"]:
            s["last"] = r
    return list(out.values())


def sent(opens, server, offset_s=0.0):
    """Each open's (sent IP bytes, lost bytes) summed over the sessions that started inside it, and the sessions no open holds;
    offset_s is the host's clock minus the laptop's."""
    totals, orphans = {id(o): [0, 0] for o in opens}, 0
    for s in server:
        at = s["start"] / 1000 - offset_s
        owner = next((o for o in opens if o["at"] - EARLY_S <= at <= o["at"] + o.get("seconds", 0) + LATE_S), None)
        if owner is None:
            orphans += 1
            continue
        last = s["last"]
        totals[id(owner)][0] += last["sent_bytes"] + HEADER_B[last["client_family"]] * last["sent_packets"]
        totals[id(owner)][1] += last["lost_bytes"]
    return totals, orphans


def median(values):
    kept = [v for v in values if v is not None]
    return statistics.median(kept) if kept else None


def jump_ms(row):
    phase = next((ph for ph in row.get("phases") or [] if ph.get("during")), None)
    steps = row["report"]["steps"][phase["from"]:phase["to"]] if phase else []
    return steps[0][2] if steps else None


def measures(row, totals):
    out_b, lost_b = totals.get(id(row), (0, 0))
    received = (row["report"].get("view") or {}).get("bytes")
    return dict(zip(KEYS, (row["report"].get("fillMs"), jump_ms(row), out_b / 1e6 if out_b else None,
                           out_b / received if out_b and received else None, lost_b / out_b if out_b else None)))


def least_wins(n, alpha=0.025):
    """The fewest of n pairs one way that a one-sided sign test at alpha calls a difference; None when n cannot."""
    for k in range(n + 1):
        if sum(math.comb(n, j) for j in range(k, n + 1)) / 2 ** n <= alpha:
            return k
    return None


def verdict(ratios):
    """`lower` or `higher` than bbr when enough pairs agree, else `no difference shown at n`."""
    n, k = len(ratios), least_wins(len(ratios))
    if k is not None and sum(r < 1 for r in ratios) >= k:
        return "lower"
    if k is not None and sum(r > 1 for r in ratios) >= k:
        return "higher"
    return f"no difference shown at {n}"


def read(rows, paths, offset_s=0.0):
    opens = [r for r in rows if r.get("kind") == "open" and r.get("cell") == "C" and r["arm"] == "jump"]
    measured, orphans = {}, {}
    for name, lines in paths.items():
        mine = [r for r in rows if r.get("kind") == "open" and r["origin"] == name]
        totals, orphans[name] = sent(mine, sessions(lines), offset_s)
        measured.update({(r["pair"], name): measures(r, totals) for r in opens if r["origin"] == name and r["ok"]})
    out = {"failed opens": sum(not r["ok"] for r in opens), "sessions outside every open": orphans, "controllers": {}, "against bbr": {}}
    names = sorted({r["origin"] for r in opens})
    for name in names:
        mine = [m for (_, n), m in measured.items() if n == name]
        failed = sum(not r["ok"] for r in opens if r["origin"] == name)
        out["controllers"][name] = {"opens": len(mine), "failed opens": failed, **{k: median([m[k] for m in mine]) for k in KEYS}}
    pairs = sorted({p for p, _ in measured})
    for name in (n for n in names if n != BASE):
        side = {}
        for k in ("fill, ms", "jump, ms", "sent / received"):
            ratios = [measured[p, name][k] / measured[p, BASE][k] for p in pairs
                      if (p, BASE) in measured and (p, name) in measured and measured[p, name][k] and measured[p, BASE][k]]
            mid = median(ratios)
            side[k] = {"pairs": len(ratios), "below 1": sum(r < 1 for r in ratios), "above 1": sum(r > 1 for r in ratios),
                       "median ratio": mid, "within 1 + delta": mid is not None and mid <= 1 + DELTA, "verdict": verdict(ratios)}
        out["against bbr"][name] = side
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("rows")
    p.add_argument("--path", action="append", default=[], help="NAME=FILE, a server's path rows by its --origin name")
    p.add_argument("--offset", type=float, default=0.0, help="the host's clock minus the laptop's, seconds")
    a = p.parse_args(argv)
    with open(a.rows) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    paths = {}
    for spec in a.path:
        name, _, file = spec.partition("=")
        with open(file) as f:
            paths[name] = [line for line in f if line.strip()]
    print(json.dumps(read(rows, paths, a.offset), indent=1))


if __name__ == "__main__":
    main()
