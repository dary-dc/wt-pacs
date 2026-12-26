"""Independent recompute of NATIVE-GAIN-ANDROID-FIX's read rerun from its raw rows (not native_gain.py)."""
import json, os, sys, statistics as st
d = sys.argv[1]
tries = [json.loads(l) for l in open(os.path.join(d, "tries.jsonl"))][1:]
def cuts(name):
    return [list(map(int, l.split())) for l in open(os.path.join(d, "rows", name)) if l.strip()]
out = {}
for r in tries:
    c = cuts(r["cuts"])
    assert len(c) == 2 and all(x[4] == 0 for x in c), r["try"]
    if r["arm"] == "page":
        res = r["result"]
        off = st.mean(p["wall"] - p["at"] for p in res["clock"])  # page clock = wall - off
        cut, back = (x[1] / 1e6 - off for x in c)
        fr = {f["i"]: (f["at"], f["askedAt"]) for f in res["frames"]}
        seen = [e["at"] for e in res["events"] if e.get("kind") == "change" and (e.get("link") or {}).get("type") != "none"]
        dials = sum(e.get("kind") == "dial" for e in res["events"])
    else:
        lines = [l.rstrip("\n").split("\t") for l in open(os.path.join(d, "rows", r["rows"]))][1:]
        mono0 = int(lines[0][4].split("=")[1]); assert lines[0][1] == "clock"
        cut, back = ((x[0] - mono0) / 1e6 for x in c)
        ask, fr = {}, {}
        for t, ev, f, _, note in lines:
            if ev == "ask": ask.setdefault(int(f), int(t) / 1000)
            if ev == "last_byte": fr[int(f)] = (int(t) / 1000, None)
        fr = {i: (a, ask.get(i)) for i, (a, _) in fr.items()}
        seen = [int(l[0]) / 1000 for l in lines if l[1] == "change"]
        dials = sum(l[1] == "dial" for l in lines)
    arr = sorted(a for a, _ in fr.values())
    pre = [a for a in arr if a < cut]
    usual = max(b - a for a, b in zip(pre, pre[1:]))
    last, first = max(pre), min(a for a in arr if a > cut)
    span = first - last  # the gap across the cut
    win = max(b - a for a, b in zip(arr, arr[1:]) if a < back and b > cut)
    ask7 = fr[7][1]
    out[(r["round"], r["arm"])] = dict(loss=win - usual, span=span - usual, after_ask=cut - ask7,
        cut_ms=(c[0][2] - c[0][0]) / 1e6, seen=min([s - cut for s in seen if cut <= s < back], default=None),
        jump=fr[40][0] - fr[40][1] if fr[40][1] else None, dials=dials, back_after=back - cut)
arms = ("native", "reconnect", "migrate")
print("placement page after_ask", sorted(round(v["after_ask"], 1) for k, v in out.items() if k[1] == "page"))
print("placement rust after_ask", sorted(round(v["after_ask"], 1) for k, v in out.items() if k[1] != "page"))
print("cmd wifi ms", min(v["cut_ms"] for v in out.values()), max(v["cut_ms"] for v in out.values()))
print("back - cut", {round(v["back_after"]) for v in out.values()})
for m in ("loss", "span"):
    print(m, "page", [round(out[(r, "page")][m]) for r in range(8)])
    for a in arms:
        diffs = [round(out[(r, a)][m] - out[(r, "page")][m]) for r in range(8)]
        print(m, a, [round(out[(r, a)][m]) for r in range(8)], "diffs", diffs, "median", st.median(diffs),
              ">=100 shorter", sum(x <= -100 for x in diffs), "within", sum(abs(x) < 100 for x in diffs))
for a in ("page",) + arms:
    s = [out[(r, a)]["seen"] for r in range(8)]
    print("seen", a, s and [round(x) for x in s], "median", st.median(s))
print("page dials", [out[(r, "page")]["dials"] for r in range(8)])
