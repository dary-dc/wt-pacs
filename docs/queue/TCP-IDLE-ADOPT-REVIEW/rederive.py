"""Independent re-derivation of TCP-IDLE-ADOPT's readings from rows + switch log (review's own reader)."""
import json, sys, statistics as st
import numpy as np
rows_p, log_p = sys.argv[1], sys.argv[2]
SPARE = 5000
blocks = {}
for ln in open(log_p):
    at, mark, val, read = ln.strip().split(",", 3)
    rd = dict(x.split("=") for x in read.split())
    if mark == "end": continue
    k = mark.split("-")[0]
    b = blocks.setdefault(k, {"v": val, "ok": True})
    b["end" if mark.endswith("read") else "start"] = int(at)
    if not (rd["server"] == val and rd["web"] == val): b["ok"] = False
checks = []
for ln in open(rows_p):
    if ln.startswith("h3 {"):
        checks.append(json.loads(ln[3:]))
rounds = {}
for c in checks:
    rounds.setdefault(c["round"], {})[c["arm"]] = c
def block_of(r):
    t0 = min(c["t0"] for c in r.values()); t1 = max(c["t1"] for c in r.values())
    for b in blocks.values():
        if b["ok"] and t0 >= b["start"] + SPARE and t1 <= b["end"] - SPARE: return b["v"]
    return None
kept = {"0": [], "1": []}; out = 0
for n, r in sorted(rounds.items()):
    v = block_of(r)
    if v is None or set(r) != {"W", "WW", "WS", "H2"}: out += 1; continue
    kept[v].append(r)
print(f"kept at 0 {len(kept['0'])}, at 1 {len(kept['1'])}, out {out}")
rng = np.random.default_rng(7)
def ratios(rs, cell, arm):
    xs = []
    for r in rs:
        try: xs.append(r[arm][cell]["ms"] / r["W"][cell]["ms"])
        except (KeyError, TypeError): pass
    return np.array(xs)
def E(a0, a1): return np.median(a0) / np.median(a1) - 1
def boot(a0, a1, n=10000):
    i0 = rng.integers(0, len(a0), (n, len(a0))); i1 = rng.integers(0, len(a1), (n, len(a1)))
    e = np.median(a0[i0], axis=1) / np.median(a1[i1], axis=1) - 1
    return np.percentile(e, [2.5, 97.5])
def verdict(lo, hi, m):
    if hi < -m: return "lower"
    if lo > m: return "higher"
    if lo >= -m and hi <= m: return "no change"
    return "not decided"
for cell in ("C2r", "C2a", "C2a5"):
    w0, w1 = ratios(kept["0"], cell, "WW"), ratios(kept["1"], cell, "WW")
    lo, hi = boot(w0, w1); m = max(0.02, abs(lo), abs(hi))
    print(f"{cell:5} WW E {E(w0,w1):+.1%} [{lo:+.1%},{hi:+.1%}] m {m:.1%}")
    for arm in ("WS", "H2"):
        a0, a1 = ratios(kept["0"], cell, arm), ratios(kept["1"], cell, arm)
        if len(a0) < 8 or len(a1) < 8: print(f"      {arm} n {len(a0)}/{len(a1)} too few"); continue
        lo, hi = boot(a0, a1)
        print(f"      {arm} n {len(a0)}/{len(a1)} E {E(a0,a1):+.1%} [{lo:+.1%},{hi:+.1%}] {verdict(lo,hi,m)}; {arm}/W med at0 {np.median(a0)-1:+.0%} at1 {np.median(a1)-1:+.0%}")
