import re,glob,os,json,sys
from datetime import datetime
def ts(s): return datetime.strptime(s[:26],'%Y-%m-%dT%H:%M:%S.%f').timestamp()
rows={ (r['round'],r['arm'],r['cell'],r['link']):r for r in map(json.loads,open('/home/user/wt-pacs/lab/want-message/rows/stream-each-cause.jsonl'))}
for d in sorted(glob.glob('/home/user/wt-pacs/target/cause/'+sys.argv[1]+'-*')):
    cell,link,loss,k,arm=os.path.basename(d).split('-')[0:1]+os.path.basename(d).split('-')[1:]
    f=glob.glob(d+'/server-*.log')
    if not f: continue
    L=[re.sub(r'\x1b\[[0-9;]*m','',l) for l in open(f[0])]
    beg=[(ts(l),int(re.search(r'frame=(\d+)',l)[1]),int(re.search(r' lost=(\d+)',l)[1]),int(re.search(r'cwnd=(\d+)',l)[1])) for l in L if 'frame begun' in l]
    lr=[(ts(l),int(re.search(r'first=(\d+)',l)[1])) for l in L if 'list read' in l]
    r=rows.get((int(k),arm,cell,link))
    g=[b for b in beg if b[1]>=15]
    if len(g)<2: print(d,'?'); continue
    last=[t for t,f in lr if f==24][0]
    print(f"{arm:2} {k} stop {r['steps'] if r else '?'} lost before flick {g[0][2]:4} during f15 {g[1][2]-g[0][2]:4} during f24 {(g[2][2]-g[1][2]) if len(g)>2 else '?':>4} | f24 begun {1000*(g[1][0]-last):.0f} ms after list 24 read, as frame {g[1][1]}; cwnd {[b[3]//1000 for b in g[:3]]}")
