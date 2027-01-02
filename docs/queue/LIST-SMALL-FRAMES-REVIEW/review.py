"""LIST-SMALL-FRAMES-REVIEW's own checks on the SMALL rows: overflow counts, drops timed against the jump, the rest
after the frames ahead, today's frames ahead against its window, the every-frame time against the model.

python3 -I review.py against-today.jsonl lists-only-against-today.jsonl MODEL.jsonl   (MODEL: LIST-SMALL-FRAMES/small-q1.jsonl)
"""
import json
import re
import statistics
import sys
from collections import defaultdict

FRAME_MS = {"r40": 20.0, "r150": 20.0, "c725": 50_000 / 12_875, "c55": 50_000 / 12_875, "f20": 4.0}
TALLY = r"server->client sent (\d+) lost \d+ overflowed (\d+)"
*paths, model_path = sys.argv[1:]
over = defaultdict(lambda: [0, 0])
cells = defaultdict(list)
for p in paths:
    for line in open(p):
        r = json.loads(line)
        if r.get("void") or r["link"] not in FRAME_MS:
            continue
        overflowed = int(re.search(TALLY, r["relayTally"]).group(2)) > 0
        if r["link"] in ("r40", "r150"):
            k = (r["link"], r["cell"] == "SMALL")
            over[k][0] += 1
            over[k][1] += overflowed
        if r["cell"] != "SMALL" or "cubic" in r["arm"]:
            continue
        at, jump = r["gesturesAt"], r["steps"][0]
        landed = sorted((f["lastByte"], f["i"]) for f in r["landed"] if f.get("lastByte"))
        got = next(t for t, i in landed if i == 599 and t >= at)
        ahead = sum(1 for t, _ in landed if at <= t < got)
        drops = r.get("drops") or []
        cells[(r["link"], r["arm"])].append({
            "rest": jump - ahead * FRAME_MS[r["link"]], "jump": jump, "ahead": ahead, "cwnd": r["path"]["cwnd"],
            "overflowed": overflowed, "atJump": any(b >= at - 200 and a <= at + jump for a, b, *_ in drops),
            "all": max(t for t, _ in landed) - landed[0][0],
        })
print("overflowed visits (link, SMALL?): over / all")
for k, (n, o) in sorted(over.items()):
    print(f"  {k}: {o} / {n}")
model = {(m["link"], m["arm"]): m for m in map(json.loads, open(model_path))}
med = lambda vs, k: statistics.median(v[k] for v in vs)
print("link arm n | rest ms | jump ms, ahead, ahead x 50 KB vs cwnd MB | drops spanning the jump | all s rows, model, model/rows")
for (link, arm), vs in sorted(cells.items()):
    m = model.get((link, arm))
    ratio = f"{m['all'] / 1000:.1f} {m['all'] / med(vs, 'all'):.2f}" if m else "- -"
    print(f"  {link} {arm} n={len(vs)} | {med(vs, 'rest'):.0f} | {med(vs, 'jump'):.0f}, {med(vs, 'ahead'):.0f}, "
          f"{med(vs, 'ahead') * 0.05:.2f} vs {med(vs, 'cwnd') / 1e6:.2f} | {sum(v['atJump'] for v in vs)} of {len(vs)} "
          f"({sum(v['overflowed'] for v in vs)} overflowed) | {med(vs, 'all') / 1000:.2f} {ratio}")
groups = defaultdict(list)
for (link, arm), vs in cells.items():
    groups[(link, "today" if arm in ("T", "TS") else "list")] += [v["rest"] for v in vs]
print("rest (jump - ahead x F/R), median by link and side, bbr-bound arms only:")
for k, xs in sorted(groups.items()):
    print(f"  {k}: n={len(xs)} {statistics.median(xs):.0f} ms")
print("today's idle bound, derived from 4F / (RTT + F/R) < R, that is F < R x RTT / 3 (page: / 4):")
for name, rate, rtt in (("r150", 2_500_000, 0.150), ("c55", 12_875_000, 0.055), ("230 Mbit/s, 140 ms", 28_750_000, 0.140)):
    print(f"  {name}: /3 {rate * rtt / 3 / 1000:.0f} KB, /4 {rate * rtt / 4 / 1000:.0f} KB")
