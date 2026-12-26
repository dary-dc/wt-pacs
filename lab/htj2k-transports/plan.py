#!/usr/bin/env python3
"""plan.json as the workflow's matrix: `mode=` and `matrix=` lines for $GITHUB_OUTPUT, one job per form (and per run
label when counted; per mutant, on the first form, under mutants), each with the plan's `args` too; a plan's `rounds` (counted),
`mutants` (a name, or `{mutate, args, form}` whose args come first, so its `--arms` wins, on `form` or the first) and `minutes` replace the defaults. lab/htj2k-transports/README.md

    python3 lab/htj2k-transports/plan.py [PLAN]
"""
import json
import sys
from pathlib import Path

MUTANTS = ["cubic", "ge-r-100", "one-direction-log", "no-force-quic", "await-restored", "digest"]
MINUTES = {"smoke": 40, "pilot": 60, "mutants": 35, "counted": 180}


def jobs(plan):
    mode, forms, page = plan["mode"], plan["forms"], ["--page", plan["page"], *plan.get("args", [])]
    if mode == "off":
        return []
    if mode == "smoke":
        return [{"name": f"{f} smoke", "args": ["--form", f, "--pilot", "--run", "smoke", "--rounds", "1", *page]} for f in forms]
    if mode == "pilot":
        return [{"name": f"{f} pilot", "args": ["--form", f, "--pilot", *page]} for f in forms]
    if mode == "mutants":
        mutants = [{"mutate": m, "args": ["--mutate", m]} if isinstance(m, str) else m for m in plan.get("mutants", MUTANTS)]
        return [{"name": f"{m.get('form', forms[0])} {m['mutate']}",
                 "args": ["--form", m.get("form", forms[0]), "--rounds", "1", *m["args"], *page]} for m in mutants]
    if mode == "counted":
        return [{"name": f"{f} run {r}", "args": ["--form", f, "--run", r, "--timeouts", plan["timeouts"], *page,
                                                       *(["--rounds", str(plan["rounds"])] if "rounds" in plan else [])]}
                for f in forms for r in plan["runs"]]
    raise SystemExit(f"plan.json: mode {mode!r}: off, smoke, pilot, mutants or counted")


def main(path):
    plan = json.loads(Path(path).read_text())
    include = [{**j, "args": " ".join(j["args"]), "minutes": plan.get("minutes", MINUTES)[plan["mode"]]} for j in jobs(plan)]
    print(f"mode={plan['mode']}")
    print("matrix=" + json.dumps({"include": include or [{"name": "none", "args": "", "minutes": 1}]}))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("plan.json"))
