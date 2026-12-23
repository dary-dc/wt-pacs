# replay.py TREE IGNOREFILE STAGE_FIRST_LINE STAGE_LAST_LINE OUT: copy each COPY (no --from) source of the Containerfile's lines, filtered by IGNOREFILE.
import sys, re, os, shutil, subprocess
tree, ign, a, b, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
def rx(p):
    p = p.strip('/'); r = ''; i = 0
    while i < len(p):
        if p.startswith('**', i): r += '.*'; i += 2; i += 1 if p[i:i+1] == '/' else 0; continue
        c = p[i]; r += '[^/]*' if c == '*' else '[^/]' if c == '?' else re.escape(c); i += 1
    return re.compile('^' + r + '$')
pats = []
for l in open(os.path.join(tree, ign)):
    l = l.strip()
    if not l or l.startswith('#'): continue
    neg = l.startswith('!'); pats.append((neg, rx(l[1:] if neg else l)))
def excluded(path):
    parts = path.split('/'); ex = False
    for neg, r in pats:
        if any(r.match('/'.join(parts[:k])) for k in range(1, len(parts)+1)): ex = not neg
    return ex
files = subprocess.run(['git','-C',tree,'ls-files'],capture_output=True,text=True).stdout.split()
lines = open(os.path.join(tree,'deploy/Containerfile')).read().split('\n')[a-1:b]
for l in lines:
    if not l.startswith('COPY ') or '--from' in l: continue
    srcs = l.split()[1:-1]
    for s in srcs:
        hit = [f for f in files if (f == s or f.startswith(s.rstrip('/') + '/')) and not excluded(f)]
        if not hit: print('COPY source empty after ignore:', s)
        for f in hit:
            d = os.path.join(out, f); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(os.path.join(tree, f), d)
