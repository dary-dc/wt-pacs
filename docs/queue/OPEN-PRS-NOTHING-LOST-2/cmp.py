import json,subprocess,sys
S=sys.argv[1]
def g(*a,ok=False):
    r=subprocess.run(['git',*a],capture_output=True,text=True,errors='replace')
    if r.returncode and not ok: return None
    return r.stdout
R='origin/claude/release-v0'; G='origin/claude/release-gather-7'
def blob(rev,path):
    o=g('rev-parse',f'{rev}:{path}',ok=True); return o.strip() if o and o.strip() and ':' not in o else None
def text(rev,path):
    o=g('show',f'{rev}:{path}'); return o
out=[]
for x in sorted(json.load(open(f'{S}/open600.json')),key=lambda x:x['number']):
    n=x['number']; h=f'refs/pr/{n}'; base=x['base']['ref']
    mb=(g('merge-base',h,f'origin/{base}') or '').strip()
    if not mb: mb=x['base']['sha']
    anc={k:subprocess.run(['git','merge-base','--is-ancestor',h,v]).returncode==0 for k,v in (('R',R),('G',G))}
    files=[l.split('\t') for l in (g('diff','--name-status','--no-renames',mb,h) or '').splitlines()]
    res=[]
    for st,*p in files:
        p=p[-1]; hb=blob(h,p)
        rec={'f':p,'st':st}
        for k,v in (('R',R),('G',G)):
            vb=blob(v,p)
            if st=='D': rec[k]='same' if vb is None else 'diff'; continue
            if vb==hb: rec[k]='same'; continue
            if vb is None: rec[k]='absent'; continue
            d=g('diff','-U0',mb,h,'--',p) or ''
            add=[l[1:].strip() for l in d.splitlines() if l.startswith('+') and not l.startswith('+++') and l[1:].strip()]
            vt=set(t.strip() for t in (text(v,p) or '').splitlines())
            rec[k]=f'{sum(a in vt for a in add)}/{len(add)}'
        res.append(rec)
    out.append({'n':n,'title':x['title'],'head':x['head']['ref'],'base':base,'sha':x['head']['sha'],'mb':mb,'anc':anc,'files':res,'updated':x['updated_at'],'created':x['created_at']})
json.dump(out,open(f'{S}/cmp.json','w'),indent=0)
