"""Medians a label and arm, and the pairs in which the change was slower: python3 read.py rows.jsonl"""
import json
import statistics
import sys

rows = [json.loads(line) for line in open(sys.argv[1])]
for label in ("cold", "reopen"):
    for key in ("firstPictureMs", "fillMs"):
        by = {(r["arm"], r["round"]): r[key] for r in rows if r["label"] == label}
        rounds = sorted({k for _, k in by if ("parent", k) in by and ("change", k) in by})
        p = statistics.median(by[("parent", k)] for k in rounds)
        c = statistics.median(by[("change", k)] for k in rounds)
        slower = sum(by[("change", k)] > by[("parent", k)] for k in rounds)
        print(f"{label:6} {key:15} parent {p:7.0f}  change {c:7.0f}  ratio {c / p:.4f}  change slower in {slower} of {len(rounds)}")
