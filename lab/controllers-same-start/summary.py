#!/usr/bin/env python3
"""The protocol's verdict from the rows: each arm's median per link, cell and read; each pair's median paired difference
and its count of worse rounds; the cell's winner; the two arms for the phone. docs/queue/CONTROLLERS-SAME-START/protocol.md.

usage: summary.py ROWS.jsonl [ROWS.jsonl ...]
"""
import json
import statistics as st
import sys
from collections import defaultdict
from itertools import permutations

ARMS = ["B", "BB", "C", "C12"]
MOBILE = {"deep", "w3d", "w4d", "wifi"}
# (cell, read, label, lower is better, relative bar, absolute bar): protocol §The smallest difference.
READS = [
    ("open", "firstMs", "opening", True, 0.05, 27),
    ("open", "fill", "fill", True, 0.033, 138),
    ("jump", "jumpMs", "jump", True, 0.083, 61),
    ("scroll", "onTime", "steady scroll, steps on time", False, 0.0, 1),
    ("scroll", "stopMs", "steady scroll, wait at the stop", True, 0.083, 61),
    ("flick", "onTime", "fast scroll, steps on time", False, 0.0, 1),
    ("flick", "stopMs", "fast scroll, wait at the stop", True, 0.083, 61),
    ("pause", "askMs", "step after 12 s", True, 0.055, 27),
]
REPORTED = ["sentPerNeeded", "queueP50Ms", "queueP99Ms", "serverCpuMs"]
CAP_MS = 90000
PAIRS_FOR_A_VERDICT = 5


def verdict(winners, unjudged, sep=","):
    said = [sep.join(winners)] if winners else []
    return "; ".join(said + ([f"no verdict for {sep.join(unjudged)}"] if unjudged else []))


def value(r, read):
    if read == "fill":
        f = (r.get("end") or {}).get("fill")
        return f if isinstance(f, (int, float)) and f == f else CAP_MS
    v = r.get(read)
    if read == "onTime":
        return v if isinstance(v, int) else 0
    return v if isinstance(v, (int, float)) else CAP_MS


def counted(r):
    return not r.get("void") and not r.get("error")


def bad(r):
    end = r.get("end") or {}
    return bool(end.get("inexact")) or bool(end.get("errors")) or not r.get("firstShown")


