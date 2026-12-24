"""The rows of lab/view-memory/run.mjs, by cell: how many lived, memory at each phase, the waits. python3 summary.py ROWS"""
import json, statistics, sys
from collections import defaultdict

rows = [json.loads(l) for l in open(sys.argv[1])]
cells = defaultdict(list)
for r in rows:
    cells[(r["limit"], r["window"])].append(r)
rng = lambda v: f"{min(v)}–{max(v)}" if v else "—"
print("| limit | window | lived | died at | tab at rest | tab peak (cine) | renderer rest | view worker JS | scroll median | back 5 | jump to 0 |")
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for (limit, window), rs in sorted(cells.items()):
    ok = [r for r in rs if not r.get("crash") and not r.get("error")]
    died = sorted({r["samples"][-1]["phase"] if r["samples"] else "open" for r in rs if r.get("crash")})
    rest = lambda r: next((s for s in r["samples"] if s["phase"] == "rest"), None)
    tab = [rest(r)["mib"] - r["load"] for r in rs if rest(r)]
    peak = [r["cinePeak"] - r["load"] for r in ok]
    rend = [rest(r)["by"].get("renderer", 0) for r in rs if rest(r)]
    vw = [v for r in rs if (r.get("uaMemory") or {}).get("by") for k, v in r["uaMemory"]["by"].items() if "view-worker" in k]
    med = [statistics.median(r["scroll"]) for r in ok]
    print(f"| {limit} | {window} | {len(ok)}/{len(rs)} | {', '.join('after ' + d if d != 'open' else 'the open' for d in died) or '—'} | {rng(tab)} | {rng(peak)} | {rng(rend)} | {rng(vw)} | {rng([round(m) for m in med])} | {rng([r['back5'] for r in ok])} | {rng([r['jump'] for r in ok])} |")
