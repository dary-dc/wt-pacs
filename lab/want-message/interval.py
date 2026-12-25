"""The floor's rerun: on r150, F2's median wait over F4's, each round's, and its resampled 95 % interval against each bar.
docs/client/evidence/ask-depth-by-link.md §The floor below four, its rerun.

    python3 lab/want-message/interval.py ROWS.jsonl [ROWS.jsonl ...] [--all]   # --all keeps the relay's VOID rows
"""
import json
import random
import statistics
import sys

BARS = {"SCROLL-JUMP": 0.90, "SCROLL": 1.10}
DRAWS, SEED = 20_000, 1


def wait(r):
    return r["steps"][-1] if r["cell"] == "SCROLL-JUMP" else sum(r["steps"])


def counted(r):
    return not (r.get("error") or (r.get("void") and "--all" not in sys.argv) or not r.get("written") or len(r["written"]) > 1
                or r["written"][0]["bytes"] < r["telemetry"]["arrivals"]["bytes"])


rows = [json.loads(line) for f in sys.argv[1:] if not f.startswith("--") for line in open(f)]
rows = [r for r in rows if r["link"] == "r150" and r["cell"] in BARS and r["arm"] in ("F2", "F4")]
for cell, bar in BARS.items():
    kept = [r for r in rows if r["cell"] == cell and counted(r)]
    arms = {a: [wait(r) for r in kept if r["arm"] == a] for a in ("F2", "F4")}
    by_round = {}
    for r in kept:
        by_round.setdefault(r["round"], {})[r["arm"]] = wait(r)
    rounds = " ".join(f"{k}:{v['F2'] / v['F4']:.3f}" for k, v in sorted(by_round.items()) if len(v) == 2)
    ratio = statistics.median(arms["F2"]) / statistics.median(arms["F4"])
    rng = random.Random(SEED)
    draws = sorted(statistics.median(rng.choices(arms["F2"], k=len(arms["F2"])))
                   / statistics.median(rng.choices(arms["F4"], k=len(arms["F4"]))) for _ in range(DRAWS))
    low, high = draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]
    side = "F2's way" if high < bar else "against F2" if low > bar else "not settled"
    print(f"r150 {cell}: n F2 {len(arms['F2'])} F4 {len(arms['F4'])}, left out {sum(r['cell'] == cell for r in rows) - len(kept)}; "
          f"F2/F4 {ratio:.3f}, 95 % {low:.3f}-{high:.3f}, bar {bar}: {side}")
    print(f"  per round {rounds}")
