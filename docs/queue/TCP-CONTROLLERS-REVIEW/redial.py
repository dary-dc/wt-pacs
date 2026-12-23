import json,glob,sys,statistics as st
rows=[json.loads(l) for f in sorted(glob.glob(sys.argv[1]+'/*-run-*.jsonl')) for l in open(f) if l.strip()]
for f in ['c40','r1-40','b1-40','r1-60-50','c40-q400','c40-police']:
  for a in ['WS','WS-cubic']:
    v=[r for r in rows if r['form']==f and r['arm']==a]
    red=[r for r in v if r['sent']['ratio']<0.95]
    print(f,a,len(red),'of',len(v), 'ratios', sorted(round(r['sent']['ratio'],2) for r in red)[:3], sorted(round(r['sent']['ratio'],2) for r in red)[-2:] if red else '')
v=[r for r in rows if r['form']=='b1-40' and r['arm']=='WS-cubic' and r['kind']=='plain']
red=[r['F']/1e3 for r in v if r['sent']['ratio']<0.95]; ok=[r['F']/1e3 for r in v if r['sent']['ratio']>=0.95]
print('b1-40 WS-cubic plain redial',len(red),st.median(red),'other',len(ok),st.median(ok))
r=[x for x in rows if x['form']=='b1-40' and x['arm']=='WS-cubic'][0]
print({k:r['server'].get(k) for k in r['server'] if k!='frames'}); print(r['sent']); print(r.get('tcp') or [k for k in r if 'tcp' in k.lower() or 'sock' in k.lower()])
d=[x['relay']['server->client']['lost']+x['relay']['server->client']['overflowed'] for x in rows if x['form']=='r1-60-50' and x['arm']=='WT' and x['kind']=='plain']; print('r1-60-50 WT drops med',st.median(d))
print('needed police', st.median(x['sent']['needed'] for x in rows if x['form']=='c40-police' and x['kind']=='plain'))
