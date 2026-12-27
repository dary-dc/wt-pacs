"""Processor by sample for the counted visits: idle.py VISITS_DIR rows.jsonl. Ticks as costs.py counts them (before.jsonl's pids out, less the first sample's)."""
import json, sys, statistics as st
X = sys.argv[1]; rows = [json.loads(l) for l in open(sys.argv[2])]
ARMS = [("relay", "(a)"), ("own", "(b)"), ("chrome", "(c)"), ("compose", "(d)")]
def kind(name):
    if "sandboxed_process" in name: return "renderer"
    if "privileged_process" in name or "webview_service" in name or "zygote" in name: return "helpers"
    return "app"
def series(r, a):
    before = set()
    for l in open(f"{X}/{r}-{a}/before.jsonl"):
        s = json.loads(l)
        for p in s.get("procs", [s] if "pid" in s else []): before.add(p["pid"])
    samples = [json.loads(l) for l in open(f"{X}/{r}-{a}/samples.jsonl")]
    samples = [{**s, "procs": [p for p in s["procs"] if p["pid"] not in before]} for s in samples]
    first = {p["pid"]: p.get("ticks", 0) for p in samples[0]["procs"]}
    last, out = {}, []
    for s in samples:
        for p in s["procs"]:
            last[p["pid"]] = (p["name"], p["ticks"])
        by = {}
        for pid, (n, t) in last.items():
            by[kind(n)] = by.get(kind(n), 0) + t - first.get(pid, 0)
        out.append((s["t"], by))
    return out
rowby = {(r["round"], r["arm"]): r for r in rows if r["counted"]}
V = {k: series(*k) for k in rowby}
ok = all(sum(V[k][-1][1].values()) == rowby[k]["cpu_ticks"] for k in V)
print("last sample's sum == rows.jsonl cpu_ticks in all", len(V), "visits:", ok)
def at(k, i): return V[k][i]
med = lambda xs: f"{st.median(xs):.2f} ({min(xs):.2f}–{max(xs):.2f})"
for i, label in ((2, "second sample after the launch"), (-1, "last sample")):
    print(f"\n## {label}")
    for a, n in ARMS:
        ks = [(r, a) for r in range(1, 8)]
        ts = [at(k, i)[0] - V[k][0][0] for k in ks]
        t1 = [at(k, i)[0] - rowby[k]["t1"] for k in ks]
        tot = [sum(at(k, i)[1].values()) / 100 for k in ks]
        parts = {p: [at(k, i)[1].get(p, 0) / 100 for k in ks] for p in ("app", "renderer", "helpers")}
        print(n, a, "since launch s", med(ts), "| since fill end s", med(t1), "| total", med(tot), "|", " ".join(f"{p} {med(v)}" for p, v in parts.items()))
    for x, y in (("relay", "chrome"), ("relay", "compose"), ("relay", "own")):
        rs = [sum(at((r, x), i)[1].values()) / sum(at((r, y), i)[1].values()) for r in range(1, 8)]
        print(f"{x}/{y} by round", " ".join(f"{v:.2f}" for v in rs), "median", f"{st.median(rs):.2f}")
print("\n## samples per visit, fill end vs sample times (relay r1)")
k = (1, "relay"); print([round(t - V[k][0][0], 1) for t, _ in V[k]], "t0", round(rowby[k]["t0"] - V[k][0][0], 1), "t1", round(rowby[k]["t1"] - V[k][0][0], 1))
print("\n## added between the second and the last sample, median (range) by visit")
for a, n in ARMS:
    ks = [(r, a) for r in range(1, 8)]
    d = lambda p: [(V[k][-1][1].get(p, 0) - V[k][2][1].get(p, 0)) / 100 for k in ks]
    tot = [(sum(V[k][-1][1].values()) - sum(V[k][2][1].values())) / 100 for k in ks]
    print(n, a, "total", med(tot), "|", " ".join(f"{p} {med(d(p))}" for p in ("app", "renderer", "helpers")))
