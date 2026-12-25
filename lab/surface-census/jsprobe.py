# Count at a source line: the innermost covered range holding the line's first non-blank character, summed over dumps.
import json, glob, os, sys, urllib.parse
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
acc = {}
for f in glob.glob(sys.argv[1] + "/*.json"):
    for url, ranges in json.load(open(f)).items():
        a = acc.setdefault(urllib.parse.urlparse(url).path, {})
        for k, c in ranges.items(): a[k] = a.get(k, 0) + c
for spec in sys.argv[2:]:
    path, line = spec.rsplit(":", 1); line = int(line)
    text = open(f"{ROOT}/{path}", encoding="utf-8").read()
    lines = text.split("\n"); off = sum(len(l) + 1 for l in lines[:line - 1]); off += len(lines[line - 1]) - len(lines[line - 1].lstrip())
    a = acc.get("/" + path)
    if a is None: print(f"{spec}: file never loaded"); continue
    best = None
    for k, c in a.items():
        s, e, _ = k.split(":", 2); s, e = int(s), int(e)
        if s <= off < e and (best is None or e - s < best[1] - best[0]): best = (s, e, c)
    print(f"{spec}: {best[2] if best else 'no range'}  | {lines[line-1].strip()[:90]}")
