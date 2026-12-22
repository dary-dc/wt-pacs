"""Parent against fix from the interleaved rows: per visit, each figure's median and range a arm."""
import json, statistics, sys
sys.path.insert(0, "/tmp/cw/parent/lab/waste-client")
from table import visit
KEYS = ["R1 frames on the wire", "R6 copies of coded bytes: session take", "R6 copies: downloader dispatch",
        "R6 copies: cache store (file)", "R7 hash passes (xxh3 into WASM)", "R9 downloader busy samples, cache store inclusive",
        "R12 MiB held (all)", "R13 OPFS writes / reads"]
rows = {arm: [json.loads(l) for l in open(f"/tmp/cw/rows/{arm}.jsonl")] for arm in ("parent", "fix")}
fmt = lambda a: f"{statistics.median(a)} ({min(a)}–{max(a)})"
for label in ("cold", "reopen"):
    print(f"\n### {label}\n\n| figure | parent, median (range) | fix, median (range) |\n| --- | --- | --- |")
    v = {arm: [visit(r) for r in rs if r["label"] == label] for arm, rs in rows.items()}
    print(f"| rounds, all shown and filled | {len(v['parent'])}, {all(r['shown'] and r['filled'] for r in rows['parent'] if r['label']==label)} | {len(v['fix'])}, {all(r['shown'] and r['filled'] for r in rows['fix'] if r['label']==label)} |")
    for k in KEYS:
        cells = []
        for arm in ("parent", "fix"):
            a = [x[k][0] for x in v[arm]]
            cells.append(fmt(a))
        print(f"| {k} (counted) | {cells[0]} | {cells[1]} |")
    print(f"| downloader busy samples | {fmt([x['R9 downloader busy samples, cache store inclusive'][1] for x in v['parent']])} | {fmt([x['R9 downloader busy samples, cache store inclusive'][1] for x in v['fix']])} |")
