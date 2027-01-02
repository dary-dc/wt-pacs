import json, sys, statistics as st, collections
# drop episodes in time from the first frame's ask, by link, arm and cell: packets dropped in [0,2) s, [2,5) s, [5,inf) s
out = collections.defaultdict(list)
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l)
        if r.get('void') or r.get('link') not in ('r40', 'r150') or not r.get('landed'): continue
        t0 = min(x['ask'] for x in r['landed'])
        b = [0, 0, 0]; first = None
        for s, e, n, by in r.get('drops') or []:
            t = (s - t0) / 1000
            if first is None and n: first = t
            b[0 if t < 2 else 1 if t < 5 else 2] += n
        out[(r['link'], r['cell'], r['arm'])].append((b, first, r['path'].get('cwnd') if r.get('path') else None))
print("link cell arm n | visits with a drop | median packets dropped 0-2s 2-5s 5s+ | median first drop s (min-max)")
for k in sorted(out):
    v = out[k]; n = len(v)
    wd = sum(1 for b, _, _ in v if sum(b))
    med = [st.median(b[i] for b, _, _ in v) for i in range(3)]
    fs = [f for _, f, _ in v if f is not None]
    fm = f"{st.median(fs):.2f} ({min(fs):.2f}-{max(fs):.2f})" if fs else "-"
    print(*k, n, "|", wd, "|", *[int(m) for m in med], "|", fm)
