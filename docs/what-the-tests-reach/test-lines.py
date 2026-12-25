"""Lines no test ran, from an lcov file: `python3 test-lines.py tests.lcov` in the repository; per-file totals to stderr."""
import os,re,sys,collections
root=os.getcwd()+'/'
lcov=sys.argv[1]
files=collections.defaultdict(dict); cur=None
for l in open(lcov):
    if l.startswith('SF:'): cur=l[3:].strip()
    elif l.startswith('DA:') and cur:
        n,c=l[3:].split(',')[:2]; n=int(n); c=int(c)
        files[cur][n]=max(files[cur].get(n,0),c)
tot=ran=0
out=[]
for f in sorted(files):
    if not f.startswith(root): continue
    rel=f[len(root):]
    if not (rel.startswith('server/src/') or rel.startswith('common/fod') or rel.startswith('common/frame-envelope') or rel.startswith('common/series-bundle')): continue
    src=open(f).read().split('\n')
    cut=len(src)+1
    for i,s in enumerate(src):
        if re.match(r'\s*mod tests\s*\{',s): cut=i+1; break
    d={n:c for n,c in files[f].items() if n<cut}
    t=len(d); r=sum(1 for c in d.values() if c>0); tot+=t; ran+=r
    un=sorted(n for n,c in d.items() if c==0)
    print(f"{rel}\t{t}\t{r}\t{len(un)}", file=sys.stderr)
    # blocks
    blk=[]
    for n in un:
        if blk and n-blk[-1][1]<=1: blk[-1][1]=n
        else: blk.append([n,n])
    for a,b in blk: out.append(f"{rel}:{a}-{b}\t{b-a+1}\t{src[a-1].strip()[:90]}")
print(f"TOTAL\t{tot}\t{ran}\t{tot-ran}", file=sys.stderr)
print('\n'.join(out))
