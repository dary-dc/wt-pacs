import sys,glob,os
for d in sorted(glob.glob('/home/user/wt-pacs/target/cause/'+sys.argv[1]+'-*')):
    try: q=[tuple(map(int,l.split()[:2])) for l in open(d+'/queue.log')]
    except: continue
    if len(q)<5000: continue
    gi=max(range(1,len(q)-3000),key=lambda i:q[i][0]-q[i-1][0]); t0=q[gi][0]
    c=[0]*8
    for t,b in q[gi:]:
        k=int((t-t0)//100e6)
        if k>=8: break
        c[k]+=1
    peak=max(b for t,b in q[gi:gi+3000])
    dr=[int(l.split()[0]) for l in open(d+'/drops.log') if l.strip()]
    nd=sum(1 for x in dr if 0<=x-t0<1e9)
    print(f"{os.path.basename(d):22} sent/100ms {c} peak {peak//1000}k drops in 1 s {nd}")
