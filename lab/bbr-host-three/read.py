#!/usr/bin/env python3
"""One BBR-HOST-THREE job read by its rule (docs/transport/bbr-cost.md §BBR-HOST-THREE): each arm against B per cell, the
sessions' wire, the fairness flow.

  read.py PLACED HOST_FILES    PLACED: lab/net-client/assign.py's output; HOST_FILES: the job's results/<id>/files
"""
import json
import random
import re
import statistics
import sys
from pathlib import Path

DRAWS = 5000
GUARD = 0.10
NOISY = 1.5
BLOWN = 1_000_000
TCP = re.compile(r"tcp cell=(\w+) goodput_mbps=(\S+)")


def reading(check):
    """(cell, value) of a placed check that passed, or None: J1, J3 the jump; F, FT the fill (ms); T the flow (Mbit/s)."""
    if check.get("exit") != "0" or "arm" not in check:
        return None
    tcp = next((TCP.match(line) for line in check["lines"] if TCP.match(line)), None)
    if tcp and tcp[1] == "T":
        return ("T", float(tcp[2])) if tcp[2] != "none" else None
    jump = check.get("jump")
    if not jump:
        return None
    cell = "FT" if tcp else jump["cell"]
    value = jump.get("jumpMs") if cell in ("J1", "J3") else jump.get("fillMs")
    return (cell, value) if isinstance(value, (int, float)) else None


def flow_beside(check):
    """The flow's goodput (Mbit/s) beside an FT visit that passed, or None."""
    tcp = next((TCP.match(line) for line in check["lines"] if TCP.match(line)), None)
    return float(tcp[2]) if tcp and tcp[1] == "FT" and tcp[2] != "none" and check.get("exit") == "0" and "arm" in check else None


def ratio(xs, bs, seed):
    """median(xs) / median(bs) and its 95 % bootstrap interval."""
    rng = random.Random(seed)
    point = statistics.median(xs) / statistics.median(bs)
    draws = sorted(statistics.median(rng.choices(xs, k=len(xs))) / statistics.median(rng.choices(bs, k=len(bs))) for _ in range(DRAWS))
    return point, draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]


def verdict(point, lo, hi):
    if (lo > 1 or hi < 1) and abs(point - 1) > GUARD:
        return "worse" if point > 1 else "better"
    return "not decided"


def noisy(rows):
    """True when one arm's block medians of this cell spread more than NOISY."""
    blocks = {}
    for block, value in rows:
        blocks.setdefault(block, []).append(value)
    medians = [statistics.median(v) for v in blocks.values()]
    return len(medians) > 1 and min(medians) > 0 and max(medians) / min(medians) > NOISY


def sessions(files):
    """[(arm, session totals)] from each slot's kept path rows: the closing row's counters, the session's start and the widest window."""
    out = []
    for slot in sorted(Path(files).glob("slot-*-*")):
        arm = slot.name.split("-", 2)[2]
        path = Path(slot, "server.jsonl")
        rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []
        widest = {}
        for row in rows:
            widest[row["session_id"]] = max(widest.get(row["session_id"], 0), row["cwnd"])
        out += [(arm, {"at": row["unix_ms"] - row["t_ms"], "sent": row["sent_bytes"], "lost": row["lost_bytes"], "lost_packets": row["lost_packets"],
                       "events": row["congestion_events"], "widest": widest[row["session_id"]]}) for row in rows if row.get("closed")]
    return out


