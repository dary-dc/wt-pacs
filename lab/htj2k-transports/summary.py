#!/usr/bin/env python3
"""The rows read by exact-frames-under-loss.md §8: per form and metric, aa_rule.py's input for each run, its verdict at
--bar 0.05 (run 1 confirmed by run 2 when both are given), and each arm's median ratio to the reference, TIMEOUT and
VOID counts; G99 beside G; BR and BRJ, the relay's offered bytes toward the client over the bytes needed; the busiest core per form. A form over 25 % VOID is read strict and round-paired. The
reference is WT and its A/A WT', or with --ref A, A and A' (native-transport-arms.md §8).

    python3 lab/htj2k-transports/summary.py [--ref A] OUTDIR ROWS.jsonl [ROWS.jsonl ...]
"""
import json
import statistics
import subprocess
import sys
from pathlib import Path

METRICS = {"F": "plain", "G": "plain", "J": "jump", "JF": "jump", "F0": "plain", "B": "plain", "BJ": "jump", "CPU": "plain",
           "BR": "plain", "BRJ": "jump"}
REF, AA = "WT", "WT'"
AA_RULE = Path(__file__).resolve().parent.parent / "scripts" / "aa_rule.py"


def by_round(rows, arm, metric, rounds, strict):
    val = {r["round"]: r.get(metric) for r in rows
           if r["arm"] == arm and not r.get("crash") and not (strict and r.get("void"))}
    return [val.get(k) for k in range(rounds)]


def arms_of(rows):
    """The reference, its A/A, then every other arm as the rows first name it."""
    return [REF, AA] + [a for a in dict.fromkeys(r["arm"] for r in rows) if a not in (REF, AA)]


def cells(rows, form, metric, strict, arms):
    kind = METRICS[metric]
    rows = [r for r in rows if r["kind"] == kind]
    rounds = max((r["round"] for r in rows), default=-1) + 1
    out = {f"{form}/{metric}/{a}": {"ref": by_round(rows, REF, metric, rounds, strict), "aa": by_round(rows, AA, metric, rounds, strict),
                                    "arm": by_round(rows, a, metric, rounds, strict)} for a in arms[2:]}
    return {k: c for k, c in out.items() if any(None not in r for r in zip(c["ref"], c["aa"], c["arm"]))}


def verdicts(paths):
    args = [sys.executable, str(AA_RULE), str(paths[0]), "--bar", "0.05"] + (["--confirm", str(paths[1])] if len(paths) > 1 else [])
    out = subprocess.run(args, capture_output=True, text=True, check=True).stdout
    return {line.split(" ", 1)[0].rsplit("/", 1)[1]: json.loads(line.split(" ", 1)[1])["verdict"] for line in out.splitlines()}


def ratio(rows, metric, arm, strict):
    rounds = max((r["round"] for r in rows), default=-1) + 1
    pairs = zip(by_round(rows, REF, metric, rounds, strict), by_round(rows, arm, metric, rounds, strict))
    r = [v / ref for ref, v in pairs if ref and v is not None]
    return f"{statistics.median(r):.3f}" if r else "—"


def p99(values):
    s = sorted(values)
    return s[min(len(s) - 1, -(-99 * len(s) // 100) - 1)] if s else None


def main(out_dir, files):
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(line) for f in files for line in Path(f).read_text().splitlines() if line.strip()]
    for r in rows:
        sent = r.get("sent") or {}
        if sent.get("relayOffered"):
            r["BR" if r["kind"] == "plain" else "BRJ"] = sent["relayOffered"] / sent["needed"]
    for form in dict.fromkeys(r["form"] for r in rows):
        fr = [r for r in rows if r["form"] == form]
        arms = arms_of(fr)
        runs = sorted(dict.fromkeys(r["run"] for r in fr))
        voids = [r for r in fr if r.get("void") or r.get("crash")]
        core = [r["busiestCore"]["visit"] for r in fr if r.get("busiestCore")]
        peak = [r["busiestCore"]["max"] for r in fr if r.get("busiestCore")]
        print(f"### {form} · runs {', '.join(runs)}\n\n{len(fr)} visits, {len(voids)} VOID; busiest core over a visit: median "
              f"{statistics.median(core):.2f}, max {max(core):.2f}; over a second: max {max(peak):.2f}\n" if core else f"### {form}\n")
        readings = [True, False] if len(voids) > 0.25 * len(fr) else [True]
        for metric in [m for m in METRICS if any(r.get(m) is not None for r in fr if r["arm"] == REF)]:
            for strict in readings:
                paths = []
                for run in runs:
                    path = out_dir / f"{form}.{metric}.run{run}{'' if strict else '.paired'}.aa.json"
                    path.write_text(json.dumps(cells([r for r in fr if r["run"] == run], form, metric, strict, arms)) + "\n")
                    paths.append(path)
                said = verdicts(paths)
                label = "" if len(readings) == 1 else (" — strict" if strict else " — round-paired")
                print(f"{metric}{label}\n\n| arm | median ratio to {REF}, by run | TIMEOUT | VOID | aa_rule |{' G99 ms |' if metric == 'G' else ''}\n"
                      f"| --- | --- | --- | --- | --- |{' --- |' if metric == 'G' else ''}")
                of_kind = [r for r in fr if r["kind"] == METRICS[metric]]
                for arm in arms:
                    mine = [r for r in of_kind if r["arm"] == arm]
                    ratios = " / ".join(ratio([r for r in of_kind if r["run"] == run], metric, arm, strict) for run in runs)
                    g99 = ""
                    if metric == "G":
                        g99 = " " + " / ".join(f"{p99([g for r in mine if r['run'] == run and not r.get('crash') for g in r.get('gaps', [])]) or 0:.0f}"
                                               for run in runs) + " |"
                    print(f"| {arm} | {ratios} | {sum(1 for r in mine if r.get('timedOut'))} | "
                          f"{sum(1 for r in mine if r.get('void') or r.get('crash'))} | {said.get(arm, 'reference' if arm == REF else 'A/A')} |{g99}")
                print()


if __name__ == "__main__":
    argv = sys.argv[1:]
    if argv[:1] == ["--ref"]:
        REF, AA, argv = argv[1], argv[1] + "'", argv[2:]
    main(Path(argv[0]), argv[1:])