def main(paths):
    rows = [json.loads(line) for p in paths for line in open(p) if line.strip()]
    by = defaultdict(dict)
    voids = defaultdict(int)
    bads = defaultdict(int)
    for r in rows:
        if not counted(r):
            voids[(r["link"], r["arm"])] += 1
            continue
        if bad(r):
            bads[(r["link"], r["arm"], r["cell"])] += 1
        by[(r["link"], r["cell"], r["arm"])][r["round"]] = r
    links = [lk for lk in ["ord", "deep", "w3d", "w4d", "wifi", "l01", "l05", "l1"] if any(k[0] == lk for k in by)]
    losses = defaultdict(set)  # a read lost counts once, whichever arms beat it
    table = []
    print("# Medians and pairs\n")
    for lk in links:
        print(f"## {lk}\n")
        print("| read | " + " | ".join(ARMS) + " | losses (loser < winner: median difference, rounds worse) |\n|---|" + "---|" * (len(ARMS) + 1))
        for cell, read, label, lower, rel, ab in READS:
            per = {a: by.get((lk, cell, a), {}) for a in ARMS}
            med = {a: st.median([value(r, read) for r in per[a].values()]) if per[a] else None for a in ARMS}
            lost = []
            unjudged = set()
            for a, b in permutations(ARMS, 2):
                rounds = sorted(set(per[a]) & set(per[b]))
                if len(rounds) < PAIRS_FOR_A_VERDICT:
                    unjudged |= {a, b}
                    continue
                d = [value(per[a][k], read) - value(per[b][k], read) for k in rounds]
                worse = [x for x in d if (x > 0 if lower else x < 0)]
                m = st.median(d)
                bar = max(rel * abs(med[b] or 0), ab)
                if len(worse) >= len(rounds) - 1 and (m > bar if lower else -m > bar):
                    lost.append((a, b, m, len(worse), len(rounds)))
                    losses[a].add((lk, label))
            for a in ARMS:
                if bads.get((lk, a, cell)):
                    lost.append((a, "exact", bads[(lk, a, cell)], 0, 0))
                    losses[a].add((lk, label + " (not exact or not shown)"))
            fmt = lambda v: "—" if v is None else (f"{v:.0f}" if read != "onTime" else f"{v:g}")
            ls = "; ".join(f"{a} < {b}: {m:+.0f}, {w}/{n}" if b != "exact" else f"{a}: {m} not exact or not shown" for a, b, m, w, n in lost) or "none"
            print(f"| {label} | " + " | ".join(fmt(med[a]) for a in ARMS) + f" | {ls} |")
            losers = {x[0] for x in lost}
            unjudged -= losers
            winners = [a for a in ARMS if a not in losers | unjudged and med[a] is not None]
            best = (min if lower else max)((m for m in med.values() if m is not None), default=None)
            table.append((lk, label, winners, sorted(unjudged), med, best, lower))
        for a in ARMS:
            got = [r for k, rs in by.items() if k[0] == lk and k[2] == a for r in rs.values()]
            rep = {k: st.median([r[k] for r in got if isinstance(r.get(k), (int, float))]) for k in REPORTED if any(isinstance(r.get(k), (int, float)) for r in got)}
            print(f"\n{a}: " + ", ".join(f"{k} {v:.2f}" for k, v in rep.items()) + f"; void {voids.get((lk, a), 0)}")
        print()
    print("# Link by cell: the arms that lose nothing there\n\n| link | cell | winners | every arm's median |\n|---|---|---|---|")
    for lk, label, winners, unjudged, med, best, lower in table:
        meds = ", ".join(f"{a} {med[a]:.0f}" for a in ARMS if med[a] is not None)
        print(f"| {lk} | {label} | {verdict(winners, unjudged, ', ') if len(winners) < len(ARMS) else 'tie'} | {meds} |")
    print("\n# The grid: link by cell, the arms that lose nothing and the nearest loser's median against the best\n")
    print("| cell | " + " | ".join(links) + " |\n|---|" + "---|" * len(links))
    for _, _, label, _, _, _ in READS:
        cells = []
        for lk in links:
            got = next(t for t in table if t[0] == lk and t[1] == label)
            _, _, winners, unjudged, med, best, lower = got
            rest = [med[a] for a in ARMS if a not in winners + unjudged and med[a] is not None]
            if not rest:
                cells.append(verdict(winners, unjudged) if unjudged else "tie")
                continue
            near = (min if lower else max)(rest)
            by = f"{near:g} vs {best:g} steps" if not lower else f"+{near - best:.0f} ms, ×{near / best:.2f}" if best >= 100 else f"+{near - best:.0f} ms"
            cells.append(f"{','.join(winners) or 'none clear'} ({by})" + (f"; no verdict for {','.join(unjudged)}" if unjudged else ""))
        print(f"| {label} | " + " | ".join(cells) + " |")
    print("\n# Losses per arm\n")
    score = {a: (len(losses[a]), sum(1 for lk, _ in losses[a] if lk in MOBILE)) for a in ARMS}
    for a in ARMS:
        print(f"{a}: {score[a][0]} lost ({score[a][1]} on the mobile-like links): " + "; ".join(f"{lk} {lab}" for lk, lab in sorted(losses[a])))
    pick = sorted(ARMS, key=lambda a: score[a])[:2]
    print(f"\nFor the phone (fewest losses, then fewest on deep, w3d, w4d, wifi): {', '.join(pick)}")


if __name__ == "__main__":
    main(sys.argv[1:])
