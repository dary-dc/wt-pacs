import gzip, json, pathlib, statistics as st, sys
D = pathlib.Path(sys.argv[1])
def top_down(p):
    nodes = {n["id"]: n for n in p["nodes"]}
    kids = {n["id"]: n.get("children", []) for n in p["nodes"]}
    root = p["nodes"][0]["id"]
    busy = own = reads = 0
    stack = [(root, False, False)]
    while stack:
        i, inK, inR = stack.pop()
        f = nodes[i]["callFrame"]["functionName"]
        k = inK or f == "serveKept"
        r = inR or (k and f == "fromCache")
        h = nodes[i].get("hitCount", 0)
        if f not in ("(idle)", "(program)", "(root)"):
            busy += h
            if k: (reads := reads + h) if r else None
            if k and not r: own += h
        stack += [(c, k, r) for c in kids[i]]
    return busy, own, reads
res = {}
for f in sorted(D.glob("rows/profiles/*/*.cpuprofile.gz")):
    arm, rnd = f.parent.name.split("-"); visit = f.name.split(".")[0]
    b, o, r = top_down(json.load(gzip.open(f)))
    res.setdefault((visit, arm), []).append((round(100*(o+r)/b, 1), round(100*o/b, 1), round(100*r/b, 1), b))
for k, v in sorted(res.items()):
    print(k, "n", len(v), "whole", st.median(x[0] for x in v), "own", st.median(x[1] for x in v), "reads", st.median(x[2] for x in v), [x[1] for x in v])
for arm in ("parent", "change"):
    for visit in ("cold", "reopen"):
        rows = [json.loads(l) for l in open(D / f"rows/count-{arm}.jsonl")]
        rows = [r for r in rows if r["label"] == visit]
        owed = [sum(c["count"] for c in r["coverage"] if c["file"].endswith("downloader.js") and c["fn"] == "owed") for r in rows]
        print(arm, visit, "owed", sorted(owed), "median", st.median(owed))
# locate
p = json.load(gzip.open(D / "locate/reopen.cpuprofile.gz")); b, o, r = top_down(p)
print("locate busy", b, "serveKept", o + r, "own", o, "reads", r)
