import json,re,sys,glob,collections,os
D=sys.argv[1]
samples=collections.defaultdict(list)
for l in open(D+"/host/path.jsonl"):
    try: r=json.loads(l)
    except: continue
    samples[r["session_id"]].append((r["unix_ms"]/1000,r["sent_bytes"]))
def sent_between(t0,t1):
    tot=0
    for v in samples.values():
        a=[b for t,b in v if t<=t0]; b=[b for t,b in v if t<=t1]
        tot+=max(0,(b[-1] if b else 0)-(a[-1] if a else 0))
    return tot
def key(p): return int(re.search(r"relay-(\d+)-",os.path.basename(p))[1])
for f in sorted(glob.glob(D+"/host/relay-*-*.log"),key=key):
    n,arm=re.search(r"relay-(\d+)-(\w+)\.log",os.path.basename(f)).groups()
    inflight={}
    for line in open(f):
        m=re.match(r"^(\S+) session (\d+) (head of frame|from the server: frame|to the page: frame|ended:)\s*(\d*)",line)
        if not m: continue
        t,s,w,fr=float(m[1]),m[2],m[3],m[4]
        d=inflight.setdefault(s,{})
        if w.startswith(("from", "head")): d.setdefault(fr,t)
        elif w.startswith("to"): d.pop(fr,None)
        elif d:
            h=min(d.values())
            print(f"visit {n:>2} {arm:7} s{s:>2}: {len(d)} in flight, oldest head {t-h:5.1f} s before close; server sent {sent_between(t-3,t)/1e3:6.0f} kB in the last 3 s, {sent_between(h,t)/1e3:6.0f} kB since that head; {line.split('ended: ')[1].strip()}")
