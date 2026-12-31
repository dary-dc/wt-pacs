import re,sys
sys.path.insert(0,'.')
src=open('by_place.py').read()
ns={}
exec(re.search(r"P90_MS = \{.*?\n\}\n",src,re.S).group(0),ns)
rows={}
sec=None
for l in open('out-atlas.txt'):
    if l.startswith('day '): sec=l.strip()
    p=l.split()
    if len(p)>=7 and re.match(r'^[A-Z]{2}$',p[0]):
        place=' '.join(p[1:-5]); rows.setdefault((p[0],place),[]).append((sec,float(p[-2]),float(p[-4])))
for c,d in ns['P90_MS'].items():
    for pl,v in d.items():
        r=rows.get((c,pl))
        a=[x[1] for x in r]; print(c,pl,"script",v,"atlas p90 (mesh, probes)",a,"ok" if int(a[0]+0.5)==v or (c=="PY" and int(a[-1]+0.5)==v) else "<<<")
