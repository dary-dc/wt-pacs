#!/usr/bin/env python3
"""The ranked sitting read blind by its rule (docs/queue/PHONE-ROUND-SITTING-RANKED.md §Rule), written apart from its tools/ranked_read.py.

usage: read.py SITTING_DIR LAST_NIGHT_ROWS.jsonl
"""
import json, sys
from bisect import bisect_left
from math import comb
from pathlib import Path
from statistics import median

D, NIGHT = Path(sys.argv[1]), Path(sys.argv[2])
REFRESH_MS, LATE_MS = 1000 / 60, 100
ORDER = {"J": ["J1-B", "J2-A", "J3-A", "J4-B"], "D": ["D1-B", "D2-A", "D3-A", "D4-B"], "T": ["T1-B", "T2-A", "T3-A", "T4-B"]}
SUBARMS = {"J": ["filled", "filling"], "D": ["view", "exact", "level"], "T": ["webtransport", "websocket"]}


def load(p):
    return [json.loads(l) for l in open(p)]


def waits(steps, paints):
    """Per step, ms until that frame or a later-stepped one is painted at or after the step; None if never."""
    out = []
    for k, (_, at, _) in enumerate(steps):
        wanted = {s[0] for s in steps[k:]}
        hit = [p[1] - at for p in paints if p[0] in wanted and p[1] >= at]
        out.append(min(hit) if hit else None)
    return out


def measures(r):
    """name -> (value, fixed floor or None for a tenth of B's median)."""
    m = {"first picture ms": (r["firstPictureMs"], None), "fill ms": (r["fillMs"], None)}
    for p in r["phases"]:
        if p["step"].startswith("p"):
            m["Lossless frame 0 ms"] = (p["presses"][0]["ms"], None)
        elif p["step"].startswith("f"):
            w = waits(p["steps"], p["paints"])
            known = [x for x in w if x is not None] or [float("inf")]
            m["scroll median wait ms"] = (median(x if x is not None else max(known) for x in w), REFRESH_MS)
            m["scroll longest wait ms"] = (max(known), REFRESH_MS)
            m["scroll steps over 100 ms"] = (sum(x is None or x > LATE_MS for x in w), 1)
            m["scroll frames passed by"] = (len({s[0] for s in p["steps"]} - {q[0] for q in p["paints"]}), 1)
    return m


