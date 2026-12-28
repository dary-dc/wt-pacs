#!/usr/bin/env python3
"""The page at a silent Wi-Fi with mobile data up, the release against the fix, cycles and variants interleaved in a
seeded order: `run` drives each try through lab/reconnect-by-case/by_case.py's page try, `read` gives each variant's
failed tries and its waits. docs/client/evidence/a-frame-lost-in-an-outage.md §Owed past the re-dials. Standard library only.

  pages.py run --by-case DIR --cell DIR --out DIR --app PKG/ACTIVITY --base release=URL --base fix=URL [--rounds 15]
  pages.py read --by-case DIR DIR
"""
import argparse
import json
import os
import random
import statistics
import subprocess
import sys
import time

VARIANTS = ("release", "fix")
KIND = "silent"


def orders(cycles, rounds, seed):
    tries = [(variant, cycle) for cycle in cycles for variant in VARIANTS]
    rng = random.Random(seed)
    return [rng.sample(tries, len(tries)) for _ in range(rounds)]


def run(a, bc):
    sys.path.insert(0, os.path.join(a.cell, "lab", "session-survival"))
    sys.path.insert(0, os.path.join(a.cell, "lab", "phone"))
    import devtools  # noqa: E402
    import emulator_networks as networks  # noqa: E402
    bases = dict(b.split("=", 1) for b in a.base)
    devtools.forward(a.adb, a.port, devtools.webview_socket(a.adb, a.app.split("/")[0]))
    os.makedirs(os.path.join(a.out, "rows"), exist_ok=True)
    plan = orders(bc.CYCLES, a.rounds, a.seed)
    with open(os.path.join(a.out, "tries.jsonl"), "a") as out:
        out.write(json.dumps({"kind": KIND, "seed": a.seed, "bases": bases, "plan": [[f"{v}:{c}" for v, c in o] for o in plan]}) + "\n")
        n = 0
        for r, order in enumerate(plan):
            for variant, cycle in order:
                start = bc.prepare(a.adb, KIND, networks)
                bc.shell(a.adb, f"rm -f {bc.CUTS}", check=True)
                name = f"{n:03d}-{cycle}-{variant}"
                row = {"try": n, "round": r, "kind": KIND, "arm": "page", "variant": variant, "cycle": cycle,
                       "began": time.time() * 1000, "start": start}
                if "why" not in start:
                    row.update(bc.page_try(devtools, a.adb, a.port, a.app, bc.page_url(bases[variant], cycle), cycle, KIND))
                if subprocess.run([a.adb, "pull", bc.CUTS, os.path.join(a.out, "rows", f"{name}.cuts")],
                                  capture_output=True).returncode == 0:
                    row["cuts"] = f"{name}.cuts"
                row["ended"] = time.time() * 1000
                out.write(json.dumps(row) + "\n")
                out.flush()
                print(f"try {n} round {r} {variant} {cycle}: {row.get('why', start.get('why', 'ended'))}", flush=True)
                n += 1
                time.sleep(a.settle)
    bc.prepare(a.adb, "lost", networks)


def read(a, bc):
    with open(os.path.join(a.dir, "tries.jsonl")) as f:
        rows = [json.loads(line) for line in f if line.strip() and "try" in json.loads(line)]
    cells = {}
    for row in rows:
        m = bc.read_try(a.dir, row, KIND)
        print(json.dumps({"try": row["try"], "round": row["round"], "variant": row["variant"], "cycle": row["cycle"], **m}))
        if m["void"] is None:
            cells.setdefault((row["cycle"], row["variant"]), []).append(m)
    for cycle in bc.CYCLES:
        for variant in VARIANTS:
            ms = cells.get((cycle, variant), [])
            waits = [m["wait"] for m in ms if not m["failed"] and m["wait"] is not None]
            print(json.dumps({"cycle": cycle, "variant": variant, "tries": len(ms), "failed": sum(bool(m["failed"]) for m in ms),
                              "why": sorted({m["failed"] for m in ms if m["failed"]}),
                              "wait_median": statistics.median(waits) if waits else None,
                              "wait_range": [min(waits), max(waits)] if waits else None}))
    fix_failed = sum(bool(m["failed"]) for (_, v), ms in cells.items() if v == "fix" for m in ms)
    fix_tries = sum(len(ms) for (_, v), ms in cells.items() if v == "fix")
    print(json.dumps({"verdict": "the fix ends every try" if fix_tries and not fix_failed else "the fix does not end every try",
                      "fix_failed": fix_failed, "fix_tries": fix_tries}))


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--by-case", required=True, help="the directory holding by_case.py")
    r.add_argument("--cell", required=True, help="a checkout holding lab/phone/devtools.py and lab/session-survival")
    r.add_argument("--out", required=True)
    r.add_argument("--adb", default="adb")
    r.add_argument("--port", type=int, default=9222)
    r.add_argument("--app", required=True)
    r.add_argument("--base", action="append", required=True, help="VARIANT=URL, the static host serving that variant's tree")
    r.add_argument("--seed", type=int, default=20261226)
    r.add_argument("--rounds", type=int, default=15)
    r.add_argument("--settle", type=float, default=5)
    d = sub.add_parser("read")
    d.add_argument("--by-case", required=True)
    d.add_argument("dir")
    a = ap.parse_args(argv)
    sys.path.insert(0, a.by_case)
    import by_case  # noqa: E402
    {"run": run, "read": read}[a.cmd](a, by_case)


if __name__ == "__main__":
    main()
