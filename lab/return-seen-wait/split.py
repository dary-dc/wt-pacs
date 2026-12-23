"""The return's wait split at frame 0's dispatch and frame 3's decode end, per stamped visit; return-seen-wait.md §3."""
import json
import statistics
import sys

GROUP = 8


def split(row):
    at, wait = row["lastStepAt"], row["steps"][-1]
    log = row["stamps"]
    after = [s for s in log if s.get("dispatched", 0) >= at - 1]
    first = {s["i"]: s for s in after if s["i"] < 4}
    if 0 not in first or 3 not in first:
        return None
    f0, f3 = first[0], first[3]
    # Decoders busy at the step: frames dispatched before it and taken after it.
    busy = sorted({(s["decoder"], s["i"]) for s in log if s.get("dispatched", 0) < at <= s["taken"]})
    later = sorted(s["i"] for s in log if s["i"] >= GROUP and s.get("dispatched", 0) >= at - 1 and s["dispatched"] < f0["dispatched"])
    return {
        "label": row["label"], "round": row["round"], "wait": wait,
        "before": round(f0["dispatched"] - at), "decode": round(f3["decodeEnd"] - f0["dispatched"]),
        "paint": round(at + wait - f3["decodeEnd"]),
        "dec0_3": [round(first[i]["decodeEnd"] - first[i]["decodeStart"]) for i in range(4) if i in first],
        "read0": round(f0.get("cacheRead", 0) - f0["ask"]) if f0.get("cacheRead") else None,
        "wire0_3": [i for i in range(4) if i in first and first[i].get("lastByte")],
        "decoder0": f0["decoder"], "busy": busy, "dispatched_between": later,
    }


rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
out = [s for r in rows if r.get("stamps") and r["cell"] == "RETURN" and not r.get("void") for s in [split(r)] if s]
for s in out:
    print(json.dumps(s))
for label in sorted({s["label"] for s in out}):
    xs = [s for s in out if s["label"] == label]
    med = lambda k: statistics.median(s[k] for s in xs)
    print(f"{label}: n {len(xs)} wait {med('wait')} before {med('before')} decode {med('decode')} paint {med('paint')}")
for label in sorted({r["label"] for r in rows if r["cell"] == "RETURN"}):
    w = [r["steps"][-1] for r in rows if r["label"] == label and r["cell"] == "RETURN" and r.get("steps") and not r.get("void")]
    print(f"{label} return wait: median {statistics.median(w)} of {len(w)}")
