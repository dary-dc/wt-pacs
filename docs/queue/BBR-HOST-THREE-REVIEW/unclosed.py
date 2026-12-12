#!/usr/bin/env python3
"""Sessions over 1 MB per profile and arm: blown among those with a closing row, and the bounds once the sessions without
one (killed at the slot's end, before the idle close) are counted; such a session's one kept row is partial.
  unclosed.py   (run from docs/queue/BBR-HOST-THREE)"""
import glob, json
for p in ("clean", "loss", "burst", "deep", "policer"):
    print(p)
    for arm in ("B", "R", "C", "AR"):
        cn = cb = un = ub = 0; ul = []
        for f in glob.glob(f"{p}-host/files/slot-*-{arm}/server.jsonl"):
            S = {}
            for l in open(f):
                r = json.loads(l); S.setdefault(r["session_id"], []).append(r)
            for v in S.values():
                if max(x["sent_bytes"] for x in v) <= 1e6: continue
                lost = max(x["lost_bytes"] for x in v)
                if any(x["closed"] for x in v): cn += 1; cb += lost > 1e6
                else: un += 1; ub += lost > 1e6; ul.append(round(lost / 1e6, 2))
        print(f"  {arm}: closed blown {cb}/{cn}; without a closing row {un} (blown already {ub}, lost so far {sorted(ul)} MB); "
              f"all: blown {cb + ub} to {cb + un} of {cn + un}")
