import re,sys
cov={}
kind=None;c=None
for l in open('out-by-place.txt'):
    if l.endswith('.parquet\n'): kind='mobile' if 'mobile' in l else 'fixed'
    m=re.match(r'  ([A-Z]{2}): ',l)
    if m: c=m.group(1)
    m=re.match(r'    (.+?)\s+\+\s*(\d+) ms .*covered ([\d. ]+) \|',l)
    if m and c: cov[(kind,c,m.group(1).strip())]=(int(m.group(2)),[float(x) for x in m.group(3).split()])
# sensitivity
for l in open('/tmp/claude-0/sens.txt'):
    m=re.match(r'(\w+)\s+(\w\w) (.+?)\s+all ([\d.]+) ([\d.]+) ([\d.]+) \|',l)
    if not m: continue
    k,cc,pl=m.group(1),m.group(2),m.group(3).strip()
    pl={'Santiago med':'Santiago','SP p90=in country':'Sao Paulo p90'}.get(pl,pl)
    got=cov.get((k,cc,pl))
    s=[float(m.group(i)) for i in (4,5,6)]
    ok= got and got[1][1:4]==s
    print('SENS',k,cc,pl,s,got[1][1:4] if got else None,'ok' if ok else '<<<')
SA=['Montevideo','Buenos Aires','Sao Paulo','Santiago']
for lab,sel in [('median',lambda p:p in SA),('p90',lambda p:p.endswith(' p90') and p[:-4] in SA),('SP either',lambda p:p in('Sao Paulo','Sao Paulo p90'))]:
    for i,w in [(1,4),(2,6)]:
        cells=[(v[1][i],k) for k,v in cov.items() if k[1] in('UY','AR','BR','PY','BO') and sel(k[2])]
        print(lab,w,'MiB min',min(cells))
print('--- table')
import math
r=lambda x: math.floor(x*100+0.5)
name={'São Paulo':'Sao Paulo','São Paulo (a reader in São Paulo)':'Sao Paulo'}
for l in open('/tmp/claude-0/page.md').read().split('\n')[91:116]:
    p=[x.strip() for x in l.strip('|').split('|')]
    pl=p[1].replace(', p90',' p90'); pl=name.get(pl,pl).replace('São Paulo','Sao Paulo')
    out=[]
    for k,col in (('mobile',3),('fixed',4)):
        v=cov.get((k,p[0],pl))
        want=[int(x) for x in p[col].split(' · ')]
        got=[r(x) for x in v[1][1:]] if v else None
        out.append('ok' if got==want and v[0]==int(p[2].split()[0]) else f'<<< {k} got {got} path {v and v[0]}')
    print(p[0],pl,*out)
print('--- p90 cells, 4 MiB below 89 or so')
c=[(k,v[1][1],v[1][2]) for k,v in cov.items() if k[1] in('UY','AR','BR','PY','BO') and k[2].endswith(' p90') and k[2][:-4] in SA]
low=sorted([x for x in c if x[1]<0.89],key=lambda x:x[1])
for x in low: print(x, round((x[2]-x[1])*100,1))
print(len(low))
print('--- all member p90 cells by 4 MiB')
for x in sorted(c,key=lambda x:x[1]): print(x, round((x[2]-x[1])*100,1))
