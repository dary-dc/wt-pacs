"""CLIENT 12 recomputed from lab/next-run/rows/count-1223-hunk.jsonl at 9c7399ff8: twice, link bytes over 9 669 305 B, refill FIX - REL by round.
    python3 c12.py <release-v0 tree>"""
import json, statistics as st, sys, random
rows = [json.loads(l) for l in open(sys.argv[1] + "/lab/next-run/rows/count-1223-hunk.jsonl") if l.strip()]
NEED = 9669305
for lab in ("REL", "FIX"):
    a = [r for r in rows if r["label"] == lab]
    print(lab, "visits", len(a), "void", sum(r["void"] for r in a), "twice", sum(r["server"]["twice"] > 0 for r in a),
          "twiceBytes", sum(r["server"]["twiceBytes"] for r in a), "link/need median %.4f" % st.median(r["linkBytes"] / NEED for r in a),
          "refill median", st.median(r["refillMs"] for r in a), "xMs median %.0f" % st.median(r["xMs"] for r in a))
b = {r["round"]: r for r in rows if r["label"] == "REL"}
d = [r["refillMs"] - b[r["round"]]["refillMs"] for r in rows if r["label"] == "FIX"]
rng = random.Random(1223); m = sorted(st.median(rng.choices(d, k=len(d))) for _ in range(10000))
print("refill FIX-REL n", len(d), "median", st.median(d), "95%%", m[250], m[9749])
