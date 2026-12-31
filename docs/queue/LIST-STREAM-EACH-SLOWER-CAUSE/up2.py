import sys,glob,os
for d in sorted(glob.glob('/home/user/wt-pacs/target/cause/'+sys.argv[1]+'-*')):
    if not os.path.exists(d+'/up.log'): continue
    q=[tuple(map(int,l.split()[:2])) for l in open(d+'/queue.log')]
    u=[tuple(map(int,l.split())) for l in open(d+'/up.log')]
    gi=max(range(1,len(q)-3000),key=lambda i:q[i][0]-q[i-1][0]); t0=q[gi][0]
    w=[s for t,_,s in u if 0<=t-t0<400e6]
    pre=[s for t,_,s in u if -400e6<=t-t0<0]
    print(f"{os.path.basename(d):20} up in 400 ms after restart: {len(w)} pkts, {sum(w)} B, sizes {sorted(set(w))[:8]} | 400 ms before: {len(pre)} | whole visit {len(u)}")
