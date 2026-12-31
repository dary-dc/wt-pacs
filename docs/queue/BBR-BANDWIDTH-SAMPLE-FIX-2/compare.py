"""rows.tsv (ab.sh) side by side: runs within an arm; the estimate against the link per arm (u published, f per frame, s step 1, n step 2); BBR rows u -> f -> s -> n, n judged against f."""
import collections, statistics, sys
rows = collections.defaultdict(lambda: collections.defaultdict(list))
for l in open(sys.argv[1]):
    f = l.rstrip("\n").split("\t")
    arm, test, rest = f[0], f[2], f[3:]
    rows[(test,) + tuple(x for x in rest if "=" not in x)][arm].append(dict(x.split("=", 1) for x in rest if "=" in x))
ARMS = "ufsn"
spread = sum(1 for v in rows.values() for a in ARMS if any(r != v[a][0] for r in v[a]))
print(f"keys {len(rows)}; runs that differ from their arm's first run: {spread}")
data = {k: v for k, v in rows.items() if k[1] != "modes"}
modes = {k: v for k, v in rows.items() if k[1] == "modes"}
rate = {}  # (test, link, cc, w, session, phase) -> Mbit/s; a quiet phase keeps the previous phase's rate
for k in sorted(data, key=lambda k: (k[:5], int(k[5][2:]))):
    r = k[7]
    rate[k[:6]] = float(r[:-4]) if r.endswith("Mbit") else rate.get(k[:5] + (f"ph{int(k[5][2:]) - 1}",))
def tag(link):
    return next((t for t in ("thin10", "radio20", "bunch20", "bunch2", "two") if link.endswith("-" + t)), "even")
print(f"\n# changed rows, f -> n, by receiver: {dict(collections.Counter(tag(k[1]) for k, v in data.items() if v['f'][0] != v['n'][0]))}")
print(f"# changed rows, f -> n, by cc: {dict(collections.Counter(k[2] for k, v in data.items() if v['f'][0] != v['n'][0]))}")
print("\n# estimate / link rate in BBR mode rows, by receiver: median, max, rows over 1.1")
by = collections.defaultdict(lambda: collections.defaultdict(list))
for k, v in modes.items():
    r = rate.get((k[0],) + k[2:])
    if r:
        for a in ARMS:
            by[tag(k[2])][a].append(float(v[a][0]["bw_Mbit"]) / r)
for t, d in sorted(by.items()):
    print(t, *(f"{a}: {statistics.median(x):.2f} {max(x):.2f} {sum(y > 1.1 for y in x)}/{len(x)}" for a, x in d.items()), sep="\t")
print("\n# mode rows u -> f -> s -> n: test link w session phase rate_Mbit | bw_Mbit ack_height_max_kB cwnd_end_kB mode_end")
for k, v in modes.items():
    print("\t".join((k[0],) + k[2:3] + k[4:]), rate.get((k[0],) + k[2:]),
          *(f"{m}={'->'.join(v[a][0][m] for a in ARMS)}" for m in ("bw_Mbit", "ack_height_max_kB", "cwnd_end_kB", "mode_end")), sep="\t")
print("\n# BBR rows u -> f -> s -> n: test link w session phase span rate | use q_mean_ms q_p90_ms loss cwnd_max_kB")
worse = []
for k, v in data.items():
    if k[2] != "bbr":
        continue
    u, f, n = v["u"][0], v["f"][0], v["n"][0]
    print("\t".join(k[:2] + k[3:]), *(f"{m}={'->'.join(v[a][0][m] for a in ARMS)}" for m in ("use", "q_mean_ms", "q_p90_ms", "loss", "cwnd_max_kB")), sep="\t")
    w = [m for m, bad in (("use", float(n["use"]) < float(f["use"]) - 0.02), ("q_mean_ms", float(n["q_mean_ms"]) > 1.1 * float(f["q_mean_ms"]) + 5),
                          ("loss", float(n["loss"]) > float(f["loss"]) + 0.005)) if bad]
    if w:
        worse.append(("\t".join(k[:2] + k[3:]), w, {m: f"{f[m]}->{n[m]}" for m in ("use", "q_mean_ms", "loss")}))
lossy = {a: sum(1 for k, v in data.items() if k[2] == "bbr" and float(v[a][0]["loss"]) > 0.01) for a in ARMS}
print(f"\n# BBR rows losing over 1 %: {lossy} of {sum(1 for k in data if k[2] == 'bbr')}")
print(f"# BBR rows worse in n than in f (use -0.02, queue +10 % +5 ms, loss +0.5 pt): {len(worse)}")
for w in worse:
    print(*w, sep="\t")
