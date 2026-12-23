import json, sys, statistics as st
rows = [json.loads(l) for l in open(sys.argv[1])]
opens = [r for r in rows if r.get("kind") == "open" and r.get("cell") == "S" and r.get("ok")]
print(len(opens), "counted opens; builds:", {r.get("report", {}).get("schema") for r in opens})
for arm in ("nearby", "on-demand"):
    print("==", arm)
    for r in [o for o in opens if o["arm"] == arm]:
        ph = r["phases"][0]; rep = r["report"]
        t = {s["what"]: ph["startMs"] + s["s"] * 1000 for s in r["switches"]}
        steps = rep["steps"][ph["from"]:ph["to"]]
        before = [w for at, _, w in steps if at < t["disable"] and w is not None]
        during = [(at, f, w) for at, f, w in steps if at >= t["disable"]]
        painted = [w for _, _, w in during if w is not None]
        bad = [(round((at - t["disable"]) / 1000, 1), f, w) for at, f, w in during if w is None or w > 100]
        atoff = max([f for at, f, w in steps if at < t["disable"]], default=None)
        print(f"pair {r['pair']} fillMs {r.get('fillMs')} fillFrames {rep['series'].get('fillFrames')} frame-at-off {atoff} "
              f"before max {max(before) if before else None} during max {max(painted)} n_during {len(during)} "
              f"over100 {sum(w>100 for w in painted)} unp {sum(w is None for _,_,w in during)} bad {bad[:6]} sw {[s['s'] for s in r['switches']]}")
near = [o for o in opens if o["arm"] == "nearby"]
mbit = lambda o, ms: o["fillView"]["bytes"] * 8 / ms / 1000
rest_s = lambda o: (o["report"]["view"]["bytes"] - o["fillView"]["bytes"]) * 8 / mbit(o, o["fillMs"]) / 1e6
print("nearby fill Mbit/s by pair, driver's fillMs:", [round(mbit(o, o["fillMs"]), 1) for o in near],
      "report's fillMs:", [round(mbit(o, o["report"]["fillMs"]), 1) for o in near],
      "rest at the driver's rate s:", [round(rest_s(o), 1) for o in near])
