"""Each open PR against gather 13 (G) and the release's tip (R): ancestry, and the share of its own added lines found in G's file."""
import json, subprocess, sys
src, dst = sys.argv[1], sys.argv[2]
G, R = 'f85ee63190c5a49b986c436b0cb9272b2e53764b', 'origin/claude/release-v0'
def g(*a):
    r = subprocess.run(['git', *a], capture_output=True, text=True, errors='replace')
    return r.stdout if r.returncode == 0 else None
def anc(a, b):
    return subprocess.run(['git', 'merge-base', '--is-ancestor', a, b]).returncode == 0
skip = ('docs/queue/', 'docs/lines/')
out = []
for x in sorted(json.load(open(src)), key=lambda x: x['n']):
    h = f"refs/pr/{x['n']}"
    mb = (g('merge-base', h, f"origin/{x['base']}") or g('merge-base', h, R) or '').strip()
    rec = dict(x, ancG=anc(h, G), ancR=anc(h, R), mb=mb, found=0, added=0, files=[])
    if not rec['ancG'] and mb:
        for line in (g('diff', '--name-status', '--no-renames', mb, h) or '').splitlines():
            st, *p = line.split('\t'); p = p[-1]
            if p.startswith(skip): continue
            gb, hb = (g('rev-parse', f'{G}:{p}') or '').strip(), (g('rev-parse', f'{h}:{p}') or '').strip()
            if st == 'D':
                f, a = (0 if gb else 1), 1
            elif gb == hb and hb:
                f = a = 1
            else:
                d = g('diff', '-U0', mb, h, '--', p) or ''
                add = [l[1:].strip() for l in d.splitlines() if l.startswith('+') and not l.startswith('+++') and l[1:].strip()]
                gt = set(t.strip() for t in (g('show', f'{G}:{p}') or '').splitlines())
                f, a = sum(l in gt for l in add), len(add)
            rec['files'].append([p, st, f, a]); rec['found'] += f; rec['added'] += a
    out.append(rec)
json.dump(out, open(dst, 'w'), indent=0)
