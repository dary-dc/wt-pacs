#!/usr/bin/env python3
"""HOST-ASK-QUEUE's rule on placed checks: per block, the median of each reading per arm and cell; (X-P)/P a block; the median over
blocks and a 95 % bootstrap interval (10 000 resamples of blocks, seed 1).   analyze.py PLACED.jsonl BASE ARM..."""
import json, random, statistics as st, sys

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
base, others = sys.argv[2], sys.argv[3:]
arms = [base, *others]
placed = [r for r in rows if "arm" in r]
ok = [r for r in placed if "jump" in r and "error" not in r["jump"]]
print(f"placed {len(placed)} of {len(rows)}; dropped " + ", ".join(
    f"{w} {sum(r.get('dropped') == w for r in rows)}" for w in sorted({r['dropped'] for r in rows if 'dropped' in r})))
print("failed (error or no jump line): " + ", ".join(f"{a} {sum(r['arm'] == a for r in placed) - sum(r['arm'] == a for r in ok)}" for a in arms))
print("rcvbuf_errors rising: " + ", ".join(f"{a} {sum(r['rcvbuf_errors'] > 0 for r in ok if r['arm'] == a)}" for a in arms))
for cell, key in (("J1", "jumpMs"), ("J3", "jumpMs"), ("J1", "fillMs"), ("J3", "fillMs"), ("F", "fillMs")):
    mine = [r for r in ok if r["jump"].get("cell") == cell]
    late = [r for r in mine if r["jump"].get("afterFill")] if key == "jumpMs" else []
    use = [r for r in mine if key in r["jump"] and not (key == "jumpMs" and r["jump"].get("afterFill"))]
    blocks = {}
    for r in use:
        blocks.setdefault(r["block"], {}).setdefault(r["arm"], []).append(r["jump"][key])
    med = {b: {a: st.median(v) for a, v in m.items()} for b, m in blocks.items()}
    full = sorted(b for b, m in med.items() if set(arms) <= set(m))
    print(f"\n{cell} {key}: {len(full)} complete blocks; afterFill out " + ", ".join(f"{a} {sum(r['arm'] == a for r in late)}" for a in arms)
          + "; all-check medians " + ", ".join(
              f"{a} {st.median([r['jump'][key] for r in use if r['arm'] == a]):.0f} (n {sum(r['arm'] == a for r in use)})"
              for a in arms if any(r['arm'] == a for r in use)))
    for b in full:
        print(f"  block {b:2}: " + "  ".join(f"{a} {med[b][a]:.0f}" for a in arms))
    if len(full) < 2:
        continue
    rng = random.Random(1)
    for arm in others:
        d = [med[b][arm] / med[b][base] - 1 for b in full]
        boot = sorted(st.median(rng.choices(d, k=len(d))) for _ in range(10_000))
        lo, hi = boot[249], boot[9_749]
        print(f"  {arm}-{base}: median {100 * st.median(d):+.1f} %, 95 % interval [{100 * lo:+.1f}, {100 * hi:+.1f}] %"
              f"{'' if lo <= 0 <= hi else ', excludes 0'}; ratio >= 1.04 in {sum(x >= 0.04 for x in d)} of {len(d)} blocks")
