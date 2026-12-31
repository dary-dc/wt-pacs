import json,sys
from collections import defaultdict
rows=[json.loads(l) for l in open(sys.argv[1])]
arms=list(dict.fromkeys(r['arm'] for r in rows))
g=defaultdict(lambda: defaultdict(lambda: [0,0,[],1.0,0]))
for r in rows:
    k=(r['seen'],r['ackDelay'],'lose' if r['lose'] else 'no loss')
    e=g[k][r['arm']]
    e[0]+=r['twice']-r['lost']; e[1]+=r['lost']
    if r['stuck'] is not None: e[2].append(f"{r['link']} {r['cell']}")
    e[3]=max(e[3],r['bytesPerByteNeeded']); e[4]+=1
print("seen ackDelay loss | arm: frames twice beyond the lost frames' refetch / lost frames / worst bytes per byte needed / visits never-come")
for k in sorted(g):
    print(*k,'|',' ; '.join(f"{a}: {g[k][a][0]}/{g[k][a][1]}/{g[k][a][3]}/{len(g[k][a][2])}" for a in arms))
