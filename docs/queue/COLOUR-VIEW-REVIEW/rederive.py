import json,statistics as S,collections,sys
R=collections.defaultdict(list)
for l in open(sys.argv[1]):
    r=json.loads(l); R[(r['set'],r['form'],r.get('q'))].append(r)
E=collections.defaultdict(int)
for l in open(sys.argv[2]):
    r=json.loads(l); E[r['set']]+=r['bytes']
sets=sorted({k[0] for k in R if k[0]!='us_liver'})
med=lambda rows,k: S.median([x[k] for x in rows if x.get(k) is not None]) if any(x.get(k) is not None for x in rows) else None
for q in (8,16,24):
  print(f'--- Q {q}')
  print('set  a/ex b/ex g/ex | a/g(sum) a/g(medframe) b/a | regionRGB a | regionRGB b | gY | aunc region | thin p99 a b aunc | regionshare | rule2a rule3')
  for s in sets+['us_liver']:
    a,b,g,u=R[(s,'a',q)],R[(s,'b',q)],R[(s,'g',q)],R[(s,'a-uncoded',None)]
    sb=lambda rows: sum(x['bytes'] for x in rows)
    ra=[med(a,'region_psnr_'+c) for c in 'rgb']; rb=[med(b,'region_psnr_'+c) for c in 'rgb']; ru=[med(u,'region_psnr_'+c) for c in 'rgb']
    gy=med(g,'psnr_y')
    r2 = None if ra[0] is None else all(x>=gy-1 for x in ra)
    ta,tb,tu=med(a,'thin_p99'),med(b,'thin_p99'),med(u,'thin_p99')
    r3 = None if ta is None else (ta>16 and ta>2*tb)
    f=lambda v: 'None' if v is None else f'{v:.1f}'
    print(f"{s:13} {sb(a)/E[s]:.3f} {sb(b)/E[s]:.3f} {sb(g)/E[s]:.3f} | {sb(a)/sb(g):.3f} {med(a,'bytes')/med(g,'bytes'):.3f} {sb(b)/sb(a):.3f} | {'/'.join(map(f,ra))} | {'/'.join(map(f,rb))} | {gy:.1f} | {'/'.join(map(f,ru))} | {f(ta)} {f(tb)} {f(tu)} | {med(a,'region_share'):.4f} | {r2} {r3}  bgap={f(min(rb)-gy) if rb[0] is not None else None}")
