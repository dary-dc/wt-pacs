"""rows.tsv (ab.sh) side by side: runs within an arm, then published (u) against patched (p), per row and per mode row."""
import collections, sys
rows = collections.defaultdict(lambda: collections.defaultdict(list))
for l in open(sys.argv[1]):
    f = l.rstrip("\n").split("\t")
    arm, test, rest = f[0], f[2], f[3:]
    split = 7 if rest[0] == "modes" else 7
    key = (test,) + tuple(x for x in rest if "=" not in x)
    rows[key][arm].append(dict(x.split("=", 1) for x in rest if "=" in x))
spread = sum(1 for v in rows.values() for a in "up" if any(r != v[a][0] for r in v[a]))
print(f"keys {len(rows)}; runs that differ from their arm's first run: {spread}")
data = {k: v for k, v in rows.items() if k[1] != "modes"}
modes = {k: v for k, v in rows.items() if k[1] == "modes"}
for name, part in (("rows", data), ("mode rows", modes)):
    same = sum(1 for v in part.values() if v["u"][0] == v["p"][0])
    byc = collections.Counter(k[2] if name == "rows" else "bbr" for k, v in part.items() if v["u"][0] != v["p"][0])
    print(f"{name}: {len(part)}, same {same}, differ {len(part) - same} {dict(byc)}")
print("\n# mode rows, published -> patched: link cc w session phase | mode_end bw_Mbit ack_height_max_kB cwnd_end_kB")
for k, v in modes.items():
    u, p = v["u"][0], v["p"][0]
    print("\t".join(k[2:]), *(f"{m}={u[m]}->{p[m]}" for m in ("mode_end", "bw_Mbit", "ack_height_max_kB", "cwnd_end_kB")), sep="\t")
print("\n# BBR rows, published -> patched: test link cc w session phase span rate | use q_mean_ms q_p90_ms loss cwnd_max_kB")
worse = []
for k, v in data.items():
    if k[2] != "bbr":
        continue
    u, p = v["u"][0], v["p"][0]
    print("\t".join(k), *(f"{m}={u[m]}->{p[m]}" for m in ("use", "q_mean_ms", "q_p90_ms", "loss", "cwnd_max_kB")), sep="\t")
    w = [m for m, bad in (("use", float(p["use"]) < float(u["use"]) - 0.02), ("q_mean_ms", float(p["q_mean_ms"]) > 1.1 * float(u["q_mean_ms"]) + 5),
                          ("loss", float(p["loss"]) > float(u["loss"]) + 0.005)) if bad]
    if w:
        worse.append((k, w, u, p))
print(f"\n# worse (use down > 0.02, mean queue up > 10 % + 5 ms, or loss up > 0.5 points): {len(worse)} rows")
for k, w, u, p in worse:
    print("\t".join(k), ",".join(w), *(f"{m}={u[m]}->{p[m]}" for m in ("use", "q_mean_ms", "loss")), sep="\t")
