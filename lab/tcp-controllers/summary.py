#!/usr/bin/env python3
"""tcp-controllers.md §7: per form, metric and pair, the median ratio by run and aa_rule.py's verdict (the A/A's
WT' ÷ WT as every pair's noise); then per form and arm the medians of the readings, J's p90, the bytes, the drops, the CPU
and the TCP visits re-dialled.

    python3 lab/tcp-controllers/summary.py OUTDIR ROWS.jsonl [ROWS.jsonl ...]
"""
import json
import statistics
import subprocess
import sys
from pathlib import Path

AA_RULE = Path(__file__).resolve().parent.parent / "scripts" / "aa_rule.py"
METRICS = {"F": "plain", "G": "plain", "B": "plain", "J": "jump", "JF": "jump"}
PAIRS = [("WT'", "WT"), ("WT-cubic", "WT"), ("WT-delivered", "WT"), ("WS-cubic", "WS"),
         ("WS", "WT"), ("WS-cubic", "WT-cubic"), ("WS", "WT-delivered")]
ARMS = ["WT", "WT'", "WT-cubic", "WT-delivered", "WS", "WS-cubic"]
TO_CLIENT = "server->client"


def by_round(rows, arm, metric, rounds, strict):
    val = {r["round"]: r.get(metric) for r in rows if r["arm"] == arm and not r.get("crash") and not (strict and r.get("void"))}
    return [val.get(k) for k in range(rounds)]


def cell(rows, metric, arm, ref, strict):
    """aa_rule's three lists: the A/A's spread carried onto `ref` as ref × WT' ÷ WT, round by round."""
    rounds = max((r["round"] for r in rows), default=-1) + 1
    x, y = (by_round(rows, a, metric, rounds, strict) for a in (arm, ref))
    wt, aa = (by_round(rows, a, metric, rounds, strict) for a in ("WT", "WT'"))
    scaled = [None if None in (v, w, a) or not w else v * a / w for v, w, a in zip(y, wt, aa)]
    return {"ref": y, "aa": scaled, "arm": x}


def median_ratio(c):
    r = [a / b for a, b in zip(c["arm"], c["ref"]) if a is not None and b]
    return f"{statistics.median(r):.3f}" if r else "—"


def verdicts(paths):
    args = [sys.executable, str(AA_RULE), str(paths[0]), "--bar", "0.05"] + (["--confirm", str(paths[1])] if len(paths) > 1 else [])
    out = subprocess.run(args, capture_output=True, text=True, check=True).stdout
    return {line.split(" ", 1)[0]: json.loads(line.split(" ", 1)[1])["verdict"] for line in out.splitlines()}


def med(values, fmt="{:.2f}"):
    v = [x for x in values if x is not None]
    return fmt.format(statistics.median(v)) if v else "—"


def quantile(values, q=99):
    s = sorted(values)
    return s[min(len(s) - 1, -(-q * len(s) // 100) - 1)] if s else None


def redialled(r):
    """A TCP visit whose last socket carried under 0.95 of the bytes owed: an earlier connection carried the rest (§10)."""
    return r["arm"].startswith("WS") and (r.get("sent") or {}).get("ratio", 1) < 0.95


def readings(rows, arm):
    mine = [r for r in rows if r["arm"] == arm and not r.get("crash") and not r.get("void")]
    plain, jump = ([r for r in mine if r["kind"] == k] for k in ("plain", "jump"))
    sent = lambda r, k: (r.get("sent") or {}).get(k)
    drops = lambda r: (lambda s: s and s["lost"] + s["overflowed"])((r.get("relay") or {}).get(TO_CLIENT))
    gaps = [g for r in plain for g in r.get("gaps", [])]
    return [med([r.get("F") and r["F"] / 1000 for r in plain]), med([r.get("G") and r["G"] / 1000 for r in plain]),
            f"{quantile(gaps) / 1000:.2f}" if gaps else "—", med([r.get("J") and r["J"] / 1000 for r in jump]),
            (lambda j: f"{quantile(j, 90) / 1000:.2f}" if j else "—")([r["J"] for r in jump if r.get("J") is not None]),
            med([r.get("B") for r in plain]), med([sent(r, "resent") for r in plain], "{:.0f}"),
            med([drops(r) for r in plain], "{:.0f}"), med([(r.get("server") or {}).get("cpuMs") for r in plain], "{:.0f}"),
            str(len([r for r in rows if r["arm"] == arm and (r.get("void") or r.get("crash"))])),
            str(len([r for r in rows if r["arm"] == arm and r.get("timedOut")])),
            str(len([r for r in mine if redialled(r)])) if arm.startswith("WS") else "—"]


def main(out_dir, files):
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(line) for f in files for line in Path(f).read_text().splitlines() if line.strip()]
    for form in dict.fromkeys(r["form"] for r in rows):
        fr = [r for r in rows if r["form"] == form]
        runs = sorted(dict.fromkeys(r["run"] for r in fr))
        voids = [r for r in fr if r.get("void") or r.get("crash")]
        core = [r["busiestCore"]["visit"] for r in fr if r.get("busiestCore")]
        print(f"### {form} · runs {', '.join(runs)}\n\n{len(fr)} visits, {len(voids)} VOID; busiest core over a visit: "
              f"median {med(core)}, max {max(core, default=0):.2f}\n")
        strictness = [True, False] if len(voids) > 0.25 * len(fr) else [True]
        print("| pair | " + " | ".join(f"{m}{'' if len(strictness) == 1 else (' strict' if s else ' paired')}" for m in METRICS for s in strictness) + " |")
        print("| --- |" + " --- |" * (len(METRICS) * len(strictness)))
        said, ratios = {}, {}
        for metric, kind in METRICS.items():
            for strict in strictness:
                paths = []
                for run in runs:
                    rr = [r for r in fr if r["run"] == run and r["kind"] == kind]
                    cells = {f"{a}:{b}": cell(rr, metric, a, b, strict) for a, b in PAIRS}
                    for k, c in cells.items():
                        ratios.setdefault((k, metric, strict), []).append(median_ratio(c))
                    path = out_dir / f"{form}.{metric}.run{run}{'' if strict else '.paired'}.aa.json"
                    path.write_text(json.dumps(cells) + "\n")
                    paths.append(path)
                for k, v in verdicts(paths).items():
                    said[(k, metric, strict)] = v
        for a, b in PAIRS:
            k = f"{a}:{b}"
            print(f"| {a} : {b} | " + " | ".join(f"{' / '.join(ratios[(k, m, s)])} {said.get((k, m, s), '?')}"
                                                for m in METRICS for s in strictness) + " |")
        print("\n| arm | F s | G s | G99 s | J s | J90 s | B | resent B | drops to client | server CPU ms | VOID | TIMEOUT | re-dialled |\n"
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for arm in ARMS:
            print(f"| {arm} | " + " | ".join(readings(fr, arm)) + " |")
        print()


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2:])