def visits(placed, files, margin_ms=1000):
    """{(arm, cell): [a visit's wire]}: every session that started within a placed check's stamps (`margin_ms` either side, the
    two clocks' offset) summed into that check; a session in no check is counted under (arm, None)."""
    found = {}
    by_check = {}
    for arm, s in sessions(files):
        check = next((c for c in placed if c.get("arm") == arm and c["t0"] - margin_ms <= s["at"] <= c["t1"] + margin_ms), None)
        cell = (reading(check) or (None,))[0] if check else None
        if check is None or cell is None:
            found.setdefault((arm, None), []).append(s)
            continue
        v = by_check.setdefault(id(check), {"arm": arm, "cell": cell, "sent": 0, "lost": 0, "lost_packets": 0, "events": 0, "widest": 0, "sessions": 0})
        for k in ("sent", "lost", "lost_packets", "events"):
            v[k] += s[k]
        v["widest"], v["sessions"] = max(v["widest"], s["widest"]), v["sessions"] + 1
    for v in by_check.values():
        found.setdefault((v["arm"], v["cell"]), []).append(v)
    return found


def main(argv):
    placed = [json.loads(line) for line in open(argv[0]) if line.strip()]
    arms = list(dict.fromkeys(c["arm"] for c in placed if "arm" in c))
    cells = {}
    for c in placed:
        r = reading(c)
        if r:
            cells.setdefault(r[0], {}).setdefault(c["arm"], []).append((c["block"], r[1]))
    failed = [c for c in placed if "arm" in c and c.get("exit") != "0"]
    print(f"placed {sum('arm' in c for c in placed)} of {len(placed)}; failed placed checks {len(failed)}: "
          + "; ".join(f"{c['arm']} {next((l for l in c['lines'] if 'rror' in l or 'tcp' in l), c['lines'][-1] if c['lines'] else '')[:100]}" for c in failed))
    for cell in ("J1", "J3", "F", "FT"):
        by = cells.get(cell, {})
        print(f"\n{cell} (ms): " + ", ".join(f"{a} n={len(by.get(a, []))} median={statistics.median([v for _, v in by[a]]) if by.get(a) else '-'}"
                                          + (" NOISY" if by.get(a) and noisy(by[a]) else "") for a in arms))
        base = [v for _, v in by.get("B", [])]
        for seed, arm in enumerate(a for a in arms if a != "B"):
            xs = [v for _, v in by.get(arm, [])]
            if len(xs) < 2 or len(base) < 2:
                print(f"  {arm}/B: too few")
                continue
            p, lo, hi = ratio(xs, base, seed)
            word = "noisy, no verdict" if noisy(by[arm]) or noisy(by["B"]) else verdict(p, lo, hi)
            print(f"  {arm}/B {p:.2f} [{lo:.2f}-{hi:.2f}] {word}")
    alone = [v for arm in cells.get("T", {}).values() for _, v in arm]
    print(f"\nflow alone (T): n={len(alone)} median={statistics.median(alone) if alone else '-'} Mbit/s")
    for arm in arms:
        beside = [g for c in placed if c.get("arm") == arm and (g := flow_beside(c)) is not None]
        if beside and alone:
            print(f"  beside {arm}: n={len(beside)} median={statistics.median(beside):.2f} Mbit/s, {statistics.median(beside) / statistics.median(alone):.2f} of alone")
    wire = visits(placed, argv[1])
    print("\nwire per visit (MB; median and range), by arm and cell; sessions in no placed check counted apart:")
    for arm in arms:
        for cell in ("J1", "J3", "F", "FT", None):
            v = wire.get((arm, cell), [])
            if not v:
                continue
            if cell is None:
                print(f"  {arm} outside a placed check: {len(v)} sessions, sent {sum(x['sent'] for x in v) / 1e6:.2f} MB")
                continue
            med = lambda k: statistics.median(x[k] for x in v) / 1e6
            rng = lambda k: f"{min(x[k] for x in v) / 1e6:.2f}-{max(x[k] for x in v) / 1e6:.2f}"
            print(f"  {arm} {cell}: n={len(v)} sent {med('sent'):.2f} ({rng('sent')}) lost {med('lost'):.3f} ({rng('lost')}) "
                  f"blown {sum(x['lost'] > BLOWN for x in v)} widest {med('widest'):.3f} ({rng('widest')}) events {statistics.median(x['events'] for x in v)}")

if __name__ == "__main__":
    main(sys.argv[1:])
