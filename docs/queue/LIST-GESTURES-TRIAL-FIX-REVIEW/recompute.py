"""Both TURN measures and TURN-CLOCK's from the raw rows, without gestures.py: python3 recompute.py <lab/want-message/rows>."""
import json, statistics as s, sys
from collections import defaultdict
for name, cell in [("gestures-normal.jsonl", "TURN"), ("gestures-turn-clock.jsonl", "TURN-CLOCK")]:
    by = defaultdict(list)
    for line in open(f"{sys.argv[1]}/{name}"):
        r = json.loads(line)
        if r["cell"] == cell:
            by[(r["link"], r["arm"])].append(r)
    for (link, arm), rs in sorted(by.items()):
        stops = [s.median(r["steps"][i] for r in rs) for i in range(len(rs[0]["steps"]))]
        to_stop = s.median(r["stepAt"][-1] + r["steps"][-1] - r["gesturesAt"] for r in rs)
        input_at = sorted(r["stepAt"][-1] - r["gesturesAt"] for r in rs)
        print(cell, link, arm, len(rs), "ends", [g[-1] for g in rs[0]["gestures"]], "stop waits", stops,
              "first input to stop", to_stop, "last input at", input_at)
