#!/usr/bin/env python3
"""The refill run's rule, written before it ran: docs/transport/evidence/refill-when-busy.md §4.

    lab/refill-load/summary.py ROWS.jsonl
"""
import json
import statistics
import sys
from collections import defaultdict

BITE = 0.02  # the bound's extra idle share of a fill that counts as running dry
EDGE_GOODPUT = 0.85  # a session's goodput under today's below this share of N=1's: the host's edge
EDGE_CPU = 1.8  # the server's cores busy, of the two it is pinned to


def idle_share(s, rate_mbit):
    """The share of a session's fill its link carried none of its bytes; QUIC's own overhead included."""
    span = s["span_us"] / 1e6
    return max(0.0, span - s["bytes"] * 8 / (rate_mbit * 1e6)) / span if span > 0 else 0.0


def goodput(s):
    return s["bytes"] * 8 / (s["span_us"] / 1e6) / 1e6


def cells(rows):
    """Each visit by cell and arm; a visit with a session that failed is void, counted in `void` and nothing more."""
    by, void = defaultdict(lambda: defaultdict(list)), defaultdict(int)
    for r in rows:
        ok = [s for s in r["session_rows"] if "error" not in s]
        if len(ok) < len(r["session_rows"]):
            void[(r["cell"], r["sessions"])] += 1
            continue
        by[(r["cell"], r["sessions"])][r["arm"]].append({
            "round": r["round"],
            "errors": len(r["session_rows"]) - len(ok),
            "idle": statistics.median(idle_share(s, r["rate_mbit"]) for s in ok) if ok else None,
            "goodput": statistics.median(goodput(s) for s in ok) if ok else None,
            "cpu": r["server_cpu_s"] / r["wall_s"],
            "dry": r["begun_unsent_0"] / r["begun"] if r["begun"] else 0.0,
        })
    return by, void


def verdict(cells_void):
    by, void = cells_void
    out, first_bite, edge = [], {}, {}
    for cell in sorted({c for c, _ in by}):
        ns = sorted(n for c, n in by if c == cell and by[(c, n)]["today"] and by[(c, n)]["bound"])
        base = statistics.median(v["goodput"] for v in by[(cell, ns[0])]["today"] if v["goodput"])
        for n in ns:
            t, b = by[(cell, n)]["today"], by[(cell, n)]["bound"]
            pairs = {v["round"]: v for v in t}
            delta = [v["idle"] - pairs[v["round"]]["idle"] for v in b if v["round"] in pairs and v["idle"] is not None and pairs[v["round"]]["idle"] is not None]
            d = statistics.median(delta) if delta else None
            gp = statistics.median(v["goodput"] for v in t if v["goodput"])
            cpu = max(statistics.median(v["cpu"] for v in t), statistics.median(v["cpu"] for v in b))
            saturated = gp < EDGE_GOODPUT * base or cpu > EDGE_CPU
            if saturated and cell not in edge:
                edge[cell] = n
            past = cell in edge
            if not past and d is not None and d >= BITE and cell not in first_bite:
                first_bite[cell] = n
            out.append(f"{cell:7} n={n:<4} idle today {statistics.median(v['idle'] for v in t):.3f} bound "
                       f"{statistics.median(v['idle'] for v in b):.3f} delta {d:+.3f} ({sum(x >= BITE for x in delta)}/{len(delta)} rounds)"
                       f" | dry begins bound {statistics.median(v['dry'] for v in b):.2f} today {statistics.median(v['dry'] for v in t):.2f}"
                       f" | goodput today {gp:.1f} Mbit/s | cpu {cpu:.2f}"
                       f" | errors {sum(v['errors'] for v in t + b)}{' | PAST THE EDGE' if past else ''}")
    lowest = [c for c, n in first_bite.items() if n == min(n for cc, n in by if cc == c)]
    if lowest:
        answer = f"needed now ({', '.join(lowest)} at one session)"
    elif first_bite:
        answer = "needed past " + ", ".join(f"{n} sessions on {c}" for c, n in first_bite.items())
    else:
        answer = "not needed below the host's edge"
    out.extend(f"void: {c} n={n}, {k} visits with a failed session" for (c, n), k in sorted(void.items()))
    out.append(f"edge: {edge or 'not reached'}")
    out.append(f"answer: {answer}")
    return out


if __name__ == "__main__":
    rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
    print("\n".join(verdict(cells(rows))))
