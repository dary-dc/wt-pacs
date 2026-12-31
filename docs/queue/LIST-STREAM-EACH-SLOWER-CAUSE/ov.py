import sys,glob,os,bisect,collections
for d in sorted(glob.glob('/home/user/wt-pacs/target/cause/'+sys.argv[1]+'-*')):
    try: q=[tuple(map(int,l.split()[:2])) for l in open(d+'/queue.log')]
    except: continue
    ts=[t for t,_ in q]
    dr=[(int(l.split()[0]),int(l.split()[2])) for l in open(d+'/drops.log') if 'overflow' in l]
    at=collections.Counter()
    for t,s in dr:
        i=bisect.bisect_right(ts,t)-1
        at[q[i][1]//1452 if i>=0 else -1]+=1
    print(os.path.basename(d), 'drops',len(dr),'sizes',collections.Counter(s for _,s in dr).most_common(3),'queued(full-pkt units) at drop',sorted(at.items())[:6])
