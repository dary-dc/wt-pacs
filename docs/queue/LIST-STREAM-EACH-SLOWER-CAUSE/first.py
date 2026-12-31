import sys,glob,os
for d in sorted(glob.glob('/home/user/wt-pacs/target/cause/'+sys.argv[1]+'-*')):
    q=[int(l.split()[0]) for l in open(d+'/queue.log')]
    gi=max(range(1,len(q)-3000),key=lambda i:q[i]-q[i-1]); t0=q[gi]
    dr=[int(l.split()[0]) for l in open(d+'/drops.log') if l.strip()]
    ms=[round((x-t0)/1e6) for x in dr if 0<=x-t0<2.5e9]
    # bursts
    b=[];
    for m in ms:
        if b and m-b[-1][1]<=20: b[-1][1]=m; b[-1][2]+=1
        else: b.append([m,m,1])
    print(os.path.basename(d)[12:], b[:6])
