#!/usr/bin/env python3
"""The run's reading: each visit's mode by its first frame, where the modes part, and each theory's signature per mode.
docs/transport/evidence/late-quic-start.md §3

    python3 lab/wt-start-mode/split.py ROWS.jsonl...   # markdown on stdout
"""
import json
import random
import statistics
import sys

SLOW_F0_MS = 350
SHOWN_IN_SLOW = 0.9
SHOWN_IN_FAST = 0.1
MIN_A_MODE = 3
HELD_WINDOW = 1_000_000

STEPS = [
    ("first packet in", lambda r: r["client"].get("firstReceived")),
    ("server's connection", lambda r: r["server"].get("connectionStart")),
    ("ready", lambda r: r["client"].get("ready")),
    ("ask sent", lambda r: r["client"].get("askSent")),
    ("first media in", lambda r: r["client"].get("firstMedia")),
]


def signature(r):
    """Each theory's mark in one visit, as §3 defines it."""
    c, s, row = r["start"]["client"], r["start"]["server"], r["row"]
    resent_early = any(p["t"] < (c.get("ready") or float("inf")) for p in c.get("resent", []))
    late_connection = (s.get("connectionStart") or 0) - (c.get("firstSent") or 0) >= 100
    late_first_ack = (s.get("firstAck") or {}).get("t", 0) - (s.get("connectionStart") or 0) >= 150
    shaper_drops = sum(q["dropped"] for q in row["counters"]["server->client"])
    return {
        "a": (s.get("largestSampleMsBeforeFrame0") or 0) >= 150,
        "b": resent_early or late_connection or late_first_ack,
        "c": (c.get("firstBlocked") is not None and c["firstBlocked"] < row["F0"]) or (c.get("firstMedia") or 0) - (c.get("ready") or 0) >= 150,
        "d": shaper_drops > 0 or (s.get("atFrame0") or {}).get("lost", 0) > 0,
        "e": (s.get("smallWindowMsBeforeFrame0") or 0) >= 150,
    }


def arm_modes(rows):
    """Per arm: how many traced visits met BBR's ProbeRtt or ProbeBw before frame 0, BBR's mode at frame 0, the plain fill,
    the visits held at a small window past Startup (§15) and the bytes quinn declared lost."""
    out = ["\n| arm | traced | ProbeRtt before F0 | ProbeBw before F0 | mode at F0 | plain F median | held | lost bytes: visits, median |",
           "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for arm in sorted({r["arm"] for r in rows}):
        mine = [r for r in rows if r["arm"] == arm]
        traced = [r["start"]["server"] for r in mine if r.get("start", {}).get("server")]
        seen = lambda m: sum(m in s.get("modesToFrame0", []) for s in traced)
        at = {}
        for s in traced:
            m = (s.get("atFrame0") or {}).get("mode")
            at[m] = at.get(m, 0) + 1
        plain = med(r.get("F") for r in mine if r["kind"] == "plain")
        ends = [s["end"] for s in traced if s.get("end")]
        held = sum(e["mode"] != "Startup" and e["window"] < HELD_WINDOW for e in ends)
        lost = [e["lost"] for e in ends if e["lost"] > 0]
        out.append(f"| {arm} | {len(traced)} | {seen('ProbeRtt')} | {seen('ProbeBw')} | "
                   f"{', '.join(f'{m} {n}' for m, n in sorted(at.items(), key=str))} | {plain} | {held} | {len(lost)}, {med(lost)} |")
    return "\n".join(out)


def f0_against(rows, base="WT", resamples=10_000):
    """Per arm, its F0 median minus `base`'s, with a 95 % percentile bootstrap interval (seeded): §15's first-image test."""
    f0 = {a: [r["F0"] for r in rows if r["arm"] == a and r.get("F0") is not None] for a in sorted({r["arm"] for r in rows})}
    if base not in f0:
        return ""
    rng = random.Random("late-quic-start §15")
    out = [f"\n| arm | F0 median − {base}'s, ms | 95 % interval |", "| --- | --- | --- |"]
    for arm, xs in f0.items():
        if arm == base or not xs:
            continue
        diffs = sorted(statistics.median(rng.choices(xs, k=len(xs))) - statistics.median(rng.choices(f0[base], k=len(f0[base])))
                       for _ in range(resamples))
        lo, hi = diffs[int(0.025 * resamples)], diffs[int(0.975 * resamples) - 1]
        out.append(f"| {arm} | {statistics.median(xs) - statistics.median(f0[base]):.1f} | {lo:.1f} to {hi:.1f} |")
    return "\n".join(out)


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 1) if xs else None


