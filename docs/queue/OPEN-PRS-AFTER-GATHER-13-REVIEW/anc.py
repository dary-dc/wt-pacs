import json,subprocess,sys
L=json.load(open('/tmp/wt-ledger/docs/queue/OPEN-PRS-AFTER-GATHER-13/lists.json'))
o={x['n']:x for x in json.load(open('/tmp/wt-ledger/docs/queue/OPEN-PRS-AFTER-GATHER-13/open.json'))}
def anc(a,b): return subprocess.run(['git','merge-base','--is-ancestor',a,b],capture_output=True).returncode
G='f85ee6319'; R='2c2fc1849'
out={}
for k in ['close_now','close_999']:
  for n in L[k]:
    n=int(n) if not isinstance(n,dict) else n
    s=o[n]['sha']
    out[n]=(k,anc(s,G),anc(s,R),o[n]['base'])
json.dump(out,open(sys.argv[1],'w'))
from collections import Counter
print(Counter((v[0],v[1],v[2]) for v in out.values()))
