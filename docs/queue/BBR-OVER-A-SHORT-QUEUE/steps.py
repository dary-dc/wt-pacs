import json, sys, statistics as st, collections
# the first gesture's wait, split by whether the relay dropped packets while it was under way; packets dropped per packet sent
out = collections.defaultdict(lambda: ([], []))
loss = collections.defaultdict(list)
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l)
        if r.get('void') or r.get('link') not in ('r40', 'r150') or not r.get('steps'): continue
        a, w = r['stepAt'][0], r['steps'][0]
        hit = any(s <= a + w and e >= a for s, e, n, _ in r.get('drops') or [] if n)
        list_arm = r['arm'] not in ('T', 'TS', 'T-cubic')
        out[(r['link'], r['cell'], 'list' if list_arm else 'today')][1 if hit else 0].append(w)
        m = __import__('re').search(r"server->client sent (\d+) lost \d+ overflowed (\d+)", r['relayTally'])
        loss[(r['link'], r['cell'], 'list' if list_arm else 'today')].append(int(m[2]) / int(m[1]))
print("link cell version | first gesture ms, no drop under way: n median | a drop under way: n median | packets dropped per sent, median")
for k in sorted(out):
    no, yes = out[k]
    f = lambda v: f"{len(v)} {st.median(v):.0f}" if v else "0 -"
    print(*k, "|", f(no), "|", f(yes), "|", f"{100*st.median(loss[k]):.1f} %")
