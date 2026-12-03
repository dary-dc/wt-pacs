"""frame-slots-why.mjs's rows by arm: medians over rounds of the renderer's PSS and its allocators at the fill's end, at the cine's peak and
after the forced collection, and the cine's growth over the fill's end. docs/client/evidence/frame-slots.md §7

    python3 lab/viewer/frame-slots-why-summary.py lab/viewer/rows/frame-slots-why.jsonl
"""
import json
import sys
from statistics import median

AB = "partition_alloc/partitions/array_buffer"
KINDS = [("PSS", lambda s: s["renderer"] or 0), ("footprint", lambda s: s["allocators"].get("renderer", {}).get("footprint", 0)), ("array_buffer", lambda s: s["allocators"].get("renderer", {}).get(AB, 0)),
         ("malloc", lambda s: s["allocators"].get("renderer", {}).get("malloc", 0)),
         ("media", lambda s: s["allocators"].get("renderer", {}).get("media", 0)),
         ("v8", lambda s: s["allocators"].get("renderer", {}).get("v8", 0) + s["allocators"].get("renderer", {}).get("v8/workers", 0)),
         ("gpu PSS", lambda s: s["gpu"] or 0)]

rows = [json.loads(line) for line in open(sys.argv[1])]
arms = list(dict.fromkeys(r["arm"] for r in rows))
print("MiB, median [range] over rounds; growth = the cine's peak minus the fill's end, per round")
for arm in arms:
    rs = [r for r in rows if r["arm"] == arm and not r["error"]]
    errors = sum(1 for r in rows if r["arm"] == arm and r["error"])
    fills = [r["fillMs"] for r in rs]
    decodes = [r["samples"][-1]["decoded"] - r["samples"][0]["decoded"] for r in rs]
    print(f"\n{arm}: {len(rs)} loads, {errors} errors, fill {median(fills):.0f} ms [{min(fills)}-{max(fills)}], decodes in the cine {median(decodes):.0f}, routes {sorted({x for r in rs for x in r['routes']})}")
    for name, f in KINDS:
        filled = [f(r["samples"][0]) for r in rs]
        peak = [max(f(s) for s in r["samples"] if s["phase"] == "cine") for r in rs]
        grow = [p - a for p, a in zip(peak, filled)]
        gc = [f(r["samples"][-1]) for r in rs]
        print(f"  {name:13} filled {median(filled):6.0f}  cine peak {median(peak):6.0f}  growth {median(grow):5.0f} [{min(grow)}-{max(grow)}]  after gc {median(gc):6.0f}")
