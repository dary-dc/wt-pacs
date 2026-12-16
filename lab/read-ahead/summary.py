#!/usr/bin/env python3
"""READ-AHEAD-O1's reading of run.mjs's rows by the rule in claude/work-ledger:docs/queue/READ-AHEAD-O1.md.

    python3 summary.py rows.jsonl
"""
import json, random, statistics as st, sys

METRIC = {"J1": "jumpMs", "K1": "jumpMs", "RT": "rMs", "S": "sMs", "X": "xMs"}
ARMS = ("V", "AA", "P", "F")


def boot(a, b, n=2000, seed=1):
    """The median ratio median(a) / median(b) and its bootstrap 95 % interval, resampling visits."""
    rnd = random.Random(seed)
    r = sorted(st.median(rnd.choices(a, k=len(a))) / st.median(rnd.choices(b, k=len(b))) for _ in range(n))
    return st.median(a) / st.median(b), r[int(0.025 * n)], r[int(0.975 * n)]


def worse(v, other, band_ratio):
    """Worse past the band: the larger of 30 ms, 5 % and the A/A spread."""
    ratio = st.median(v) / st.median(other)
    band = max(30 / st.median(other), 0.05, band_ratio)
    return ratio > 1 + band, band


def main(path):
    rows = [json.loads(l) for l in open(path)]
    kept = [r for r in rows if not r.get("error") and not r.get("void")]
    print(f"visits {len(rows)}, kept {len(kept)}, void {sum(1 for r in rows if r.get('void'))}, failed {sum(1 for r in rows if r.get('error'))}")
    for r in rows:
        if r.get("error"):
            print(f"  failed: r{r['round']} {r['form']} {r['cell']} {r['label']}: {r['error']}")
    forms = sorted({r["form"] for r in rows}, key=["CLEAN", "LTE", "LOSS", "DEEP18"].index)
    cells = [c for c in METRIC if any(r["cell"] == c for r in rows)]
    print("\n== setup check c1, on K1: keep frames (index 16 or more, not asks) written before frame 49, and 49 written as an ask")
    for form in forms:
        for a in ARMS:
            v = [r for r in kept if r["form"] == form and r["cell"] == "K1" and r["label"] == a]
            if not v:
                continue
            ok = 0
            for r in v:
                w = r["server"].get("written") or []
                k = w.index("a49") if "a49" in w else None
                ok += k is not None and any(isinstance(x, int) and x >= 16 for x in w[:k])
            print(f"{form:7} {a:3} {ok} of {len(v)}")
    print("\n== setup check c2: frames written by the lossy server per visit (median), J1 and X")
    for form in forms:
        for cell in ("J1", "K1", "X"):
            out = [f"{a} {st.median(r['server']['frames'] for r in kept if r['form'] == form and r['cell'] == cell and r['label'] == a):.0f}"
                   for a in ARMS if any(r["form"] == form and r["cell"] == cell and r["label"] == a for r in kept)]
            print(f"{form:7} {cell:3} " + ", ".join(out))
    print("\n== data used: the lossy server's UDP bytes per visit, MB (median)")
    for form in forms:
        for cell in cells:
            out = [f"{a} {st.median(r['server'].get('udp_tx_bytes', 0) for r in kept if r['form'] == form and r['cell'] == cell and r['label'] == a) / 1e6:.1f}"
                   for a in ARMS if any(r["form"] == form and r["cell"] == cell and r["label"] == a for r in kept)]
            print(f"{form:7} {cell:3} " + ", ".join(out))
    print("\n== the cells: medians (ms), V / P and V / F with 95 % intervals, the band, the verdict")
    fails = {"R1": [], "R2": []}
    for cell in cells:
        m = METRIC[cell]
        for form in forms:
            arm = {a: [r[m] for r in kept if r["form"] == form and r["cell"] == cell and r["label"] == a and r.get(m) is not None] for a in ARMS}
            if not all(arm[a] for a in ARMS):
                print(f"{cell:3} {form:7} incomplete: " + ", ".join(f"{a} {len(arm[a])}" for a in ARMS))
                continue
            aa = abs(st.median(arm["AA"]) / st.median(arm["V"]) - 1)
            vp, vf = boot(arm["V"], arm["P"]), boot(arm["V"], arm["F"])
            wp, band = worse(arm["V"], arm["P"], aa)
            better = "P" if st.median(arm["P"]) <= st.median(arm["F"]) else "F"
            wb, _ = worse(arm["V"], arm[better], aa)
            med = ", ".join(f"{a} {st.median(arm[a]):.0f} (n {len(arm[a])})" for a in ARMS)
            print(f"{cell:3} {form:7} {med}; V/P x{vp[0]:.3f} [{vp[1]:.2f}-{vp[2]:.2f}], V/F x{vf[0]:.3f} [{vf[1]:.2f}-{vf[2]:.2f}]; "
                  f"AA/V {aa:.3f}, band {band:.3f}; vs P {'WORSE' if wp else 'no worse'}, vs better ({better}) {'WORSE' if wb else 'no worse'}")
            if wp:
                fails["R1"].append(f"{cell} {form}")
            if wb and cell != "X":
                fails["R2"].append(f"{cell} {form}")
    if "RT" in cells:
        print("\n== RT's turn (tMs) and frames passed, medians")
        for form in forms:
            out = []
            for a in ARMS:
                v = [r for r in kept if r["form"] == form and r["cell"] == "RT" and r["label"] == a]
                if v:
                    out.append(f"{a} t {st.median(r['tMs'] for r in v):.0f} ms, passed r {st.median(r['rPassed'] for r in v):.0f} t {st.median(r['tPassed'] for r in v):.0f}")
            print(f"{form:7} " + "; ".join(out))
    print(f"\nR1 (read-ahead as the default, no worse than window everywhere, X included): {'PASS' if not fails['R1'] else 'FAIL on ' + ', '.join(fails['R1'])}")
    print(f"R2 (O1: no worse than the better of window and on demand, X apart): {'PASS' if not fails['R2'] else 'FAIL on ' + ', '.join(fails['R2'])}")


if __name__ == "__main__":
    main(sys.argv[1])
