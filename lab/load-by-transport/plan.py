#!/usr/bin/env python3
"""plan.json as the workflow's matrix: `mode=` and `matrix=` lines for $GITHUB_OUTPUT, one job a link and order (and
run, when counted). README.md here.

    python3 lab/load-by-transport/plan.py [PLAN]
"""
import json
import sys
from pathlib import Path

LINKS = ["clean", "r1", "bursts", "police"]
ORDERS = {"main": LINKS, "second": ["clean", "police"], "hold": ["clean"], "trace": LINKS, "tunnel": ["clean"]}
MINUTES = {"smoke": 60, "pilot": 120, "counted": 355, "fix": 120, "tunnel-smoke": 60, "tunnel": 200, "check": 120}


def jobs(plan):
    mode, page = plan["mode"], ["--page", plan["page"]]
    if mode == "off":
        return []
    if mode == "smoke":
        smoke = ["--run", "smoke", *page]
        return [{"name": "clean smoke", "args": ["--link", "clean", "--order", "pilot", "--sessions", "1,16", *smoke]},
                {"name": "police smoke", "args": ["--link", "police", "--order", "pilot", "--sessions", "1", "--arms", "WS,NQ-ackfreq", *smoke]},
                {"name": "hold smoke", "args": ["--link", "clean", "--order", "hold", "--rounds", "1", "--arms", "WS,WT,NQ", *smoke]}]
    if mode == "pilot":
        return [{"name": f"{link} pilot", "args": ["--link", link, "--order", "pilot", *page]} for link in LINKS]
    if mode == "counted":
        n = {"main": "1,16", "second": "16", "hold": "16", "trace": "1,16"}  # what the pilot found the links carry (amendment A3)
        out = [{"name": f"{order} {link} run {r}", "args": ["--link", link, "--order", order, "--run", r, "--sessions", n[order], *page]}
               for order in ("main", "second", "hold") for link in ORDERS[order] for r in plan["runs"]]
        return out + [{"name": f"trace {link}", "args": ["--link", link, "--order", "trace", "--run", "trace", "--trace", "--sessions", n["trace"], *page]}
                      for link in LINKS]
    if mode == "fix":  # the user timeout's rerun, page §A4
        return [{"name": "hold clean fix", "args": ["--link", "clean", "--order", "hold", "--run", "fix", "--sessions", "16", "--arms", "WS,WT", "--rounds", "6", *page]}]
    if mode in ("tunnel-smoke", "tunnel"):  # nginx's WebSocket tunnel, page §A5
        rounds = "1" if mode == "tunnel-smoke" else "6"
        return [{"name": f"{mode} clean", "args": ["--link", "clean", "--order", "tunnel", "--run", mode, "--sessions", "16", "--rounds", rounds, *page]}]
    if mode == "check":  # both paths' vanished reader, two rounds, on a gathered tree
        return [{"name": "hold clean check", "args": ["--link", "clean", "--order", "hold", "--run", "check", "--sessions", "16", "--arms", "WS,WT", "--rounds", "2", *page]},
                {"name": "tunnel clean check", "args": ["--link", "clean", "--order", "tunnel", "--run", "check", "--sessions", "16", "--rounds", "2", *page]}]
    raise SystemExit(f"plan.json: mode {mode!r}: off, smoke, pilot, counted, fix, tunnel-smoke, tunnel or check")


def main(path):
    plan = json.loads(Path(path).read_text())
    include = [{**j, "args": " ".join(j["args"]), "minutes": MINUTES[plan["mode"]]} for j in jobs(plan)
               if j["name"] in plan.get("only", [j["name"]])]
    print(f"mode={plan['mode']}")
    print("matrix=" + json.dumps({"include": include or [{"name": "none", "args": "", "minutes": 1}]}))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("plan.json"))
