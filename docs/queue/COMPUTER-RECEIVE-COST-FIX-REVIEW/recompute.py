import json,sys,statistics as st,collections
for p in sys.argv[1:]:
    rows=[json.loads(l) for l in open(p)]
    g=collections.defaultdict(list)
    flags=collections.Counter()
    for r in rows:
        g[(r['cell'],r['arm'])].append(r)
        flags[(r['arm'],r['cell'],' '.join(r['server_flags']))]+=1
    print('==',p.split('/')[-1],len(rows),'fills; exact',sum(r['exact'] for r in rows),'of',sum(r['frames'] for r in rows), 'errors',[r.get('error') for r in rows if r.get('error')])
    for k,v in sorted(flags.items()): print('  flags',k,v)
    for (c,a),v in sorted(g.items()):
        v.sort(key=lambda r:r['round'])
        mb=[r['mb_per_s'] for r in v]; med=st.median(mb)
        cpu=[r['client_ms_per_mb'] for r in v]
        fill=[r['fill_ms'] for r in v]
        stalls=[(r['round'],r['mb_per_s']) for r in v if r['mb_per_s']<med/3]
        print(f"  {c:10} {a:12} n={len(v)} ceil {med:.1f} [{min(mb):.0f}-{max(mb):.0f}] cpu {st.median(cpu):.2f} [{min(cpu):.2f}-{max(cpu):.2f}] ccores {st.median([r['client_cores'] for r in v]):.2f} score {st.median([r['server_cores'] for r in v]):.2f} [{min(r['server_cores'] for r in v):.2f}-{max(r['server_cores'] for r in v):.2f}] fill {st.median(fill)/1000:.1f}s stalls {stalls}")
    for c in sorted({c for c,a in g}):
        ch={r['round']:r['fill_ms'] for r in g.get((c,'chrome'),[])}
        for (cc,a),v in sorted(g.items()):
            if cc!=c or a=='chrome': continue
            rat=[ch[r['round']]/r['fill_ms'] for r in v]
            print(f"  ratio {c} chrome/{a}: {st.median(rat):.3f} [{min(rat):.3f}-{max(rat):.3f}] slower {sum(x>1 for x in rat)}/{len(rat)}")
