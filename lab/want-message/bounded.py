"""The bounded list's trial: each link and cell, each arm's medians, and the deciding ratios with their 95 % intervals.
docs/design/evidence/list-with-a-bound.md §5.

    python3 lab/want-message/bounded.py ROWS.jsonl [ROWS.jsonl ...] [--all]   # --all keeps the relay's VOID rows
"""
import json
import random
import statistics
import sys
from collections import defaultdict

DRAWS, SEED = 20_000, 1


def counted(r):
    return not (r.get("error") or (r.get("void") and "--all" not in sys.argv) or not r.get("written") or len(r["written"]) > 1
                or r["written"][0]["bytes"] < r["telemetry"]["arrivals"]["bytes"])


def held(r, k):
    """The step's frame had landed before the step began: its wait is the page's, not the link's."""
    to = r["gestures"][k] if isinstance(r["gestures"][k], int) else r["gestures"][k][-1]
    return any(f["i"] == to and f["lastByte"] and f["lastByte"] < r["stepAt"][k] - r["steps"][k] for f in r["landed"])


def measures(r):
    steps = r["steps"]
    written = sum(w["bytes"] for w in r["written"])
    twice = sum(w["bytesTwice"] for w in r["written"])
    frames = {f["i"] for f in r["landed"]}
    named = {i for s in r["gestures"] for i in ([s] if isinstance(s, int) else s)}
    m = {"slowest": max(steps), "sum": sum(steps), "first": r.get("firstPicture") or float("nan"),
         "opening": r["fillMs"] or float("nan"), "x": written / (written - twice),
         "taken": written / r["telemetry"]["arrivals"]["bytes"], "owed": len(named - frames),
         "drops k": sum(b[2] for b in r.get("drops") or []) / 1e3, "held": sum(held(r, k) for k in range(len(steps)))}
    if r["cell"] in ("JUMP", "SMALL"):
        m["jump"] = steps[0]
    if r["cell"] == "SMALL":
        m["refill"] = max(steps[1:])
        m["fill"] = r.get("allViewableMs") or float("nan")
    if r.get("begins"):
        m["U/cwnd"] = statistics.median(u / c for _, _, u, c, *_ in r["begins"][1:] if c) if len(r["begins"]) > 1 else 0
    return m


def interval(num, den):
    rng = random.Random(SEED)
    draws = sorted(statistics.median(rng.choices(num, k=len(num))) / statistics.median(rng.choices(den, k=len(den))) for _ in range(DRAWS))
    return statistics.median(num) / statistics.median(den), draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]


rows = [json.loads(line) for f in sys.argv[1:] if not f.startswith("--") for line in open(f)]
cells, left, dials = defaultdict(lambda: defaultdict(list)), defaultdict(int), defaultdict(int)
for r in rows:
    if not counted(r):
        left[(r["link"], r["cell"], r["arm"])] += 1
        # The server's tally short of what the page took: the visit's first session ended and the page dialled again (§9).
        dials[(r["link"], r["cell"], r["arm"])] += bool(r.get("written") and r["written"][0]["bytes"] < r["telemetry"]["arrivals"]["bytes"])
        continue
    cells[(r["link"], r["cell"])][r["arm"]].append(r)

print("ms, medians over visits; slowest: the cell's slowest step (JUMP's is its jump); held: steps whose frame had landed before")
print("first: the first picture, ms from the page's start; opening: the first window's fill, from its ask")
print("owed: frames the path named and never landed; x: written over distinct; taken: written over the bytes the page took")
for (link, cell), arms in sorted(cells.items()):
    ms = {a: [measures(r) for r in rs] for a, rs in arms.items()}
    for arm, vs in sorted(ms.items()):
        med = {k: statistics.median([v[k] for v in vs]) for k in vs[0] if all(v[k] == v[k] for v in vs)}
        print(f"{link:5} {cell:6} {arm:9} n {len(vs):2} (left out {left[(link, cell, arm)]}, second dials {dials[(link, cell, arm)]}) "
              + " ".join(f"{k} {v:.3f}" if isinstance(v, float) and v < 10 else f"{k} {v:.0f}" for k, v in med.items()))
    # On the merged tree A + 839 runs as A*-bound (§5, *Build needed*).
    if "A*-bound" in ms and "A839" not in ms:
        ms["A839"] = ms["A*-bound"]
    key = {"JUMP": "jump", "SMALL": "refill"}.get(cell, "slowest")
    keys = [key, "sum"] + (["jump", "fill"] if cell == "SMALL" else [])
    base = [a for a in ("A4", "A839") if a in ms]
    if not base:
        continue
    best = min(base, key=lambda a: statistics.median(v[key] for v in ms[a]))
    for num, den, bar in (("L", best, "refuted if low > 1.10"), ("L", "A839", "0.90 (r150 JUMP, BURST)"), ("B", "L", "tie 0.90-1.10"),
                          ("B", "A839", "beats < 0.90"), ("A4", "A839", ""), ("L-bbr", "A839-bbr", "the bbr leg"),
                          ("LR", "L", "refuted unless < 0.90 at r150 JUMP"), ("R", "L", "below 1 on the jump"), ("R", "LR", "over 1 on BURST"),
                          ("LR", best, "")):
        if num in ms and den in ms:
            for q in keys:
                a, b = [v[q] for v in ms[num]], [v[q] for v in ms[den]]
                if all(x == x for x in a + b):
                    ratio, low, high = interval(a, b)
                    print(f"{'':12} {num}/{den} {q}: {ratio:.3f}, 95 % {low:.3f}-{high:.3f}  [{bar}]")
