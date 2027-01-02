#!/usr/bin/env python3
"""Lists only against today: the rows read: each step's wait by arm, the pairs' interval against T, and the visits each needs.
docs/transport/evidence/lists-only-against-today.md §2.

    python3 lab/want-message/against_today.py ROWS.jsonl [--visits] [--kept FIRST.txt]

--kept: the first trial's read (`against-today.txt`); each step it found a D-T gain, with L6-T's and L2-T's verdicts here.
"""
import json
import math
import re
import statistics as st
import sys
from collections import defaultdict

STEP_MS = 15000
PAIRS = [("L6", "T"), ("L2", "T"), ("L6", "L2")]
# Two-sided 95 % Student t by degrees of freedom; 2.0 past the table.
T95 = {1: 12.71, 2: 4.30, 3: 3.18, 4: 2.78, 5: 2.57, 6: 2.45, 7: 2.36, 8: 2.31, 9: 2.26, 10: 2.23, 12: 2.18, 15: 2.13, 20: 2.09}


def t95(df):
    return next((v for k, v in sorted(T95.items()) if k >= df), 2.0)


def judged(row):
    """Each judged step `(name, wait ms, from memory, idle ms while waiting)`; a step never shown waits the cap."""
    paths = row["gestures"]
    steps, at = row.get("steps") or [], row.get("stepAt") or []
    landed = defaultdict(list)
    for f in row.get("landed") or []:
        if f.get("lastByte"):
            landed[f["i"]].append(f["lastByte"])
    idle = row.get("idle") or []
    out = []
    for k, p in enumerate(paths):
        name = f"step{k}" if len(paths) > 1 else "stop"
        if k < len(steps):
            wait, t0 = steps[k], at[k]
            frame = p[-1] if isinstance(p, list) else p
            # From memory: landed before the input and not again while it waited (RETURN's frame lands twice).
            memory = any(t < t0 for t in landed[frame]) and not any(t0 <= t <= t0 + wait for t in landed[frame])
            idle_ms = sum(max(0, min(b, t0 + wait) - max(a, t0)) for a, b in idle)
            out.append((name, wait, memory, idle_ms))
        else:
            out.append((name, STEP_MS, False, None))
            break
    if row["cell"].startswith("PRESS"):
        wait, t0 = row.get("pressMs", STEP_MS), row.get("pressAt")
        out = [("press", wait, False, t0 and sum(max(0, min(b, t0 + wait) - max(a, t0)) for a, b in idle))]
    if row["cell"] == "SMALL":
        out = out[:1] + ([("whole", row["allViewableMs"], False, None)] if row.get("allViewableMs") is not None else [])
    return out


def twice(row):
    seen = defaultdict(int)
    for f in row.get("landed") or []:
        seen[f["i"]] += 1
    return sum(1 for n in seen.values() if n > 1)


def named_again(row):
    """Frames some list named in its `resend`, in the order named."""
    return [int(i) for u in row.get("up") or [] if len(u) > 3 and u[3] for i in u[3].split(",")]


def ahead_of_exact(row):
    """A press's view frames landed between `l` and its exact frame's last byte, and their MB; None if none landed."""
    exact = [f["lastByte"] for f in row.get("landed") or [] if f["i"] >= row["frames"] and f.get("lastByte")]
    if not exact or row.get("pressAt") is None:
        return None
    ahead = [f for f in row["landed"] if f["i"] < row["frames"] and f.get("lastByte") and row["pressAt"] <= f["lastByte"] <= exact[0]]
    return len(ahead), sum(f["bytes"] for f in ahead) / 1e6, exact[0] - row["pressAt"]


def bytes_per_needed(row):
    own = {f["i"]: f.get("bytes") or 0 for f in row.get("landed") or []}
    arrived = ((row.get("telemetry") or {}).get("arrivals") or {}).get("bytes")
    return arrived / sum(own.values()) if arrived and sum(own.values()) else None


def interval(d):
    if len(d) < 2:
        return None
    m, s = st.mean(d), st.stdev(d)
    h = t95(len(d) - 1) * s / math.sqrt(len(d))
    return m - h, m + h, s


