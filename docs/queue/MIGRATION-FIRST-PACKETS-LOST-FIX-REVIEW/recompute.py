import re, sys, collections
rows = collections.defaultdict(list)
for path in sys.argv[1:]:
    for line in open(path):
        m = re.match(r"(Lost\w+|WritesSlowly)\s+(\w+) \|.*", line)
        if not m: continue
        case, verdict = m.groups()
        r = dict(verdict=verdict, file=path.split('/')[-1])
        g = re.search(r"\| (?:moved|ended) (\d+) ms after the cut", line); r['cut'] = int(g.group(1)) if g else None
        g = re.search(r"at the send tick ([^;]*);", line)
        ev = re.findall(r"(moved|back) ([\d.]+) s", g.group(1)) if g else []
        r['ev'] = [(k, float(v)) for k, v in ev]
        g = re.search(r"migration initiated (\d+), path validation failed (\d+)", line)
        r['log'] = (int(g.group(1)), int(g.group(2))) if g else None
        g = re.search(r"longest wait (\d+) ms", line); r['wait'] = int(g.group(1)) if g else None
        r['timedout'] = 'timed out' in line
        rows[case].append(r)
def rng(xs, f="{:.2f}"):
    return f"{f.format(min(xs))}–{f.format(max(xs))} (n={len(xs)})" if xs else "none"
for case, rs in rows.items():
    print(case, collections.Counter(r['verdict'] for r in rs), "log:", collections.Counter(r['log'] for r in rs))
    print("  cut ms:", rng([r['cut'] for r in rs if r['cut'] is not None], "{}"),
          " early(<200):", sum(1 for r in rs if r['cut'] is not None and r['cut'] < 200 and not r['timedout']),
          " late:", sum(1 for r in rs if r['cut'] is not None and r['cut'] >= 200 and not r['timedout']))
    print("  early range", rng([r['cut'] for r in rs if r['cut'] is not None and r['cut'] < 200 and not r['timedout']],"{}"),
          " late range", rng([r['cut'] for r in rs if r['cut'] is not None and r['cut'] >= 200 and not r['timedout']],"{}"))
    backs = [r['ev'][1][1]-r['ev'][0][1] for r in rs if len(r['ev'])>=2 and r['ev'][1][0]=='back']
    agains = [r['ev'][2][1]-r['ev'][1][1] for r in rs if len(r['ev'])>=3]
    print("  back after move:", rng(backs), " again after back:", rng(agains))
    print("  tick saw return:", sum(1 for r in rs if any(k=='back' for k,_ in r['ev'])), "of", len(rs))
    print("  longest wait ms:", rng([r['wait'] for r in rs if r['wait'] is not None], "{}"))
