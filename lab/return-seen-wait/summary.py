"""The change against today's: medians per cell and arm against N, and the brief's rule. return-seen-wait.md §5

    python3 lab/return-seen-wait/summary.py ROWS.jsonl
"""
import json
import statistics
import sys

ONE_STEP = {"JUMP", "RETURN"}
CELLS = ["SCROLL", "SIL17", "SIL30", "JUMP", "RETURN"]
SLOW_MS = 600  # the return's slow mode, §4


def wait(row):
    return row["steps"][-1] if row["cell"] in ONE_STEP else sum(row["steps"])


rows = [json.loads(line) for line in open(sys.argv[1]) if line.strip()]
kept = [r for r in rows if not r.get("error") and not r.get("void") and r.get("steps")]
print(f"{len(rows)} visits, {len(kept)} kept, {len(rows) - len(kept)} void or failed\n")
print("| cell | N | N2 | F | F − N | noise | MB N / F |\n| --- | --- | --- | --- | --- | --- | --- |")
verdict = []
for c in CELLS:
    m, mb = {}, {}
    for a in ("N", "N2", "F"):
        got = [r for r in kept if r["cell"] == c and r["label"] == a]
        m[a] = statistics.median(wait(r) for r in got)
        mb[a] = statistics.median((r.get("arrivals") or {}).get("bytes", 0) / 1e6 for r in got)
    noise = max(30, abs(m["N2"] - m["N"]))
    d = m["F"] - m["N"]
    print(f"| {c} | {m['N']:.0f} | {m['N2']:.0f} | {m['F']:.0f} | {d:+.0f} | {noise:.0f} | {mb['N']:.1f} / {mb['F']:.1f} |")
    if c == "RETURN":
        verdict.append(f"RETURN falls beyond the noise: {'yes' if -d > noise else 'no'}")
    elif d > noise:
        verdict.append(f"{c} worse beyond the noise ({d:+.0f})")
for a in ("N", "N2", "F"):
    ret = [wait(r) for r in kept if r["cell"] == "RETURN" and r["label"] == a]
    print(f"\nRETURN {a}: {sum(w > SLOW_MS for w in ret)} of {len(ret)} over {SLOW_MS} ms: {sorted(ret)}", end="")
print("\n\nThe rule:", "; ".join(verdict) or "no cell worse", "->",
      "proposed" if verdict == ["RETURN falls beyond the noise: yes"] else "not proposed")
