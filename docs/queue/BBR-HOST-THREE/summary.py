#!/usr/bin/env python3
"""BBR-HOST-THREE: every session of each job that sent over 1 MB (a visit's fill), by arm: lost share, blown, widest window."""
import statistics
import sys

sys.path.insert(0, sys.argv[1])
import read  # noqa: E402

for profile in ("clean", "loss", "burst", "deep", "policer"):
    by = {}
    for arm, s in read.sessions(f"{profile}-host/files"):
        if s["sent"] > 1e6:
            by.setdefault(arm, []).append(s)
    print(f"{profile}:")
    for arm in ("B", "R", "C", "AR"):
        v = by.get(arm, [])
        if not v:
            print(f"  {arm}: none")
            continue
        share = [x["lost"] / x["sent"] for x in v]
        print(f"  {arm}: n={len(v)} lost MB median {statistics.median(x['lost'] for x in v) / 1e6:.2f} "
              f"(max {max(x['lost'] for x in v) / 1e6:.2f}), lost/sent median {statistics.median(share):.3f} "
              f"({min(share):.3f}-{max(share):.3f}), blown {sum(x['lost'] > read.BLOWN for x in v)}/{len(v)}, "
              f"widest MB median {statistics.median(x['widest'] for x in v) / 1e6:.2f} (max {max(x['widest'] for x in v) / 1e6:.2f})")
