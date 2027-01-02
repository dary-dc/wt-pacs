"""LIST-SMALL-FRAMES-FIX: each figure the fix changes, recomputed from the SMALL rows (bbr-bound arms).

python3 -I check.py against-today.jsonl lists-only-against-today.jsonl
"""
import json
import statistics
import sys
from collections import defaultdict

F = 50_000
RATE = {"r40": 2_500_000, "r150": 2_500_000, "c725": 12_875_000, "c55": 12_875_000, "f20": 12_500_000}
TODAY = ("T", "TS")
cells = defaultdict(list)
for p in sys.argv[1:]:
    for line in open(p):
        r = json.loads(line)
        if r.get("void") or r["link"] not in RATE or r["cell"] != "SMALL" or "cubic" in r["arm"]:
            continue
        at, jump = r["gesturesAt"], r["steps"][0]
        landed = sorted((f["lastByte"], f["i"]) for f in r["landed"] if f.get("lastByte"))
        got = next(t for t, i in landed if i == 599 and t >= at)
        ahead = sum(1 for t, _ in landed if at <= t < got)
        cells[(r["link"], r["arm"])].append({
            "jump": jump, "ahead": ahead, "rest": jump - ahead * F / RATE[r["link"]] * 1000,
            "cwnd": r["path"]["cwnd"], "all": max(t for t, _ in landed) - landed[0][0],
            "atJump": any(b >= at - 200 and a <= at + jump for a, b, *_ in r.get("drops") or []),
        })
med = lambda vs, k: statistics.median(v[k] for v in vs)

print("m1 rest (jump - ahead x F/R), median ms, by link and side; visits with drops spanning the jump")
side = defaultdict(list)
for (link, arm), vs in cells.items():
    side[(link, "today" if arm in TODAY else "list")] += vs
for k, vs in sorted(side.items()):
    print(f"  {k[0]} {k[1]}: n={len(vs)} rest {med(vs, 'rest'):.0f}, drops at the jump {sum(v['atJump'] for v in vs)}")

print("m3 today idles the link where F < R x RTT / 3, derived")
for name, rate, rtt in (("r150", 2_500_000, 0.150), ("c55", 12_875_000, 0.055), ("230 Mbit/s 140 ms", 28_750_000, 0.140)):
    print(f"  {name}: {rate * rtt / 3 / 1000:.0f} KB")

print("m4 r150 list arms: end-of-visit C, MB, against R x m + B = 0.621 MB")
for arm in ("D", "L6", "L2"):
    print(f"  {arm}: {med(cells[('r150', arm)], 'cwnd') / 1e6:.2f}")

print("m5 today's frames ahead x F against its own C, MB; r40 T slow visits (jump >= 900 ms) without drops at the jump")
for link in ("r40", "r150", "c725", "c55", "f20"):
    vs = cells[(link, "T")]
    print(f"  {link} T n={len(vs)}: ahead {med(vs, 'ahead'):.0f} = {med(vs, 'ahead') * F / 1e6:.2f} vs C {med(vs, 'cwnd') / 1e6:.2f}")
slow = [v for v in cells[("r40", "T")] if v["jump"] >= 900]
print(f"  r40 T slow {len(slow)} of {len(cells[('r40', 'T')])}, {sum(not v['atJump'] for v in slow)} without drops at the jump")

print("nit: the list's every-frame time against 600 F / R, and per frame (all / 599) against F / R")
for (link, arm), vs in sorted(cells.items()):
    if arm in TODAY:
        continue
    ideal = 600 * F / RATE[link] * 1000
    print(f"  {link} {arm}: {med(vs, 'all') / ideal - 1:+.1%}, {med(vs, 'all') / 599:.1f} ms a frame vs {F / RATE[link] * 1000:.1f}")
L = 65_536
print(f"nit: L + F = {(L + F) / 1000:.1f} KB; L / F + 1 at 50 KB {L / F + 1:.1f}, at 5 KB {L / 5_000 + 1:.1f}")
