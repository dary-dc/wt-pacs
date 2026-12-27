import json, sys, glob, collections
def walk(o, p=''):
    if isinstance(o, dict):
        for k, v in o.items(): yield from walk(v, p + '.' + k)
    else: yield p, o
for f in sorted(glob.glob(sys.argv[1] + '/*/shell-react-native-*/trial/rows.jsonl')):
    print('##', f.split('/art/')[1])
    agg = collections.Counter(); sizes = collections.Counter(); rb = collections.defaultdict(set)
    lines=[]
    for l in open(f):
        if l.startswith('{') or not lines: lines.append(l.rstrip('\n'))
        else: lines[-1]+=l.rstrip('\n'); agg[('JOINED-LINE',)]+=1
    for l in lines:
        l = l.replace("\"udp_owner_stopped\": [][]", "\"udp_owner_stopped\": []")
        d = json.loads(l); arm, v = d['arm'], d['visit']; r = d['result']
        agg[(arm, v)] += 1
        # every page result found anywhere in the row
        for p, x in walk(r):
            if p.endswith('.exact') and isinstance(x, int):
                base = p[:-6]
                vals = dict((q[len(base)+1:], y) for q, y in walk(r) if q.startswith(base + '.') and q.count('.') == base.count('.') + 1)
                ok = vals.get('exact') == vals.get('n') == vals.get('received') and vals.get('inexact', 0) == 0 and vals.get('unchecked', 0) == 0 and not vals.get('errors')
                agg[(arm, v, 'exact-ok' if ok else 'EXACT-BAD %s' % ({k: vals.get(k) for k in ('n','received','exact','inexact','unchecked')}))] += 1
        def rbs(o):
            if isinstance(o, dict):
                if 'readbacks' in o:
                    for b in o['readbacks']: yield b
                for y in o.values(): yield from rbs(y)
            elif isinstance(o, list):
                for y in o: yield from rbs(y)
        for b in rbs(r):
            sizes[(arm, b['size'])] += 1; rb[(b['i'], b['size'])].add(b['sha256'])
            if b['worst'] != 0: agg[(arm, v, 'READBACK-WORST %s' % b['worst'])] += 1
        # status strings
        for p, x in walk(r):
            if p.endswith('status') and isinstance(x, str) and 'not exact' in x and 'not exact 0' not in x: agg[(arm, v, 'STATUS-NOT-EXACT')] += 1
        # udp owner
        def owners(o, path=''):
            if isinstance(o, dict):
                for k, y in o.items():
                    if k.startswith('udp_owner'): yield path + '.' + k, y
                    else: yield from owners(y, path + '.' + k)
        for p, u in owners(r):
            if isinstance(u, dict):  # android
                inapp = [e for e in u['udp'] if e['in_app_process']]
                uidm = [e for e in u['udp'] if e['uid'] == u['app_uid']]
                agg[(arm, v, p.split('.')[-1], 'android in_app=%d uid_match=%d pid=%s' % (len(inapp), len(uidm), bool(u['app_pid'])))] += 1
            else:
                agg[(arm, v, p.split('.')[-1], 'ios n=%d cmds=%s' % (len(u), sorted({e['command'] for e in u})))] += 1
    for k, n in sorted(agg.items(), key=str): print(' ', n, k)
    print('  sizes', dict(sizes))
    print('  readback frames with >1 hash at same size:', {k: len(s) for k, s in rb.items() if len(s) > 1})
