import json, sys, copy
sys.path.insert(0, sys.argv[1]); import under_verdict as u
from pathlib import Path
out = Path(sys.argv[2]); rows = [json.loads(l) for l in (out/"rows.jsonl").read_text().splitlines() if l.strip()]
row = next(r for r in rows if r["visit"] == "under")
def run(name, edit):
    r = copy.deepcopy(row); edit(r); c = u.checks(r, out)
    fl = [f"{m}.{k}" for m, x in c.items() for k, v in x.items() if v is False or (isinstance(v, dict) and v.get("ok") is False)]
    print(name, "passed" if all(u.passed(x) for x in c.values()) else "FAILED", fl)
def step(r, mark, name): return next(s for s in r[mark]["page"]["steps"] if s["name"] == name)
run("unchanged", lambda r: None)
def empty(r):
    s = step(r, "before", "scroll"); s.update(messages=0, last=0, painted=0, differing=0)
run("empty scroll", empty)
def scroll23(r):
    s = step(r, "before", "scroll"); s.update(messages=23, last=23, painted=23)
run("scroll 23", scroll23)
run("jump to 5", lambda r: step(r, "before", "jump").update(last=5))
run("return jump to 37", lambda r: step(r, "return", "jump").update(last=37))
run("return jump to 2", lambda r: step(r, "return", "jump").update(last=2))
run("show while away", lambda r: r["return"]["native"]["counts"].update(away=1))
run("two repaints", lambda r: r["return"]["native"]["counts"].update(repaints=2))
