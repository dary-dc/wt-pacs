# Sum the CDP precise-coverage dumps; print, per repository file the page served, each function never run and its line.
import json, glob, sys, os, urllib.parse
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
acc = {}
for f in glob.glob(sys.argv[1] + "/*.json"):
    for url, ranges in json.load(open(f)).items():
        p = urllib.parse.urlparse(url).path
        if not p.startswith("/client/") and not p.startswith("/lab/"): continue
        a = acc.setdefault(p, {})
        for k, c in ranges.items(): a[k] = a.get(k, 0) + c
for p in sorted(acc):
    src = os.path.join(ROOT, p.lstrip("/"))
    if not os.path.exists(src): continue
    text = open(src, encoding="utf-8").read()
    byname = {}
    for k, c in acc[p].items():
        s, e, name = k.split(":", 2); byname.setdefault(name, []).append((int(s), int(e), c))
    dead = []
    for name, rs in byname.items():
        if not name: continue
        rs.sort(key=lambda r: (r[0], -r[1]))
        outer = [r for r in rs if not any(o[0] <= r[0] and r[1] <= o[1] and o != r for o in rs)]
        for s, e, c in outer:
            if c == 0: dead.append((text.count("\n", 0, s) + 1, name))
    print(f"{p}: {len(dead)} functions never run" + ("" if not dead else ": " + ", ".join(f"{n}@{l}" for l, n in sorted(dead))))
