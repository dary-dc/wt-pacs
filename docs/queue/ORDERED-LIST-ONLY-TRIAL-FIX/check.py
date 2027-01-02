"""Frames landed per step (with indices), path.cwnd at visit end, SMALL VOID by arm: python3 -I check.py ROWS.jsonl"""
import json, sys, statistics as st
rows=[json.loads(l) for l in open(sys.argv[1])]
rows.sort(key=lambda r:r["round"])
def sel(link,cell,arm): return [r for r in rows if r["link"]==link and r["cell"]==cell and r["arm"]==arm]
for link,cell,steps in [("c55","FLICK",[0]),("c55","JUMPS",[1,2]),("f140","JUMPS",[1,2]),("c725","FLICK",[0])]:
  for i in steps:
    for arm in ["T","L6","L2"]:
      out=[]
      for r in sel(link,cell,arm):
        if r["void"]: continue
        t0=r["stepAt"][i]; t1=t0+r["steps"][i]
        L=[x["i"] for x in r["landed"] if t0-5<=x["lastByte"]<=t1+5]
        out.append((round(r["steps"][i]),len(L),L))
      print(link,cell,i,arm,"gestures",sel(link,cell,arm)[0]["gestures"]);print("  ",[(a,b) for a,b,_ in out]); print("   idx",[c for *_,c in out][:4])
for link in ["c55","c725","f140"]:
  for arm in ["L6","L2","T"]:
    cw=[r["path"]["cwnd"] for r in rows if r["link"]==link and r["arm"]==arm and not r["void"] and r["cell"] in("FLICK","JUMPS")]
    print("cwnd",link,arm,min(cw),st.median(cw),max(cw))
for link in ["f140","f230"]:
  for arm in ["T","L6","L2"]:
    print("void SMALL",link,arm,sum(r["void"] for r in sel(link,"SMALL",arm)),"/",len(sel(link,"SMALL",arm)))
