"""Blind re-derivation of HOST-ASK-QUEUE from the runner's job log and the host's switch logs (written from the protocol only)."""
import json, re, sys, random, statistics as st
log, switch, base, margin = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 1000
others = sys.argv[5].split(",") if len(sys.argv) > 5 else []
checks, stamp = [], {}
for line in open(log):
    m = re.search(r"round=(\d+) arm=ts stamp t0=(\d+) t1=(\d+) rcvbuf_errors=(\d+) (\d+)", line)
    if m:
        stamp[int(m[1])] = (int(m[2]), int(m[3]), int(m[5]) - int(m[4]))
    m = re.search(r"round=(\d+) arm=ts jump (\{.*\})", line)
    if m:
        d = json.loads(m[2]); d["t0"], d["t1"], d["rcv"] = stamp[int(m[1])]; d["round"] = int(m[1]); checks.append(d)
slots = [json.loads(l) for l in open(switch) if '"slot"' in l]
placed, dropped = [], 0
for c in checks:
    s = [s for s in slots if c["t0"] >= s["start"] + margin and c["t1"] <= s["end"] - margin]
    if s:
        c["arm"], c["block"] = s[0]["arm"], s[0]["block"]; placed.append(c)
    else:
        dropped += 1
print(f"checks in log {len(checks)}, placed {len(placed)}, outside a slot {dropped}, margin {margin} ms")
from collections import Counter
print("placed per arm", dict(Counter(c["arm"] for c in placed)), "errors", dict(Counter(c["arm"] for c in placed if "error" in c)),
      "afterFill", sum(1 for c in placed if c.get("afterFill")), "rcvbuf rises", sum(1 for c in placed if c["rcv"] > 0))
blocks = sorted({c["block"] for c in placed})
def med(arm, cell, b, key):
    v = [c[key] for c in placed if c["arm"] == arm and c["cell"] == cell and c["block"] == b and key in c and "error" not in c and not c.get("afterFill")]
    return st.median(v) if v else None
def paired(x, cell, key):
    out = []
    for b in blocks:
        p, q = med(base, cell, b, key), med(x, cell, b, key)
        if p is not None and q is not None:
            out.append((q - p) / p)
    return out
def boot(v, n=10000):
    r = random.Random(1); ms = sorted(st.median([r.choice(v) for _ in v]) for _ in range(n))
    return ms[int(0.025 * n)], ms[int(0.975 * n) - 1]
for x in others:
    for cell in ("J1", "J3", "F"):
        for key in (("jumpMs", "fillMs") if cell != "F" else ("fillMs",)):
            v = paired(x, cell, key)
            if not v: continue
            lo, hi = boot(v)
            print(f"{x}-{base} {cell} {key:7s} n={len(v)} median {100*st.median(v):+6.1f} % [{100*lo:+6.1f}, {100*hi:+6.1f}] below0 {sum(1 for d in v if d<0)}/{len(v)} blocks {' '.join(f'{100*d:+.1f}' for d in v)}")
