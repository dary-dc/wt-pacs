#!/usr/bin/env python3
"""H2-ARM-RUN-REVIEW: the run's verdicts re-derived from the rows and the jobs' switch logs, written from
delivery-prior-art.md §8.1 and §8.1.1's rule before reading h2_read.py.
usage: rederive.py ROWS:JOBDIR[,ROWS:JOBDIR...] (one run; a run may join segments from two jobs) PROFILE"""
import json, sys
import numpy as np

def load(rows, job):
    blocks = [json.loads(l) for l in open(f"{job}/switch.jsonl")]
    checks = []
    for l in open(rows):
        if not l.startswith("h3 {"):
            continue
        d = json.loads(l[3:])
        if "void" in d or d.get("cell") not in ("K0", "K1", "K2", "K3"):
            continue
        b = [b for b in blocks if b["start"] <= d["t0"] and d["t1"] <= b["end"]]
        if len(b) != 1:
            continue  # the warm-up, or a check across a switch
        d["blk"] = b[0]
        checks.append(d)
    ss = [json.loads(l) for l in open(f"{job}/ss.jsonl")]
    return blocks, checks, ss

def reading(d, cell, what="ms"):
    v = d.get("K0dial" if (cell == "K0" and d["arm"] == "W") else cell)
    return None if v is None else v.get(what)

def stall(arr, rtt):
    return sum(b - a for a, b in zip(arr, arr[1:]) if b - a > rtt / 2)

def table(checks, profile, cell, what="ms", rtt=None):
    """{(kind, round): {arm: value}}"""
    t = {}
    for d in checks:
        if d["blk"]["profile"] != profile or d["cell"] != cell:
            continue
        if what == "stall":
            if "arrivals" not in d.get(cell, {}):
                continue
            v = stall(d[cell]["arrivals"], rtt)
        else:
            v = reading(d, cell, what)
        if v is None:
            continue
        t.setdefault((d["blk"]["kind"], d["round"]), {})[d["arm"]] = v
    return t

RNG_N = 10000
def boot_within(r):
    r = np.asarray(r)
    rng = np.random.default_rng(1)
    idx = rng.integers(0, len(r), (RNG_N, len(r)))
    meds = np.median(r[idx], axis=1)
    return np.median(r), np.percentile(meds, 2.5), np.percentile(meds, 97.5)

def boot_across(a, b):
    a, b = np.asarray(a), np.asarray(b)
    rng = np.random.default_rng(1)
    ma = np.median(a[rng.integers(0, len(a), (RNG_N, len(a)))], axis=1)
    mb = np.median(b[rng.integers(0, len(b), (RNG_N, len(b)))], axis=1)
    s = ma / mb - 1
    return np.median(a) / np.median(b) - 1, np.percentile(s, 2.5), np.percentile(s, 97.5)

def within(t, kind, x, y):
    r = [v[x] / v[y] - 1 for (k, _), v in sorted(t.items()) if k == kind and x in v and y in v and v[y] > 0]
    return (len(r),) + boot_within(r) if len(r) >= 2 else (len(r), None, None, None)

def across(t, x, anchor, ka, kb):
    """X ÷ anchor of its round, block kind ka against kb; anchor None: X's raw reading."""
    def vals(k):
        return [v[x] / (v[anchor] if anchor else 1) for (kk, _), v in sorted(t.items())
                if kk == k and x in v and (anchor is None or (anchor in v and v[anchor] > 0))]
    a, b = vals(ka), vals(kb)
    if len(a) < 2 or len(b) < 2:
        return (len(a), len(b), None, None, None)
    return (len(a), len(b)) + boot_across(a, b)

def verdict(lo, hi, m):
    if lo is None:
        return "n/a"
    if hi < -m:
        return "better"
    if lo > m:
        return "worse"
    if lo >= -m and hi <= m:
        return "tie"
    return "not decided"

def pct(x):
    return "    -" if x is None else f"{100 * x:+6.1f}"

