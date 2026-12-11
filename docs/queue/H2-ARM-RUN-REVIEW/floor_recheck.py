#!/usr/bin/env python3
"""H2-ARM-RUN-REVIEW: h2_read.py's own bbr ÷ cubic numbers, judged with the floor §8.1.1 names for them ("S ÷ S across the
block types is its A/A and floor": max(2 %, the larger end of S's own bbr ÷ cubic interval)) beside the floor h2_read used
(K1's H′ ÷ H). usage: floor_recheck.py read-*.json ..."""
import json, sys

def verdict(lo, hi, m):
    return "better" if hi < -m else "worse" if lo > m else "tie" if -m <= lo and hi <= m else "not decided"

for f in sys.argv[1:]:
    d = json.load(open(f))
    held = {}
    for i, run in enumerate(d["runs"], 1):
        for prof, seg in run["segments"].items():
            r = seg.get("readings")
            if not r:
                continue
            for k, v in r.items():
                if "bbr÷cubic" not in k or "(A/A)" in k:
                    continue
                aa = r.get(k.rsplit(" ", 2)[0] + " S bbr÷cubic (A/A)")
                m = max(0.02, abs(aa["lo"]), abs(aa["hi"])) if aa else None
                new = verdict(v["lo"], v["hi"], m) if m is not None else "no A/A"
                old = v["verdict"].split()[-1] if v["verdict"].split()[-1] in ("better", "worse", "tie") else v["verdict"]
                held.setdefault((prof, k), []).append((old, new))
                print(f"{f.split('/')[-1]} run {i} {prof} {k}: {v['median']:+.3f} [{v['lo']:+.3f}, {v['hi']:+.3f}]  "
                      f"h2_read m {r['floor']:.3f} {old:12} | S A/A m {m if m is None else round(m, 3)} {new}")
    print(f"held over the runs ({f.split('/')[-1]}):")
    for (prof, k), vs in sorted(held.items()):
        o = vs[0][0] if len(vs) > 1 and len({a for a, _ in vs}) == 1 else "not decided"
        n = vs[0][1] if len(vs) > 1 and len({b for _, b in vs}) == 1 else "not decided"
        if o != n or o != "not decided":
            print(f"    {prof} {k}: h2_read {o} | §8.1.1's floor {n}{'   <- differs' if o != n else ''}")
