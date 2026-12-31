"""rows.tsv (ab.sh): BBR rows' medians per receiver and arm (u published, f per frame, s step 1, n step 2)."""
import collections, statistics, sys
v = collections.defaultdict(list)
for l in open(sys.argv[1]):
    f = l.rstrip("\n").split("\t")
    if f[3] == "modes" or f[4] != "bbr":
        continue
    link = f[3]
    tag = next((t for t in ("thin10", "radio20", "bunch20", "bunch2", "two") if link.endswith("-" + t)), "even")
    d = dict(x.split("=", 1) for x in f[3:] if "=" in x)
    v[(tag, f[0], f[1])].append(d)
print("receiver\tarm\trows\tuse\tq_mean_ms\tloss\tcwnd_max_kB\trows losing >1%")
for tag in ("even", "thin10", "radio20", "bunch2", "bunch20", "two"):
    for arm in "ufsn":
        runs = sorted(r for (t, a, r) in v if t == tag and a == arm)
        rows = v[(tag, arm, runs[0])]
        med = lambda m: statistics.median(float(d[m]) for d in rows)
        print(tag, arm, len(rows), f"{med('use'):.3f}", f"{med('q_mean_ms'):.0f}", f"{med('loss'):.4f}", f"{med('cwnd_max_kB'):.0f}",
              sum(float(d["loss"]) > 0.01 for d in rows), sep="\t")
