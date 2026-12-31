"""rows.tsv's BBR rows, published (u) against patched (p), by kind of phase: medians and maxima."""
import collections, statistics as st, sys
r = collections.defaultdict(dict)
for l in open(sys.argv[1]):
    f = l.rstrip("\n").split("\t")
    if f[1] not in ("1", "2") or f[3] == "modes" or f[4] != "bbr":
        continue
    r[tuple(f[2:10])][f[0]] = dict(x.split("=") for x in f[10:])
kinds = (("busy, one session", lambda k: k[7] != "quiet" and k[0] != "two_sessions"),
         ("quiet phase", lambda k: k[7] == "quiet"), ("two sessions, each", lambda k: k[0] == "two_sessions"))
for label, keep in kinds:
    ks = [k for k in r if keep(k)]
    for m in ("use", "q_mean_ms", "loss", "cwnd_max_kB"):
        u, p = ([float(r[k][a][m]) for k in ks] for a in "up")
        print(f"{label}\t{len(ks)} rows\t{m}\tmedian {st.median(u):.4g} -> {st.median(p):.4g}\tmax {max(u):.4g} -> {max(p):.4g}")
for a in "up":
    print(f"{a}: BBR rows with loss over 1 %: {sum(1 for k in r if float(r[k][a]['loss']) > 0.01)} of {len(r)}")
