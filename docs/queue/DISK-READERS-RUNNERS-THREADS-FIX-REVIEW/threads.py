import csv,sys
POOL1=['A1','A1aa','A2']; RING=['A4','A5','A5aa']
for h in ['ubuntu-24.04','ubuntu-24.04-arm']:
    rows=list(csv.DictReader(open(f'lab/disk-readers/rows/2026-12-25-runners/sessions-1-16/{h}/rows.tsv'),delimiter='\t'))
    print(h,len(rows))
    for s in ['s1','s16']:
        R=[r for r in rows if r['label']==s]
        def g(arms): return [int(r['threads_peak']) for r in R if r['arm'] in arms]
        ring=g(RING); p1=g(POOL1); p4=g(['A3'])
        print(' ',s,'ring',len(ring),min(ring),max(ring),'| pool1',len(p1),min(p1),max(p1),'>4:',sum(x>4 for x in p1),'17-18+:',sum(x>=17 for x in p1),'| A3',sorted(p4),'>4:',sum(x>4 for x in p4))
        for a in POOL1+['A3']+RING:
            print('    ',a,[ (r['round'],int(r['threads_peak'])) for r in R if r['arm']==a])
        a1={r['round']:int(r['threads_peak']) for r in R if r['arm']=='A1'}
        aa={r['round']:int(r['threads_peak']) for r in R if r['arm']=='A1aa'}
        rat=[ (aa[k]/a1[k]-1)*100 for k in sorted(a1)]
        print('    AA%',[round(x) for x in rat],round(min(rat)),round(max(rat)))
