import sys,json,glob,statistics as st,re,collections
for f in sorted(glob.glob(sys.argv[1]+'/*.jsonl')):
    rows=[json.loads(l) for l in open(f)]
    g=collections.defaultdict(list)
    for r in rows: g[(r['cell'],r['arm'])].append(r)
    print(f.split('/')[-1], len(rows), 'exact', sum(r.get('exact',0) for r in rows), sum(r['frames'] for r in rows))
    for (c,a),rs in sorted(g.items()):
        size=250000 if '250k' in c else 32000
        mb=[r['frames']*size/1e6 for r in rs]
        cpu=[r['client_cpu_ms']/m for r,m in zip(rs,mb)]
        ceil=[m/(r['fill_ms']/1000) for r,m in zip(rs,mb)]
        sp=[dict(kv.split('=') for kv in r['server_path'].split()) if r.get('server_path') else {} for r in rs]
        sent=[int(p.get('sent',0)) for p in sp]; lost=[int(p.get('lost',0)) for p in sp]
        net=[r['cpu_by_process'].get('network',0)/m for r,m in zip(rs,mb)] if a=='chrome' else [0]
        print(f" {c:10} {a:11} n={len(rs)} cpu {st.median(cpu):6.2f} [{min(cpu):.2f}-{max(cpu):.2f}] ceil {st.median(ceil):6.1f} [{min(ceil):.0f}-{max(ceil):.0f}] fill {st.median([r['fill_ms'] for r in rs])/1000:7.2f}s ccores {st.median([r['client_cores'] for r in rs]):.2f} score {st.median([r['server_cores'] for r in rs]):.2f} sent {st.median(sent)} lost {st.median(lost)} net {st.median(net):.2f} rounds {[r['round'] for r in rs]}")
