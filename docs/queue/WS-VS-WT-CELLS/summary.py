#!/usr/bin/env python3
"""WS-VS-WT-CELLS' summary: per profile and measure, the medians of T, T2, W and aa_rule.py's verdict on W against T.

    python3 summary.py rows.jsonl AA_RULE_PY
"""
import importlib.util
import json
import statistics
import sys

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
spec = importlib.util.spec_from_file_location("aa_rule", sys.argv[2])
aa_rule = importlib.util.module_from_spec(spec)
spec.loader.exec_module(aa_rule)


def pct(v, q):
    s = sorted(v)
    return s[min(len(s) - 1, int(q * len(s)))]


MEASURES = {
    "first picture from navigation, ms": lambda r: r["firstShown"],
    "first picture from connect, ms": lambda r: r["firstFromConnect"],
    "view fill from connect, ms": lambda r: r["fillMs"],
    "scroll step, median ms": lambda r: statistics.median(r["steps"]),
    "scroll step, p90 ms": lambda r: pct(r["steps"], 0.9),
    "scroll steps over 100 ms": lambda r: sum(s > 100 for s in r["steps"]),
}
kept = [r for r in rows if not r.get("error") and not r.get("void")]
print(f"visits {len(rows)}, kept {len(kept)}, void {sum(bool(r.get('void')) for r in rows)}, "
      f"failed {sum(bool(r.get('error')) for r in rows)}")
for form in sorted({r["form"] for r in rows}):
    print(f"\n## {form}")
    rounds = sorted({r["round"] for r in rows if r["form"] == form})
    for name, f in MEASURES.items():
        cell = {"ref": [], "aa": [], "arm": []}
        for k in rounds:
            by = {r["label"]: r for r in kept if r["form"] == form and r["round"] == k}
            for arm, label in (("ref", "T"), ("aa", "T2"), ("arm", "W")):
                cell[arm].append(f(by[label]) if label in by else None)
        med = {a: statistics.median([v for v in cell[a] if v is not None] or [float("nan")]) for a in cell}
        if name.startswith("scroll steps over"):
            tot = {a: sum(v for v in cell[a] if v is not None) for a in cell}
            print(f"{name:34s} T {tot['ref']:8d}  T2 {tot['aa']:8d}  W {tot['arm']:8d}  (totals over the kept visits)")
            continue
        verdict = aa_rule.judge({name: cell}, None, 0.05)[name]
        print(f"{name:34s} T {med['ref']:8.1f}  T2 {med['aa']:8.1f}  W {med['arm']:8.1f}  "
              f"W/T {verdict['arm']:.3f}  T2/T {verdict['aa']:.3f}  n {verdict['n']}  mdl {verdict['mdl']:.3f}  {verdict['verdict']}")
