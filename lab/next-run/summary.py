"""REL against FIX by docs/client/evidence/next-run-after-its-frames.md §Protocol: frames written twice, bytes, the refill end."""
import json
import random
import statistics
import sys

NEEDED = 9_669_305
MARGIN_MS = 40

rows = [json.loads(line) for line in open(sys.argv[1])]
kept = [r for r in rows if not r.get("void") and not r.get("error") and "server" in r]
print(f"visits {len(rows)}, kept {len(kept)}, void or failed {len(rows) - len(kept)}")
by = {}
for r in kept:
    by.setdefault(r["label"], []).append(r)
for label in ("REL", "FIX"):
    rs = by.get(label, [])
    twice = [r for r in rs if r["server"]["twice"]]
    link = statistics.median(r["linkBytes"] / NEEDED for r in rs) if rs else float("nan")
    refill = statistics.median(r["refillMs"] for r in rs if r.get("refillMs") is not None) if rs else float("nan")
    print(f"{label}: n {len(rs)}; written twice in {len(twice)} ({sum(r['server']['twiceBytes'] for r in twice)} B, "
          f"frames {[r['server']['twiceIdx'] for r in twice]}); link {link:.3f}x needed (median); refill end median {refill} ms")

rounds = {}
for r in kept:
    rounds.setdefault(r["round"], {})[r["label"]] = r
diffs = [p["FIX"]["refillMs"] - p["REL"]["refillMs"] for p in rounds.values()
         if "FIX" in p and "REL" in p and p["FIX"].get("refillMs") is not None and p["REL"].get("refillMs") is not None]
rng = random.Random(1223)
boot = sorted(statistics.median(rng.choices(diffs, k=len(diffs))) for _ in range(10_000)) if diffs else []
if boot:
    lo, hi = boot[249], boot[9749]
    print(f"refill end FIX - REL, paired by round: median {statistics.median(diffs):+.0f} ms [{lo:+.0f}, {hi:+.0f}], n {len(diffs)}")
    twice_ok = not any(r["server"]["twice"] for r in by.get("FIX", []))
    print(f"twice: {'pass' if twice_ok else 'fail'}; refill end: {'pass' if hi <= MARGIN_MS else 'fail'} (margin +{MARGIN_MS} ms)")
