#!/usr/bin/env python3
"""The fours of the steps past the window (frames 15 to 30), read against losses, flow control and fills.

docs/transport/evidence/want-on-the-wire.md §Why today's messages land in fours and §Under `bbr-bound`: their terms and tests.

    python3 lab/want-message/fours.py lab/want-message/rows/fours.jsonl
"""
import json
import statistics
import sys
from collections import defaultdict

SLOW = 1500
PAST = range(14, 30)  # RETURN's and SCROLL's step k shows frame k + 1: frames 15 to 30


def flights(row):
    landed = {}
    for f in row.get("landed") or []:
        if f["lastByte"] and f["i"] not in landed:
            landed[f["i"]] = f["lastByte"]
    drops = sorted(d["t"] for d in row.get("drops") or [])
    asks = row.get("asks") or []
    out = {}
    for k in PAST:
        frame, end = k + 1, landed.get(k + 1)
        if end is None:
            continue
        written = [a["t"] for a in asks if a["i"] == frame and a["t"] <= end]
        if not written:
            out[k] = {"fill": True, "end": end}
            continue
        start = written[-1]
        out[k] = {"fill": False, "end": end, "ms": end - start,
                  "drops": sum(start <= t <= end for t in drops),
                  "overlap": sum(start <= a["t"] <= end and a["i"] != frame for a in asks)}
    return out


def lands_before(row, a, b):
    first = {}
    for f in row.get("landed") or []:
        if f["lastByte"] and f["i"] not in first:
            first[f["i"]] = f["lastByte"]
    return a in first and b in first and first[a] < first[b]


def share(n, d):
    return f"{n}/{d}" + (f" ({100 * n / d:.0f} %)" if d else "")


def main(path):
    rows = [json.loads(line) for line in open(path)]
    groups = defaultdict(list)
    for r in rows:
        if r.get("error") or not r.get("steps"):
            print(f"set aside: round {r['round']} {r['link']} {r['arm']}: {r.get('error')}")
            continue
        groups[(r["link"], r.get("cell", "RETURN"), r["arm"])].append(r)
    for (link, cell, arm), visits in sorted(groups.items()):
        slow, fours, after, gaps = [], 0, [], []
        free_overlap = free_overlap_fast = 0
        visits_with_four = 0
        for r in visits:
            s, fl = r["steps"], flights(r)
            four_here = False
            for k in PAST:
                if s[k] < SLOW:
                    f = fl.get(k)
                    if f and not f["fill"] and f["drops"] == 0 and f["overlap"] >= 1:
                        free_overlap += 1
                        free_overlap_fast += 1
                    continue
                slow.append((r, k, fl.get(k)))
                f = fl.get(k)
                if f and not f["fill"] and f["drops"] == 0 and f["overlap"] >= 1:
                    free_overlap += 1
                nxt = [s[j] for j in range(k + 1, k + 4) if j in PAST]
                if len(nxt) == 3 and max(nxt) < SLOW:
                    fours += 1
                    four_here = True
                    after.append(max(nxt))
                    ends = [fl.get(j, {}).get("end") for j in range(k, k + 4)]
                    if None not in ends:
                        gaps.append(max(ends) - ends[0])
            visits_with_four += four_here
        known = [f for _, _, f in slow if f]
        asked = [f for f in known if not f["fill"]]
        with_drop = [f for f in asked if f["drops"] > 0]
        print(f"\n{link} {cell} {arm}: {len(visits)} visits, steps past the window {16 * len(visits)}, slow {len(slow)}, "
              f"fours {fours} (in {visits_with_four} visits)")
        if after:
            print(f"  longest of the three after a four: median {statistics.median(after):.0f} ms; "
                  f"last landing of a four after its first: median {statistics.median(gaps):.0f} ms" if gaps else "")
        print("  per visit: drops " + ", ".join(str(len(r["drops"])) for r in visits)
              + "; lost " + ", ".join(str((r.get("path") or {}).get("lost")) for r in visits)
              + "; congestion events " + ", ".join(str((r.get("path") or {}).get("congestion_events")) for r in visits))
        print("  frame 15: step " + ", ".join(str(r["steps"][14]) for r in visits) + " ms; flight "
              + ", ".join(str(flights(r).get(14, {}).get("ms")) for r in visits) + " ms; landed before 16 "
              + ", ".join(str(lands_before(r, 15, 16)) for r in visits))
        print(f"  L: slow steps with a drop in flight {share(len(with_drop), len(asked))}")
        print(f"  F: slow steps in a drop-free flight {len(asked) - len(with_drop)}; drop-free flights with overlap >= 1 "
              f"under {SLOW} ms {share(free_overlap_fast, free_overlap)}")
        print(f"  R: slow steps' frames with their own ask written {share(len(asked), len(known))}")
        for r, k, f in slow:
            print(f"    round {r['round']} frame {k + 1}: {r['steps'][k]} ms, "
                  + ("no landing" if not f else "a fill" if f["fill"] else
                     f"flight {f['ms']} ms, drops {f['drops']}, overlap {f['overlap']}"))


if __name__ == "__main__":
    main(sys.argv[1])
