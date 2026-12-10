import json,glob,sys,os
base=sys.argv[1]
for job in sorted(glob.glob(base+"/results/*")):
    for d in sorted(glob.glob(job+"/files/outage-*")):
        p=open(d+"/profile.csv").read().split(); R=int(p[2].split(",")[1]); A=int(p[1].split(",")[1])
        rows=[json.loads(x) for x in open(d+"/server.jsonl") if x.strip()]
        ses={}
        for r in rows:
            s=r.get("session_id"); st=r["unix_ms"]-r["t_ms"]
            e=ses.setdefault(s,dict(start=st,last=r["unix_ms"],sent=0))
            e["last"]=max(e["last"],r["unix_ms"]); e["sent"]=max(e["sent"],r.get("sent_bytes",r.get("bytes_sent",0)) or 0)
        after=sorted((v["start"]-R,k,v["sent"]) for k,v in ses.items() if v["start"]>R)
        hitlast=[ (k,(v["last"]-R)/1e3) for k,v in ses.items() if v["start"]<A]
        print(os.path.basename(job)[-2:],os.path.basename(d),"sessions",len(ses),"first after R:",[(round(a/1e3,3),k,s) for a,k,s in after[:2]],"before-cut sessions' last row rel R:",hitlast)
