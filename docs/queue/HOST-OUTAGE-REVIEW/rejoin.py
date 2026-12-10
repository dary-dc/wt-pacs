import json,re,sys,glob,os
def visits(path):
    st={}; out=[]
    for l in open(path):
        m=re.match(r"round=(\d+) arm=\w+ stamp t0=(\d+) t1=(\d+).*exit=(\d+)",l)
        if m: st[int(m[1])]=(int(m[2]),int(m[3]),int(m[4]))
        m=re.match(r"round=(\d+) arm=\w+ jump (\{.*\})",l)
        if m:
            r=int(m[1]); j=json.loads(m[2]); t0,t1,ex=st[r]; out.append(dict(r=r,t0=t0,t1=t1,exit=ex,**j))
    return out
for job,run in (("b2","net-check-run2-48606763598.txt"),("a4","net-check-run4-48624894604.txt")):
    V=visits(run)
    for l in open(f"{job}/outage.jsonl"):
        o=json.loads(l)
        prof=open(glob.glob(f"{job}/outage-{o['n']:02d}-*profile.csv")[0]).read().split()
        ap=int(prof[1].split(",")[1]); cl=int(prof[2].split(",")[1])
        hit=[v for v in V if v['t0']<=ap<=v['t1']]
        for v in hit:
            gf,gt=v.get('gapFromUtc'),v.get('gapToUtc')
            cov = gf is not None and gf-1000<=ap<=gt+1000
            res = (gt-cl) if gt and gt>cl else None
            print(job,o['n'],o['length_s'],'s applied-cut_at=%d'%(ap-o['cut_at']),'R-applied=%.1fs'%((cl-ap)/1e3),
                  'round',v['r'],'exit',v['exit'],'haveBefore',v.get('haveBefore'),'have',v.get('have'),
                  'gap %s..%s rel applied %.2f..%.2f'%(gf,gt,(gf-ap)/1e3 if gf else 0,(gt-ap)/1e3 if gt else 0),
                  'covers' if cov else 'NOT-covers','resume-R=%s'%(res/1e3 if res is not None else None),
                  'visit end - applied=%.1fs'%((v['t1']-ap)/1e3), 'err' if 'error' in v else 'fill=%s'%v.get('fillMs'))
        if not hit: print(job,o['n'],'no visit')
