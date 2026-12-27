import json,sys,re
S=sys.argv[1]; D='/tmp/wt-ledger/docs/queue/OPEN-PRS-AFTER-GATHER-13'
def rows(p): return {int(l.split('|')[1]):[c.strip() for c in l.split('|')[1:-1]] for l in open(p) if l.startswith('| ')}
def lists(p):
    L=json.load(open(p)); out={}
    for k,v in L.items():
        for x in v: out[x[0] if isinstance(x,list) else x]=k
    return out
o,n=rows(f'{S}/old_rows.md'),rows(f'{D}/rows.md'); ol,nl=lists(f'{S}/old_lists.json'),lists(f'{D}/lists.json')
B1={739,744,775}; B2={405,408,409,436,526,857,879,880,882,884,897,900,907,925,934,967,982}
M1={1043,1044,1045,1046,1047,1048,1016,1017,1018,1019,1023,1029,1040,1041}; M3={886,936}
G14={998,1020,1025,1026,1029,1030,1032,1034,1035,1036,1037}; PG={397,420,497,519,524,646,658,753,777,762,785,794,826,876,945}
C13={388,389,505,513,522,648,702,732,754,764,767,809,856}
named=B1|B2|M1|M3; disclosed=G14|PG|C13
print('removed',sorted(set(o)-set(n)),'added',sorted(set(n)-set(o)))
ch={k for k in set(o)&set(n) if o[k]!=n[k]}; lc={k for k in set(ol)&set(nl) if ol[k]!=nl[k]}
print('rows changed',len(ch),'list moved',len(lc))
print('changed, named:',len(ch&named),'disclosed only:',sorted((ch-named)&disclosed))
print('changed, neither:',sorted(ch-named-disclosed))
for k in sorted(ch-named-disclosed): print(k,'\n  OLD',o[k][3:],'\n  NEW',n[k][3:])
print('list moves:',sorted((k,ol[k],nl[k]) for k in lc))
