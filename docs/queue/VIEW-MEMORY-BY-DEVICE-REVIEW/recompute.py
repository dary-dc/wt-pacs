import json,sys,statistics as st,collections as C
R=[json.loads(l) for l in open(sys.argv[1])]
g=C.defaultdict(list)
for r in R: g[(r['limit'],r['window'])].append(r)
def rng(xs): return f"{min(xs)}-{max(xs)}" if xs else '-'
print("rounds per cell", C.Counter(len(v) for v in g.values()), "cells", len(g))
for k in sorted(g):
    v=g[k]; live=[r for r in v if 'crash' not in r]; dead=[r for r in v if 'crash' in r]
    rest=[next(s['mib'] for s in r['samples'] if s['phase']=='rest')-r['load']  for r in live]
    restd=[ (next((s['mib'] for s in r['samples'] if s['phase']=='rest'),None) or 0)-r['load'] for r in dead if r['samples']]
    peak=[r['cinePeak']-r['load'] for r in live if 'cinePeak' in r]
    gpeak=[r['peak']-r['load'] for r in live]
    vw=[r['uaMemory']['by'].get('JavaScript:DedicatedWorkerGlobalScope:view-worker.js') for r in v if 'uaMemory' in r]
    sc=[st.median(r['scroll']) for r in live]
    sc1=[st.median(r['scroll'][1:]) for r in live]
    b5=[r['back5'] for r in live]; j=[r['jump'] for r in live]
    print(k, f"live {len(live)}/{len(v)} died_at {[r['crash']['at'] for r in dead]} oom {[r['oomKills'] for r in dead]} rest {rng(rest)} restDead {restd} cinePeak-load {rng(peak)} groupPeak-load {rng(gpeak)} vw {sorted(set(vw))} scrollMed {rng([round(x) for x in sc])} (no first {rng([round(x) for x in sc1])}) back5 {rng([round(x) for x in b5])} jump {rng([round(x) for x in j])} routed {sorted(set(r.get('routed') for r in v))}")
