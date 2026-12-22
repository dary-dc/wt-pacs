"""§6 and §7.1's jump claims as the corrected page words them, recomputed from rows.jsonl and recheck.jsonl; and §9.1's void jumps."""
import json, re, sys
from statistics import median
def over(r): return int(re.search(r"server->client sent \d+ lost \d+ overflowed (\d+)", r["udp"]).group(1))
for f in sys.argv[1:3]:
    rows = [json.loads(l) for l in open(f) if l.strip()]
    js = [r for r in rows if r["cell"] == "JUMP"]
    k = [r for r in js if not r.get("void") and not r.get("error")]
    print(f, "JUMP visits", len(js), "kept", len(k))
    for a in sorted({r["label"] for r in k}):
        fast = [r["steps"][-1] for r in k if r["label"] == a and r["steps"][-1] < 900]
        print(f"  {a} fast median {median(fast)}")
    slow = [over(r) for r in k if r["steps"][-1] >= 900]; fast = [over(r) for r in k if r["steps"][-1] < 900]
    print("  slow", len(slow), "overflow", min(slow), max(slow), "zero-overflow slow:", sum(o == 0 for o in slow), "| fast", len(fast), "max overflow", max(fast))
rows = [json.loads(l) for l in open(sys.argv[3]) if l.strip()]
print("§9.1 void jumps:", [(r["round"], r["label"], r["cell"], r["steps"][-1], over(r)) for r in rows if r["cell"].startswith("JUMP") and r.get("void")])
