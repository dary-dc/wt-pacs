#!/usr/bin/env python3
"""The release round's rows read: per cell, each measure's medians, paired difference and ratio with their intervals, and the rule's verdict.

usage: release_read.py ROWS.jsonl...      docs/phone-rows/round-3-release.md, round-3-mobile.md
"""
import json
import sys
from collections import Counter
from math import comb
from pathlib import Path
from statistics import median

LATE_MS = 100
REFRESH_MS = 1000 / 60
# The arm compared against first. A difference under a tenth of its median is taken as not felt.
ARMS = {"K": ("first", "reopen"), "G-jump": ("g8", "g1"), "G-scroll": ("g8", "g1"), "T": ("webtransport", "websocket"), "E": ("view", "exact"),
        "D": ("view", "exact", "level"), "J": ("filled", "filling"), "F": ("g8", "g1", "q24"),
        "C": ("g8", "g8-again", "g1", "q24", "g8-v0", "g1-v0", "q24-v0")}
# The phone's crossovers on dbts_b1, Mbit/s: the view turns decode-bound, the level series and then the exact series pass it.
# claude/link-profiles-map:docs/transport/link-profiles.md §5, derived.
BANDS = (77, 97, 357)
TENTH = 0.1
PHASES = {"f": "scroll to the end", "b": "scroll back", "j": "jump to frame "}


def waits(steps, paints):
    """Per step, ms until its frame, or one stepped to after it, is painted; None if never."""
    out = []
    for k, (_, at, _) in enumerate(steps):
        awaited = {i for i, _, _ in steps[k:]}
        out.append(next((drawn - at for i, drawn, *_ in sorted(paints, key=lambda p: p[1]) if i in awaited and drawn >= at), None))
    return out


def late(ms):
    return sum(w is None or w > LATE_MS for w in ms)


def passed_by(steps, paints):
    """Frames stepped to and never painted: a scroll faster than the paints."""
    return len({i for i, _, _ in steps} - {p[0] for p in paints})


