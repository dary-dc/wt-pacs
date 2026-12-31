import json,ast,re,glob,sys
from datetime import datetime,timezone
V=lambda v: ast.literal_eval(v) if isinstance(v,str) else v
def ts(s): return datetime.strptime(s[:26],'%Y-%m-%dT%H:%M:%S.%f').replace(tzinfo=timezone.utc).timestamp()*1000
base=sys.argv[1]
rows={(r['round'],r['arm']):r for r in map(json.loads,open(base+'/review.jsonl'))}
for k,a in [(8,'D'),(8,'DS'),(9,'DS'),(9,'D')]:
    d=f'{base}/{k}-{a}'
    q=[tuple(map(int,l.split()[:2])) for l in open(d+'/queue.log')]
    gi=next(i for i in range(1,len(q)) if q[i][0]-q[i-1][0]>2e9); t0=q[gi][0]
    n150=sum(1 for t,_ in q[gi:gi+800] if t-t0<150e6); n400=sum(1 for t,_ in q[gi:] if t-t0<400e6)
    peak=max(b for t,b in q[gi:] if t-t0<1.5e9)
    af=[(int(l.split()[0])-t0)/1e6 for l in open(d+'/drops.log') if 'overflow' in l]; af=[x for x in af if x>=0]
    u=[tuple(map(int,l.split())) for l in open(d+'/up.log') if l.strip()]
    u4=sum(1 for t,*_ in u if 0<=t-t0<400e6)
    sl=glob.glob(d+'/server-*.log')[0]
    L=[re.sub(r'\x1b\[[0-9;]*m','',l) for l in open(sl)]
    beg=[(ts(l),int(re.search(r'frame=(\d+)',l)[1])) for l in L if 'frame begun' in l]
    rd=[ts(l) for l in L if 'list read first=24' in l][0]
    inh=[f for t,f in beg if t<=rd][-1]; nx=[(f,round(t-rd)) for t,f in beg if t>rd][0]
    r=rows[(k,a)]; land={x['i']:x['lastByte'] for x in V(r['landed'])}
    tail=[(round(x[0]-land[15]-891),x[2]) for x in V(r['drops']) if land[24]-300<=x[0]<=land[24]]
    print(k,a,'stop',r['steps'][0],'f24',land[24]-land[15],'inhand',inh,'next',nx,'n150',n150,'n400',n400,'peak',peak//1000,'1st ovf',round(af[0]) if af else '-','ovf<1s',sum(x<1000 for x in af),'up400',u4,'tail',tail)
