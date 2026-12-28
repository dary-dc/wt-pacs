import re,sys,glob,os,collections
D=sys.argv[1]
out=collections.defaultdict(list)
for f in glob.glob(D+"/host/relay-*-*.log"):
    n,arm=re.search(r"relay-(\d+)-(\w+)\.log",os.path.basename(f)).groups()
    heads={}
    for line in open(f):
        m=re.match(r"^(\S+) session (\d+) (head of frame|from the server: frame|to the page: frame)\s*(\d+)",line)
        if not m: continue
        t,s,w,fr=float(m[1]),m[2],m[3],m[4]
        if w.startswith(("from", "head")): heads.setdefault((s,fr),t)
        elif (s,fr) in heads: out[arm].append((t-heads.pop((s,fr)),int(n)))
for arm,v in sorted(out.items()):
    long=sorted([x for x in v if x[0]>3],reverse=True)
    print(arm,"frames delivered",len(v),"; over 3 s head to last byte:",len(long),[f"{d:.1f}s v{n}" for d,n in long[:8]])
