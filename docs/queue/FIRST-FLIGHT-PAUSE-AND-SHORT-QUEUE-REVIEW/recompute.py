import json,statistics as st,sys
def med(x): return st.median(x) if x else None
for f in ["first-flight-pause-q50.jsonl","first-flight-q10.jsonl","first-flight-q32.jsonl"]:
    rows=[json.loads(l) for l in open(f)]
    R={(r["arm"],r["cell"],r["round"]):r for r in rows}
    cells=sorted({r["cell"] for r in rows})
    print("==",f)
    for c in cells:
        for read in ["firstMs","jumpMs","askMs","afterRestartMs","fill","sentPerNeeded","ovf","ovfFrac","exactbad"]:
            def g(r):
                if r is None or r["void"]: return None
                if read=="fill": return (r["end"] or {}).get("fill")
                if read=="ovf": return r["s2c"][2]
                if read=="ovfFrac": return r["s2c"][2]/r["s2c"][0] if r["s2c"][0] else None
                if read=="exactbad": return r["end"]["received"]-r["end"]["exact"]+len(r["end"]["errors"])+(0 if r["firstShown"] else 1)
                return r.get(read)
            base=[g(R.get(("iw12k",c,i))) for i in range(5)]
            if all(b is None for b in base): continue
            out=[f"{c:8}{read:15} iw12k med={med([b for b in base if b is not None])}"]
            for a in ["iw38k","iw240k","bbr"]:
                v=[g(R.get((a,c,i))) for i in range(5)]
                d=[x-b for x,b in zip(v,base) if x is not None and b is not None]
                nl=sum(1 for x in d if x<0); ng=sum(1 for x in d if x>0)
                out.append(f"{a}: med={med([x for x in v if x is not None])} dmed={med(d)} n={len(d)} lower={nl} higher={ng}")
            print(" | ".join(str(o) for o in out))
