#!/usr/bin/env python3
"""H2-ARM-EXT's verdicts re-derived from §8.1 and §8.1.1 alone, written before reading h2_read.py.

usage: rederive.py DIR [--void90]   (DIR holds c1.txt ... e2.txt and job-C1/ ... job-E2/)
A check counts in a block when its t0 and t1 both fall inside the switch log's block; a round with a check
started before the segment's first block is the warm-up round and is dropped whole (§8.1.1: "one warm-up round (discarded)"). --void90 also voids
every check whose reading passes 90 s (§8.1.1: "A check past 90 s is void")."""
import json, sys, statistics as st
import numpy as np

DIR, VOID90 = sys.argv[1], "--void90" in sys.argv
RUNS = {"burst1-40": [("c1", "C1"), ("e2", "E2")], "policer-10": [("d1", "D1"), ("d2", "D2")]}

def load(f, J, profile):
    sw = [json.loads(l) for l in open(f"{DIR}/job-{J}/switch.jsonl")]
    sw = [s for s in sw if s["profile"] == profile]
    ss = [json.loads(l) for l in open(f"{DIR}/job-{J}/ss.jsonl")]
    lo, hi = sw[0]["start"], sw[-1]["end"]
    mins = [k["minrtt_ms"] for x in ss if lo <= x["utc_ms"] <= hi for k in x["sockets"] if k["peer"] == "runner"]
    rtt = st.median(mins)
    out, voids = {}, {}
    rows = [json.loads(l[3:]) for l in open(f"{DIR}/{f}.txt") if l.startswith("h3 {")]
    warm = {r["round"] for r in rows if lo - 600000 <= r["t0"] < lo}
    for r in rows:
        if r["round"] in warm:
            continue
        b = [s for s in sw if s["start"] <= r["t0"] and r["t1"] <= s["end"]]
        if not b:
            continue
        kind, cell, arm = b[0]["kind"], r["cell"], r["arm"]
        c = r.get(cell, {})
        ms = c.get("ms") if isinstance(c, dict) else None
        reason = r.get("void") or (c.get("void") if isinstance(c, dict) else None)
        if ms is not None and VOID90 and ms > 90000:
            reason = "past 90 s"
        if reason or ms is None:
            voids.setdefault((kind, cell, arm), []).append(reason or "no reading")
            continue
        key = (kind, r["round"])
        out.setdefault(key, {})[(cell, arm)] = ms
        if cell == "K2" and "arrivals" in c:
            a = c["arrivals"]
            out[key][("K2stall", arm)] = sum(d for d in np.diff(a) if d > rtt / 2)
    return out, voids, rtt

def boot(x, y=None, seed=1, n=10000):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    if y is None:
        m = np.median(x - 1)
        bs = np.median(x[rng.integers(0, len(x), (n, len(x)))] - 1, axis=1)
    else:
        y = np.asarray(y, float)
        m = np.median(x) / np.median(y) - 1
        bs = np.median(x[rng.integers(0, len(x), (n, len(x)))], axis=1) / np.median(y[rng.integers(0, len(y), (n, len(y)))], axis=1) - 1
    return m, np.percentile(bs, 2.5), np.percentile(bs, 97.5)

def verdict(m, lo, hi, floor):
    if hi < -floor: return "better"
    if lo > floor: return "worse"
    if -floor <= lo and hi <= floor: return "tie"
    return "not decided"

def within(d, kind, num, den, cell):
    return [v[(cell, num)] / v[(cell, den)] for (k, _), v in sorted(d.items()) if k == kind and (cell, num) in v and (cell, den) in v]

def anchored(d, kind, arm, cell, anchor="S"):
    return within(d, kind, arm, anchor, cell)

def raw(d, kind, arm, cell):
    return [v[(cell, arm)] for (k, _), v in sorted(d.items()) if k == kind and (cell, arm) in v]

CELLS = ["K0", "K1", "K2", "K2stall"]
for prof, runs in RUNS.items():
    for f, J in runs:
        d, voids, rtt = load(f, J, prof)
        print(f"== {prof} {J} rtt {rtt:.1f} ms; voids in blocks: " + "; ".join(f"{k} {len(v)}x {sorted(set(x[:40] for x in v))}" for k, v in sorted(voids.items())))
        hh = boot(within(d, "cubic", "HH", "H", "K1"))
        m = max(0.02, abs(hh[1]), abs(hh[2]))
        print(f"  floor K1 H'/H {hh[0]:+.3f} [{hh[1]:+.3f},{hh[2]:+.3f}] -> m {m:.3f}")
        for cell in CELLS:
            for num, den in (("H", "S"), ("W", "S"), ("W", "H")):
                x = within(d, "cubic", num, den, cell)
                if len(x) < 2: continue
                b = boot(x)
                print(f"  {cell:7} {num}/{den} cubic n{len(x):2} {b[0]:+.3f} [{b[1]:+.3f},{b[2]:+.3f}] {verdict(*b, m)}")
            sx, sy = raw(d, "bbr", "S", cell), raw(d, "cubic", "S", cell)
            if len(sx) < 2 or len(sy) < 2: continue
            sa = boot(sx, sy)
            fl = max(0.02, abs(sa[1]), abs(sa[2]))
            print(f"  {cell:7} S bbr/cubic (A/A) n{len(sx)},{len(sy)} {sa[0]:+.3f} [{sa[1]:+.3f},{sa[2]:+.3f}] floor {fl:.3f}")
            for arm in ("H", "W"):
                x, y = anchored(d, "bbr", arm, cell), anchored(d, "cubic", arm, cell)
                if len(x) < 2 or len(y) < 2: continue
                b = boot(x, y)
                print(f"  {cell:7} {arm} bbr/cubic n{len(x)},{len(y)} {b[0]:+.3f} [{b[1]:+.3f},{b[2]:+.3f}] {verdict(*b, fl)}")
        for cell in CELLS:
            for kind in ("cubic", "bbr"):
                print(f"  median {kind:5} {cell:7} " + " ".join(f"{a}={st.median(raw(d, kind, a, cell)):.0f}" for a in ("S", "H", "HH", "W") if raw(d, kind, a, cell)))
