import json, re, statistics as st, sys, os, datetime as dt
D = sys.argv[1]
rows = [json.loads(l) for l in open(os.path.join(D, "rows.jsonl"))]
R = {(r["round"], r["arm"]): r for r in rows}
arms = ["relay", "own", "chrome", "compose"]
def med(xs): return st.median(xs), min(xs), max(xs)
print("counted", sum(r["counted"] for r in rows), "void", [k for k,r in R.items() if r["void"]], "killed", [k for k,r in R.items() if r["killed"]])
for a in arms:
    rs = [R[(i, a)] for i in range(1, 8)]
    out = [a]
    for f, k in (("peak_kb", 1024), ("after_kb", 1024), ("cpu_ticks", 100), ("first_ms", 1)):
        xs = [r[f] / k for r in rs if r[f] is not None]
        out.append(f + " %.2f (%.2f-%.2f)" % med(xs) if xs else f + " -")
    print(" | ".join(out))
for num, den in (("relay","chrome"),("relay","compose"),("relay","own"),("own","chrome")):
    for f in ("peak_kb", "cpu_ticks"):
        xs = [R[(i,num)][f]/R[(i,den)][f] for i in range(1,8)]
        print(num, den, f, "%.3f (%.3f-%.3f)" % med(xs), [round(x,3) for x in xs])
print("relay-own peak MiB by round", [round((R[(i,"relay")]["peak_kb"]-R[(i,"own")]["peak_kb"])/1024) for i in range(1,8)])
# arm proof from the server's own log, by visit window
ts = []
for l in open(os.path.join(D, "server.out")):
    l = re.sub(r"\x1b\[[0-9;]*m", "", l)
    m = re.match(r"(\S+Z).*session opened peer=(\S+) alpn=(\S+)", l)
    if m: ts.append((dt.datetime.fromisoformat(m[1].replace("Z","+00:00")).timestamp(), m[3], "WebSocket" in l))
    elif "WebSocket session opened" in l: ts.append((None, "ws", True))
print("server sessions", len(ts), "ws", sum(1 for t in ts if t[2]))
for i in range(1,8):
    order = R[(i,"relay")]["order"].split()
    line = []
    for a in order:
        v = json.load(open(os.path.join(D, f"{i}-{a}", "visit.json")))
        lo, hi = v["t0"], v["t1"] + 16
        al = sorted({t[1] for t in ts if t[0] and lo - 1 <= t[0] <= hi})
        line.append(f"{a}:{','.join(al)}")
    print("round", i, " ".join(line))
