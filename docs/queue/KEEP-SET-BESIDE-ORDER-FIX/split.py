"""Per arm, reopen and cold: medians (range) of serveKept's inclusive share of the downloader's busy samples, its own part
(serveKept less the fromCache calls under it) and the reads' part. Usage: split.py ROWS_DIR (its profiles/<arm>-<round>/)."""
import gzip, json, pathlib, statistics, sys

IDLE = ("(idle)", "(program)", "(root)")


def split(path):
    p = json.load(gzip.open(path) if path.suffix == ".gz" else open(path))
    nodes = {n["id"]: n for n in p["nodes"]}
    parent = {c: n["id"] for n in nodes.values() for c in n.get("children", [])}
    name = lambda i: nodes[i]["callFrame"]["functionName"]
    busy = kept = reads = 0
    for n in nodes.values():
        hits = n.get("hitCount", 0)
        if not hits or name(n["id"]) in IDLE: continue
        busy += hits
        stack = []
        i = n["id"]
        while i is not None: stack.append(name(i)); i = parent.get(i)
        if "serveKept" in stack:
            kept += hits
            if "fromCache" in stack[:stack.index("serveKept")]: reads += hits
    return busy, kept, reads


rows = {}
for f in sorted(pathlib.Path(sys.argv[1], "profiles").glob("*/*.cpuprofile*")):
    arm = f.parent.name.rsplit("-", 1)[0]
    busy, kept, reads = split(f)
    rows.setdefault((f.name.split(".")[0], arm), []).append((100 * kept / busy, 100 * (kept - reads) / busy, 100 * reads / busy))
fmt = lambda xs: f"{statistics.median(xs):.1f} ({min(xs):.1f}-{max(xs):.1f})"
for (visit, arm), r in sorted(rows.items(), key=lambda x: (x[0][0] != "reopen", x[0][1] != "parent")):
    print(f"{visit} {arm} n={len(r)}: serveKept {fmt([x[0] for x in r])} %; own part {fmt([x[1] for x in r])} %; reads {fmt([x[2] for x in r])} %")
