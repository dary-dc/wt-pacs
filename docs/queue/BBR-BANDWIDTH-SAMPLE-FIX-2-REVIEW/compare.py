"""FIX-2's rows.tsv (arms u f s n) beside this review's (n d g e): n reproduced; per receiver, BBR rows' medians and the
estimate against the link; the even receivers' queue against per frame (f). Usage: compare.py FIX2_ROWS REVIEW_ROWS"""
import collections, statistics, sys
def load(path, rename):
    rows = collections.defaultdict(lambda: collections.defaultdict(list))
    for l in open(path):
        f = l.rstrip("\n").split("\t")
        rows[(f[2],) + tuple(x for x in f[3:] if "=" not in x)][rename(f[0])].append(dict(x.split("=", 1) for x in f[3:] if "=" in x))
    return rows
old = load(sys.argv[1], lambda a: a + "0" if a == "n" else a)
new = load(sys.argv[2], lambda a: a)
keys = set(old) | set(new)
same = sum(1 for k in keys if old[k]["n0"] and all(r == old[k]["n0"][0] for r in old[k]["n0"] + new[k]["n"]))
print(f"keys {len(keys)}; keys where all four n runs (FIX-2's two, this review's two) are identical: {same}")
spread = sum(1 for k in new for a in new[k] if any(r != new[k][a][0] for r in new[k][a]))
print(f"this review's runs that differ from their arm's first run: {spread}")
rows = {k: {**{a: v[0] for a, v in old[k].items()}, **{a: v[0] for a, v in new[k].items()}} for k in keys}
ARMS = ["u", "f", "s", "n", "d", "g", "e"]
def tag(link):
    return next((t for t in ("thin10", "radio20", "bunch20", "bunch2", "two") if link.endswith("-" + t)), "even")
data = {k: v for k, v in rows.items() if k[1] != "modes"}
modes = {k: v for k, v in rows.items() if k[1] == "modes"}
rate = {}
for k in sorted(data, key=lambda k: (k[:5], int(k[5][2:]))):
    r = k[7]
    rate[k[:6]] = float(r[:-4]) if r.endswith("Mbit") else rate.get(k[:5] + (f"ph{int(k[5][2:]) - 1}",))
print("\n# BBR rows, medians per receiver | estimate / link in mode rows: median, max")
print("receiver", "arm", "rows", "use", "q_mean_ms", "loss", "cwnd_max_kB", "losing>1%", "est/link med", "est/link max", sep="\t")
for t in ("even", "thin10", "radio20", "bunch2", "bunch20", "two"):
    for a in ARMS:
        b = [v[a] for k, v in data.items() if k[2] == "bbr" and tag(k[1]) == t]
        m = lambda x: statistics.median(float(d[x]) for d in b)
        est = [float(v[a]["bw_Mbit"]) / rate[(k[0],) + k[2:]] for k, v in modes.items() if tag(k[2]) == t and rate.get((k[0],) + k[2:])]
        print(t, a, len(b), f"{m('use'):.3f}", f"{m('q_mean_ms'):.0f}", f"{m('loss'):.4f}", f"{m('cwnd_max_kB'):.0f}",
              sum(float(d["loss"]) > 0.01 for d in b), f"{statistics.median(est):.2f}" if est else "-", f"{max(est):.2f}" if est else "-", sep="\t")
print("\n# even receivers, BBR rows: mean queue minus per frame's (f), ms: median, p90, max")
for a in ["n", "d", "g", "e"]:
    dq = sorted(float(v[a]["q_mean_ms"]) - float(v["f"]["q_mean_ms"]) for k, v in data.items() if k[2] == "bbr" and tag(k[1]) == "even")
    print(a, f"{statistics.median(dq):+.0f}", f"{dq[int(0.9 * len(dq))]:+.0f}", f"{dq[-1]:+.0f}", sep="\t")
lossy = {a: sum(1 for k, v in data.items() if k[2] == "bbr" and float(v[a]["loss"]) > 0.01) for a in ARMS}
print(f"\n# BBR rows losing over 1 %: {lossy} of {sum(1 for k in data if k[2] == 'bbr')}")
cub = sum(1 for k, v in data.items() if k[2] != "bbr" and any(v[a] != v["u"] for a in ARMS))
print(f"# non-BBR rows that differ between any two arms: {cub}")
