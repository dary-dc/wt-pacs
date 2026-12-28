"""Each sampler step of 100 ms or more read against every clock beside it, in the server and outside it:
docs/app/evidence/scheme-check-stops-short.md §The sampler's hand-off."""
import random
import statistics
import sys
from busy_windows import TICKERS, held, log, stalled
from probe_windows import wakes

SLOW_MS = 100
STEPS = ("append_row", "row_write")
BASE_MS = 140
BASE_DRAWS = 5000


def shares(rows, probe, x, y):
    """The share of [x, y] each clock was not run: the reference stalled; the tickers and the probe not asleep."""
    return {"reference": stalled(rows["stall"], x, y)} | {k: held(rows[k], x, y) for k in TICKERS} | {"probe": held(probe, x, y)}


def main(host):
    rows, probe = log(f"{host}/ticks.log"), wakes(f"{host}/probe.log")
    cpu = sorted(int(line.split()[0]) for line in open(f"{host}/cpu.log") if line[:1].isdigit())
    print("step, ms, ending unix ms | share not run | cpu.log's seconds around it")
    for step in STEPS:
        for t, ms in rows[step]:
            if ms >= SLOW_MS:
                s = " ".join(f"{k} {v:.0%}" for k, v in shares(rows, probe, t - ms, t).items())
                before = max((c for c in cpu if c <= t // 1000), default=0)
                after = min((c for c in cpu if c > t // 1000), default=0)
                print(f"{step} {ms} {t:.0f} | {s} | {before} to {after} ({after - before} s)")
    x0 = max(rows["stall"][0][0], rows["thread"][0][0], rows["task"][0][0], probe[0][0])
    y0 = min(rows["stall"][-1][0], rows["thread"][-1][0], rows["task"][-1][0], probe[-1][0]) - BASE_MS
    draws = random.Random(1)
    base = [shares(rows, probe, x, x + BASE_MS) for x in (draws.uniform(x0, y0) for _ in range(BASE_DRAWS))]
    print(f"base, {BASE_DRAWS} random {BASE_MS} ms windows: mean share not run, and windows at 50 % or more")
    for k in base[0]:
        v = [b[k] for b in base]
        print(f"  {k}: {statistics.mean(v):.0%}, {sum(s >= 0.5 for s in v) / len(v):.0%}")
    handoffs = [ms for _, ms in rows["append_row"]]
    print(f"append_row: {len(handoffs)} rows, median {statistics.median(handoffs)} ms, at 10 ms or more {sum(ms >= 10 for ms in handoffs)}")
    gaps = sorted(b - a for a, b in zip(cpu, cpu[1:]))
    print(f"cpu.log: median gap {gaps[len(gaps) // 2]} s, longest {gaps[-3:]}")


if __name__ == "__main__":
    main(sys.argv[1])
