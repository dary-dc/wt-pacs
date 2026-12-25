"""CLIENT 14 recomputed from lab/one-downloader-check/rows at 9c7399ff8: void per arm, raw medians, bytes on LOSS with and without void.
    python3 c14.py <release-v0 tree>"""
import json, statistics as st, sys, collections
R = sys.argv[1] + "/lab/one-downloader-check/rows/"
def rows(f): return [json.loads(l) for l in open(R + f) if l.strip()]
fin, step = rows("final-1225.jsonl"), rows("step-1225.jsonl")
for name, rs in (("final", fin), ("step", step)):
    c = collections.Counter((r["form"], r["label"], r.get("void"), bool(r.get("error"))) for r in rs)
    print(name, "visits", len(rs), "by (form, arm, void, error):", dict(sorted(c.items())))
def paired(rs, key, cells, form, keep):
    g = [r for r in rs if keep(r) and r["form"] == form and r["cell"] in cells and r.get(key) is not None]
    b = {(r["cell"], r["round"]): r[key] for r in g if r["label"] == "REL"}
    d = [r[key] - b[(r["cell"], r["round"])] for r in g if r["label"] == "OD" and (r["cell"], r["round"]) in b]
    return len(d), (st.median(d) if d else None)
clean = lambda r: not r.get("void") and not r.get("error")
anyrow = lambda r: not r.get("error")
for form in ("LTE", "LOSS"):
    for key, cells in (("firstShown", ("X", "XJ")), ("stepMs", ("X", "S")), ("xMs", ("X",)), ("jumpMs", ("XJ",))):
        print(form, key, "clean n,med", paired(fin, key, cells, form, clean), "void kept n,med", paired(fin, key, cells, form, anyrow))
    for lab in ("REL", "OD"):
        v = sorted(r["sentPerNeeded"] for r in fin if r["form"] == form and r["cell"] == "X" and r["label"] == lab and r.get("fillDone"))
        print(form, lab, "sentPerNeeded every X visit with fill done:", len(v), v)
