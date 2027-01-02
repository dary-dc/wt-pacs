"""Frames landed between each step's input and its frame shown, per visit: python3 -I landed.py ROWS.jsonl"""
import json, sys
rows = sorted((json.loads(l) for l in open(sys.argv[1])), key=lambda r: r["round"])
for link, cell, i in [("c55", "FLICK", 0), ("c55", "JUMPS", 1), ("c55", "JUMPS", 2), ("c725", "FLICK", 0), ("f140", "JUMPS", 1), ("r40", "JUMPS", 0)]:
    for arm in ["T", "L6", "L2"]:
        out = []
        for r in rows:
            if r["link"] != link or r["cell"] != cell or r["arm"] != arm or r["void"]:
                continue
            t0 = r["stepAt"][i]; t1 = t0 + r["steps"][i]
            out.append((round(r["steps"][i]), sum(t0 - 5 <= x["lastByte"] <= t1 + 5 for x in r["landed"])))
        print(link, cell, f"step{i}", arm, "(wait ms, frames landed in it):", out)
