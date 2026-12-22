"""serveKept's samples on a profile from locate.mjs: its own lines, and each function it calls, inclusive. Usage: locate.py PROFILE..."""
import collections, json, sys

IDLE = ("(idle)", "(program)", "(root)")
for path in sys.argv[1:]:
    p = json.load(open(path))
    nodes = {n["id"]: n for n in p["nodes"]}
    busy = sum(n.get("hitCount", 0) for n in nodes.values() if n["callFrame"]["functionName"] not in IDLE)
    incl = lambda n: n.get("hitCount", 0) + sum(incl(nodes[c]) for c in n.get("children", []))
    tops = [n for n in nodes.values() if n["callFrame"]["functionName"] == "serveKept"]
    parent = {c: n["id"] for n in nodes.values() for c in n.get("children", [])}
    def nested(n):
        i = parent.get(n["id"])
        while i is not None:
            if nodes[i]["callFrame"]["functionName"] == "serveKept": return True
            i = parent.get(i)
        return False
    tops = [n for n in tops if not nested(n)]
    total = sum(incl(n) for n in tops)
    lines, callees = collections.Counter(), collections.Counter()
    def walk(n):
        for t in n.get("positionTicks", []): lines[t["line"]] += t["ticks"]
        for c in n.get("children", []):
            cf = nodes[c]["callFrame"]
            if cf["functionName"] == "serveKept": walk(nodes[c]); continue
            callees[f'{cf["functionName"] or "(anonymous)"}:{cf["lineNumber"] + 1} {cf["url"].rsplit("/", 1)[-1]}'] += incl(nodes[c])
    for n in tops: walk(n)
    print(f"{path}: busy {busy}; serveKept inclusive {total} ({100 * total / busy:.1f} %)")
    print("  serveKept's own lines (1-based), self samples:")
    for l, t in sorted(lines.items(), key=lambda x: -x[1]): print(f"    line {l}: {t} ({100 * t / total:.1f} % of serveKept)")
    print("  functions it calls, inclusive (name:defining line):")
    for k, t in callees.most_common(): print(f"    {k}: {t} ({100 * t / total:.1f} %)")
    print("  the tree under serveKept, inclusive (self), samples:")
    def tree(n, depth):
        for c in sorted(n.get("children", []), key=lambda c: -incl(nodes[c])):
            cf = nodes[c]["callFrame"]
            if incl(nodes[c]) < 2: continue
            name = f'{cf["functionName"] or "(anonymous)"}:{cf["lineNumber"] + 1} {cf["url"].rsplit("/", 1)[-1]}'
            print(f'    {"  " * depth}{name}: {incl(nodes[c])} ({nodes[c].get("hitCount", 0)})')
            tree(nodes[c], depth + 1)
    for n in tops: tree(n, 0)