def main():
    rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
    visits = "--visits" in sys.argv
    void = defaultdict(lambda: [0, 0])
    by = defaultdict(dict)
    extra = defaultdict(list)
    for r in rows:
        for key in (r["link"], (r["link"], r["arm"])):
            void[key][0] += 1
            void[key][1] += bool(r.get("void") or r.get("error"))
        if r.get("void") or r.get("error"):
            continue
        for name, wait, memory, idle_ms in judged(r):
            by[(r["link"], r["cell"], name)].setdefault(r["arm"], {})[r["round"]] = (wait, memory, idle_ms)
        extra[(r["link"], r["cell"], r["arm"])].append((twice(r), bytes_per_needed(r), r.get("dials"), r.get("firstPicture"), 0 in named_again(r), ahead_of_exact(r)))
    print("VOID or failed visits by link:", {k: f"{v[1]}/{v[0]}" for k, v in void.items() if isinstance(k, str)})
    print("  and by arm:", {"/".join(k): f"{v[1]}/{v[0]}" for k, v in void.items() if not isinstance(k, str)})
    verdicts = {}
    need = 0
    for (link, cell, name), arms in sorted(by.items()):
        t = arms.get("T") or {}
        if not t:
            continue
        med_t = st.median(w for w, _, _ in t.values())
        line = [f"{link:5} {cell:11} {name:6}"]
        for arm in ("T", "L6", "L2"):
            if arm in arms:
                v = arms[arm].values()
                mem = sum(1 for _, m, _ in v if m)
                idle = [i for _, _, i in v if i is not None]
                line.append(f"{arm} {st.median(w for w, _, _ in v):6.0f} ({len(v)}, mem {mem}, idle {st.median(idle) if idle else 0:.0f})")
        for a, b in PAIRS:
            if a in arms and b in arms:
                d = [arms[a][k][0] - arms[b][k][0] for k in arms[a] if k in arms[b]]
                iv = interval(d)
                if not iv:
                    continue
                lo, hi, s = iv
                verdict = "gain" if hi < 0 else "loss" if lo > 0 else "same"
                verdicts[(link, cell, name, a, b)] = f"{st.median(d):+.0f} [{lo:+.0f},{hi:+.0f}] {verdict}"
                delta = max(100, 0.1 * (st.median(w for w, _, _ in arms[b].values())))
                n = max(6, math.ceil((2.1 * s / delta) ** 2))
                need = max(need, n)
                line.append(f"| {a}-{b} {st.median(d):+.0f} [{lo:+.0f},{hi:+.0f}] {verdict}" + (f" n={n}" if visits else ""))
        print("  ".join(line))
    print("twice, bytes per byte needed, dials, first picture (medians):")
    for (link, cell, arm), v in sorted(extra.items()):
        med = lambda xs: st.median(x for x in xs if x is not None) if any(x is not None for x in xs) else None
        tw = [x[0] for x in v]
        print(f"  {link:5} {cell:11} {arm:7} twice {med(tw)} (max {max(tw)}) bytes {med([x[1] for x in v]) or 0:.3f} dials {med([x[2] for x in v])} first {med([x[3] for x in v])}"
              + (f" resend-0 {sum(x[4] for x in v)}/{len(v)}" if cell == "RETURN" else "")
              + (" ahead {} frames {:.2f} MB, exact landed {} ms".format(*(st.median(x[5][k] for x in v if x[5]) for k in range(3))) if cell.startswith("PRESS") else ""))
    if visits:
        print("rounds needed:", need)
    if "--kept" in sys.argv:
        first = open(sys.argv[sys.argv.index("--kept") + 1]).read().splitlines()
        print("the first trial's D-T gains, and here:")
        for line in first:
            m = re.match(r"(\S+)\s+(\S+)\s+(\S+)\s.*\| D-T (\S+ \S+) gain", line)
            if m:
                link, cell, name, was = m.groups()
                here = [f"{a}-T {verdicts.get((link, cell, name, a, 'T'), 'not run')}" for a in ("L6", "L2")]
                print(f"  {link:5} {cell:11} {name:6} first {was}  " + "  ".join(here))


if __name__ == "__main__":
    main()