def interval(values):
    """The median's interval from order statistics, at least 95 % of the time; None under six values."""
    n, values = len(values), sorted(values)
    covered = lambda k: 1 - 2 * sum(comb(n, j) for j in range(k)) / 2**n
    k = max((k for k in range(1, n // 2 + 1) if covered(k) >= 0.95), default=0)
    return (values[k - 1], values[n - k]) if k else None


def verdict(of, matters):
    """Pre-registered: lower or higher past ± `matters` alone, a tie inside it, else not decided."""
    if of is None:
        return "not decided"
    low, high = of
    return "lower" if high < -matters else "higher" if low > matters else "tie" if -matters < low and high < matters else "not decided"


def pairs(rows, cell):
    """Each pair's last attempt in which every arm passed, its opens in ARMS' order."""
    attempts = {}
    for r in rows:
        if r.get("kind") == "open" and r["cell"] == cell and r["ok"]:
            attempts.setdefault((r["pair"], r["attempt"]), {})[r["arm"]] = r
    last = {pair: arms for (pair, _), arms in sorted(attempts.items()) if len(arms) == len(ARMS[cell])}
    return [tuple(arms[a] for a in ARMS[cell]) for _, arms in sorted(last.items())]


def band(pair):
    """The pair's goodput band, by its fastest open: the one the link, not the decoder, bound."""
    fastest = max((r.get("goodputMbps") or 0 for r in pair), default=0)
    edges = (0, *BANDS)
    low = max(e for e in edges if fastest >= e)
    high = next((e for e in BANDS if e > low), None)
    return f"goodput under {high} Mbit/s" if low == 0 else f"goodput {low} Mbit/s and over" if high is None else f"goodput {low} to {high} Mbit/s"


def phase_name(step):
    pace = f", {1000 / int(step[1:]):.0f} frames a second" if step[0] in "fb" else step[1:]
    return PHASES[step[0]] + pace


def measures(r):
    """An open's measures, `{name: (value, the difference that matters or None for a tenth)}`."""
    out = {"first picture, ms": (r["firstPictureMs"], None), "fill of the window, ms": (r["fillMs"], None)}
    for p in r["phases"]:
        if p["step"] == "whole":
            out["every frame arrived, ms"] = (p["wholeMs"] if p["wholeMs"] is not None else float("inf"), None)
        if p["step"][0] == "p":
            out[f"Lossless on frame {p['step'][1:]}, ms"] = (p["presses"][0]["ms"], None)
        if "steps" not in p:
            continue
        ms, name = waits(p["steps"], p["paints"]), phase_name(p["step"])
        if p["step"][0] == "j":
            out[f"{name}, ms"] = (ms[0], REFRESH_MS)
            continue
        # A step never painted is as late as the scroll allows: the longest wait there was.
        known = [w for w in ms if w is not None] or [float("inf")]
        out[f"{name}: median wait, ms"] = (median(w if w is not None else max(known) for w in ms), REFRESH_MS)
        out[f"{name}: longest wait, ms"] = (max(known), REFRESH_MS)
        out[f"{name}: the last step's wait, ms"] = (ms[-1] if ms[-1] is not None else max(known), REFRESH_MS)
        out[f"{name}: steps over {LATE_MS} ms"] = (late(ms), 1)
        out[f"{name}: frames passed by unpainted"] = (passed_by(p["steps"], p["paints"]), 1)
    return out


def signed(x):
    return f"{x:+.0f}" if abs(x) >= 10 or x == int(x) else f"{x:+.1f}"


def compared(name, a, b, matters):
    differences = [y - x for x, y in zip(a, b)]
    of = interval(differences)
    matters = TENTH * median(a) if matters is None else matters
    text = f"  {name}: {median(a):.0f} and {median(b):.0f}; difference {signed(median(differences))}"
    text += f" [{signed(of[0])}, {signed(of[1])}]" if of else " (no interval under six pairs)"
    if all(x > 0 for x in a):
        ratios = [y / x for x, y in zip(a, b)]
        r = interval(ratios)
        text += f"; ratio {median(ratios):.2f}" + (f" [{r[0]:.2f}, {r[1]:.2f}]" if r else "")
    return text + f"; matters from {matters:.0f}: {verdict(of, matters)}"


def single(name, values):
    of = interval(values)
    return f"  {name}: {median(values):.0f}" + (f" [{of[0]:.0f}, {of[1]:.0f}]" if of else f" (from {min(values):.0f} to {max(values):.0f})")


def sources(r, step):
    """Where each painted frame of a phase came from."""
    return {i: s for i, _, _, s, *_ in next(p for p in r["phases"] if p["step"] == step)["paints"]}


def late_steps(reopens):
    for step in [p["step"] for p in reopens[0]["phases"] if "steps" in p]:
        over, from_, cache = Counter(), {}, []
        for r in reopens:
            p = next(p for p in r["phases"] if p["step"] == step)
            source = sources(r, step)
            cache.append(sum(s == "cache" for s in source.values()))
            for (i, _, _), w in zip(p["steps"], waits(p["steps"], p["paints"])):
                if w is None or w > LATE_MS:
                    over[i] += 1
                    from_[i] = source.get(i, "passed by")
        print(f"  {phase_name(step)}: {median(cache):.0f} of the frames painted read from the cache; steps over {LATE_MS} ms, in how many reopens:")
        print("    " + (", ".join(f"frame {i} ({from_[i]}): {k} of {len(reopens)}" for i, k in over.most_common(12)) or "none")
              + (f", and {len(over) - 12} frames more" if len(over) > 12 else ""))


def jumps(opens):
    """Per jump of an arm, where its frame came from, and in how many opens it was held before the jump."""
    for step in [p["step"] for p in opens[0]["phases"] if p["step"][0] == "j"]:
        found = [next(p for p in r["phases"] if p["step"] == step) for r in opens]
        from_ = "/".join(sorted({p["paints"][-1][3] for p in found}))
        print(f"  {opens[0]['arm']}, {phase_name(step)}: from the {from_}, held before it in {sum(p['steps'][0][2] for p in found)} of {len(found)}")


def cache_cell(both):
    reopens = [b for _, b in both]
    served = lambda key: "/".join(str(v) for v in sorted({r[key] for r in reopens}))
    print(f"  the reopen's window: from the cache {served('fromCache')}, on the wire {served('fromWire')}")
    print(single("the first open's store written, ms after its fill", [p["storedMs"] for a, _ in both for p in a["phases"] if p["step"] == "store"]))
    for name in [n for n in measures(reopens[0]) if "scroll" in n]:
        print(single(name, [measures(r)[name][0] for r in reopens]))
    late_steps(reopens)
    presses = [p["presses"] for r in reopens for p in r["phases"] if "presses" in p]
    if presses:
        print(compared(f"Lossless ({presses[0][0]['source']}), then Lossless again ({presses[0][1]['source']}), ms", [x["ms"] for x, _ in presses], [y["ms"] for _, y in presses], None))


def compare(a, b):
    first, second = [measures(x) for x in a], [measures(y) for y in b]
    for name in [n for n in first[0] if n in second[0]]:
        print(compared(name, [m[name][0] for m in first], [m[name][0] for m in second], first[0][name][1]))


def network(opens):
    seen = Counter(f"{(r.get('device') or {}).get('technology')} (NR {(r.get('device') or {}).get('nrState')})" for r in opens)
    print("  network: " + ", ".join(f"{k} {n}" for k, n in seen.most_common()))


def main(files):
    for file in files:
        rows = [json.loads(line) for line in Path(file).read_text().splitlines()]
        opens = [r for r in rows if r.get("kind") == "open"]
        failed = [r for r in opens if not r["ok"]]
        print(f"\n== {file}: {len(opens)} opens, {len(failed)} open{'s' * (len(failed) != 1)} failed")
        for r in failed:
            print(f"  {r['cell']} pair {r['pair'] + 1} {r['arm']}: {r.get('failure')}")
        if any("technology" in (r.get("device") or {}) for r in opens):
            network(opens)
        for cell, arms in ARMS.items():
            both = pairs(rows, cell)
            if not both:
                continue
            mobile = any(r.get("goodputMbps") is not None for p in both for r in p)
            for k in range(1, len(arms)):
                print(f"\n{cell}: {arms[0]}, then {arms[k]}; {len(both)} pairs")
                compare([p[0] for p in both], [p[k] for p in both])
                bands = sorted({band(p) for p in both}) if mobile else []
                for name in bands if len(bands) > 1 else ():
                    within = [p for p in both if band(p) == name]
                    print(f" {name}: {len(within)} pairs")
                    compare([p[0] for p in within], [p[k] for p in within])
            for arm in zip(*both):
                jumps(arm)
            if cell == "K":
                cache_cell(both)


if __name__ == "__main__":
    main(sys.argv[1:] or sys.exit(__doc__))
