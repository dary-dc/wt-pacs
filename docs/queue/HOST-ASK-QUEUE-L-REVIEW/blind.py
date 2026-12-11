"""Blind re-derivation of HOST-ASK-QUEUE-L from the runner's job log and the host's switch logs, written from the form-L protocol only."""
import json, re, sys, random, statistics as st
from collections import Counter
log, margin = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1000
checks, stamp = [], {}
for line in open(log):
    m = re.search(r"round=(\d+) arm=ts stamp t0=(\d+) t1=(\d+) rcvbuf_errors=(\d+) (\d+)", line)
    if m:
        stamp[int(m[1])] = (int(m[2]), int(m[3]), int(m[5]) - int(m[4]))
    m = re.search(r"round=(\d+) arm=ts jump (\{.*\})", line)
    if m:
        d = json.loads(m[2]); d["t0"], d["t1"], d["rcv"] = stamp[int(m[1])]; d["round"] = int(m[1]); checks.append(d)
slots = []
for job in ("aa", "l"):
    for l in open(f"{job}-switch.jsonl"):
        if '"slot"' in l:
            s = json.loads(l); s["job"] = job; slots.append(s)
placed, unplaced = [], []
for c in checks:
    s = [s for s in slots if c["t0"] >= s["start"] + margin and c["t1"] <= s["end"] - margin]
    if s:
        c["arm"], c["block"], c["job"] = s[0]["arm"], s[0]["block"], s[0]["job"]; placed.append(c)
    else:
        unplaced.append(c)
print(f"margin {margin} ms: checks in log {len(checks)}, placed {len(placed)}, not placed {len(unplaced)}")
for job in ("aa", "l"):
    p = [c for c in placed if c["job"] == job]
    print(f" {job}: placed per arm {dict(Counter(c['arm'] for c in p))}")
    print(f"   failed per arm {dict(Counter(c['arm'] for c in p if 'error' in c))}: " + "; ".join(f"r{c['round']} {c['arm']} b{c['block']} {c['cell']} {c['error']}" for c in p if "error" in c))
    for arm in sorted({c['arm'] for c in p}):
        for cell in ("J1", "J3"):
            a = [c for c in p if c["arm"] == arm and c["cell"] == cell]
            if a:
                print(f"   afterFill {arm} {cell} {sum(1 for c in a if c.get('afterFill'))}/{len(a)}")
    print(f"   rcvbuf rises {sum(1 for c in p if c['rcv'] > 0)}")
print("failed checks not placed: " + "; ".join(f"r{c['round']} {c['cell']} {c['error']}" for c in unplaced if "error" in c))
def med(job, arm, cell, b, key):
    v = [c[key] for c in placed if c["job"] == job and c["arm"] == arm and c["cell"] == cell and c["block"] == b
         and key in c and "error" not in c and not c.get("afterFill")]
    return st.median(v) if v else None
def paired(job, base, x, cell, key):
    out = []
    for b in sorted({c["block"] for c in placed if c["job"] == job}):
        p, q = med(job, base, cell, b, key), med(job, x, cell, b, key)
        if p is not None and q is not None:
            out.append((b, (q - p) / p))
    return out
def boot(v, n=10000):
    r = random.Random(1); ms = sorted(st.median([r.choice(v) for _ in v]) for _ in range(n))
    return ms[int(0.025 * n)], ms[int(0.975 * n) - 1]
spread = {}
for job, base, xs in (("aa", "P", ["PP"]), ("l", "P", ["R", "W"])):
    for x in xs:
        for cell in ("J1", "J3", "F"):
            for key in (("jumpMs", "fillMs") if cell != "F" else ("fillMs",)):
                bv = paired(job, base, x, cell, key)
                if not bv: continue
                v = [d for _, d in bv]; lo, hi = boot(v)
                if x == "PP": spread[(cell, key)] = max(abs(lo), abs(hi))
                print(f"{x}-{base} {cell} {key:7s} n={len(v)} median {100*st.median(v):+7.1f} % [{100*lo:+7.1f}, {100*hi:+7.1f}]"
                      + (f" A/A spread {100*spread[(cell, key)]:.1f} %" if x == "PP" else f" |median|>spread {abs(st.median(v)) > spread.get((cell, key), 9e9)}")
                      + f" blocks {' '.join(f'b{b}:{100*d:+.1f}' for b, d in bv)}")
r = paired("l", "P", "R", "J1", "fillMs")
print(f"PR 473 fill: R J1 fill >= 1.04 x P in {sum(1 for _, d in r if d >= 0.04)} of {len(r)} blocks (reproduced if >= 7 of 9)")
for arm in ("P", "R", "W"):
    for cell in ("J1", "J3"):
        bm = [med("l", arm, cell, b, "jumpMs") for b in range(9)]
        bm = [m for m in bm if m is not None]
        print(f"block medians {arm} {cell} jumpMs min {min(bm)} max {max(bm)} ratio {max(bm)/min(bm):.1f}")
