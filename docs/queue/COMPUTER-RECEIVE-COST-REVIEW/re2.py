import sys,json,glob,statistics as st,collections
for f in sorted(glob.glob(sys.argv[1]+'/*.jsonl')):
    rows=[json.loads(l) for l in open(f)]
    g={(r['cell'],r['arm'],r['round']):r for r in rows}
    cells=sorted({r['cell'] for r in rows}); arms=sorted({r['arm'] for r in rows})
    for c in cells:
        for a in arms:
            if a=='chrome' or (c,a,0) not in g: continue
            rat=[g[(c,'chrome',k)]['fill_ms']/g[(c,a,k)]['fill_ms'] for k in range(7)]
            print(f.split('/')[-1][:6],c,a,'chrome/arm median %.3f [%.3f-%.3f] arm faster %d/7'%(st.median(rat),min(rat),max(rat),sum(x>1 for x in rat)))
    for r in rows:
        if r['arm']!='chrome' and 'loop' in r['cell'] and r['mb_per_s']< (60 if '250k' in r['cell'] else 40):
            print('  slow',r['cell'],r['arm'],r['round'],r['mb_per_s'],r['fill_ms'],r['server_flags'],r['server_path'][:200], {k:v for k,v in r.items() if k.startswith('client_') or k in('gro','batch','socket','udp')})