def main(paths):
    rows = [json.loads(l) for p in paths for l in open(p) if l.strip()]
    visits = [{"row": r, "start": r["start"], "client": r["start"]["client"], "server": r["start"]["server"],
               "mode": "slow" if r["F0"] >= SLOW_F0_MS else "fast"} for r in rows if r.get("start") and r.get("F0") is not None]
    by = {m: [v for v in visits if v["mode"] == m] for m in ("fast", "slow")}
    print("| arm | visits | slow (F0 >= %d ms) | F0 median fast | F0 median slow |\n| --- | --- | --- | --- | --- |" % SLOW_F0_MS)
    for arm in sorted({r["arm"] for r in rows}):
        f0 = [r["F0"] for r in rows if r["arm"] == arm and r.get("F0") is not None]
        slow = [x for x in f0 if x >= SLOW_F0_MS]
        print(f"| {arm} | {len(f0)} | {len(slow)} | {med(x for x in f0 if x < SLOW_F0_MS)} | {med(slow)} |")
    print(arm_modes(rows))
    print(f0_against(rows))
    print(f"\ntraced visits {len(visits)}: fast {len(by['fast'])}, slow {len(by['slow'])}\n")
    if min(len(by["fast"]), len(by["slow"])) < MIN_A_MODE:
        print(f"fewer than {MIN_A_MODE} visits in a mode: the modes cannot be split (§3)")
    print("| step, ms from the client's creation | fast median | slow median | slow − fast |\n| --- | --- | --- | --- |")
    steps = STEPS + [("frame 0 (F0, from the dial)", lambda r: r["row"]["F0"])]
    for name, f in steps:
        a, b = med(f(v) for v in by["fast"]), med(f(v) for v in by["slow"])
        print(f"| {name} | {a} | {b} | {None if a is None or b is None else round(b - a, 1)} |")
    print("\n| theory | fast with its mark | slow with its mark | shown (§3) |\n| --- | --- | --- | --- |")
    for k in "abcde":
        nf, ns = (sum(signature(v)[k] for v in by[m]) for m in ("fast", "slow"))
        shown = min(len(by["slow"]), len(by["fast"])) >= MIN_A_MODE and ns >= SHOWN_IN_SLOW * len(by["slow"]) and nf <= SHOWN_IN_FAST * len(by["fast"])
        print(f"| ({k}) | {nf} of {len(by['fast'])} | {ns} of {len(by['slow'])} | {'yes' if shown else 'no'} |")
    print("\n| round | arm | kind | mode | F0 | first in | server conn | first ack sample | ready | ask | first media | resent "
          "| largest sample to F0 | small window ms | client socket drops |")
    print("| --- " * 15 + "|")
    for v in visits:
        r, c, s = v["row"], v["client"], v["server"]
        print(f"| {r['round']} | {r['arm']} | {r['kind']} | {v['mode']} | {r['F0']:.0f} | {c.get('firstReceived')} | {s.get('connectionStart')} | "
              f"{(s.get('firstAck') or {}).get('latestMs')} | {c.get('ready')} | {c.get('askSent')} | {c.get('firstMedia')} | "
              f"{len(c.get('resent', []))} | {s.get('largestSampleMsBeforeFrame0')} | {s.get('smallWindowMsBeforeFrame0')} | "
              f"{r['counters']['clientUdp']['RcvbufErrors']} |")


if __name__ == "__main__":
    main(sys.argv[1:])
