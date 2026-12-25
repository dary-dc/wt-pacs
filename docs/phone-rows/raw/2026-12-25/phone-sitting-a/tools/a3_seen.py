"""Each finished visit of a cost run in one line: a3_seen.py COST_DIR"""
import json, pathlib, sys
for f in sorted(pathlib.Path(sys.argv[1]).glob("[0-9]*-*/visit.json"), key=lambda p: p.stat().st_mtime):
    try: v = json.loads(f.read_text())
    except ValueError: print(f.parent.name, "UNREADABLE"); continue
    r = v["result"] or {}; p = r.get("page", r) or {}
    print(f.parent.name, f"{v['visit_s']}s", {k: p[k] for k in ("n", "exact", "inexact", "unchecked", "error", "timeout") if k in p} or f"keys {list(r)[:12]}")
