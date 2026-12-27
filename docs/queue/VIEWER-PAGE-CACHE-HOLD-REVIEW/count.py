import csv,sys,collections
for f in sys.argv[1:]:
    rows=list(csv.DictReader(open(f),delimiter='\t'))
    by=collections.defaultdict(list)
    for r in rows: by[r['label']].append(r)
    for lab,rs in by.items():
        n=len(rs); ref=sum(r['next_page']=='refused' for r in rs); res=sum(r['restored']=='yes' for r in rs)
        other=sum('1 s after a page left for another page' in r['failures'] for r in rs)
        tab=sum('1 s after a page its tab closed' in r['failures'] for r in rs)
        refres=sum(r['next_page']=='refused' and r['restored']=='yes' for r in rs)
        unk=sum(r['restored']=='?' for r in rs)
        rc0=sum(r['rc']=='0' for r in rs)
        print(f.split('/')[-2],lab,'n',n,'refused',ref,'other',other,'tab',tab,'restored',res,'refused&restored',refres,'unfinished',unk,'rc0',rc0)