def main():
    pairs = [p.split(":") for p in sys.argv[1].split(",")]
    profile = sys.argv[2]
    checks, ss_all, blocks_all = [], [], []
    for rows, job in pairs:
        b, c, s = load(rows, job)
        checks += c; ss_all += s; blocks_all += b
    seg = [b for b in blocks_all if b["profile"] == profile]
    lo_t, hi_t = min(b["start"] for b in seg), max(b["end"] for b in seg)
    mins = [s["minrtt_ms"] for e in ss_all if lo_t <= e["utc_ms"] <= hi_t for s in e["sockets"] if s.get("peer") == "runner"]
    rtt = float(np.median(mins))
    kinds = sorted({b["kind"] for b in seg})
    print(f"{profile}: checks in blocks {sum(1 for d in checks if d['blk']['profile'] == profile)}; H minrtt median {rtt:.1f} ms")
    for k in kinds:
        n = {c: len({r for (kk, r) in table(checks, profile, c) if kk == k}) for c in ("K0", "K1", "K2", "K3")}
        print(f"  rounds in {k} blocks: {n}")
    k1 = table(checks, profile, "K1")
    aa = within(k1, "cubic", "HH", "H")
    m = max(0.02, abs(aa[2]), abs(aa[3]))
    aa_all = [v["HH"] / v["H"] - 1 for v in k1.values() if "HH" in v and "H" in v]
    print(f"  floor: K1 H'/H cubic n={aa[0]} med {pct(aa[1])} [{pct(aa[2])}, {pct(aa[3])}] -> m {100*m:.1f} %")
    out = []
    def row(name, res, mm, n):
        med, lo, hi = res[-3:]
        v = verdict(lo, hi, mm)
        out.append((name, v))
        print(f"  {name:34} n={n:<7} {pct(med)} [{pct(lo)}, {pct(hi)}] m {100*mm:4.1f}  {v}")
    cells = ("K0", "K1", "K2", "K3")
    for c in cells:
        t = table(checks, profile, c)
        if not t:
            continue
        for x, y in (("H", "S"), ("W", "S"), ("W", "H")):
            if c == "K0" and x == "W":
                continue
            r = within(t, "cubic", x, y)
            if r[1] is not None:
                row(f"{c} {x}/{y} cubic", r, m, str(r[0]))
        if "bbr" in kinds:
            sa = across(t, "S", None, "bbr", "cubic")
            ms = max(0.02, abs(sa[3]), abs(sa[4])) if sa[2] is not None else 0.02
            for x in ("H", "W"):
                if c == "K0" and x == "W":
                    continue
                r = across(t, x, "S", "bbr", "cubic")
                if r[2] is not None:
                    row(f"{c} {x} bbr/cubic (/S)", r, ms, f"{r[0]}/{r[1]}")
            print(f"      ({c} S bbr/cubic raw A/A {pct(sa[2])} [{pct(sa[3])}, {pct(sa[4])}])")
        if "stock" in kinds and c in ("K1", "K2"):
            r = across(t, "S", "W", "stock", "cubic")
            wa = across(t, "W", None, "stock", "cubic")
            mw = max(0.02, abs(wa[3]), abs(wa[4]))
            row(f"{c} S-stock/S (/W)", r, mw, f"{r[0]}/{r[1]}")
            print(f"      ({c} W stock/cubic raw A/A {pct(wa[2])} [{pct(wa[3])}, {pct(wa[4])}])")
    t = table(checks, profile, "K2", "stall", rtt)
    for x, y in (("H", "S"),):
        r = within(t, "cubic", x, y)
        print(f"  K2 stall medians ms cubic: H {np.median([v['H'] for (k,_),v in t.items() if k=='cubic' and 'H' in v]):.0f} "
              f"S {np.median([v['S'] for (k,_),v in t.items() if k=='cubic' and 'S' in v]):.0f}")
        if "bbr" in kinds:
            print(f"  K2 stall medians ms bbr: H {np.median([v['H'] for (k,_),v in t.items() if k=='bbr' and 'H' in v]):.0f} "
                  f"S {np.median([v['S'] for (k,_),v in t.items() if k=='bbr' and 'S' in v]):.0f}")
            r = across(t, "H", None, "bbr", "cubic")
            sa = across(t, "S", None, "bbr", "cubic")
            ms = max(0.02, abs(sa[3]), abs(sa[4]))
            row("K2 stall H bbr/cubic (raw)", r, ms, f"{r[0]}/{r[1]}")
            print(f"      (stall S bbr/cubic raw A/A {pct(sa[2])} [{pct(sa[3])}, {pct(sa[4])}])")
    # medians of raw readings, cubic blocks
    for c in cells:
        t = table(checks, profile, c)
        if not t:
            continue
        s = []
        for k in kinds:
            for x in ("S", "H", "W"):
                v = [vv[x] for (kk, _), vv in t.items() if kk == k and x in vv]
                if v:
                    s.append(f"{k[:2]}:{x} {np.median(v):.0f}")
        print(f"  median ms {c}: " + "  ".join(s))
    # K0 connect, SC2
    t0c = table(checks, profile, "K0", "connectMs")
    for x, lo_, hi_ in (("S", .5, 1.5), ("H", 1.5, 2.5)):
        v = np.median([vv[x] for vv in t0c.values() if x in vv])
        print(f"  SC2 K0 {x} connect median {v:.0f} ms = {v/rtt:.2f} RTT (band {lo_}-{hi_})")
    t0 = table(checks, profile, "K0")
    d = np.median([vv["H"] - vv["S"] for vv in t0.values() if "H" in vv and "S" in vv])
    print(f"  SC2 K0 H-S median {d:.0f} ms = {d/rtt:.2f} RTT (band 0.5-1.5)")
    return out

if __name__ == "__main__":
    main()
