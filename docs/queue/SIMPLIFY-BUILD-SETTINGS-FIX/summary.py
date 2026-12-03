import json,sys,random,statistics as st
rows=[json.loads(l) for l in open(sys.argv[1])]
random.seed(1)
def boot(r):
    m=[st.median(random.choices(r,k=len(r))) for _ in range(4000)]; m.sort(); return m[100],m[3899]
for mode,metric in [("fill","fill"),("fill","first"),("on demand","first")]:
    by={}
    for x in rows:
        if x["mode"]==mode and x[metric] is not None: by.setdefault(x["round"],{})[x["arm"]]=x[metric]
    R=[v for v in by.values() if len(v)==3]
    ba=[v["B"]/v["A"] for v in R]; ca=[v["C"]/v["A"] for v in R]
    print(f"| {mode}, {'fill' if metric=='fill' else 'first picture'} | {st.median([v['A'] for v in R])} ms | {st.median([v['B'] for v in R])} ms | {st.median(ba):.3f} [{boot(ba)[0]:.3f}-{boot(ba)[1]:.3f}] | {st.median(ca):.3f} [{boot(ca)[0]:.3f}-{boot(ca)[1]:.3f}] | n={len(R)}")
