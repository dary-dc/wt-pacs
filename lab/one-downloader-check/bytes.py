"""sentPerNeeded paired by round with the fill completed alone: this relay prints no last_full, so every X visit reached the
refill cap and rule.py, which also asks for no cap, pairs none. docs/client/evidence/exact-frames-as-further-indexes.md §The final check's result

    python3 lab/one-downloader-check/bytes.py rows.jsonl
"""
import json
import random
import statistics
import sys

rows = [json.loads(line) for p in sys.argv[1:] for line in open(p) if line.strip()]
good = [r for r in rows if not r.get("error") and not r.get("void") and r["cell"] == "X" and r.get("fillDone")]
rng = random.Random(1225)
for form in sorted({r["form"] for r in rows}):
    base = {r["round"]: r for r in good if r["form"] == form and r["label"] == "REL"}
    pairs = [(r["sentPerNeeded"], base[r["round"]]["sentPerNeeded"]) for r in good if r["form"] == form and r["label"] == "OD" and r["round"] in base]
    deltas = [o - b for o, b in pairs]
    meds = sorted(statistics.median(rng.choices(deltas, k=len(deltas))) for _ in range(10000))
    lo, hi = meds[250], meds[9749]
    print(f"{form} sentPerNeeded: n {len(pairs)} REL median {statistics.median(b for _, b in pairs):.4f} OD median {statistics.median(o for o, _ in pairs):.4f} "
          f"OD−REL {statistics.median(deltas):.4f} [{lo:.4f}, {hi:.4f}] {'tie or better' if lo <= 0 else 'WORSE'}")
