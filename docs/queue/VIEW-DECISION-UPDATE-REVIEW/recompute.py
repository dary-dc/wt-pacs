#!/usr/bin/env python3
"""Re-read VIEW-DECISION-UPDATE's new numbers from the sitting rows: python3 -I recompute.py [ledger revision]."""
import json, subprocess, sys, statistics as st
rev = sys.argv[1] if len(sys.argv) > 1 else "origin/claude/work-ledger"
RAW = "docs/phone-rows/raw/2026-12-08"
def show(p):
    return subprocess.run(["git", "show", f"{rev}:{RAW}/{p}"], capture_output=True, text=True, check=True).stdout
def jsonl(p):
    return [json.loads(l) for l in show(p).splitlines() if l.strip()]
for clip, sitting in (("crc1", 2), ("crc2", 3), ("crc3", 3)):
    d = f"sitting-{sitting}/cell-5-copies-uscine_{clip}/copies"
    j = json.loads(show(f"{d}/copies.json"))
    for pair, v in j["paired"].items():
        t = v["total"]
        print(clip, pair, "total", t["msPerFrame"]["median"], "spread", t["aaSpread"], "renderer", v["renderer"]["msPerFrame"]["median"])
    for arm, a in j["draws"].items():
        print(clip, arm, f"exact {a['exact']}/{a['judged']} late {a['late']} pss growth {a['pssPeakMiB']['median']}")
    rows = jsonl(f"{d}/rows.jsonl")
    for arm in ("copy", "frame", "software"):  # ms a frame: cpuS of every process at the cine pass's end over 2 880 frames
        v = [sum(r["cpuS"].values()) * 1000 / 2880 for r in rows
             if r["kind"] == "mark" and r.get("pass") == "cine" and r.get("at") == "end" and r["draw"] == arm]
        print(clip, arm, "total", round(st.median(v), 3), "of", len(v), "runs")
peaks = {}
for r in jsonl("sitting-2/cell-M/run/rows.jsonl"):
    if r["kind"] == "mark" and r.get("at") == "end":
        peaks.setdefault(r["arm"], []).append(r["peakPssKb"] / 1024)
print("cell M whole-Chrome peak MiB", {a: round(st.median(v), 1) for a, v in peaks.items()})
def rounds(p):
    return [x for r in jsonl(p) if r.get("kind") == "round" for x in r["rows"]]
g1, g8 = rounds("cell-2-hwdbt/rows-2026-12-08.jsonl"), rounds("sitting-2/cell-2-g8/rows-2026-12-08.jsonl")
def med(R, kind, name, arm, rnd, key, keep=lambda x: True):
    return st.median([x[key] for x in R if x["kind"] == kind and x["name"] == name and x["arm"] == arm and x["round"] == rnd and keep(x)])
H, S = "prefer-hardware", "prefer-software"
for size in ("full", "crop"):
    print(size, "G 1 fill3 hw/sw", [round(med(g1, "fill3", size, H, r, "fps") / med(g1, "fill3", size, S, r, "fps"), 2) for r in range(8)])
    print(size, "G 1 hw fill1/sw fill3", [round(med(g1, "fill1", size, H, r, "fps") / med(g1, "fill3", size, S, r, "fps"), 2) for r in range(8)])
    print(size, "G 8 fill3 hw/sw", [round(med(g8, "fill3", size + " G 8", H, r, "fps") / med(g8, "fill3", size + " G 8", S, r, "fps"), 2) for r in range(8)])
    for arm in (H, S):
        for label, keep in (("after the first slice", lambda x: not x["first"]), ("every slice", lambda x: True)):
            q = [med(g8, "latency", size + " G 8", arm, r, "output", keep) / med(g1, "latency", size, arm, r, "output", keep) for r in range(8)]
            print(size, arm, "G 8 over G 1,", label, round(min(q), 2), "to", round(max(q), 2))
