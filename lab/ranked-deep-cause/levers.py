#!/usr/bin/env python3
"""Each lever read from its own pair of arms, per form and cell, by RANKED-LEVERS' rule (docs/queue/RANKED-LEVERS.md on
claude/work-ledger, §Theory): bytes from every visit, timings from the visits the relay kept.

    python3 levers.py rows.jsonl
"""
import json, random, re, statistics as st, sys

med = st.median
every = [json.loads(l) for l in open(sys.argv[1])]
rows = [r for r in every if not r.get("error") and r.get("server", {}).get("ended")]
ARMS = ("P", "AA", "PB", "A", "AB", "AW", "AWB")
PAIRS = (("ranks", "A", "P"), ("bbr on P", "PB", "P"), ("bbr on A", "AB", "A"), ("W", "AW", "A"), ("W under bbr", "AWB", "AB"),
         ("ranks under bbr", "AB", "PB"))
FORMS = ("CLEAN", "LTE", "LOSS", "DEEP103", "DEEP18")


def fill(r):
    """The fill after the jump: K's own window from the jump, else the view's fill."""
    return r["refillMs"] if r["cell"] == "K" else r["fillMs"]


TIMES = (("fill", fill), ("jump", lambda r: r["jumpMs"]))


def ratio_ci(a, b, n=2000):
    rnd = random.Random(1)
    rs = sorted(med(rnd.choices(a, k=len(a))) / med(rnd.choices(b, k=len(b))) for _ in range(n))
    return med(a) / med(b), rs[int(0.025 * n)], rs[int(0.975 * n) - 1]


def kept(v):
    return [x for x in v if not x.get("void")]


def verdict(r, lo, hi, floor, few):
    v = "helps" if r < 1 - floor and hi < 1 else "costs" if r > 1 + floor and lo > 1 else "tie"
    return v + ("?" if few else "")


def relay(r):
    m = re.search(r"server->client sent (\d+) lost \d+ overflowed (\d+)", r["udp"][0])
    return int(m.group(1)), int(m.group(2))


against_p = {a: [] for a in ARMS}
for form in FORMS:
    for cell in ("J1", "J3", "K"):
        by = {}
        for r in rows:
            if r["form"] == form and r["cell"] == cell:
                by.setdefault(r["label"], []).append(r)
        if "P" not in by:
            continue
        k = {a: kept(v) for a, v in by.items()}
        print(f"== {form} {cell}  visits/kept: " + ", ".join(f"{a} {len(by[a])}/{len(k[a])}" for a in ARMS if a in by))
        print("arm   fill ms  jump ms  ahead fr  tx MB   lost MB  overflow")
        for a in ARMS:
            if a not in by:
                continue
            v, s = by[a], (lambda key: med(x["server"][key] for x in by[a]))
            kv = k[a] or v
            print(f"{a:4} {med(fill(x) for x in kv):8.0f} {med(x['jumpMs'] for x in kv):8.0f}  {med(len(x['server']['ahead']) for x in v):8.0f}"
                  f"  {s('udp_tx_bytes') / 1e6:6.2f}  {s('lost_bytes') / 1e6:7.2f}  {med(relay(x)[1] for x in v):8.0f}")
        floors = {}
        for name, t in TIMES:
            p, aa = [t(x) for x in k["P"] or by["P"]], [t(x) for x in k.get("AA") or by.get("AA", [])]
            floors[name] = max(30 / med(p), 0.05, abs(med(aa) / med(p) - 1) if aa else 0)
        print("floor: " + ", ".join(f"{n} {f:.3f}" for n, f in floors.items()))
        for label, x, y in PAIRS + tuple((f"{a} / P", a, "P") for a in ARMS if a not in ("P", "AA")):
            if x not in by or y not in by:
                continue
            few = len(k[x]) < 4 or len(k[y]) < 4
            out = []
            for name, t in TIMES:
                r, lo, hi = ratio_ci([t(z) for z in k[x] or by[x]], [t(z) for z in k[y] or by[y]])
                v = verdict(r, lo, hi, floors[name], few)
                out.append(f"{name} {r:.3f} [{lo:.3f}-{hi:.3f}] {v}")
                if y == "P" and label.endswith("/ P"):
                    against_p[x].append(v)
            print(f"  {label:16} {x}/{y}: " + "; ".join(out))
        print()

print("== the rule that follows the link: every arm against P, fill and jump, every form and cell")
for a, vs in against_p.items():
    if vs:
        costs = sum(v.startswith("costs") for v in vs)
        print(f"{a:4} costs {costs:2}  helps {sum(v.startswith('helps') for v in vs):2}  ties {sum(v.startswith('tie') for v in vs):2}"
              f"  provisional {sum(v.endswith('?') for v in vs):2}  of {len(vs)}")
print(f"left out: {sum(1 for x in every if x.get('error'))} errors, {sum(1 for x in every if not x.get('server', {}).get('ended'))} without the session's end")
