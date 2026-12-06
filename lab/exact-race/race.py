"""C at its best against A at its best, per cell, load and press: lab/exact-race/README.md §The race.

usage: python3 race.py ROWS.jsonl ...   (rows of lab/exact-levers/run.mjs with arms pauseIw and Cpause)
"""
import json
import pathlib
import random
import re
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "exact-levers"))
from floors import IW, WIDE, during, transfer  # noqa: E402

F, IN_FLIGHT = 2_148_202, 1_878_348
A, C = "pauseIw", "Cpause"
STAGES = {
    "total": lambda r: r["label"] - r["press"],
    "wire": lambda r: r["stamps"]["lastByte"] - r["stamps"]["ask"],
    "viewDone": lambda r: r["viewDoneMs"],
}


def floors(link, when, order):
    """The wire floor, s, of A at its best and of C at its best. A deep queue is empty at press 1 (it comes at the jump,
    after 1 s of quiet) and full at press 2 during (after the refill's first frame): lab/exact-race/README.md §Floors."""
    m = re.search(r"--rate-kbit (\d+) --delay-ms (\d+) --queue-ms (\d+)", link)
    rate, rtt, queue = int(m[1]) * 1e3 / 8, 2 * int(m[2]) / 1e3, int(m[3]) / 1e3
    loaded = rtt + (queue if queue <= 0.02 or (when, order) == ("during", 2) else 0)
    if when == "rest":
        return (rtt + (transfer(F, rate, rtt, WIDE) if order == 1 else F / rate), rtt + F / rate)
    return (during(F, IN_FLIGHT, rate, loaded, WIDE if order == 1 else float("inf")), loaded + F / rate)


def paired(diffs, draws=2000):
    rng = random.Random(1)
    meds = sorted(statistics.median(rng.choices(diffs, k=len(diffs))) for _ in range(draws))
    return statistics.median(diffs), meds[int(0.025 * draws)], meds[int(0.975 * draws) - 1]


def main(paths):
    rows = [json.loads(line) for p in paths for line in open(p) if line.strip()]
    good = [r for r in rows if not r.get("error") and r.get("exact") is True]
    print(f"{len(rows)} rows, {len(rows) - len(good)} failed or not exact\n")
    print("| link | load · press | n | A best total | C best total | Δ total C − A [95 %] | Δ % | rule | A wire ÷ floor | "
          "C wire ÷ floor | Δ view done C − A [95 %] |")
    print("| --- | --- | ---: | ---: | ---: | --- | ---: | --- | ---: | ---: | --- |")
    keys = sorted({(r["link"], r["when"], r["order"]) for r in good}, key=lambda k: (k[0], k[1] != "during", k[2]))
    for link, when, order in keys:
        cell = [r for r in good if (r["link"], r["when"], r["order"]) == (link, when, order)]
        by = {arm: {r["round"]: r for r in cell if r["arm"] == arm} for arm in (A, C)}
        rounds = sorted(set(by[A]) & set(by[C]))
        if not rounds:
            continue
        med = {s: {arm: statistics.median(f(by[arm][k]) for k in rounds) for arm in (A, C)} for s, f in STAGES.items()}
        d, lo, hi = paired([STAGES["total"](by[C][k]) - STAGES["total"](by[A][k]) for k in rounds])
        dv = paired([STAGES["viewDone"](by[C][k]) - STAGES["viewDone"](by[A][k]) for k in rounds])
        a_total = med["total"][A]
        ok = hi < -0.2 * a_total if when == "during" else hi <= 20
        fa, fc = floors(link, when, order)
        name = re.sub(r"--rate-kbit (\d+) --delay-ms (\d+) --queue-ms (\d+)",
                      lambda m: f"{int(m[1]) // 1000} Mbit/s, {2 * int(m[2])} ms, {m[3]} ms", link).replace(" --loss ", ", loss % ")
        print(f"| {name} | {when} · {order} | {len(rounds)} | {a_total:.0f} | {med['total'][C]:.0f} | {d:+.0f} [{lo:+.0f}, {hi:+.0f}] | "
              f"{100 * d / a_total:+.0f} | {'pass' if ok else 'fail'} | {med['wire'][A] / 1e3 / fa:.2f} | "
              f"{med['wire'][C] / 1e3 / fc:.2f} | {dv[0]:+.0f} [{dv[1]:+.0f}, {dv[2]:+.0f}] |")


if __name__ == "__main__":
    main(sys.argv[1:])
