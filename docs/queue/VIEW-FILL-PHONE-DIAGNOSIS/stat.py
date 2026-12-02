import json,glob,os,re,sys,statistics as st,collections
base=sys.argv[1]; beacons=sys.argv[2:]
arm={}
for b in beacons:
  for l in open(b):
    r=json.loads(l)
    if r.get('kind')=='load': arm[r['step']]=(r['cell'],r['arm'],r['frameCount'],r['counted'],round(r['fillMs']))
def rd(f):
  p=open(f).read().split(') ',1); name=p[0].split('(',1)[1]; x=p[1].split()
  # x[0]=state(field3); field N -> x[N-3]
  return name,int(x[11]),int(x[12]),int(x[7]),int(x[9]) # utime,stime,minflt,majflt
rows=collections.defaultdict(list)
for step in sorted(arm):
  fs=glob.glob(f'{base}/{step:03d}-*.stat')
  if not fs: continue
  before={re.search(r'-(\d+)\.stat',f).group(1):rd(f) for f in fs if '-before-' in f}
  after={re.search(r'-(\d+)\.stat',f).group(1):rd(f) for f in fs if '-after-' in f}
  d={}
  for pid,(n,u,s,mi,ma) in after.items():
    if pid in before:
      _,u0,s0,mi0,ma0=before[pid]; kind=n
      d[n]=(u-u0+s-s0, mi-mi0, ma-ma0)
    elif 'Service0' in n:
      d['renderer(new)']=(u+s,mi,ma)
  rows[arm[step][:3]].append((step,arm[step][3],arm[step][4],d))
for k,v in sorted(rows.items()):
  print(k)
  for step,counted,fill,d in v:
    print('  ',step,counted,fill,{n:x for n,x in d.items() if x[0] or x[1]>1000})
