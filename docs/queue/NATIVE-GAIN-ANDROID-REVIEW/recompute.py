"""The review's own reading of claude/native-gain-android's counted rows (run 51806019245), written apart from native_gain.py.
  python3 -I recompute.py <checkout>/docs/app/evidence/native-gain-android/counted-51806019245"""
import json
import statistics as st
import sys

d = sys.argv[1]
rows = [json.loads(l) for l in open(d + "/tries.jsonl") if '"try"' in l]
loss, lae, jump, after_cut = {}, {}, {}, {"page none": [], "page cellular": [], "rust del_route": [], "rust change": []}
for r in rows:
    if r["arm"] == "page":
        res = r["result"]
        arr = sorted([res["issuedAt"]] + [f["at"] for f in res["frames"]])
        cuts = [s["at"] for s in r["switches"]]
        asks = {f["i"]: f.get("askedAt") for f in res["frames"]}
        arrive = {f["i"]: f["at"] for f in res["frames"]}
        ev = [e for e in res["events"] if e.get("kind") == "change" and e["at"] >= cuts[0]]
        after_cut["page none"].append(ev[0]["at"] - cuts[0])
        after_cut["page cellular"].append(next(e["at"] for e in ev if (e.get("link") or {}).get("type") not in (None, "none")) - cuts[0])
    else:
        L = [x.split("\t") for x in open(d + "/rows/" + r["rows"]).read().splitlines()[1:]]
        ms = lambda x: int(x[0]) / 1000
        arr = sorted([min(ms(x) for x in L if x[1] in ("ask", "fill"))] + [ms(x) for x in L if x[1] == "last_byte"])
        cuts = [ms(x) for x in L if x[1] == "switch"]
        asks = {int(x[2]): ms(x) for x in L if x[1] == "ask"}
        arrive = {int(x[2]): ms(x) for x in L if x[1] == "last_byte"}
        first = lambda p: next(ms(x) for x in L if ms(x) >= cuts[0] and p(x)) - cuts[0]
        after_cut["rust del_route"].append(first(lambda x: x[1] == "netlink" and x[4] == "del_route"))
        after_cut["rust change"].append(first(lambda x: x[1] == "change"))
    cut, back = cuts[0], (cuts[1] if len(cuts) > 1 else float("inf"))
    pre = [a for a in arr[1:] if a < cut]
    usual = max(b - a for a, b in zip(pre, pre[1:]))
    key = (r["round"], r["cycle"], r["arm"])
    loss[key] = round(max(b - a for a, b in zip(arr, arr[1:]) if a < back and b > cut) - usual)
    if r["cycle"] == "read":
        lae[key] = round(cut - max(t for t in asks.values() if t is not None and t <= cut))
        jump[key] = round(arrive[40] - asks[40])
for cycle in ("read", "fill"):
    print(cycle, "page loss", [loss[(k, cycle, "page")] for k in range(8)])
    for arm in ("native", "reconnect", "migrate"):
        diffs = [loss[(k, cycle, arm)] - loss[(k, cycle, "page")] for k in range(8)]
        print(f"  {arm} less page", diffs, "shorter by 100+:", sum(x <= -100 for x in diffs))
        if cycle == "read":
            offset = [lae[(k, "read", "page")] - lae[(k, "read", arm)] for k in range(8)]
            both = [loss[(k, "read", arm)] + jump[(k, "read", arm)] - loss[(k, "read", "page")] - jump[(k, "read", "page")] for k in range(8)]
            print(f"    the cut later after the last ask in the page's try by (ms)", offset)
            print(f"    loss+jump less page", both, "shorter by 100+:", sum(x <= -100 for x in both))
            print(f"    the same, the cut's place equalised", [b + o for b, o in zip(both, offset)],
                  "shorter by 100+:", sum(b + o <= -100 for b, o in zip(both, offset)))
for k, v in after_cut.items():
    print(f"{k} after the arm's own cut stamp: n {len(v)}, {min(v):.0f}-{max(v):.0f} ms, median {st.median(v):.0f}")
