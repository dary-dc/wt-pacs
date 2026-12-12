#!/usr/bin/env python3
"""BBR-HOST-THREE re-derived blind from the rows, switch log and path rows, not from read.py: python3 rederive.py DIR PROFILE"""
import json, re, sys, statistics as st, random, glob, os
D = sys.argv[1]; P = sys.argv[2]   # dir, profile prefix
MARGIN = 1000
sw = [json.loads(l) for l in open(f"{D}/{P}-host/files/switch.jsonl") if l.strip()]
sw = [s for s in sw if "arm" in s]
checks = []
cur = None
for line in open(f"{D}/{P}-rows.txt"):
    line = line.strip()
    m = re.match(r"round=(\d+) arm=\S+ stamp t0=(\d+) t1=(\d+) rcvbuf_errors=\d+ \d+ exit=(\S+)", line)
    if m:
        cur = dict(round=int(m[1]), t0=int(m[2]), t1=int(m[3]), exit=m[4], jump=None, tcp=None); checks.append(cur); continue
    m = re.match(r"round=(\d+) arm=\S+ (.*)", line)
    if m and cur and int(m[1]) == cur["round"]:
        rest = m[2]
        if rest.startswith("jump "): cur["jump"] = json.loads(rest[5:])
        t = re.match(r"tcp cell=(\w+) goodput_mbps=(\S+) from=(\d+) to=(\d+)", rest)
        if t: cur["tcp"] = (t[1], None if t[2] == "none" else float(t[2]), int(t[3]), int(t[4]))
for c in checks:
    for s in sw:
        if s["start"] + MARGIN <= c["t0"] and c["t1"] <= s["end"] - MARGIN:
            c["arm"], c["block"], c["slot"] = s["arm"], s["block"], s["slot"]
    c["cell"] = c["tcp"][0] if c["tcp"] else (c["jump"] or {}).get("cell")
placed = [c for c in checks if "arm" in c]
ok = [c for c in placed if c["exit"] == "0"]
arms = ["B", "R", "AR", "C"]
print(f"{P}: checks {len(checks)} placed {len(placed)} exit0 {len(ok)}; by arm", {a: sum(c['arm'] == a for c in placed) for a in arms})
def val(c):
    if c["cell"] in ("J1", "J3"): return c["jump"].get("jumpMs") if c["jump"] else None
    if c["cell"] in ("F", "FT"): return c["jump"].get("fillMs") if c["jump"] else None
def boot(x, b, seed=7, n=5000):
    r = random.Random(seed); d = sorted(st.median(r.choices(x, k=len(x))) / st.median(r.choices(b, k=len(b))) for _ in range(n))
    return d[int(.025 * n)], d[int(.975 * n) - 1]
for cell in ("J1", "J3", "F", "FT"):
    by = {a: [(c["block"], val(c)) for c in ok if c["arm"] == a and c["cell"] == cell and isinstance(val(c), (int, float))] for a in arms}
    def noisy(rows):
        bl = {}
        for b, v in rows: bl.setdefault(b, []).append(v)
        m = [st.median(v) for v in bl.values()]
        return len(m) > 1 and min(m) > 0 and max(m) / min(m) > 1.5
    line = f" {cell}: " + " ".join(f"{a} n{len(by[a])} med {st.median([v for _, v in by[a]]) if by[a] else '-'}{'*' if by[a] and noisy(by[a]) else ''}" for a in arms)
    print(line)
    base = [v for _, v in by["B"]]
    for a in arms[1:]:
        x = [v for _, v in by[a]]
        if len(x) < 2 or len(base) < 2: print(f"   {a}/B too few"); continue
        p = st.median(x) / st.median(base); lo, hi = boot(x, base)
        nz = noisy(by[a]) or noisy(by["B"])
        v = "noisy" if nz else ("worse" if p > 1 else "better") if ((lo > 1 or hi < 1) and abs(p - 1) > .1) else "nd"
        print(f"   {a}/B {p:.2f} [{lo:.2f},{hi:.2f}] {v}")
# fairness
T = [c["tcp"][1] for c in ok if c["cell"] == "T" and c["tcp"][1] is not None]
Tall = [c["tcp"][1] for c in checks if c["cell"] == "T" and c["exit"] == "0" and c["tcp"][1] is not None]
print(f" T placed n{len(T)} med {st.median(T) if T else '-'}; T all (placed or not) n{len(Tall)} med {st.median(Tall) if Tall else '-'}")
for a in arms:
    ft = [c for c in ok if c["arm"] == a and c["cell"] == "FT" and c["tcp"][1] is not None]
    if ft and T:
        g = [c["tcp"][1] for c in ft]
        win = [(c["tcp"][3] - c["tcp"][2]) / 1000 for c in ft]
        fill = [c["jump"]["fillMs"] / 1000 for c in ft if c["jump"]]
        print(f"   beside {a}: n{len(g)} med {st.median(g):.2f} = {st.median(g)/st.median(T):.2f} of alone; window s med {st.median(win):.1f}, fill s med {st.median(fill) if fill else '-'}")
# wire: each session's last row (closed or not); a session belongs to the placed check whose [t0-1s,t1+1s] holds its start
sess = []
for f in glob.glob(f"{D}/{P}-host/files/slot-*/server.jsonl"):
    arm = f.split("/")[-2].split("-", 2)[2]
    last = {}
    for l in open(f):
        if not l.strip(): continue
        r = json.loads(l); k = r["session_id"]
        if k not in last or r["unix_ms"] >= last[k]["unix_ms"]: last[k] = r
    for r in last.values():
        sess.append(dict(arm=arm, at=r["unix_ms"] - r["t_ms"], sent=r["sent_bytes"], lost=r["lost_bytes"], closed=r["closed"]))
vis = {}
unmatched = {}
for s in sess:
    c = next((c for c in ok if c["arm"] == s["arm"] and c["t0"] - 1000 <= s["at"] <= c["t1"] + 1000), None)
    if c is None or c["cell"] == "T": unmatched[s["arm"]] = unmatched.get(s["arm"], 0) + 1; continue
    v = vis.setdefault(c["round"], dict(arm=s["arm"], cell=c["cell"], sent=0, lost=0, open=0, n=0))
    v["sent"] += s["sent"]; v["lost"] += s["lost"]; v["open"] += (not s["closed"]); v["n"] += 1
print(" wire (all sessions, last row): arm: visits, blown>1MB, lost med MB, sent med MB, visits with an unclosed session, visits whose sent<0.1MB")
for a in arms:
    vv = [v for v in vis.values() if v["arm"] == a]
    if not vv: continue
    print(f"   {a}: n{len(vv)} blown {sum(v['lost'] > 1e6 for v in vv)} lost {st.median(v['lost'] for v in vv)/1e6:.3f} sent {st.median(v['sent'] for v in vv)/1e6:.2f} open {sum(v['open'] > 0 for v in vv)} tiny {sum(v['sent'] < 1e5 for v in vv)}; by cell " +
          ", ".join(f"{cl}:{sum(v['cell']==cl for v in vv)}/{sum(v['cell']==cl and v['lost']>1e6 for v in vv)}" for cl in ("J1","J3","F","FT")) + f"; unmatched sessions {unmatched.get(a,0)}")
