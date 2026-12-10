#!/usr/bin/env python3
"""The HTTP/3 comparison's rule, fixed before any row (docs/transport/delivery-prior-art.md §8.1 §Rule; §8.2's C3, C4 and T0-T2 bases
and floors), applied to h3.mjs's `h3 {…}` lines: one file a run, each run read alone, a verdict holding only if every run gives it.

  h3_read.py RUN [RUN ...]
"""
import json
import random
import statistics
import sys

# reading: (X's cell, arm, key, field), (its base's cell, arm, key, field), the A/A that sets its floor
READINGS = {
    "C0": (("C0", "S", "C0", "ms"), ("C0", "W", "C0", "ms"), "C2r"),
    "C1f": (("C1", "Sf", "C1f", "ms"), ("C1", "W", "C1f", "ms"), "C1f"),
    "C1e": (("C1", "Se", "C1e", "ms"), ("C1", "W", "C1f", "ms"), "C1f"),
    "C1x": (("C1", "Sf", "C1x", "ms"), ("C1", "W", "C1x", "ms"), "C2r"),
    "C2r": (("C2", "Sr", "C2r", "ms"), ("C2", "W", "C2r", "ms"), "C2r"),
    "C2r frame 0": (("C2", "Sr", "C2r", "frame0Ms"), ("C2", "W", "C2r", "frame0Ms"), "C2r frame 0"),
    "C2f": (("C2", "Sf", "C2f", "ms"), ("C2", "W", "C2r", "ms"), "C2r"),
    "C2f frame 0": (("C2", "Sf", "C2f", "frame0Ms"), ("C2", "W", "C2r", "frame0Ms"), "C2r frame 0"),
    "C2a": (("C2", "Sr", "C2a", "ms"), ("C2", "W", "C2a", "ms"), "C2r"),
    **{f"C3 {what} {arm}÷W": (("C3", arm, key, field), ("C3", "W", key, field), f"C3 {what}")
       for arm in ("Sa", "Sb") for what, key, field in (("ask", "C3ask", "ms"), ("fill", "C3fill", "ms"),
                                                        ("frame 0", "C3fill", "frame0Ms"))},
    "C4 fill Sf÷W": (("C4", "Sf", "C4", "ms"), ("C4", "W", "C4", "ms"), "C3 fill"),
    "C4 frame 0 K1÷W": (("C4", "K1", "C4", "frame0Ms"), ("C4", "W", "C4", "frame0Ms"), "C3 frame 0"),
    **{f"C4 {what} {arm}÷Sf": (("C4", arm, "C4", field), ("C4", "Sf", "C4", field), f"C3 {what}")
       for arm in ("K1", "K4", "g4") for what, field in (("fill", "ms"), ("frame 0", "frame0Ms"))},
    **{f"{cell} {what} {arm}÷W": ((cell, arm, key, field), (cell, "W", key, field), floor)
       for arm in ("WS", "H2") for cell, what, key, field, floor in (
           ("T0", "C0", "C0", "ms", "T2 C2r"), ("T1", "C1f", "C1f", "ms", "T1 C1f"), ("T1", "C1x", "C1x", "ms", "T2 C2r"),
           ("T2", "C2r", "C2r", "ms", "T2 C2r"), ("T2", "C2r frame 0", "C2r", "frame0Ms", "T2 C2r frame 0"),
           ("T2", "C2a", "C2a", "ms", "T2 C2r"), ("T2", "C2a5", "C2a5", "ms", ("T2 C2r", "T2 C2a")))},
}
# the A/A: WW ÷ W of (cell, key, field)
AA = {"C1f": ("C1", "C1f", "ms"), "C2r": ("C2", "C2r", "ms"), "C2r frame 0": ("C2", "C2r", "frame0Ms"),
      "C3 ask": ("C3", "C3ask", "ms"), "C3 fill": ("C3", "C3fill", "ms"), "C3 frame 0": ("C3", "C3fill", "frame0Ms"),
      "T1 C1f": ("T1", "C1f", "ms"), "T2 C2r": ("T2", "C2r", "ms"), "T2 C2r frame 0": ("T2", "C2r", "frame0Ms"),
      "T2 C2a": ("T2", "C2a", "ms")}
FLOOR = 0.02
RESAMPLES = 10_000
MAX_VOID = 2
DELIVERY = ["C1f", ("C2r", "C2f"), "C1x", "C2a"]


