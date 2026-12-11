import json, sys, statistics as st, random
rows=[json.loads(l) for l in open(sys.argv[1])]
kept=[r for r in rows if not r["void"]]
random.seed(7)
def boot(a,b,n=4000):
    rs=sorted(st.median(random.choices(a,k=len(a)))/st.median(random.choices(b,k=len(b))) for _ in range(n))
    return rs[int(.025*n)], rs[int(.975*n)-1]
M={"J1":["firstShown","fillMs","jumpMs"],"J3":["firstShown","fillMs","jumpMs"],"K":["firstShown","fillMs","jumpMs","refillMs"],"X":["firstShown","fillMs","exactMs"]}
cnt={}
for f in ("LOSS","DEEP18","JIT"):
  for c,ms in M.items():
    for m in ms:
      g=lambda a:[r[m] for r in kept if r["form"]==f and r["cell"]==c and r["label"]==a and r.get(m) is not None]
      ab,aa,ar=g("AB"),g("AA"),g("AR")
      mab=st.median(ab); ratio=st.median(ar)/mab
      floor=max(30/mab,.05,abs(st.median(aa)/mab-1))
      lo,hi=boot(ar,ab)
      w="helps" if ratio<1-floor and hi<1 else "costs" if ratio>1+floor and lo>1 else "tie"
      cnt[w]=cnt.get(w,0)+1
      print(f"{f:6} {c:2} {m:10} AB {mab:6.0f} AR/AB {ratio:.3f} [{lo:.3f}-{hi:.3f}] floor {floor:.3f} {w}")
print(cnt)
# first picture per round, paired
print("\nfirstShown AR-AB by round (ms), per form/cell")
for f in ("LOSS","DEEP18","JIT"):
  for c in M:
    d=[]
    for rd in range(5):
      a=[r["firstShown"] for r in rows if r["form"]==f and r["cell"]==c and r["round"]==rd and r["label"]=="AR"]
      b=[r["firstShown"] for r in rows if r["form"]==f and r["cell"]==c and r["round"]==rd and r["label"]=="AB"]
      if a and b: d.append(round(a[0]-b[0]))
    print(f,c,d)
