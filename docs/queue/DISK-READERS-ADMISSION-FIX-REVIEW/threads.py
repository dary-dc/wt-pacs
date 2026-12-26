import csv,sys
rows=list(csv.DictReader(open(sys.argv[1]),delimiter='\t'))
for L in ['s1','s16','s64','s256']:
    out=[]
    for a in ['A1','A1aa','A2','A3','A4','A5','A5aa']:
        t=[int(r['threads_peak']) for r in sorted(rows,key=lambda r:r['round']) if r['label']==L and r['arm']==a]
        out.append(f"{a}:{min(t)}-{max(t)}")
    print(L,' '.join(out))
