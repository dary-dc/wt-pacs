import json, os, sys, statistics as st
D = sys.argv[1]
rows = {(r["round"], r["arm"]): r for r in map(json.loads, open(os.path.join(D, "rows.jsonl")))}
gaps = []; inside = {}; peakpos = {}
for (i, a), r in sorted(rows.items()):
    names = set(r["names"])
    S = [json.loads(l) for l in open(os.path.join(D, f"{i}-{a}", "samples.jsonl"))]
    v = json.load(open(os.path.join(D, f"{i}-{a}", "visit.json")))
    t0, t1 = v["t0"], v["t1"]
    fill = (v.get("result", {}).get("page", {}) or {}).get("fillMs")
    tot = [(s["t"], sum(p["pss_kb"] for p in s["procs"] if p["name"] in names)) for s in S]
    gaps += [b[0] - a_[0] for a_, b in zip(tot, tot[1:])]
    k = max(range(len(tot)), key=lambda j: tot[j][1])
    rel = [round(t - t0, 1) for t, _ in tot]
    fs = t1 - (fill / 1000 if fill else 0)
    n_in = sum(1 for t, _ in tot if fs <= t <= t1)
    inside.setdefault(a, []).append(n_in)
    peakpos.setdefault(a, []).append(round(tot[k][0] - t1, 1))
    assert tot[k][1] == r["peak_kb"], (i, a, tot[k][1], r["peak_kb"])
    if a in ("relay", "own"):
        print(i, a, "fill_s", round(fill / 1000, 2) if fill else None, "t1", round(t1 - t0, 2), "samples@", rel, "MiB", [round(x / 1024) for _, x in tot])
print("gap s median %.2f min %.2f max %.2f" % (st.median(gaps), min(gaps), max(gaps)))
print("samples inside the fill by arm", inside)
print("peak sample minus t1, s", peakpos)
