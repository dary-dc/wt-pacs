import sys,glob,os,bisect
for d in sorted(glob.glob('/home/user/wt-pacs/target/cause/'+sys.argv[1]+'-*')):
    q=[int(l.split()[0]) for l in open(d+'/queue.log')]
    gi=max(range(1,len(q)-3000),key=lambda i:q[i]-q[i-1]); t0=q[gi]
    w=[t for t in q[gi:gi+1500] if t-t0<400e6]
    W=2e6
    mx=max(bisect.bisect_left(w,t+W)-i for i,t in enumerate(w))
    # count of 2 ms windows with > 2x link rate (link 20 Mbit/s=1.72 pkt/ms -> 2ms=3.4 pkts)
    print(os.path.basename(d)[12:], 'max pkts in 2 ms', mx)
