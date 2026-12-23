#!/usr/bin/env python3
"""plan.json as the workflow's matrix: `mode=` and `matrix=` lines for $GITHUB_OUTPUT, one job per cell. lab/fast-link/README.md

    python3 lab/fast-link/plan.py [PLAN]
"""
import json
import sys
from pathlib import Path

MINUTES = {"smoke": 30, "counted": 90}


def jobs(plan):
    mode, common = plan["mode"], ["--seed", plan["seed"], "--page", plan["page"]]
    if mode == "off":
        return []
    if mode == "smoke":
        return [{"name": f"{c} smoke", "args": ["--cell", c, "--smoke", *common]} for c in plan["cells"]]
    if mode == "counted":
        return [{"name": f"{c} run {plan['run']}", "args": ["--cell", c, "--run", plan["run"], *common]} for c in plan["cells"]]
    raise SystemExit(f"plan.json: mode {mode!r}: off, smoke or counted")


def main(path):
    plan = json.loads(Path(path).read_text())
    include = [{**j, "args": " ".join(j["args"]), "minutes": MINUTES[plan["mode"]]} for j in jobs(plan)]
    print(f"mode={plan['mode']}")
    print("matrix=" + json.dumps({"include": include or [{"name": "none", "args": "", "minutes": 1}]}))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("plan.json"))
