# The review's recomputation of claude/stop-keep-reach §8 from its rows: python3 recompute.py lab/jump-stop-viewer/rows/rows.jsonl
import json, statistics as st, sys
from math import comb
R = [json.loads(l) for l in open(sys.argv[1])]
def wait(a, c="JUMP"): return [sum(r["steps"]) for r in R if r["cell"] == c and r["label"] == a and not r["void"]]
med = {a: st.median(wait(a)) for a in ["N", "N2", "S", "W", "WS", "WC"]}
slow = {a: sum(x >= 900 for x in wait(a)) for a in med}
for a in med: print(a, len(wait(a)), med[a], slow[a], st.median(wait(a, "SCROLL")))
gm, gc = max(30, abs(med["N2"] - med["N"])), max(2, abs(slow["N2"] - slow["N"]))
worse = lambda a, ref: med[a] - med[ref] > gm or slow[a] - slow[ref] > gc
print("noise", gm, gc, "S worse", worse("S", "N"), "WC worse", worse("WC", "W"), "WS worse", worse("WS", "W"))
def fisher(a, n1, b, n2):
    K, N = a + b, n1 + n2
    return sum(comb(K, x) * comb(N - K, n1 - x) for x in range(a, min(K, n1) + 1)) / comb(N, n1)
print("S>N", fisher(11, 16, 7, 16), "W>WC", fisher(11, 16, 5, 16), "stop 22/48 > none 24/48", fisher(22, 48, 24, 48))
