"""Which of page-check.json's never-run functions a node test ran: `python3 node-reach.py DIR` with DIR/v8 (NODE_V8_COVERAGE) and DIR/page-check.json."""
import os,json,glob,collections,sys,re
S=sys.argv[1]
R=os.getcwd()+'/'
ran=collections.defaultdict(set)   # file -> {(name,line)} counted
names=collections.defaultdict(set) # bundle -> {name} counted
src={}
def line_of(path,off):
    if path not in src:
        try: src[path]=open(R+path).read()
        except: src[path]=''
    return src[path].count('\n',0,off)+1
for f in glob.glob(S+'/v8/*.json'):
    for r in json.load(open(f))['result']:
        u=r['url']
        if '/wt-pacs/' not in u: continue
        p=u.split('/wt-pacs/')[1].split('?')[0]
        for fn in r['functions']:
            rg=fn['ranges'][0]
            if rg['count']>0:
                ran[p].add((fn['functionName'].split('.')[-1], line_of(p,rg['startOffset'])))
                names[p].add(fn['functionName'])
d=json.load(open(S+'/page-check.json'))
reach=[];left=[]
for f,v in d.items():
    for item in v['never']:
        name,_,ln=item.rpartition(':'); ln=int(ln); short=name.split('.')[-1]
        if name=='(anonymous)': short=''
        if ' (in ' in f:
            b=f.split(' (in ')[1].rstrip(')')
            hit=any(n.split('.')[-1]==short for n in names['client/transport/ts/test/run.mjs']) if short else None
        else:
            hit=any(n==short and l==ln for n,l in ran[f]) or (short=='' and any(n=='' and l==ln for n,l in ran[f]))
        (reach if hit else left).append(f"{f}\t{item}\t{'name-only' if ' (in ' in f else 'name+line'}" if hit else f"{f}\t{item}")
open(S+'/page-node-reached.tsv','w').write('\n'.join(reach)+'\n')
open(S+'/page-left.tsv','w').write('\n'.join(left)+'\n')
print(len(reach),'reached by node tests;',len(left),'left')
