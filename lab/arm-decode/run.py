"""The variants interleaved in a seeded order, each run's last pass checked against the sources' SHA-256: README.md.

python3 -I run.py BUILT FRAMES OUT [--rounds N] [--passes N] [--seed N] [--sets a,b,c]
"""
import argparse
import hashlib
import json
import platform
import random
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def variants(built):
    """The A/A pair is one binary run as two variants."""
    today, simde = [str(Path(built) / a / "bench") for a in ("today", "simde")]
    return {"a1": [today], "a2": [today], "b": [simde], "c": ["node", str(HERE / "node_bench.mjs")]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("built")
    ap.add_argument("frames", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--rounds", type=int, default=12)
    ap.add_argument("--passes", type=int, default=4)
    ap.add_argument("--seed", type=int, default=20261225)
    ap.add_argument("--sets", default="mr_ispy1,us_liver,dbt12_ea1141")
    a = ap.parse_args()
    files = [(s, f) for s in a.sets.split(",") for f in sorted((a.frames / s).glob("*.htj2k"))]
    truth = [f.with_suffix(".sha256").read_text().strip() for _, f in files]
    cmds = variants(a.built)
    a.out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(a.seed)
    rows, exact = [], []
    for r in range(a.rounds):
        order = list(cmds)
        rng.shuffle(order)
        for pos, v in enumerate(order):
            with tempfile.TemporaryDirectory() as dump:
                p = subprocess.run(cmds[v] + [str(a.passes), dump] + [str(f) for _, f in files],
                                   capture_output=True, text=True)
                if p.returncode:
                    sys.exit(f"round {r} variant {v}: exit {p.returncode}\n{p.stderr}")
                ok = [hashlib.sha256((Path(dump) / f"{i}.raw").read_bytes()).hexdigest() == t
                      for i, t in enumerate(truth)]
            for line in p.stdout.strip().splitlines():
                pas, i, us = line.split("\t")
                rows.append((r, pos, v, int(pas), files[int(i)][0], int(i), float(us)))
            for s in a.sets.split(","):
                got = [o for (fs, _), o in zip(files, ok) if fs == s]
                exact.append((r, v, s, sum(got), len(got)))
            print(f"round {r} {v}: {sum(ok)}/{len(ok)} exact", flush=True)
    with open(a.out / "rows.tsv", "w") as f:
        f.write("round\tposition\tvariant\tpass\tset\tframe\tus\n")
        f.writelines("\t".join(map(str, x)) + "\n" for x in rows)
    with open(a.out / "exact.tsv", "w") as f:
        f.write("round\tvariant\tset\texact\tframes\n")
        f.writelines("\t".join(map(str, x)) + "\n" for x in exact)
    machine = {"machine": platform.machine(), "system": platform.platform(), "seed": a.seed, "rounds": a.rounds,
               "passes": a.passes, "counted": "every pass but the first",
               "node": subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip()}
    (a.out / "machine.json").write_text(json.dumps(machine, indent=1) + "\n")
    sys.exit(0 if all(e == n for *_, e, n in exact) else 1)


if __name__ == "__main__":
    main()
