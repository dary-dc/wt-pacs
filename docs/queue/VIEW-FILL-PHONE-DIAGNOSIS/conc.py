import json,sys,statistics as st
def conc(fr):
  ev=[]
  for f in fr:
    s=f['decodedAt']-f['decodeMs']; ev+= [(s,1),(f['decodedAt'],-1)]
  ev.sort(); c=0; acc={}; last=ev[0][0]
  for t,d in ev:
    acc[c]=acc.get(c,0)+t-last; last=t; c+=d
  return {k:round(v) for k,v in sorted(acc.items())}
path,cell=sys.argv[1],sys.argv[2]
rows=[json.loads(l) for l in open(path)]
loads=[r for r in rows if r.get('kind')=='load' and r.get('cell')==cell and r.get('counted') and r.get('frameCount')==50]
out={}
for r in loads:
  fr=r['frames']; f0=r['fillFrom']
  starts=[f['decodedAt']-f['decodeMs']-f0 for f in fr]
  sd=sum(f['decodeMs'] for f in fr)
  out.setdefault(r['arm'],[]).append(dict(fill=r['fillMs'],sumDec=sd,med=st.median(f['decodeMs'] for f in fr),firstStart=min(starts),conc=conc(fr),routes=r['routes']))
for arm,v in out.items():
  print(arm,'n',len(v),'routes',v[0]['routes'])
  print('  fill median',round(st.median(x['fill'] for x in v)),'range',round(min(x['fill'] for x in v)),round(max(x['fill'] for x in v)))
  print('  sumDec median',round(st.median(x['sumDec'] for x in v)),' per-frame decodeMs median of medians',round(st.median(x['med'] for x in v),1))
  print('  sumDec/fill median',round(st.median(x['sumDec']/x['fill'] for x in v),2),' firstStart median',round(st.median(x['firstStart'] for x in v)))
  ks=sorted(set(k for x in v for k in x['conc']))
  print('  time at concurrency k, median ms:',{k:round(st.median(x['conc'].get(k,0) for x in v)) for k in ks})
