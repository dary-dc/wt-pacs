"""Each slow window's share past due of the server's two tickers over its longest sample gap: docs/app/evidence/scheme-check-stops-short.md §The server's own tickers."""
import sys
import slow_sessions as ss
from probe_windows import SAMPLE_MS, stalled

LATE_MS = 500
PERIOD_MS = 50
HELD, ON_TIME = 0.5, 0.2


def ticks(path):
    rows = {"thread": [], "task": []}
    for line in open(path):
        f = line.split()
        if len(f) == 3 and f[2] in rows:
            rows[f[2]].append((float(f[0]), float(f[1])))
    return rows


def busy(wakes, x_ms, y_ms):
    """The ms of [x_ms, y_ms] a ticker spent past due or outside its sleep: [previous wake, due − PERIOD_MS] with [due, wake]."""
    spans = []
    for (p, _), (t, late) in zip(wakes, wakes[1:]):
        spans += [(p, t - late - PERIOD_MS), (t - late, t)]
    spans = sorted((max(a, x_ms), min(b, y_ms)) for a, b in spans if min(b, y_ms) > max(a, x_ms))
    ms, end = 0, x_ms
    for a, b in spans:
        ms += max(0, b - max(a, end))
        end = max(end, b)
    return ms


def verdict(server_late_ms, thread, task):
    if server_late_ms <= LATE_MS:
        return "server on time"
    if thread >= HELD:
        return "runner"
    if thread < ON_TIME and task >= HELD:
        return "runtime"
    if thread < ON_TIME and task < ON_TIME:
        return "sampler"
    return "unsettled"


def run_verdict(calls):
    late = [c for c in calls if c != "server on time"]
    for c in ("runner", "runtime", "sampler"):
        if late and calls.count(c) >= 2 and calls.count(c) * 3 >= len(late) * 2:
            return c
    return "unsettled"


def main():
    host = sys.argv[1]
    t = ticks(f"{host}/ticks.log")
    calls = []
    for sid, s in ss.sessions(f"{host}/path.jsonl", 0).items():
        w = ss.slowest(s)
        if not w:
            continue
        a, b = w[2]["unix_ms"], w[3]["unix_ms"]
        x, y = max(((x["unix_ms"], y["unix_ms"]) for x, y in zip(s, s[1:]) if a <= x["unix_ms"] < b), key=lambda g: g[1] - g[0])
        gap = y - x
        share = {k: stalled(v, x, y)[0] / gap for k, v in t.items()}
        calls.append(verdict(gap - SAMPLE_MS, share["thread"], share["task"]))
        print(f"path {sid}: window {a / 1000:.1f}..{b / 1000:.1f}; server's longest gap {gap} ms (late {gap - SAMPLE_MS} ms);"
              f" past due: thread {share['thread']:.0%}, task {share['task']:.0%}: {calls[-1]};"
              f" past due or outside its sleep: thread {busy(t['thread'], x, y) / gap:.0%}")
    for k, v in t.items():
        span = (v[-1][0] - v[0][0]) if len(v) > 1 else 0
        held = stalled(v, v[0][0], v[-1][0])[0] if len(v) > 1 else 0
        out = busy(v, v[0][0], v[-1][0]) if len(v) > 1 else 0
        print(f"{k}: {len(v)} wakes in {span / 1000:.0f} s, past due {held / span if span else 0:.0%} of the run,"
              f" past due or outside its sleep {out / span if span else 0:.0%}")
    print(f"run: {run_verdict(calls)} ({', '.join(f'{c} {calls.count(c)}' for c in sorted(set(calls)))})")


if __name__ == "__main__":
    main()
