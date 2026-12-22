#!/usr/bin/env python3
"""The rows read by docs/transport/evidence/a-jump-during-a-fill.md §1: per form and metric, aa_rule.py's verdict at
--bar 0.05 (run 1 confirmed by run 2) against WT0 with WT0' as A/A, each arm's median ratio to WT0 by run, its median
by run, and the difference of medians WT0 - WT, the rule's 100 ms.

    python3 lab/htj2k-transports/jump_wait_summary.py OUTDIR ROWS.jsonl [ROWS.jsonl ...]
"""
import json
import statistics
import subprocess
import sys
from pathlib import Path

REF, AA, ARMS = "WT0", "WT0'", ["WT1", "WT", "H2", "H3"]
# metric: (kind, the row's field); `packets`: the server->client packets the relay carried.
METRICS = {"F": ("plain", "F"), "J": ("move", "J"), "B": ("back", "B"), "S": ("scroll", "S"),
           "packets": ("back", "packets")}
AA_RULE = Path(__file__).resolve().parent.parent / "scripts" / "aa_rule.py"


def value(row, field):
    if field == "packets":
        s = row["relay"].get("server->client") or {}
        return s.get("sent", 0) + s.get("lost", 0) + s.get("overflowed", 0) + s.get("codel", 0)
    return row.get(field)


def by_round(rows, arm, field, rounds):
    val = {r["round"]: value(r, field) for r in rows if r["arm"] == arm and not r.get("crash") and not r.get("void")}
    return [val.get(k) for k in range(rounds)]


def median(v):
    v = [x for x in v if x is not None]
    return statistics.median(v) if v else None


def main(out_dir, files):
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(line) for f in files for line in Path(f).read_text().splitlines() if line.strip()]
    for form in dict.fromkeys(r["form"] for r in rows):
        fr = [r for r in rows if r["form"] == form]
        runs = sorted(dict.fromkeys(r["run"] for r in fr))
        print(f"### {form} · runs {', '.join(runs)} · {len(fr)} visits, {sum(1 for r in fr if r.get('void') or r.get('crash'))} VOID, "
              f"{sum(1 for r in fr if r.get('timedOut'))} TIMEOUT\n")
        arms = [a for a in ARMS if any(r["arm"] == a for r in fr)]
        print("| metric | arm | median ms (packets), by run | ratio to WT0, by run | WT0 − arm, by run | aa_rule |\n| --- | --- | --- | --- | --- | --- |")
        for metric, (kind, field) in METRICS.items():
            if not any(r["kind"] == kind for r in fr):
                continue
            paths = []
            for run in runs:
                kr = [r for r in fr if r["run"] == run and r["kind"] == kind]
                rounds = max((r["round"] for r in kr), default=-1) + 1
                cells = {f"{form}/{metric}/{a}": {"ref": by_round(kr, REF, field, rounds), "aa": by_round(kr, AA, field, rounds),
                                                  "arm": by_round(kr, a, field, rounds)} for a in arms}
                path = out_dir / f"{form}.{metric}.run{run}.aa.json"
                path.write_text(json.dumps(cells) + "\n")
                paths.append(path)
            args = [sys.executable, str(AA_RULE), str(paths[0]), "--bar", "0.05"] + (["--confirm", str(paths[1])] if len(paths) > 1 else [])
            out = subprocess.run(args, capture_output=True, text=True, check=True).stdout
            said = {l.split(" ", 1)[0].rsplit("/", 1)[1]: json.loads(l.split(" ", 1)[1])["verdict"] for l in out.splitlines()}
            for arm in [REF, AA, *arms]:
                meds, ratios, diffs = [], [], []
                for run in runs:
                    kr = [r for r in fr if r["run"] == run and r["kind"] == kind]
                    rounds = max((r["round"] for r in kr), default=-1) + 1
                    ref, mine = by_round(kr, REF, field, rounds), by_round(kr, arm, field, rounds)
                    m, mref = median(mine), median(ref)
                    meds.append("—" if m is None else f"{m:.0f}")
                    pr = [v / x for x, v in zip(ref, mine) if x and v is not None]
                    ratios.append(f"{statistics.median(pr):.3f}" if pr else "—")
                    diffs.append("—" if m is None or mref is None else f"{mref - m:.0f}")
                verdict = said.get(arm, "reference" if arm == REF else "A/A")
                print(f"| {metric} | {arm} | {' / '.join(meds)} | {' / '.join(ratios)} | {' / '.join(diffs)} | {verdict} |")
        print()


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2:])
