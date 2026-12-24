#!/usr/bin/env python3
"""docs/transport/evidence/bbr-clock-at-start.md §4's readings and tests, FIX against REL, per cell. lab/bbr-start/README.md

    python3 lab/bbr-start/read.py ROWS.jsonl… [--trace DIR]   # markdown on stdout
"""
import gzip
import json
import random
import statistics
import sys
from pathlib import Path

LATE_MS = 350
HELD_WINDOW = 1_000_000
RESAMPLES = 10_000


def jsonl_gz(path):
    return [json.loads(l) for l in gzip.open(path, "rt") if l.strip()] if path.exists() else []


def visit(row, trace):
    name = f"{row['cell']}-{row['run']}-r{row['round']}-{row['arm']}-{row['kind']}"
    cc, samples = jsonl_gz(trace / f"{name}.cc.jsonl.gz"), jsonl_gz(trace / f"{name}.path.jsonl.gz")
    last = samples[-1] if samples else {}
    shaper = {q["qdisc"]: q for q in row["counters"]["server->client"]}
    return {
        "arm": row["arm"], "kind": row["kind"], "F0": row.get("F0"), "F": row.get("F"), "J": row.get("J"),
        "ratio": last["sent_bytes"] / row["deliveredBytes"] if last and row.get("deliveredBytes") else None,
        "drops": shaper["netem"]["dropped"], "queueDrops": shaper["tbf"]["dropped"], "lost": last.get("lost_packets"),
        "probeRtt": any(r["mode"] == "ProbeRtt" for r in cc),
        "held": bool(cc) and cc[-1]["mode"] != "Startup" and cc[-1]["window"] < HELD_WINDOW,
        "void": row.get("void"),
    }


def median(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def interval(fix, rel, seed):
    rng = random.Random(seed)
    diffs = sorted(median(rng.choices(fix, k=len(fix))) - median(rng.choices(rel, k=len(rel))) for _ in range(RESAMPLES))
    return diffs[int(0.025 * RESAMPLES)], diffs[int(0.975 * RESAMPLES) - 1]


def tests(arms, seed):
    rel, fix = arms["REL"], arms["FIX"]
    of = lambda vs, k, kind=None: [v[k] for v in vs if v[k] is not None and (kind is None or v["kind"] == kind)]
    f0 = (of(fix, "F0", "plain"), of(rel, "F0", "plain"))
    lo, hi = interval(*f0, seed)
    drop_margin = max(0.25 * median(of(rel, "drops")), 10)
    return [
        ("first image: FIX − REL median F0, 95 % interval wholly below 0",
         f"{median(f0[0]) - median(f0[1]):+.0f} ms ({lo:+.0f} to {hi:+.0f})", hi < 0),
        ("fill: FIX's median F no more than 10 % above REL's",
         f"{median(of(fix, 'F', 'plain')):.0f} against {median(of(rel, 'F', 'plain')):.0f} ms",
         median(of(fix, "F", "plain")) <= 1.10 * median(of(rel, "F", "plain"))),
        ("bytes: FIX's median sent ÷ needed no more than 0.02 above REL's",
         f"{median(of(fix, 'ratio')):.3f}× against {median(of(rel, 'ratio')):.3f}×",
         median(of(fix, "ratio")) <= median(of(rel, "ratio")) + 0.02),
        ("drops: FIX's median shaper drops within 25 % or 10 packets of REL's",
         f"{median(of(fix, 'drops')):.0f} against {median(of(rel, 'drops')):.0f}",
         median(of(fix, "drops")) <= median(of(rel, "drops")) + drop_margin),
        ("no FIX visit held", f"{sum(v['held'] for v in fix)} of {len(fix)}", not any(v["held"] for v in fix)),
        ("no ProbeRtt in any FIX visit", f"{sum(v['probeRtt'] for v in fix)} of {len(fix)}", not any(v["probeRtt"] for v in fix)),
    ]


def report(rows, trace):
    out = []
    for cell in sorted({r["cell"] for r in rows}):
        visits = [visit(r, trace) for r in rows if r["cell"] == cell]
        arms = {a: [v for v in visits if v["arm"] == a] for a in ("REL", "FIX")}
        out += [f"\n### {cell}\n", "| arm | visits | void | late (F0 ≥ 350 ms) | F0 median (range) | plain F median (range) | J median |"
                " sent ÷ needed, median (range) | shaper drops, median (queue) | quinn lost packets, median | ProbeRtt | held |",
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for arm, vs in arms.items():
            f0 = [v["F0"] for v in vs if v["kind"] == "plain" and v["F0"] is not None]
            f = [v["F"] for v in vs if v["kind"] == "plain" and v["F"] is not None]
            ratio = [v["ratio"] for v in vs if v["ratio"] is not None]
            out.append(f"| {arm} | {len(vs)} | {sum(bool(v['void']) for v in vs)} | {sum(x >= LATE_MS for x in f0)} of {len(f0)} | "
                       f"{median(f0):.0f} ({min(f0):.0f}–{max(f0):.0f}) | {median(f):.0f} ({min(f):.0f}–{max(f):.0f}) | "
                       f"{median(v['J'] for v in vs if v['kind'] == 'jump'):.0f} | {median(ratio):.3f}× ({min(ratio):.3f}–{max(ratio):.3f}) | "
                       f"{median(v['drops'] for v in vs):.0f} ({median(v['queueDrops'] for v in vs):.0f}) | "
                       f"{median(v['lost'] for v in vs)} | {sum(v['probeRtt'] for v in vs)} | {sum(v['held'] for v in vs)} |")
        out += ["", "| test | reading | pass |", "| --- | --- | --- |"]
        out += [f"| {t} | {reading} | {'pass' if ok else '**fail**'} |" for t, reading, ok in tests(arms, f"{rows[0]['seed']}|{cell}")]
    return "\n".join(out)


if __name__ == "__main__":
    args = sys.argv[1:]
    trace = Path(args[args.index("--trace") + 1]) if "--trace" in args else Path(__file__).with_name("rows") / "trace"
    paths = [a for i, a in enumerate(args) if a != "--trace" and (i == 0 or args[i - 1] != "--trace")]
    print(report([json.loads(l) for p in paths for l in Path(p).read_text().splitlines() if l.strip()], trace))
