# Written from HOST-CC-POLICER's protocol alone (not its analyze.py or assign.py).
import json,re,sys,random,statistics as st
log,switch,margin=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 1000
slots=[s for s in (json.loads(l) for l in open(switch) if l.strip()) if 'start' in s]
checks={}
for line in open(log):
    m=re.search(r'round=(\d+) arm=ts stamp t0=(\d+) t1=(\d+) rcvbuf_errors=(\d+) (\d+) exit=(\d+)',line)
    if m:
        r=int(m.group(1)); checks.setdefault(r,{}).update(t0=int(m.group(2)),t1=int(m.group(3)),rb=(int(m.group(4)),int(m.group(5))),exit=int(m.group(6)))
    m=re.search(r'round=(\d+) arm=ts jump (\{.*\})',line)
    if m: checks.setdefault(int(m.group(1)),{}).update(json.loads(m.group(2)))
placed=[];failed_in=[];dropped=0
for r,c in sorted(checks.items()):
    s=[s for s in slots if c['t0']>=s['start']+margin and c['t1']<=s['end']-margin]
    if not s: dropped+=1; continue
    s=s[0]
    if c['exit']!=0 or 'fillMs' not in c: failed_in.append((r,s['arm'])); continue
    placed.append(dict(block=s['block'],arm=s['arm'],fill=c['fillMs'],first=c.get('firstShownMs'),rb=c['rb']))
n={a:sum(1 for p in placed if p['arm']==a) for a in ('A','AA','B')}
print(f"checks {len(checks)} failed {sum(1 for c in checks.values() if c['exit']!=0)} placed {len(placed)} {n} failed-in-slot {failed_in} rcvbuf-rising {sum(1 for p in placed if p['rb'][1]>p['rb'][0])}")
for key in ('fill','first'):
    blocks={}
    for p in placed: blocks.setdefault(p['block'],{}).setdefault(p['arm'],[]).append(p[key])
    comp=[{a:st.median(v) for a,v in b.items()} for k,b in sorted(blocks.items()) if len(b)==3]
    med={a:st.median([p[key] for p in placed if p['arm']==a]) for a in ('A','AA','B')}
    def stat(bs,x): return st.median([(b[x]-b['A'])/b['A'] for b in bs])
    rnd=random.Random(1)
    out=[]
    for x in ('B','AA'):
        boots=sorted(stat([rnd.choice(comp) for _ in comp],x) for _ in range(10000))
        out.append(f"{x}-A {100*stat(comp,x):+.1f} % [{100*boots[249]:+.1f}, {100*boots[9749]:+.1f}]")
    print(f"{key}: complete blocks {len(comp)}; medians A {med['A']:.0f} AA {med['AA']:.0f} B {med['B']:.0f}; "+'; '.join(out))
