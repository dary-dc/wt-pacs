#!/usr/bin/env python3
"""The review's own count of LIST-A-STREAM-EACH's rows, written without its reader: per cell and arm, the stop's list
held (read up more than 30 ms after one way) and the stop a frame late (>= 500 ms on c725), and the c725 flicks split
by the relay's seed (rows without `seed` ran under the relay's one seed).

    python3 recount.py <branch>/lab/want-message/rows/stream-each.jsonl <branch>/lab/want-message/rows/stream-each-two.jsonl
"""
import json, math, sys
from collections import defaultdict
from math import comb

ONE_WAY = {"r40": 20, "r150": 75, "c725": 13}


def last_list_up(r):
    """ms from the page's write of the last list before the stop's frame to the server's last read after it."""
    stop = r["stepAt"][-1] + r["steps"][-1]
    wants = [u for u in r["up"] if u[2] == "want" and u[0] < stop]
    if not wants:
        return None
    reads = [t for t, _ in r["listsRead"] if t >= wants[-1][0] - 2]
    return max(reads) - wants[-1][0] if reads else None


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return "%.1f–%.1f %%" % (100 * max(0, c - h), 100 * min(1, c + h))


def fisher_one_sided(a, n1, b, n2):
    k, n = a + b, n1 + n2
    return sum(comb(k, x) * comb(n - k, n1 - x) for x in range(a, min(k, n1) + 1)) / comb(n, n1)


rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
cells = defaultdict(list)
for r in rows:
    if r["arm"] != "TS" and r.get("steps"):
        cells[(r["cell"], r["link"], r.get("fixture"), r["loss"].replace("--loss-only up ", ""), r["arm"])].append(r)
for key in sorted(cells):
    ups = [(r["round"], last_list_up(r)) for r in cells[key]]
    held = [(rd, u - ONE_WAY[key[1]]) for rd, u in ups if u is not None and u > ONE_WAY[key[1]] + 30]
    print(key, "n", len(ups), "held", len(held), held)

lossy_c725 = lambda r: r["link"] == "c725" and r["cell"] == "FLICK" and r["loss"] and r["arm"] in ("D", "DS")
for label, keep in (("every lossy c725 flick", lambda r: True), ("own seed", lambda r: r.get("seed") is not None),
                    ("the one seed", lambda r: r.get("seed") is None)):
    got = {}
    for arm in ("D", "DS"):
        v = [r for r in rows if lossy_c725(r) and r["arm"] == arm and keep(r)]
        got[arm] = (sum(last_list_up(r) > 13 + 30 for r in v), sum(r["steps"][-1] >= 500 for r in v), len(v))
    (hl, fl, n), (hs, fs, m) = got["D"], got["DS"]
    print("%s: held L %d/%d (%s), S %d/%d (%s), one-sided Fisher p %.3f; a frame late L %d, S %d, p %.3f" % (
        label, hl, n, wilson(hl, n), hs, m, wilson(hs, m), fisher_one_sided(hl, n, hs, m), fl, fs, fisher_one_sided(fl, n, fs, m)))

for r in (json.loads(l) for l in open(sys.argv[2]) if l.strip()):
    w = [u[0] for u in r["up"] if u[2] == "want"]
    print("TWO", r["arm"], r["round"], "second list read %d ms after its own write, %d after the first's" % (
        r["listsRead"][-1][0] - w[-1], r["listsRead"][-1][0] - w[-2]))
