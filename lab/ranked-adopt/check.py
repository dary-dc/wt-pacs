#!/usr/bin/env python3
"""RANKED-ADOPT's check beside levers.py's verdict: failures by arm, X's exact frame, and the firm differences read per visit.

    python3 check.py rows.jsonl SERVER_LOG_DIR
"""
import json, pathlib, re, statistics as st, sys

rows = [json.loads(l) for l in open(sys.argv[1])]
logs = pathlib.Path(sys.argv[2])
ARMS = ("P", "AA", "A")
print("== failures (any error) by arm")
for a in ARMS:
    v = [r for r in rows if r["label"] == a]
    bad = [f"{r['form']} {r['cell']} r{r['round']}: {r['error']}" for r in v if r.get("error")]
    print(f"{a:3} {len(bad)} of {len(v)} visits" + "".join(f"\n    {b}" for b in bad))
print("== X: the exact frame on request painted, and its time (ms, median of kept)")
for form in ("CLEAN", "LTE", "LOSS", "DEEP103", "DEEP18"):
    out = []
    for a in ARMS:
        v = [r for r in rows if r["label"] == a and r["form"] == form and r["cell"] == "X"]
        ok = [r for r in v if r.get("exactMs") is not None and not r.get("error")]
        kept = [r["exactMs"] for r in ok if not r.get("void")]
        out.append(f"{a} {len(ok)}/{len(v)} {st.median(kept):.0f}" if kept else f"{a} {len(ok)}/{len(v)} -")
    print(f"{form:8} " + "; ".join(out))
print("== firm differences: each server's banner, and bbr's loss counter on the lossy forms (median per visit)")
strip = lambda s: re.sub(r"\x1b\[[0-9;]*m", "", s)
for name, arm in (("P", "parent-4433"), ("A", "af-4443")):
    text = strip((logs / f"{arm}.log").read_text())
    print(f"{name}: " + ", ".join(sorted(set(re.findall(r"^(stream_mode=\S+|transport=\S+)", text, re.M)))))
for form in ("LTE", "LOSS", "DEEP18"):
    out = []
    for a in ARMS:
        v = [r["server"] for r in rows if r["label"] == a and r["form"] == form and r["server"].get("ended")]
        if v:
            out.append(f"{a} lost {st.median(s['lost_bytes'] for s in v) / 1e6:.2f} MB, events {st.median(s['congestion_events'] for s in v):.0f}")
    print(f"{form:8} " + "; ".join(out))
