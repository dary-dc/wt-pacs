#!/usr/bin/env python3
"""Medians a cell and arm of rows from run.mjs against P: bytes from every visit, timings from the visits the relay kept. RANKED-DEEP-CAUSE."""
import json, random, re, statistics as st, sys

every = [json.loads(l) for l in open(sys.argv[1])]
rows = [r for r in every if not r.get("error") and r.get("server", {}).get("ended")]
med = st.median

def relay(r):
    m = re.search(r"server->client sent (\d+) lost \d+ overflowed (\d+)", r["udp"][0])
    return int(m.group(1)), int(m.group(2))

def ratio_ci(a, p, n=2000):
    rnd = random.Random(1)
    rs = sorted(med(rnd.choices(a, k=len(a))) / med(rnd.choices(p, k=len(p))) for _ in range(n))
    return med(a) / med(p), rs[int(0.025 * n)], rs[int(0.975 * n) - 1]

for cell in sorted({r["cell"] for r in rows}):
    by = {}
    for r in rows:
        if r["cell"] == cell:
            by.setdefault(r["label"], []).append(r)
    P = by["P"]
    kept = lambda v: [x for x in v if not x.get("void")]
    base = {k: med(x["server"][k] for x in P) for k in ("aheadBytes", "udp_tx_bytes", "lost_bytes")}
    print(f"== DEEP18 {cell}  (visits, kept: " + ", ".join(f"{a} {len(v)}, {len(kept(v))}" for a, v in sorted(by.items())) + ")")
    print("arm  fill ms  x P [95%] (kept)               jump ms  x P [95%]            ahead fr  ahead MB  tx MB   lost MB  twice  resets  relay sent/overflow  (f) share")
    for arm in ("P", "AA", "A", "AB", "AW"):
        v = by.get(arm)
        if not v:
            continue
        s = lambda k: med(x["server"][k] for x in v)
        kv, kp = kept(v) or v, kept(P) or P
        f, fl, fh = ratio_ci([x["fillMs"] for x in kv], [x["fillMs"] for x in kp])
        j, jl, jh = ratio_ci([x["jumpMs"] for x in kv], [x["jumpMs"] for x in kp])
        fa, ja = med(x["fillMs"] for x in v) / med(x["fillMs"] for x in P), med(x["jumpMs"] for x in v) / med(x["jumpMs"] for x in P)
        extra_net = (s("udp_tx_bytes") - s("lost_bytes")) - (base["udp_tx_bytes"] - base["lost_bytes"])
        share = (s("aheadBytes") - base["aheadBytes"]) / extra_net if abs(extra_net) > 1e5 else float("nan")
        rs = [relay(x) for x in v]
        print(f"{arm:4} {med(x['fillMs'] for x in kv):7.0f}  {f:.3f} [{fl:.3f}-{fh:.3f}] all {fa:.3f}  {med(x['jumpMs'] for x in kv):7.0f}  {j:.3f} [{jl:.3f}-{jh:.3f}] all {ja:.3f}"
              f"  {med(len(x['server']['ahead']) for x in v):8.0f}  {s('aheadBytes')/1e6:8.3f}  {s('udp_tx_bytes')/1e6:6.3f}  {s('lost_bytes')/1e6:7.3f}"
              f"  {max(x['server']['twice'] for x in v):5}  {max(x['server']['reset_stream_tx'] + x['server']['stop_sending_rx'] for x in v):6}"
              f"  {med(a for a, _ in rs):7.0f}/{med(b for _, b in rs):5.0f}  {share:.2f}")
    out = [x for x in every if x["cell"] == cell]
    print(f"timings from kept visits ('all': every visit); left out of everything: {sum(1 for x in out if x.get('error'))} errors, "
          f"{sum(1 for x in out if not x.get('server', {}).get('ended'))} without the session's end")
