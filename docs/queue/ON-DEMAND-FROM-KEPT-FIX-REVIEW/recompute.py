"""§4's rows recomputed from the raw events by the page's definitions (§2, §4), written without summary.mjs: python3 -I recompute.py ROWS..."""
import itertools, json, statistics, sys

def mulberry32(seed):
    s = seed & 0xFFFFFFFF
    def imul(a, b):
        return (a * b) & 0xFFFFFFFF
    def nxt():
        nonlocal s
        s = (s + 0x6D2B79F5) & 0xFFFFFFFF
        t = imul(s ^ (s >> 15), 1 | s)
        t = ((t + imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return nxt

def shuffled(xs, rand):
    a = list(xs)
    for k in range(len(a) - 1, 0, -1):
        j = int(rand() * (k + 1))
        a[k], a[j] = a[j], a[k]
    return a

def order_seed(rows, seed=20261224):
    """The arm lists whose cells, shuffled per round from seed + round, give every round's order."""
    speeds = [20, 30, 40]
    rounds = sorted({r["round"] for r in rows})
    got = {k: [(r["arm"], r["speed"], r["restMs"]) for r in rows if r["round"] == k] for k in rounds}
    for arms in itertools.permutations(["today", "aa", "nearby", "c", "c8"]):
        rest = [a for a in arms if a != "aa"]
        cells = [(a, s, 0) for a in arms for s in speeds] + [(a, s, 1000) for a in rest for s in speeds]
        if all(shuffled(cells, mulberry32(seed + k)) == got[k] for k in rounds):
            return arms
    return None

def sweep(steps, shown, end):
    """Share of steps whose own frame is painted at or after the step and before the next; each such wait; the new-frame paints per step."""
    waits = []
    for k, st in enumerate(steps):
        until = steps[k + 1]["at"] if k + 1 < len(steps) else end
        own = [d for i, d in shown if i == st["i"] and st["at"] <= d < until]
        waits.append(min(own) - st["at"] if own else None)
    during = [i for i, d in shown if steps[0]["at"] <= d < end]
    paints = sum(1 for k, i in enumerate(during) if k == 0 or i != during[k - 1])
    ok = [w for w in waits if w is not None]
    return len(ok) / len(steps), (statistics.median(ok) if ok else None), paints / len(steps), waits[-1]

def measures(r):
    n, st = r["n"], r["stepped"]
    shown = [(e["i"], e["drawnMs"] + r["issuedAt"]) for e in r["events"] if e["type"] == "shown"]
    d = sweep(st[: n - 1], shown, st[n - 1]["at"])
    b = sweep(st[n - 1 :], shown, float("inf"))
    return {"downShown": d[0], "downWait": d[1], "downPaints": d[2], "backShown": b[0], "settleMs": b[3],
            "toFrame0Ms": r["toFrame0Ms"], "heldAtFirstStep": r["heldAtFirstStep"], "heldPeak": r["heldPeak"], "cpuBusy": r["cpuBusy"]}

for path in sys.argv[1:]:
    rows = [json.loads(l) for l in open(path)]
    print(path, len(rows), "runs; order from seed:", order_seed(rows), "; errors", sum(len(r["errors"]) for r in rows),
          "; kept short", sum(r["kept"] < r["n"] for r in rows), "; steps", {len(r["stepped"]) for r in rows})
    cells = {}
    for r in rows:
        cells.setdefault((r["restMs"], r["speed"], r["arm"]), []).append(measures(r))
    print("cpuBusy max %.3f" % max(m["cpuBusy"] for ms in cells.values() for m in ms))
    keys = ["downShown", "downWait", "downPaints", "backShown", "settleMs", "toFrame0Ms", "heldAtFirstStep", "heldPeak"]
    print("rest speed arm runs | " + " | ".join(keys) + " | settle never")
    for k in sorted(cells, key=lambda k: (k[0], k[1], ["today", "aa", "nearby", "c", "c8"].index(k[2]))):
        ms = cells[k]
        med = lambda f: statistics.median([m[f] for m in ms if m[f] is not None])
        print(*k, len(ms), "|", " | ".join("%.3f" % med(f) for f in keys), "|", sum(m["settleMs"] is None for m in ms))
