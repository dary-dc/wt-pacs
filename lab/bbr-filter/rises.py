#!/usr/bin/env python3
"""Per arm and form: how many times a visit's estimate rose after its first 2x the link, and the gap between rises. BBR-FILTER-FIX."""
import json, statistics as st, sys

LINK = {"LOSS": 2_500_000, "DEEP18": 2_250_000, "JIT": 2_500_000}
rows = [json.loads(l) for l in open(sys.argv[1])]
for form in LINK:
    for arm in ("AB", "AA", "AF"):
        rises, gaps, falls = [], [], []
        for r in rows:
            if r["form"] != form or r["label"] != arm:
                continue
            s = [(t, e) for t, e in r["trace"][0]["series"] if e > 2 * LINK[form]]
            up = [t for (t, e), (_, p) in zip(s[1:], s) if e > p]
            rises.append(len(up))
            gaps += [b - a for a, b in zip([s[0][0]] + up, up)] if s else []
            falls.append(r["trace"][0]["decreases"])
        print(f"{form:6} {arm}: rises above 2x per visit med {st.median(rises):.0f} max {max(rises)}; gap between rises ms "
              f"med {st.median(gaps) if gaps else float('nan'):.0f} p90 {sorted(gaps)[int(0.9 * len(gaps))] if gaps else float('nan'):.0f} (n {len(gaps)}); "
              f"falls per visit med {st.median(falls):.0f} max {max(falls)}")
