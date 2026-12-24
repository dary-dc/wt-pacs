import json,statistics as S,sys,random
from pathlib import Path
def mw(a,b):
    # exact-ish permutation p for difference of medians of round medians
    obs=S.median(b)-S.median(a); pool=a+b; n=len(a); c=0; N=20000; rnd=random.Random(1)
    for _ in range(N):
        rnd.shuffle(pool)
        if abs(S.median(pool[n:])-S.median(pool[:n]))>=abs(obs): c+=1
    return obs,c/N
for d in sys.argv[1:]:
  for img in ["macos-15","macos-26"]:
    rows=[json.loads(l) for l in open(f"lab/safari-draws/rows/{d}/{img}/rows.jsonl")]
    for k in ["steps","cine"]:
      m={t:[round(S.median(r[k]),1) for r in sorted(rows,key=lambda r:r['order']) if r['arm']==f"chrome-wt-cost-{t}"] for t in ["before","after"]}
      obs,p=mw(m["before"],m["after"])
      print(d,img,k,"before",m["before"],"after",m["after"],f"diff-of-median-round-medians {obs:+.1f} perm p={p:.3f}")