def rows(lines):
    """Each check's row but the warm-up round's."""
    found = [json.loads(line.split("h3 ", 1)[1]) for line in lines if line.lstrip().startswith("h3 {")]
    return [r for r in found if r["round"] > 0]


def value(rows, cell, arm, key, field):
    """{round: ms, or None when void or missing} of one arm's reading, and {round: RcvbufErrors rose}."""
    got, drops = {}, {}
    for r in rows:
        if r["cell"] == cell and r["arm"] == arm:
            reading = r.get(key) or {}
            got[r["round"]] = reading.get(field) if "void" not in reading and "void" not in r else None
            drops[r["round"]] = r.get("rcvbufErrors", 0) > 0
    return got, drops


def interval(ratios, seed=1):
    """The median of R - 1 and its 95 % bootstrap interval over rounds (10 000 resamples, seeded)."""
    rng = random.Random(seed)
    meds = sorted(statistics.median(rng.choices(ratios, k=len(ratios))) - 1 for _ in range(RESAMPLES))
    return statistics.median(ratios) - 1, meds[int(0.025 * RESAMPLES)], meds[int(0.975 * RESAMPLES) - 1]


def verdict(lo, hi, m):
    if hi < -m:
        return "S better"
    if lo > m:
        return "S worse"
    if -m <= lo and hi <= m:
        return "tie"
    return "not decided"


def paired(x, w):
    rounds = sorted(r for r in x if x[r] is not None and w.get(r) is not None)
    return [x[r] / w[r] for r in rounds]


def read_run(rs):
    """Each reading's n, median, interval, floor and verdict for one run."""
    out, aa = {}, {}
    for name, (cell, key, field) in AA.items():
        w, _ = value(rs, cell, "W", key, field)
        ww, _ = value(rs, cell, "WW", key, field)
        if paired(ww, w):
            aa[name] = interval(paired(ww, w))
    for name, ((cell, arm, key, field), (wcell, warm, wkey, wfield), floor_of) in READINGS.items():
        x, x_drops = value(rs, cell, arm, key, field)
        w, w_drops = value(rs, wcell, warm, wkey, wfield)
        if not x:
            continue
        voids = {"S": sum(v is None for v in x.values()), "W": sum(v is None for v in w.values())}
        floors = [f for f in (floor_of if isinstance(floor_of, tuple) else (floor_of,)) if f in aa]
        m = max([FLOOR] + [abs(e) for f in floors for e in aa[f][1:]])
        row = {"n": len(paired(x, w)), "void": voids, "m": m, "aa": aa.get(floors[0]) if floors else None}
        if max(voids.values()) > MAX_VOID or not row["n"]:
            row["verdict"] = "no verdict (void rounds)"
        else:
            row["median"], row["lo"], row["hi"] = interval(paired(x, w))
            row["verdict"] = verdict(row["lo"], row["hi"], m)
        if sum(x_drops.values()) > sum(w_drops.values()):
            row["client_bound"] = True
        out[name] = row
    return out


def held(runs, name):
    """The verdict every run gives, or "not decided"."""
    said = {r[name]["verdict"] for r in runs if name in r}
    return said.pop() if len(said) == 1 and all(name in r for r in runs) else "not decided"


def answer(runs):
    """The owner's question: as well when S ties or wins every delivery reading in every run, worse when any is worse."""
    verdicts = []
    for item in DELIVERY:
        names = item if isinstance(item, tuple) else (item,)
        got = [held(runs, n) for n in names]
        verdicts.append(next((v for v in got if v in ("tie", "S better")), "S worse" if "S worse" in got else "not decided"))
    if any(v == "S worse" for v in verdicts):
        return "does worse"
    return "does as well" if all(v in ("tie", "S better") for v in verdicts) else "not decided"


def main(paths):
    runs = []
    for p in paths:
        with open(p) as f:
            runs.append(read_run(rows(f)))
        print(f"# {p}")
        for name, r in runs[-1].items():
            stat = f"{r['median']:+.1%} [{r['lo']:+.1%}, {r['hi']:+.1%}]" if "median" in r else "-"
            print(f"{name:22} n {r['n']:2}  X÷base−1 {stat:26} m {r['m']:.1%}  void S {r['void']['S']} W {r['void']['W']}  "
                  f"{r['verdict']}{'  client-bound' if r.get('client_bound') else ''}")
    if any("C2r" in r for r in runs):
        print(f"HTTP/3 delivery from a browser {answer(runs)} on this path ({len(runs)} runs)")


if __name__ == "__main__":
    main(sys.argv[1:])
