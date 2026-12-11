import json, re, sys, glob, os
base = sys.argv[1]
visits = []
for f in glob.glob(f"{base}/run-*.txt"):
    run = f.split("-")[-1][:-4]; cur = {}
    for line in open(f):
        m = re.match(r"round=(\d+) arm=ts stamp t0=(\d+) t1=(\d+) .*exit=(\d+)", line)
        if m:
            cur = {"run": run, "round": int(m[1]), "t0": int(m[2]), "t1": int(m[3]), "exit": int(m[4])}; visits.append(cur); continue
        m = re.match(r"round=(\d+) arm=ts jump (.*)", line)
        if m:
            try: cur["jump"] = json.loads(m[2])
            except Exception: cur["jump"] = {"raw": m[2][:200]}
        elif line.startswith("round="):
            cur["other"] = line.strip()[:200]
bad = [v for v in visits if v["exit"] or "fillMs" not in v.get("jump", {})]
print("visits", len(visits), "not complete:", [(v["run"], v["round"], v.get("other") or v.get("jump")) for v in bad])
for job in sorted(glob.glob(f"{base}/res/results/*/files/outage.jsonl")):
    jd = os.path.dirname(job)
    for line in open(job):
        o = json.loads(line)
        if "back" not in o: continue
        d = glob.glob(f"{jd}/outage-{o['n']:02d}-*")[0]
        prof = {r.split(",")[0]: int(r.split(",")[1]) for r in open(f"{d}/profile.csv").read().split()[1:]}
        A, R = prof["applied"], prof["cleared"]
        rows = [json.loads(l) for l in open(f"{d}/server.jsonl")]
        starts = {}
        for r in rows:
            s = r["unix_ms"] - r["t_ms"]
            sid = r["session_id"]
            starts.setdefault(sid, [s, 0])
            starts[sid][1] = max(starts[sid][1], r["sent_bytes"])
        after = sorted((s, sid, b) for sid, (s, b) in starts.items() if s > R and b > 0)
        hit = [v for v in visits if v["t0"] <= A <= v["t1"]]
        print(f"\n{job.split('/')[-3]} n{o['n']} L={o['length_s']} applied={A} R={R} (R-A {(R-A)/1000:.1f}s) first server session after R: {(after[0][0]-R)/1000 if after else None}s sid={after[0][1] if after else None}")
        for v in hit:
            j = v.get("jump", {})
            cov = j.get("gapFromUtc", 0) - 1000 <= A <= j.get("gapToUtc", 0) + 1000 if "gapFromUtc" in j else None
            fu = j.get("failedUtc", [])
            print(f"  visit run {v['run']} round {v['round']} t0..t1 {(v['t1']-v['t0'])/1000:.1f}s exit {v['exit']} fillMs {j.get('fillMs')} have {j.get('have')}/{j.get('total')} haveBefore {j.get('haveBefore')} gapMs {j.get('gapMs')} gapFrom-A {(j.get('gapFromUtc',0)-A)/1000:.2f} gapTo-R {(j.get('gapToUtc',0)-R)/1000:.2f}s covers {cov} gapToEnd {j.get('gapToEnd')}")
            print(f"    failed n={len(fu)} first-A {[(x-A)/1000 for x in fu[:1]]} last-A {[(x-A)/1000 for x in fu[-1:]]} spread {[round((x-A)/1000,1) for x in fu]}" if fu else "    failed none", j.get("raw",""), v.get("other",""))
            ends = v["t0"] + j.get("fillMs", 0) if j.get("fillMs") else None
        if not hit: print("  no visit covers the cut")
