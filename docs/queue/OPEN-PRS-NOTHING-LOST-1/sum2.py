import json,sys
S=sys.argv[1]; d=json.load(open(f'{S}/cmp.json'))
def ab(v):
    if v=='same': return None
    if v in('absent','diff'): return (0,None)
    a,b=map(int,v.split('/')); return (a,b)
for x in d:
    cnt={'code':[0,0],'docs':[0,0]}
    miss={'code':[],'docs':[]}
    for f in x['files']:
        k='docs' if f['f'].startswith('docs/') or f['f'].endswith('.md') else 'code'
        v=f['R']
        if v=='same': cnt[k][0]+=1;cnt[k][1]+=1; continue
        if v in('absent','diff'): cnt[k][1]+=1; miss[k].append(f['f']+('(D)' if f['st']=='D' else '(absent)' if v=='absent' else '')); continue
        a,b=map(int,v.split('/'))
        fr=a/b if b else 1
        cnt[k][0]+=fr; cnt[k][1]+=1
        if fr<0.9: miss[k].append(f"{f['f']}({a}/{b})")
    x['cnt']=cnt; x['miss']=miss
    c=cnt['code'];dd=cnt['docs']
    print(f"{x['n']} anc={'R' if x['anc']['R'] else 'G' if x['anc']['G'] else '-'} code={c[0]:.0f}/{c[1]} docs={dd[0]:.0f}/{dd[1]} {x['head'][7:]}->{x['base'][7:]} | {x['title'][:60]}")
json.dump(d,open(f'{S}/cmp3.json','w'))
