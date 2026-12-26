import sys, glob, os, statistics as st
def rd(p):
    out=[]
    for l in open(p).read().splitlines()[1:]:
        f=l.split("\t")
        if len(f)<5: f+=[""]*(5-len(f))
        try: out.append((int(f[0]),f[1],f[2],f[3],f[4]))
        except: pass
    return out
for d in sys.argv[1:]:
    print("==",os.path.basename(d))
    agg={}
    for p in sorted(glob.glob(d+"/*-loss*.tsv")):
        r=rd(p); n=os.path.basename(p)
        sw=next(x[0] for x in r if x[1]=="switch")
        de=next((x[0] for x in r if x[1]=="watch" and x[4].startswith("RTM_DELADDR") and x[0]>=sw),None)
        se=next((x[0] for x in r if x[1]=="send_error" and x[0]>=sw),None)
        ch=next((x for x in r if x[1]=="change"),None)
        act=next((x[0] for x in r if x[1] in("move","dial") and x[0]>sw and "conn=0 " not in x[4]),None)
        nw=next((x[0] for x in r if x[1]=="last_byte" and act and x[0]>=act),None)
        # last paced ask before the failed send, and the frame in flight
        ask_before=max((x[0] for x in r if x[1]=="ask" and se and x[0]<=se),default=None)
        lb_before=max((x[0] for x in r if x[1]=="last_byte" and x[0]<=sw),default=None)
        end=next(x[4] for x in r if x[1]=="end")
        whole=len({x[2] for x in r if x[1]=="last_byte"})
        f=lambda a,b: None if a is None or b is None else (a-b)/1000
        row=dict(de_sw=f(de,sw),se_de=f(se,de),act_se=f(act,se),nw_act=f(nw,act),ask_se=f(se,ask_before))
        print(n, end.split()[0], whole, " ".join(f"{k}={v:.2f}" if v is not None else f"{k}=-" for k,v in row.items()), (ch[4].split()[0] if ch else "-"))
        if "-os" not in n:
            arm=n.split("-")[1]
            for k,v in row.items():
                if v is not None: agg.setdefault((arm,k),[]).append(v)
    for (arm,k),v in sorted(agg.items()):
        print(f"  {arm:9} {k:7} n={len(v)} min={min(v):.2f} med={st.median(v):.2f} max={max(v):.2f}")
    allk={}
    for (arm,k),v in agg.items(): allk.setdefault(k,[]).extend(v)
    for k,v in allk.items(): print(f"  both {k} n={len(v)} {min(v):.2f}-{max(v):.2f}")
