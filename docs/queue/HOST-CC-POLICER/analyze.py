#!/usr/bin/env python3
"""HOST-IW-REAL's rule on one run: assign.py's placed checks -> per-block medians per arm -> B-A and AA-A as fractions of A,
their medians over blocks and 95 % bootstrap intervals (10 000 resamples of blocks, seed 1).   analyze.py PLACED.jsonl"""
import json, random, statistics as st, sys

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
kept = [r for r in rows if "arm" in r and "jump" in r and "error" not in r["jump"]]
failed = [r for r in rows if "arm" in r and ("jump" not in r or "error" in r["jump"])]
print(f"placed {sum('arm' in r for r in rows)} of {len(rows)}; usable {len(kept)}; failed in a slot "
      + ", ".join(f"{a} {sum(r['arm'] == a for r in failed)}" for a in ("A", "AA", "B")))
print("rcvbuf_errors rising: " + ", ".join(f"{a} {sum(r['rcvbuf_errors'] > 0 for r in kept if r['arm'] == a)}" for a in ("A", "AA", "B")))
for key in ("firstShownMs", "fillMs"):
    blocks = {}
    for r in kept:
        blocks.setdefault(r["block"], {}).setdefault(r["arm"], []).append(r["jump"][key])
    med = {b: {a: st.median(v) for a, v in arms.items()} for b, arms in blocks.items()}
    full = sorted(b for b, m in med.items() if {"A", "AA", "B"} <= set(m))
    print(f"\n{key}: {len(full)} complete blocks; all-check medians " + ", ".join(
        f"{a} {st.median([r['jump'][key] for r in kept if r['arm'] == a]):.0f} (n {sum(r['arm'] == a for r in kept)})" for a in ("A", "AA", "B")))
    for b in full:
        print(f"  block {b:2}: A {med[b]['A']:.0f}  AA {med[b]['AA']:.0f}  B {med[b]['B']:.0f}")
    rng = random.Random(1)
    for arm in ("B", "AA"):
        d = [med[b][arm] / med[b]["A"] - 1 for b in full]
        boot = sorted(st.median(rng.choices(d, k=len(d))) for _ in range(10_000))
        lo, hi = boot[249], boot[9_749]
        print(f"  {arm}-A: median {100 * st.median(d):+.1f} %, 95 % interval [{100 * lo:+.1f}, {100 * hi:+.1f}] %"
              f"{'' if lo <= 0 <= hi else ', excludes 0'}")
