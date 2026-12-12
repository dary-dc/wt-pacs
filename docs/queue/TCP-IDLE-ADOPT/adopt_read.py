#!/usr/bin/env python3
"""TCP-IDLE-ADOPT's rule (claude/tcp-idle-adopt:docs/transport/evidence/tcp-restart-after-idle.md §2): TCP-IDLE-CHECK's
idle_read.py with one change, the read-back checked on the switched containers only (server, web; the host stays 1), from
lab/host/idle-deploys.sh's switch.log. H2's sender is never switched: its E is the unswitched TCP control.

  adopt_read.py ROWS SWITCH_LOG
"""
import json
import random
import statistics
import sys

MARGIN_MS = 5_000
FLOOR = 0.02
RESAMPLES = 10_000
MIN_ROUNDS = 8
READINGS = ("C2a", "C2a5", "C2r")
# the near end of each predicted effect: "no change" refutes the theory only when the floor is narrower than it
PREDICTED_NEAR = {"C2a": 0.25, "C2a5": 0.45}
SWITCHED = ("server", "web")


def blocks(log_lines):
    """[(start_ms, end_ms, setting)] from toggle.sh's log: a block runs from one switch to the next (or the end line), and
    is kept only when every switched container read back its setting at both ends; and the blocks dropped for a read-back."""
    marks, reads = [], {}
    for line in log_lines:
        at, k, v, values = line.strip().split(",", 3)
        if not at.isdigit():
            continue  # a stop's trap can write before `date` answers: a line without its time places nothing
        read = dict(part.split("=") for part in values.split())
        held = all(read.get(s) == v for s in SWITCHED)
        if k.endswith("-read"):
            reads[k[:-5]] = held
        elif k != "restore":
            marks.append((int(at), v, k, held))
    spans = [(a, b) for a, b in zip(marks, marks[1:]) if a[2] != "end"]
    kept = [(a[0], b[0], a[1]) for a, b in spans if a[3] and reads.get(a[2], False)]
    return kept, len(spans) - len(kept)


def rounds(row_lines, spans):
    """{round: (setting, {arm: row})} for T2 rounds after round 0 that lie inside one block with MARGIN_MS at each end;
    and the count of rounds dropped for straddling."""
    by = {}
    for line in row_lines:
        if line.lstrip().startswith("h3 {"):
            r = json.loads(line.split("h3 ", 1)[1])
            if r["cell"] == "T2" and r["round"] > 0:
                by.setdefault(r["round"], {})[r["arm"]] = r
    kept, dropped = {}, 0
    for n, arms in sorted(by.items()):
        t0, t1 = min(r["t0"] for r in arms.values()), max(r["t1"] for r in arms.values())
        inside = [s for a, b, s in spans if a + MARGIN_MS <= t0 and t1 <= b - MARGIN_MS]
        if inside:
            kept[n] = (inside[0], arms)
        else:
            dropped += 1
    return kept, dropped


def ratios(kept, setting, arm, key):
    """X ÷ W of one reading over the rounds at one setting, a void or missing reading leaving its round out."""
    out = []
    for s, arms in kept.values():
        x, w = (arms.get(arm, {}).get(key) or {}), (arms.get("W", {}).get(key) or {})
        if s == setting and "ms" in x and "ms" in w and "void" not in x and "void" not in w:
            out.append(x["ms"] / w["ms"])
    return out


def interval(stat, samples, rng):
    draws = sorted(stat(*[[rng.choice(s) for _ in s] for s in samples]) for _ in range(RESAMPLES))
    return draws[int(0.025 * RESAMPLES)], draws[int(0.975 * RESAMPLES) - 1]


def effect(r0, r1, rng):
    """median(X ÷ W at 0) ÷ median(X ÷ W at 1) − 1, with its percentile bootstrap 95 % interval."""
    stat = lambda a, b: statistics.median(a) / statistics.median(b) - 1
    return stat(r0, r1), interval(stat, [r0, r1], rng)


def cost(r, rng):
    """median(X ÷ W) − 1 at one setting, with its interval (delivery-prior-art.md §8.1's reading)."""
    stat = lambda a: statistics.median(a) - 1
    return stat(r), interval(stat, [r], rng)


def verdict(lo, hi, m, words=("lower", "higher")):
    if hi < -m:
        return words[0]
    if lo > m:
        return words[1]
    if -m <= lo and hi <= m:
        return "no change"
    return "not decided"


def main(rows_path, log_path):
    spans, unread = blocks(open(log_path))
    kept, dropped = rounds(open(rows_path), spans)
    per = {s: sum(1 for v, _ in kept.values() if v == s) for s in ("0", "1")}
    print(f"blocks dropped for a read-back: {unread}; rounds kept: at 0 {per['0']}, at 1 {per['1']}; outside a kept block: {dropped}")
    for key in READINGS:
        rng = random.Random(1)
        p0, p1 = ratios(kept, "0", "WW", key), ratios(kept, "1", "WW", key)
        if min(len(p0), len(p1)) < MIN_ROUNDS:
            print(f"{key}: not decided (rounds: WW {len(p0)} at 0, {len(p1)} at 1)")
            continue
        pe, (plo, phi) = effect(p0, p1, rng)
        m = max(FLOOR, abs(plo), abs(phi))
        aa = {s: cost(p, rng) for s, p in (("0", p0), ("1", p1))}
        floors = {s: max(FLOOR, abs(lo), abs(hi)) for s, (_, (lo, hi)) in aa.items()}
        print(f"{key:5} WW placebo  E {pe:+7.1%} [{plo:+7.1%}, {phi:+7.1%}]  m {m:5.1%}"
              f"  A/A at 0 [{aa['0'][1][0]:+.1%}, {aa['0'][1][1]:+.1%}]  at 1 [{aa['1'][1][0]:+.1%}, {aa['1'][1][1]:+.1%}]")
        for arm in ("WS", "H2"):
            r0, r1 = ratios(kept, "0", arm, key), ratios(kept, "1", arm, key)
            if min(len(r0), len(r1)) < MIN_ROUNDS:
                print(f"{key:5} {arm}  not decided (rounds: {len(r0)} at 0, {len(r1)} at 1)")
                continue
            e, (lo, hi) = effect(r0, r1, rng)
            ev = verdict(lo, hi, m)
            costs = {s: cost(r, rng) for s, r in (("0", r0), ("1", r1))}
            cv = {s: verdict(c[1][0], c[1][1], floors[s], ("better", "worse")) for s, c in costs.items()}
            if key == "C2r":
                outcome = "the control: a fill, no idle before its ask"
            elif ev == "lower":
                outcome = "the idle cost goes away" if cv["0"] != "worse" else "the idle cost shrinks, part remains"
            elif ev == "no change" and m < PREDICTED_NEAR[key]:
                outcome = "not this setting"
            elif ev == "no change":
                outcome = f"not decided (floor {m:.0%} not under the predicted {PREDICTED_NEAR[key]:.0%})"
            else:
                outcome = f"{ev} at 0"
            print(f"{key:5} {arm} n {len(r0)}/{len(r1)}  E {e:+7.1%} [{lo:+7.1%}, {hi:+7.1%}] {ev:11}"
                  f"  {arm}÷W at 0 {costs['0'][0]:+.1%} [{costs['0'][1][0]:+.1%}, {costs['0'][1][1]:+.1%}] {cv['0']}"
                  f"  at 1 {costs['1'][0]:+.1%} [{costs['1'][1][0]:+.1%}, {costs['1'][1][1]:+.1%}] {cv['1']}  -> {outcome}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
