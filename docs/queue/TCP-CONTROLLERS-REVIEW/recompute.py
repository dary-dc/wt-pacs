import json, statistics as st, sys, glob, os
from collections import defaultdict
rows=[json.loads(l) for f in sorted(glob.glob(sys.argv[1]+'/*-run-*.jsonl')) for l in open(f) if l.strip()]
print(len(rows),'rows; void',sum(1 for r in rows if r.get('void')),'crash',sum(1 for r in rows if r.get('crash')),'timedOut',sum(1 for r in rows if r.get('timedOut')))
print('inexact', sum(1 for r in rows if not all(r.get('exact',{}).values())), 'failures', sum(1 for r in rows if r.get('failures')))
print('pages', set(r['page'] for r in rows), 'pilot', set(r['pilot'] for r in rows))
cnt=defaultdict(int)
for r in rows: cnt[(r['form'],r['run'],r['arm'],r['kind'])]+=1
print('cells', len(cnt), 'counts', set(cnt.values()))
forms=['c40','r1-40','b1-40','r1-60-50','c40-q400','c40-police']
arms=['WT',"WT'",'WT-cubic','WT-delivered','WS','WS-cubic']
m=lambda xs: st.median([x for x in xs if x is not None])
print('form arm F G J B resentMB cpu coremax')
for f in forms:
  for a in arms:
    p=[r for r in rows if r['form']==f and r['arm']==a and r['kind']=='plain']
    j=[r for r in rows if r['form']==f and r['arm']==a and r['kind']=='jump']
    print(f,a, '%.2f %.2f %.2f %.2f %.1f %d %.2f'%(m([r['F'] for r in p])/1e3, m([r['G'] for r in p])/1e3, m([r['J'] for r in j])/1e3, m([r['B'] for r in p]), m([r['sent']['resent'] for r in p])/1e6, m([r['server']['cpuMs'] for r in p]), max(r['busiestCore']['visit'] for r in p+j)))
# paired median ratios per run
def ratio(f,run,metric,kind,a,b):
  g=lambda arm:{r['round']:r[metric] for r in rows if r['form']==f and r['run']==run and r['arm']==arm and r['kind']==kind}
  x,y=g(a),g(b); return st.median([x[k]/y[k] for k in x if k in y])
print('form metric pair run1 run2')
for f in forms:
  for metric,kind in [('F','plain'),('G','plain'),('J','jump')]:
    for a,b in [('WT-cubic','WT'),('WS-cubic','WS'),('WS','WT'),('WS-cubic','WT-cubic'),("WT'",'WT')]:
      print(f,metric,a+':'+b,'%.2f %.2f'%(ratio(f,'1',metric,kind,a,b),ratio(f,'2',metric,kind,a,b)))
