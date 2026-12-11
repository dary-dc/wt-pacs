"""Independent S-stock ÷ S: (S÷W of its round) stock against cubic, floored by W's raw stock ÷ cubic; numpy bootstrap."""
import json, sys, statistics as st
import numpy as np
sys.path.insert(0, ".")
import h2_read as h
R = "rows/h2-2026-12-11"
def boot(x, b, seed=7):
    x, b = np.array([v for v in x if v is not None]), np.array([v for v in b if v is not None])
    if not len(x) or not len(b): return None
    g = np.random.default_rng(seed)
    m = np.median(g.choice(x, (10000, len(x))), 1) / np.median(g.choice(b, (10000, len(b))), 1) - 1
    return np.median(x) / np.median(b) - 1, np.percentile(m, 2.5), np.percentile(m, 97.5)
def vals(rows, cell, arm, key, field, kind):
    return {r["round"]: (None if "void" in (r.get(key) or {}) or "void" in r else (r.get(key) or {}).get(field))
            for r in rows if r["cell"] == cell and r["arm"] == arm and r["kind"] == kind}
def ratio(a, b): return [a[k] / b[k] for k in sorted(a) if a[k] is not None and b.get(k)]
for jobn, lines, readfile, run in [("job-A1d","a1d.txt","read-clean-40.json",0),("job-A2c","a2c.txt","read-clean-40.json",1),
                                   ("job-A1","a1.txt","read-far-40.json",0),("job-B1","b1.txt","read-group-b.json",0),("job-B2","b2.txt","read-group-b.json",1)]:
    job = h.job_dir(f"{R}/{jobn}")
    rows, settings = h.checks(open(f"{R}/{lines}").read().splitlines())
    rows = h.placed(rows, job["blocks"], 1000)
    d = json.load(open(f"{R}/{readfile}"))["runs"][run]["segments"]
    for prof, seg in d.items():
        if "readings" not in seg: continue
        segn = [b["segment"] for b in job["blocks"] if b["profile"] == prof][0]
        mine = [r for r in rows if r["segment"] == segn]
        for name, got in seg["readings"].items():
            if not name.endswith("S-stock÷S"): continue
            cell = name.split()[0]
            key, field = {"K0 S-stock÷S": ("K0","ms"), "K1 S-stock÷S": ("K1","ms"), "K2 last S-stock÷S": ("K2","ms"),
                          "K2 stall S-stock÷S": ("K2","stallMs"), "K3 S-stock÷S": ("K3","ms"), "K3 frame 0 S-stock÷S": ("K3","frame0Ms")}.get(name, (None,None))
            if key is None: print("?", name); continue
            if field == "stallMs":
                for r in mine:
                    if r["cell"] == "K2" and "arrivals" in r.get("K2", {}) and seg["rtt_ms"]:
                        r["K2"]["stallMs"] = h.stall_ms(r["K2"]["arrivals"], seg["rtt_ms"] / 2)
            r = boot(ratio(vals(mine,cell,"S",key,field,"stock"), vals(mine,cell,"W",key,field,"stock")),
                     ratio(vals(mine,cell,"S",key,field,"cubic"), vals(mine,cell,"W",key,field,"cubic")))
            aa = boot(list(vals(mine,cell,"W",key,field,"stock").values()), list(vals(mine,cell,"W",key,field,"cubic").values()))
            if r is None or aa is None: print(jobn, prof, name, "mine: no data |", got); continue
            fl = max(0.02, abs(aa[1]), abs(aa[2]))
            v = "worse" if r[1] > fl else "better" if r[2] < -fl else "tie" if -fl <= r[1] and r[2] <= fl else "not decided"
            print(f"{jobn} {prof} {name}: mine {r[0]:+.3f} [{r[1]:+.3f}, {r[2]:+.3f}] floor {fl:.3f} {v:12} | h2_read {got['median']:+.3f} [{got['lo']:+.3f}, {got['hi']:+.3f}] floor {got.get('floor',0):.3f} {got['verdict']}")
