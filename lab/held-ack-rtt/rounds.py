#!/usr/bin/env python3
"""The unpatched and the patched server interleaved by round on one emulator, each try through by_case.py:
docs/transport/evidence/held-ack-rtt.md §3. Standard library only.

  rounds.py run --by-case PATH --rounds N --seed S --out DIR -- BY_CASE_RUN_ARGS   (without --url --out --rounds --seed)
  rounds.py read --by-case PATH DIR
"""
import argparse
import json
import os
import random
import statistics
import subprocess
import sys

SERVERS = {"unpatched": 4434, "patched": 4435}
ARMS = ("reconnect", "move")


def order(seed, r):
    return random.Random(seed + r).sample(sorted(SERVERS), len(SERVERS))


def run(a, rest):
    os.makedirs(a.out, exist_ok=True)
    for r in range(a.rounds):
        servers = order(a.seed, r)
        with open(os.path.join(a.out, "rounds.jsonl"), "a") as f:
            f.write(json.dumps({"round": r, "order": servers}) + "\n")
        for s in servers:
            subprocess.run([sys.executable, a.by_case, "run", *rest, "--url", f"https://10.0.2.2:{SERVERS[s]}/",
                            "--rounds", "1", "--seed", str(a.seed + r), "--out", os.path.join(a.out, s, f"r{r}")])


def waits(by_case, d):
    """Each arm's added wait in ms in one round's directory; a failed try waits forever, a void one is left out."""
    out = subprocess.run([sys.executable, by_case, "read", d], capture_output=True, text=True).stdout
    rows = [json.loads(x) for x in out.splitlines() if x.startswith("{")]
    return {x["arm"]: float("inf") if x["failed"] else x["wait"] for x in rows if "try" in x and x["void"] is None}


def summary(diffs):
    return {"n": len(diffs), "median": statistics.median_low(diffs) if diffs else None,
            "range": [min(diffs), max(diffs)] if diffs else None, "diffs": diffs}


def difference(x, y):
    return 0 if x == y == float("inf") else x - y


def read(a):
    with open(os.path.join(a.dir, "rounds.jsonl")) as f:
        rounds = [json.loads(x)["round"] for x in f if x.strip()]
    cells = {(s, r): waits(a.by_case, os.path.join(a.dir, s, f"r{r}")) for r in rounds for s in SERVERS}
    for r in rounds:
        print(json.dumps({"round": r, **{s: cells[(s, r)] for s in SERVERS}}))
    for s in SERVERS:
        diffs = [difference(c["move"], c["reconnect"]) for (x, _), c in cells.items() if x == s and set(ARMS) <= set(c)]
        print(json.dumps({"server": s, "move_less_reconnect": summary(diffs)}))
    for arm in ARMS:
        pairs = [(cells[("patched", r)], cells[("unpatched", r)]) for r in rounds]
        diffs = [difference(p[arm], u[arm]) for p, u in pairs if arm in p and arm in u]
        print(json.dumps({"arm": arm, "patched_less_unpatched": summary(diffs)}))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    rest = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--by-case", required=True)
    r.add_argument("--rounds", type=int, required=True)
    r.add_argument("--seed", type=int, required=True)
    r.add_argument("--out", required=True)
    d = sub.add_parser("read")
    d.add_argument("--by-case", required=True)
    d.add_argument("dir")
    a = p.parse_args(argv[:argv.index("--")] if "--" in argv else argv)
    run(a, rest) if a.cmd == "run" else read(a)


if __name__ == "__main__":
    main()
