"""FIX-2's rows.tsv: in the even receivers' mode rows ending in ProbeBw under both per frame (f) and the draft's sample
(n), the window's change against the ack height's and gain x BDP's. Usage: trace.py FIX2_ROWS"""
import collections, statistics, sys
m = collections.defaultdict(dict)
for l in open(sys.argv[1]):
    f = l.rstrip("\n").split("\t")
    if f[3] != "modes":
        continue
    k = (f[2],) + tuple(x for x in f[4:] if "=" not in x)
    if any(k[1].endswith(t) for t in ("thin10", "radio20", "bunch2", "bunch20", "two")):
        continue
    m[k][f[0]] = dict(x.split("=", 1) for x in f[4:] if "=" in x)
d = [tuple(float(v["n"][x]) - float(v["f"][x]) for x in ("cwnd_end_kB", "ack_height_end_kB", "gain_bdp_kB"))
     for v in m.values() if all(v[a]["mode_end"].startswith("ProbeBw") for a in "fn")]
dc, ah, dg = map(list, zip(*d))
print(len(dc), "even mode rows ending in ProbeBw in both f and n")
print("cwnd_end n-f median %.0f kB; ack_height_end n-f median %.0f kB; gain_bdp n-f median %.0f kB" % tuple(statistics.median(x) for x in (dc, ah, dg)))
print("rows where the window's change is the ack height's plus gain x BDP's, within 2 kB: %d of %d" % (sum(abs(c - a - g) <= 2 for c, a, g in zip(dc, ah, dg)), len(dc)))