def ci(values):
    """The median's interval from order statistics with coverage >= 95 %; None under six values."""
    n, v = len(values), sorted(values)
    best = 0
    for k in range(1, n // 2 + 1):
        if 1 - 2 * sum(comb(n, j) for j in range(k)) / 2 ** n >= 0.95:
            best = k
    return (v[best - 1], v[n - best]) if best else None


def judge(iv, floor):
    if iv is None:
        return "not decided (under six pairs)"
    lo, hi = iv
    if hi < -floor:
        return "HELP"
    if lo > floor:
        return "COST"
    if -floor < lo and hi < floor:
        return "tie"
    return "not decided"


def sampled(path):
    """(times ms, counters...) from a per-second sampler log."""
    rows = [list(map(int, l.split())) for l in open(path) if l.strip()]
    return [r[0] for r in rows], rows


def over(t, rows, col, a, b):
    """Counter increase from the last sample at or before a to the first at or after b (the open's span, rounded out)."""
    i = max(bisect_left(t, a) - 1, 0)
    j = min(bisect_left(t, b), len(t) - 1)
    return rows[j][col] - rows[i][col]


def sessions(block):
    """Each QUIC session's (start ms, close ms, sent, lost) from its closed path row."""
    return [(r["unix_ms"] - r["t_ms"], r["unix_ms"], r["sent_bytes"], r["lost_bytes"]) for r in load(D / block / "path.jsonl") if r["closed"]]


ht, hrows = sampled(D / "host-tx.log")
pt, prows = sampled(D / "phone-bytes.log")


def opens(block):
    ss = sessions(block)
    out = []
    for r in load(D / block / "rows.jsonl"):
        if r["kind"] != "open":
            continue
        a, b = r["navigation"], r["at"] * 1000
        mine = [s for s in ss if a - 500 <= s[0] <= b]
        r["_m"] = measures(r)
        r["_m"]["server sent bytes"] = (sum(s[2] for s in mine), None)
        r["_m"]["server lost bytes"] = (sum(s[3] for s in mine), None)
        r["_m"]["host tx bytes"] = (over(ht, hrows, 1, a, b), None)
        r["_m"]["phone mobile rx bytes"] = (over(pt, prows, 1, a, b), None)
        r["_sessions"] = len(mine)
        out.append(r)
    return out


def night_spread():
    """Last night's spread per (cell, arm, measure): max(1 - min/median, max/median - 1), six opens each."""
    got = {}
    for r in load(NIGHT):
        if r.get("kind") == "open" and r["ok"] and r["cell"] != "warm-up":
            for k, (v, _) in measures(r).items():
                got.setdefault((r["cell"], r["arm"], k), []).append(v)
    return {k: max(1 - min(v) / median(v), max(v) / median(v) - 1) for k, v in got.items() if median(v) > 0}


spread = night_spread()
print("# Last night's spread (2026-12-10 cellular sitting), per cell arm measure")
for k, v in sorted(spread.items()):
    if "scroll" not in k[2]:
        print(f"  {k[0]} {k[1]:13} {k[2]:22} {v:.0%}")

failed = {}
for cell, blocks in ORDER.items():
    per = {"A": [], "B": []}
    for blk in blocks:
        arm = blk[-1]
        for r in opens(blk):
            if r["cell"] == "warm-up":
                continue
            if not r["ok"]:
                failed[(cell, arm)] = failed.get((cell, arm), 0) + 1
            per[arm].append(r)
    print(f"\n# Cell {cell}: A = 54d92c0b6 (ranked, bbr), B = 62a084283 (one stream, cubic-restart); A - B, k-th open with k-th in block order")
    for sub in SUBARMS[cell]:
        A = [r for r in per["A"] if r["arm"] == sub and r["ok"]]
        B = [r for r in per["B"] if r["arm"] == sub and r["ok"]]
        n = min(len(A), len(B))
        print(f"## {cell} {sub}: {len(A)} A opens, {len(B)} B opens, {n} pairs; QUIC sessions joined A {sum(r['_sessions'] for r in A)}, B {sum(r['_sessions'] for r in B)}")
        for name in A[0]["_m"]:
            a = [r["_m"][name][0] for r in A[:n]]
            b = [r["_m"][name][0] for r in B[:n]]
            d = [x - y for x, y in zip(a, b)]
            iv = ci(d)
            fixed = A[0]["_m"][name][1]
            kit = fixed if fixed is not None else 0.1 * median(b)
            sp = spread.get((cell, sub, name))
            floor = max(kit, sp * median(b)) if sp is not None and "bytes" not in name else kit
            ratio = (f"; ratio of medians {median(a) / median(b):.2f}" if median(b) else "")
            ivs = f"[{iv[0]:+.0f}, {iv[1]:+.0f}]" if iv else "none"
            print(f"  {name:24} A {median(a):>12.0f}  B {median(b):>12.0f}  diff {median(d):+12.0f} {ivs:>26}  floor {floor:.0f}{ratio}  -> {judge(iv, floor)}")
print("\nfailed opens (counted cells):", failed or "none")

print("\n# Survival (Wi-Fi; 4 runs a cell an arm; no interval)")
for cell in ("O", "O-press"):
    for arm, blocks in (("A", ["s1-A", "s4-A"]), ("B", ["s2-B", "s3-B"])):
        runs = [r for b in blocks for r in load(D / b / "rows.jsonl") if r["cell"] == cell]
        withheld = sum(max(s["withheld"] for s in r["samples"]) for r in runs)
        lines = [f"len {r['length']} noticed {r.get('noticedMs')} back {r.get('backMs')} ok {r['ok']} owedAtT0 {r.get('owedAtT0')} have {r['samples'][-1]['have']} fillMs {r['samples'][-1]['fillMs']:.0f} quality {r['samples'][-1]['quality']}" for r in runs]
        print(f"  {cell} {arm}: withheld (max over samples, summed) {withheld}")
        for x in lines:
            print("     ", x)
