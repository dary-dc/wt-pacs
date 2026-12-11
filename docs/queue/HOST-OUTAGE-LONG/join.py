"""Each cut of a HOST-OUTAGE-LONG job joined to the visit whose t0..t1 holds its applied time. join.py RUN_ROWS RESULTS_DIR"""
import glob, json, re, sys
run, res = sys.argv[1], sys.argv[2]
visits, cur = [], None
for line in open(run):
    m = re.search(r'round=(\d+) arm=ts stamp t0=(\d+) t1=(\d+).*exit=(\d+)', line)
    if m:
        cur = {'round': int(m[1]), 't0': int(m[2]), 't1': int(m[3]), 'exit': int(m[4])}; visits.append(cur); continue
    if ' jump {' in line and cur:
        cur.update(json.loads(line.split('jump ', 1)[1]))
for line in open(res + '/outage.jsonl'):
    c = json.loads(line)
    d = glob.glob(f"{res}/outage-{c['n']:02d}-*")[0]
    prof = open(d + '/profile.csv').read()
    A = int(prof.split('applied,')[1].split(',')[0]); R = int(prof.split('cleared,')[1].split(',')[0])
    rows = [json.loads(x) for x in open(d + '/server.jsonl') if x.strip()]
    opened = {}
    for r in rows:
        opened.setdefault(r['session_id'], r['unix_ms'] - r['t_ms'])
    after = sorted(t for t in opened.values() if t >= R)
    rel = lambda x: None if x is None else round((x - R) / 1000, 2)
    print(f"n={c['n']} L={c['length_s']} applied={A} R={R} R-applied={(R-A)/1000}s settled-R={(c['settled']-R)/1000}s server sessions opened after R: {[rel(t) for t in after[:4]]}")
    for v in [v for v in visits if v['t0'] <= A <= v['t1']]:
        gap_from, gap_to = v.get('gapFromUtc'), v.get('gapToUtc')
        counted = bool(v.get('haveBefore')) and gap_from is not None and gap_from - 1000 <= A <= gap_to + 1000
        fails = [round((t - A) / 1000, 1) for t in v.get('failedUtc', [])]
        print(f"   r{v['round']} visit [{rel(v['t0'])}, {rel(v['t1'])}] s from R; fillMs {v.get('fillMs')} error {str(v.get('error'))[:80]}; "
              f"gap {v.get('gapMs')} ms [{rel(gap_from)}, {rel(gap_to)}] toEnd={v.get('gapToEnd')}; have {v.get('haveBefore')}->{v.get('have')}/{v.get('total')}; "
              f"failed at s after applied {fails}; counted={counted}; resume-R (b) {rel(gap_to) if not v.get('gapToEnd') else None} s")
