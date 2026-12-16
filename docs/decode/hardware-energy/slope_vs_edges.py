# Each block's counter power against the model's 1 000 mW: the least-squares slope against the block's first and last reads.
# python3 cmp.py DIR...   (DIRs from: energy.py synthetic DIR --arms A --rounds 6 --power-mw prefer-hardware=1000,prefer-software=1000 --load-sd 0 --update-s U)
import json, statistics, sys
for d in sys.argv[1:]:
    S = [json.loads(l) for l in open(d + "/samples.jsonl")]; B = [json.loads(l) for l in open(d + "/blocks.jsonl")]
    slope, edges = [], []
    for b in B:
        ins = [s for s in S if b["start"] <= s["t"] < b["end"]]
        v = statistics.fmean(s["voltage"] for s in ins) / 1e6
        sl = statistics.linear_regression([s["t"] for s in ins], [s["counterUah"] for s in ins]).slope
        slope.append(-sl * 3600 / 1e6 * v * 1000 - 1000)
        edges.append((ins[0]["counterUah"] - ins[-1]["counterUah"]) / 1e6 * 3600 / (ins[-1]["t"] - ins[0]["t"]) * v * 1000 - 1000)
    f = lambda e: f"sd {statistics.pstdev(e):.1f} largest {max(map(abs, e)):.1f} mW"
    print(f"{d}: {len(B)} blocks; slope {f(slope)}; edges {f(edges)}")
