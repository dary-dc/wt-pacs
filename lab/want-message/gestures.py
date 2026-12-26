#!/usr/bin/env python3
"""The gestures' trial, each link, cell and arm: the stop's wait, bytes up, frames passed over for nothing, frames twice.
docs/design/evidence/list-every-gesture.md §10

  python3 lab/want-message/gestures.py lab/want-message/rows/gestures.jsonl [--steps]
"""
import json
import statistics
import sys
from collections import defaultdict


def passed_over(row):
    """Frames landed after the gestures began, never shown, between the gesture's first and last positions."""
    # Every cell's gestures begin at frame 0.
    stops = [0] + [i for step in row["gestures"] for i in (step if isinstance(step, list) else [step])]
    lo, hi = min(stops), max(stops)
    shown = set(row.get("shown") or [])
    late = [f for f in row.get("landed") or [] if f.get("lastByte") and f["lastByte"] >= row["gesturesAt"]]
    over = [f for f in late if lo <= f["i"] <= hi and f["i"] not in shown]
    return len(over), sum(f["bytes"] or 0 for f in over)


def to_stop_ms(row):
    """From the gesture's first input to the stop's frame shown."""
    return row["stepAt"][-1] + row["steps"][-1] - row["gesturesAt"]


def bytes_up(row):
    return (row["telemetry"] or {}).get("sent", {}).get("bytes", 0) - (row["before"] or {}).get("sent", {}).get("bytes", 0)


def up_rate_kbit(row):
    """The page's bytes up over the gesture, from its first input to the stop's frame shown."""
    ms = to_stop_ms(row)
    return 8 * bytes_up(row) / ms if ms > 0 else None


def twice_landed(row):
    """Frames handed to the page more than once; the server's own tally is not used, since a session left by the arm before
    on the same server can end inside the next visit and be read as its."""
    seen = [f["i"] for f in row.get("landed") or []]
    return len(seen) - len(set(seen))


def relay_up(row):
    t = (row.get("relayTally") or "").split()
    return int(t[t.index("sent") + 1]) if "sent" in t else None


def main():
    rows = [json.loads(line) for line in open(sys.argv[1])]
    cells = defaultdict(list)
    for r in rows:
        cells[(r["link"], r["cell"], r["arm"])].append(r)
    med = lambda xs: statistics.median(xs) if xs else None
    print("link cell arm | visits void miss | stop wait ms (each) | start to stop ms (each) | bytes up | up kbit/s | passed over frames, MB | twice | relay pkts up")
    for (link, cell, arm), rs in sorted(cells.items()):
        counted = [r for r in rs if not r.get("void") and not r.get("error")]
        done = [r for r in counted if not r.get("stepError")]
        misses = len(counted) - len(done)
        waits = [r["steps"][-1] for r in done]
        over = [passed_over(r) for r in counted]
        twice = [twice_landed(r) for r in counted]
        rates = [x for x in (up_rate_kbit(r) for r in done) if x is not None]
        line = (f"{link} {cell} {arm} | {len(rs)} {sum(bool(r.get('void')) for r in rs)} {misses} | {med(waits)} ({','.join(map(str, waits))})"
                f" | {med([to_stop_ms(r) for r in done])} ({','.join(str(to_stop_ms(r)) for r in done)})"
                f" | {med([bytes_up(r) for r in counted])} | {med(rates) and round(med(rates), 1)}"
                f" | {med([o[0] for o in over])}, {med([o[1] for o in over]) and round(med([o[1] for o in over]) / 1e6, 1)}"
                f" | {med([t for t in twice if t is not None])} | {med([x for x in map(relay_up, counted) if x is not None])}")
        print(line)
        if "--steps" in sys.argv and cell == "JUMPS":
            for k in range(len(done[0]["steps"]) if done else 0):
                print(f"    step {k}: median {med([r['steps'][k] for r in done])} ({','.join(str(r['steps'][k]) for r in done)})")
        for r in rs:
            if r.get("error") or r.get("stepError"):
                print(f"    round {r['round']}: {r.get('error') or r.get('stepError')}")


if __name__ == "__main__":
    main()
