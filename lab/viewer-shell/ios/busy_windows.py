"""Each slow window read against the server's reference thread (its stalls), its runtime's busy time and `append_row`'s own time:
docs/app/evidence/scheme-check-stops-short.md §The runtime's busy time."""
import statistics
import sys
import slow_sessions as ss
from probe_windows import SAMPLE_MS

PERIOD_MS = 50
ON_TIME_MS = 5
LATE_MS = 500
HELD, ON_TIME = 0.5, 0.2
LONG_WRITE_MS = 250
BUSY = 0.8
TICKERS = ("thread", "task")


def log(path):
    """{name: [(unix ms, value)]} of every three-field line."""
    rows = {}
    for line in open(path):
        f = line.split()
        if len(f) == 3:
            rows.setdefault(f[2], []).append((float(f[0]), float(f[1])))
    return rows


def overlap(a, b, x, y):
    return max(0.0, min(b, y) - max(a, x))


def held(wakes, x, y):
    """The share of [x, y] a ticker was not asleep: past due or outside its sleep (each sleep is the PERIOD_MS before its due)."""
    asleep = sum(overlap(t - late - PERIOD_MS, t - late, x, y) for t, late in wakes)
    return 1 - asleep / (y - x)


def stalled(stalls, x, y):
    """The share of [x, y] the reference, which never sleeps, spent between two clock reads at least 2 ms apart."""
    return sum(overlap(t - ms, t, x, y) for t, ms in stalls) / (y - x)


def longest_write(writes, x, y):
    return max((overlap(t - ms, t, x, y) for t, ms in writes), default=0.0)


def busiest_worker(rows, x, y):
    """The highest share of [x, y] one runtime worker was busy, each sample spreading its ms over the 250 ms before it."""
    shares = [sum(ms * overlap(t - SAMPLE_MS, t, x, y) / SAMPLE_MS for t, ms in v) / (y - x)
              for k, v in rows.items() if k.startswith("busy")]
    return max(shares, default=None)


def background(wakes):
    """The share of the run a ticker was not asleep, and the share of its wakes on time."""
    on_time = sum(1 for _, late in wakes if late < ON_TIME_MS) / len(wakes)
    return held(wakes, wakes[0][0], wakes[-1][0]), on_time


def run_span(rows):
    """The reference's first and last 250 ms busy read: the span it ran."""
    reads = rows.get("busy0", [])
    return (reads[0][0], reads[-1][0]) if len(reads) > 1 else None


def cause(write_ms, busy):
    if write_ms >= LONG_WRITE_MS:
        return "long write"
    if busy is not None and busy >= BUSY:
        return "busy worker"
    return "neither named"


def verdict(server_late_ms, reference, task, write_ms, busy):
    if server_late_ms <= LATE_MS:
        return "server on time"
    if reference >= HELD:
        return "runner"
    if reference < ON_TIME and task >= HELD:
        return f"runtime: {cause(write_ms, busy)}"
    if reference < ON_TIME and task < ON_TIME:
        return f"sampler: {cause(write_ms, busy)}"
    return "unsettled"


def run_verdict(calls):
    late = [c for c in calls if c != "server on time"]
    for c in ("runner", "runtime", "sampler"):
        n = sum(1 for k in late if k.startswith(c))
        if n >= 2 and n * 3 >= len(late) * 2:
            return c
    return "unsettled"


def main():
    host = sys.argv[1]
    rows = log(f"{host}/ticks.log")
    span = run_span(rows)
    stalls = rows.get("stall", [])
    for k in TICKERS:
        if rows.get(k):
            share, on_time = background(rows[k])
            late = statistics.median(v for _, v in rows[k])
            print(f"{k}: {len(rows[k])} wakes, median {late:.0f} ms late, on time {on_time:.0%} of wakes, not asleep {share:.0%} of the run")
    print(f"qos: {[v for _, v in rows.get('qos', [])]} (0: user-interactive)")
    if span is None:
        print("run: no reference (decides nothing)")
        return
    background_share = stalled(stalls, *span)
    print(f"reference: {len(stalls)} stalls, longest {max((v for _, v in stalls), default=0):.0f} ms, stalled {background_share:.0%} of the run")
    if background_share >= ON_TIME:
        print("run: reference not on time (decides nothing)")
        return
    calls = []
    for sid, s in ss.sessions(f"{host}/path.jsonl", 0).items():
        w = ss.slowest(s)
        if not w:
            continue
        a, b = w[2]["unix_ms"], w[3]["unix_ms"]
        x, y = max(((x["unix_ms"], y["unix_ms"]) for x, y in zip(s, s[1:]) if a <= x["unix_ms"] < b), key=lambda g: g[1] - g[0])
        share = {"reference": stalled(stalls, x, y)} | {k: held(rows[k], x, y) for k in TICKERS if rows.get(k)}
        write_ms, busy = longest_write(rows.get("append_row", []), x, y), busiest_worker(rows, x, y)
        calls.append(verdict(y - x - SAMPLE_MS, share["reference"], share["task"], write_ms, busy))
        print(f"path {sid}: gap {y - x:.0f} ms at {x / 1000:.1f}; stalled or not asleep: "
              + ", ".join(f"{k} {v:.0%}" for k, v in share.items())
              + f"; longest write {write_ms:.0f} ms; busiest worker {'-' if busy is None else f'{busy:.0%}'}: {calls[-1]}")
    print(f"run: {run_verdict(calls)} ({', '.join(f'{c} {calls.count(c)}' for c in sorted(set(calls)))})")


if __name__ == "__main__":
    main()
