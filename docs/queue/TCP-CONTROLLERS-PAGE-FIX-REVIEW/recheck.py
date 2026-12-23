import json,glob,statistics as st,sys,collections
rows=[json.loads(l) for f in glob.glob(sys.argv[1]+'/*.jsonl') for l in open(f) if l.strip()]
print(len(rows))
need=collections.Counter((r['kind'],r['sent']['needed']) for r in rows); print(need)
for arm in ['WT','WS','WT-delivered','WT-cubic','WS-cubic',"WT'"]:
  p=[r for r in rows if r['form']=='c40-police' and r['arm']==arm and r['kind']=='plain']
  print(arm, len(p), 'resent MB med', round(st.median(r['sent']['resent'] for r in p)/1e6,3), 'share med', round(st.median(r['sent']['resent']/r['sent']['needed'] for r in p),4), 'B', round(st.median(r['B'] for r in p),3))
cpu=collections.defaultdict(list)
for r in rows:
  if r['kind']=='plain': cpu[(r['form'],r['arm'])].append(r['server']['cpuMs'])
for k in sorted(cpu): print(k, st.median(cpu[k]))
