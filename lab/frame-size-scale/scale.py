#!/usr/bin/env python3
"""AB against P per fixture, form and cell by FRAME-SIZE-SCALE's rule (docs/queue/FRAME-SIZE-SCALE.md on
claude/work-ledger, §Theory), with the setup checks: frames in flight read from the server, the round trip, bytes ahead.

    python3 scale.py rows.jsonl
"""
import json, random, statistics as st, sys

med = st.median
every = [json.loads(l) for l in open(sys.argv[1])]
rows = [r for r in every if not r.get("error") and r.get("server", {}).get("ended")]
ARMS = ("P", "AA", "AB")


def ratio_ci(a, b, n=2000):
    rnd = random.Random(1)
    rs = sorted(med(rnd.choices(a, k=len(a))) / med(rnd.choices(b, k=len(b))) for _ in range(n))
    return med(a) / med(b), rs[int(0.025 * n)], rs[int(0.975 * n) - 1]


def verdict(r, lo, hi, floor, few):
    v = "helps" if r < 1 - floor and hi < 1 else "costs" if r > 1 + floor and lo > 1 else "tie"
    return v + ("?" if few else "")


def frame_bytes(r):
    """A visit's mean frame written, in bytes."""
    return r["server"]["bytes"] / max(1, r["server"]["frames"])


TIMES = (("fill", lambda r: r["fillMs"]), ("jump", lambda r: r["jumpMs"]))
tally = []
for fx in sorted({r["id"] for r in every}, key=lambda i: med(frame_bytes(r) for r in rows if r["id"] == i)):
    for form in ("LOSS", "LONG"):
        for cell in ("J1", "J3"):
            by = {}
            for r in rows:
                if (r["id"], r["form"], r["cell"]) == (fx, form, cell):
                    by.setdefault(r["label"], []).append(r)
            if "P" not in by:
                continue
            k = {a: [x for x in v if not x.get("void")] or v for a, v in by.items()}
            failed = {a: sum(1 for x in every if (x["id"], x["form"], x["cell"], x["label"]) == (fx, form, cell, a) and x.get("error")) for a in ARMS}
            fb = med(frame_bytes(x) for v in by.values() for x in v)
            print(f"== {fx} {form} {cell}  frame {fb / 1e3:.0f} KB  visits/kept/failed: "
                  + ", ".join(f"{a} {len(by.get(a, []))}/{sum(not x.get('void') for x in by.get(a, []))}/{failed[a]}" for a in ARMS))
            print("arm   fill ms  jump ms  ahead fr  ahead MB  tx MB  lost MB  ask cwnd KB  ask rtt ms  F")
            for a in ARMS:
                if a not in by:
                    continue
                v, s = by[a], (lambda key: med(x["server"].get(key, 0) for x in by[a]))
                cw = [x["server"]["askCwnd"] for x in v if "askCwnd" in x["server"]]
                rt = [x["server"]["askRttUs"] for x in v if "askRttUs" in x["server"]]
                F = med(cw) / fb if cw else float("nan")
                print(f"{a:4} {med(x['fillMs'] for x in k[a]):8.0f} {med(x['jumpMs'] for x in k[a]):8.0f}  {med(len(x['server']['ahead']) for x in v):8.0f}"
                      f"  {s('aheadBytes') / 1e6:8.2f}  {s('udp_tx_bytes') / 1e6:5.2f}  {s('lost_bytes') / 1e6:7.2f}"
                      f"  {(med(cw) / 1e3 if cw else float('nan')):11.0f}  {(med(rt) / 1e3 if rt else float('nan')):10.0f}  {F:.2f}")
            floors = {}
            for name, t in TIMES:
                p, aa = [t(x) for x in k["P"]], [t(x) for x in k.get("AA", [])]
                floors[name] = max(30 / med(p), 0.05, abs(med(aa) / med(p) - 1) if aa else 0)
            if "AB" in by:
                few = sum(not x.get("void") for x in by["AB"]) < 4 or sum(not x.get("void") for x in by["P"]) < 4
                out = []
                for name, t in TIMES:
                    r, lo, hi = ratio_ci([t(z) for z in k["AB"]], [t(z) for z in k["P"]])
                    v = verdict(r, lo, hi, floors[name], few)
                    out.append(f"{name} x{r:.3f} [{lo:.3f}-{hi:.3f}] {v} (floor {floors[name]:.3f})")
                    tally.append((fx, v))
                print("  AB/P: " + "; ".join(out))
            print()

print("== AB against P, fill and jump, by fixture")
for fx in dict.fromkeys(f for f, _ in tally):
    vs = [v for f, v in tally if f == fx]
    print(f"{fx:20} costs {sum(v.startswith('costs') for v in vs)}  helps {sum(v.startswith('helps') for v in vs)}"
          f"  ties {sum(v.startswith('tie') for v in vs)}  provisional {sum(v.endswith('?') for v in vs)}  of {len(vs)}")
print(f"left out: {sum(1 for x in every if x.get('error'))} failed, {sum(1 for x in every if not x.get('server', {}).get('ended'))} without the session's end")
