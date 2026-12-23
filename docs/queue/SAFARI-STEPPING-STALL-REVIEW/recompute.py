"""PR 726's counted rows re-read without held_summary.py: per arm, the probe's silence, the loss, the asks; per probed round, the loss against the release.
Usage: python3 -I recompute.py <checkout>/lab/redial-after-drop/rows/held-counted"""
import json, re, sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

root = Path(sys.argv[1])
agg = defaultdict(lambda: defaultdict(list))
for img in ["macos-26", "macos-15"]:
    log = [re.sub(r"\x1b\[[0-9;]*m", "", l) for l in (root / img / "server.log").read_text(errors="replace").splitlines()]
    asks = [datetime.fromisoformat(l.split()[0].replace("Z", "+00:00")).timestamp() * 1000 for l in log if "ask written" in l]
    for line in (root / img / "held.jsonl").read_text().splitlines():
        r = json.loads(line); arm = r["arm"]; p = r["page"]; A = agg[arm]
        t0 = r.get("firstStepAt") or r["cutAt"]
        loss = next((x["at"] for x in p["log"] if x["at"] >= t0 and "context was lost" in json.dumps(x)), None)
        A["loss"].append(None if loss is None else (loss - t0) / 1000)
        w = [t for t in asks if t0 <= t <= r["closedAt"]][1:]
        if w: A["asks after the first"] += [(min(w) - t0) / 1000, (max(w) - t0) / 1000]
        probe = [t for t in p.get("probe", []) if t >= t0]
        if probe:
            edges = [t0, *probe, r["closedAt"]]
            gap, before, after = max((b - a, a, b) for a, b in zip(edges, edges[1:]))
            A["silence"].append(gap / 1000)
            if w: A["asks minus the first answer after"] += [(min(w) - after) / 1000, (max(w) - after) / 1000]
            print(f"{img} {arm} order {r['order']}: last answer {(before - t0) / 1000:.2f}, loss {(loss - t0) / 1000 if loss else float('nan'):.2f}, "
                  f"first answer after {(after - t0) / 1000:.2f}, lag after the loss {(after - loss) / 1000 if loss else float('nan'):.2f}")
for arm, A in agg.items():
    print(arm, {k: f"{min(v):.2f}-{max(v):.2f} ({len(v)})" for k, u in A.items() if (v := [x for x in u if x is not None])})
