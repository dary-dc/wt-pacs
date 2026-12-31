import sys,collections
rows=collections.defaultdict(dict)
for l in open(sys.argv[1]):
    f=l.rstrip('\n').split('\t'); arm,n,t=f[0],f[1],f[2]
    if n not in ('2','1'): continue
    key=(t,)+tuple(f[3:10]); kv=dict(x.split('=') for x in f[10:])
    rows[key][arm]=kv
same=diff=0; out=[]
for k,v in rows.items():
    if v['u']==v['p']: same+=1; continue
    diff+=1; out.append((k,v))
print("same",same,"differ",diff)
cc=collections.Counter(k[2] for k,_ in out); print(cc)
for k,v in out:
    u,p=v['u'],v['p']
    print("\t".join([k[0],k[1],k[2],k[3],k[4],k[5]]), *(f"{m}={u[m]}->{p[m]}" for m in ['use','q_mean_ms','loss','app_limited','cwnd_max_kB']), sep="\t")
