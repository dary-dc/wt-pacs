import sys, collections
sys.path.insert(0, sys.argv[1]); from rate_log_steps import seconds
t = collections.Counter(); f = collections.Counter()
for p in sys.argv[2:]:
    rows = seconds(p)[0]; k = [float(r["DL_bitrate"]) for r in rows]
    for s in range(2, len(rows) - 1):
        a, b = rows[s-1], rows[s]
        m = "mode" + a["NetworkMode"] + ">" + b["NetworkMode"] if a["NetworkMode"] != b["NetworkMode"] else ("cell" if a["CellID"] != b["CellID"] else "none")
        x, y = (k[s-2]+k[s-1])/2, (k[s]+k[s+1])/2
        if x > 0 and y > 0:
            t[m] += 1; f[m] += x >= 2*y
for m in ("none", "mode5G>LTE", "modeLTE>5G", "cell"): print(m, f[m], t[m], f"{f[m]/t[m]:.3%}")
