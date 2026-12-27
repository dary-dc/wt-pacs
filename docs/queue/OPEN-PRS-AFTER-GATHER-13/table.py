"""table.md from cmp.json, the three earlier tables' verdicts (old.json) and verdicts.py."""
import json, sys, collections
sys.path.insert(0, sys.argv[1]); from verdicts import V, G13, APP, PAGES, CARRIED_NEXT
d = sys.argv[2]
cmp = {r['n']: r for r in json.load(open(f'{d}/cmp.json'))}
old = {int(k): v for k, v in json.load(open(f'{d}/old.json')).items()}
rows, close_now, close_999, keep, app = [], [], [], [], []
for n, r in sorted(cmp.items()):
    share = 'R' if r['ancR'] else 'G' if r['ancG'] else f"{r['found']}/{r['added']}"
    if n in V:
        cls, why, nxt = V[n]; src = 'new'
    elif r['ancR']:
        cls, why, nxt, src = 'in the release', 'head an ancestor of release-v0' + (f" (was: {old[n]['verdict'][:60]})" if n in old else ''), 'close', 'changed'
    elif r['ancG']:
        cls, why, nxt, src = G13, 'head an ancestor of f85ee6319', 'closes once 999 is merged', 'changed'
    else:
        o = old[n]; cls, why, nxt, src = 'carried', o['verdict'], o['next'], 'carried'
        if n in CARRIED_NEXT: cls, why, nxt = CARRIED_NEXT[n]
    if n in PAGES: nxt = f'STUDY-PAGES-GATHER takes {PAGES[n]}; ' + nxt
    if cls == G13: close_999.append(n)
    elif nxt.lower().startswith(('close', 'owner: close', 'none; close')) and 'or merge' not in nxt and not nxt.startswith('none; close when'): close_now.append(n)
    elif cls == APP: app.append(n)
    else: keep.append((n, nxt))
    rows.append(f"| {n} | {r['base'].replace('claude/', '')} | {share} | {r['title'][:70].replace('|', '/')} | {cls}: {why.replace('|', '/')} | {nxt.replace('|', '/')} |")
out = open(f'{d}/rows.md', 'w')
out.write('\n'.join(rows) + '\n')
json.dump({'close_now': close_now, 'close_999': close_999, 'keep': keep, 'app': app}, open(f'{d}/lists.json', 'w'), indent=0)
print(len(rows), len(close_now), len(close_999), len(keep), len(app))
