#!/usr/bin/env python3
"""BBR-CUBIC-RANDOM step 3: arms B (`bbr`), R (`cubic-restart`), C (`cubic-classify`) on ranked streams, read by the rule in
docs/transport/bbr-cost.md §BBR-CUBIC-RANDOM: the firm checks first, then each form and cell. Bytes from every visit,
timings from the visits the relay kept (every visit where an arm has none kept).

    python3 lab/bbr-cubic-random/arms.py rows/arms-1211.jsonl.gz
"""
import gzip
import json
import random
import re
import statistics as st
import sys

med = st.median
ARMS, FORMS, CELLS = ("B", "R", "C"), ("LOSS", "DEEP18", "JIT20"), ("J1", "J3", "K", "X")


def fill(r):
    """K's own window from the jump, else the view's fill."""
    return r["refillMs"] if r["cell"] == "K" else r["fillMs"]


def second(r):
    """The cell's other time: the exact frame's for X, the jump's else."""
    return r["exactMs"] if r["cell"] == "X" else r["jumpMs"]


def overflow(r):
    m = re.search(r"server->client sent (\d+) lost \d+ overflowed (\d+)", r["udp"][0])
    return int(m.group(2))


def opening(events):
    """Epoch-opening, non-persistent congestion events, as lab/loss-class's unit; `skipped` when the window held."""
    out, epoch = [], None
    for e in sorted(events, key=lambda e: e["now_ns"]):
        if e["persistent"]:
            continue
        if epoch is None or e["sent_ns"] > epoch:
            epoch = e["now_ns"]
            out.append(e)
    return out


def skipped(r):
    ev = opening(r.get("losses", []))
    return sum(e["window_after"] >= e["window_before"] for e in ev), len(ev)


def ratio_ci(a, b, n=2000):
    rnd = random.Random(1)
    rs = sorted(med(rnd.choices(a, k=len(a))) / med(rnd.choices(b, k=len(b))) for _ in range(n))
    return med(a) / med(b), rs[int(0.025 * n)], rs[int(0.975 * n) - 1]


def main(path):
    every = [json.loads(l) for l in (gzip.open if path.endswith(".gz") else open)(path, "rt") if l.strip()]
    rows = [r for r in every if not r.get("error") and r.get("server", {}).get("ended")]
    print(f"left out: {sum(1 for r in every if r.get('error'))} errors, "
          f"{sum(1 for r in every if not r.get('error') and not r.get('server', {}).get('ended'))} without the session's end; "
          f"VOID kept: {sum(1 for r in rows if r.get('void'))} of {len(rows)}")
    print("== firm checks")
    for form in FORMS:
        for a in ("R", "C"):
            v = [skipped(r) for r in rows if r["form"] == form and r["label"] == a]
            if v:
                with_skip = sum(s > 0 for s, _ in v)
                s, n = sum(s for s, _ in v), sum(n for _, n in v)
                print(f"  {form:6} {a}: visits with a skip {with_skip}/{len(v)}; skipped {s} of {n} opening events"
                      f" ({100 * s / n if n else 0:.0f} %)")
    b18 = [r["server"]["lost_bytes"] / 1e6 for r in rows if r["form"] == "DEEP18" and r["label"] == "B"]
    if b18:
        print(f"  DEEP18 B lost MB a visit: max {max(b18):.3f} (bar < 0.1)")
    for form in FORMS:
        for cell in CELLS:
            by = {a: [r for r in rows if (r["form"], r["cell"], r["label"]) == (form, cell, a)] for a in ARMS}
            if not all(by.values()):
                continue
            k = {a: [r for r in v if not r.get("void")] or v for a, v in by.items()}
            t2 = "exact" if cell == "X" else "jump"
            print(f"\n== {form} {cell}  visits/kept: " + ", ".join(f"{a} {len(by[a])}/{len([r for r in by[a] if not r.get('void')])}" for a in ARMS))
            print(f"arm  fill ms  {t2} ms   tx MB  lost MB  max lost  >1 MB  overflow")
            for a in ARMS:
                v = by[a]
                lost = [r["server"]["lost_bytes"] / 1e6 for r in v]
                print(f"{a:3} {med(fill(r) for r in k[a]):8.0f} {med(second(r) for r in k[a]):8.0f}"
                      f"  {med(r['server']['udp_tx_bytes'] for r in v) / 1e6:6.2f}  {med(lost):7.2f}  {max(lost):8.2f}"
                      f"  {sum(x > 1 for x in lost):5d}  {med(overflow(r) for r in v):8.0f}")
            for x, y in (("C", "R"), ("C", "B"), ("R", "B")):
                out = []
                for name, t in (("fill", fill), (t2, second)):
                    r, lo, hi = ratio_ci([t(z) for z in k[x]], [t(z) for z in k[y]])
                    out.append(f"{name} {r:.3f} [{lo:.3f}-{hi:.3f}]")
                print(f"  {x}/{y}: " + "; ".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
