import json,subprocess,sys,io,tarfile
S=sys.argv[1]
def lines_of(rev):
    t=subprocess.run(['git','archive',rev],capture_output=True).stdout
    st=set()
    with tarfile.open(fileobj=io.BytesIO(t)) as tf:
        for m in tf:
            if not m.isfile() or m.size>3_000_000: continue
            b=tf.extractfile(m).read()
            if b'\0' in b[:4096]: continue
            for l in b.decode('utf8','replace').splitlines():
                l=l.strip()
                if len(l)>=25: st.add(l)
    return st
R=lines_of('origin/claude/release-v0'); G=lines_of('origin/claude/release-gather-7')
d=json.load(open(f'{S}/cmp.json'))
out={}
for x in d:
    diff=subprocess.run(['git','diff','-U0','--no-renames',x['mb'],f"refs/pr/{x['n']}",'--',':!docs/queue',':!docs/lines'],capture_output=True,text=True,errors='replace').stdout
    per={};cur=None
    for l in diff.splitlines():
        if l.startswith('+++ '): cur=l[6:]; per.setdefault(cur,[0,0,0]); continue
        if l.startswith('+') and cur:
            t=l[1:].strip()
            if len(t)>=25:
                per[cur][0]+=1; per[cur][1]+= t in R; per[cur][2]+= t in (R|G) if False else (t in R or t in G)
    tot=[sum(v[i] for v in per.values()) for i in range(3)]
    out[x['n']]={'tot':tot,'files':per}
    print(x['n'],f"added={tot[0]} inR={tot[1]} inRorG={tot[2]}",f"{(tot[1]/tot[0]*100 if tot[0] else 100):.0f}%")
json.dump(out,open(f'{S}/anywhere.json','w'),indent=0)
