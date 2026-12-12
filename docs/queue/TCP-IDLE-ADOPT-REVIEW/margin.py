"""Rounds adopt_read.py keeps whose last check ends after their block's end read-back (m1); run from docs/queue/TCP-IDLE-ADOPT."""
import json,sys,importlib.util
spec=importlib.util.spec_from_file_location("a","adopt_read.py"); a=importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
for n in ("clean","clean2"):
    spans,_=a.blocks(open(f"{n}-switch.log")); kept,_=a.rounds(open(f"{n}-rows.txt"),spans)
    log=[l.strip().split(",",3) for l in open(f"{n}-switch.log")]
    marks=[(int(l[0]),l[1]) for l in log]
    for r,(s,arms) in sorted(kept.items()):
        t0=min(x["t0"] for x in arms.values()); t1=max(x["t1"] for x in arms.values())
        # last mark at or before t1
        before=[m for m in marks if m[0]<=t1]
        if before and before[-1][1].endswith("-read"):
            print(n,"round",r,"setting",s,"after",before[-1][1],"by",(t1-before[-1][0])/1000,"s",
                  {x:round(arms[x]["C2a5"]["ms"]) for x in arms if "C2a5" in arms[x]}, {x:(arms[x]["t0"]-before[-1][0])/1000 for x in arms})
