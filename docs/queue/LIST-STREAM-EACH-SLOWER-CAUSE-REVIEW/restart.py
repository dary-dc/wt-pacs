import json,sys,glob,os,gzip,re
from datetime import datetime,timezone
R='/tmp/wt-ledger/docs/queue/LIST-STREAM-EACH-SLOWER-CAUSE/raw/'
rows={(r['cell'],r['round'],r['arm']):r for r in map(json.loads,open(R+'stream-each-cause.jsonl'))}
def ts(s): return datetime.strptime(s[:26],'%Y-%m-%dT%H:%M:%S.%f').replace(tzinfo=timezone.utc).timestamp()*1000
for d in sorted(glob.glob(R+'FLICK-*'),key=lambda d:(int(d.split('-')[-2]),d)):
    k=int(d.split('-')[-2]); arm=d.split('-')[-1]; r=rows[('FLICK',k,arm)]
    q=[tuple(map(int,l.split()[:2])) for l in gzip.open(d+'/queue.log.gz','rt')]
    # restart = first queue entry after the longest gap (the idle)
    gi=next(i for i in range(1,len(q)) if q[i][0]-q[i-1][0]>2e9); t0=q[gi][0]; gap=(q[gi][0]-q[gi-1][0])/1e6
    sent=sum(1 for t,_ in q[gi:] if t-t0<400e6); peak=max(b for t,b in q[gi:] if t-t0<1.5e9)
    dr=[int(l.split()[0]) for l in open(d+'/drops.log') if 'overflow' in l]
    after=[(x-t0)/1e6 for x in dr if x>=t0]
    up=[tuple(map(int,l.split())) for l in open(d+'/up.log')] if os.path.exists(d+'/up.log') and os.path.getsize(d+'/up.log') else []
    u4=sum(1 for t,_,s in up if 0<=t-t0<400e6); ub=sum(1 for t,_,s in up if -400e6<=t-t0<0)
    L=[re.sub(r'\x1b\[[0-9;]*m','',l) for l in open(d+'/server.log')]
    beg=[(ts(l),int(re.search(r'frame=(\d+)',l)[1])) for l in L if 'frame begun' in l]
    lr=[ts(l) for l in L if 'list read first=24' in l]
    rd=lr[0] if lr else None
    inhand=[f for t,f in beg if t<=rd][-1] if rd else None
    nxt=[(f,t-rd) for t,f in beg if t>rd][:1] if rd else None
    print(f"{arm:2} {k:2} stop {r['steps'][0]} idle {gap:.0f}ms sent400 {sent} peak {peak/1000:.1f}k first-ovf {after[0] if after else '-':>6.6} n_after {len(after)} up400 {u4} upbefore {ub} | inhand {inhand} next {nxt}")
