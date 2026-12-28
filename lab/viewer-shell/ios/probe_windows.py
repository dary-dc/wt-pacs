"""Each slow window's probe lateness against the server's sample gaps: docs/app/evidence/scheme-check-stops-short.md §The runner's stalls."""
import sys
import slow_sessions as ss

SAMPLE_MS = 250


def wakes(path):
    return [tuple(float(x) for x in line.split()) for line in open(path) if len(line.split()) == 2]


def longest_late(probe, a_ms, b_ms):
    """The probe's longest lateness, in ms, over wakes whose wait from due to wake meets [a_ms, b_ms]."""
    return max((late for t, late in probe if t - late <= b_ms and t >= a_ms), default=None)


def stalled(probe, x_ms, y_ms):
    """The ms of [x_ms, y_ms] the probe spent past due, and its wakes inside."""
    ms = sum(max(0, min(t, y_ms) - max(t - late, x_ms)) for t, late in probe)
    return ms, sum(1 for t, _ in probe if x_ms < t < y_ms)


def verdict(probe_ms, server_ms):
    if probe_ms is None:
        return "no probe"
    if server_ms <= 250:
        return "server on time"
    if probe_ms <= 100 or server_ms > probe_ms + 500:
        return "server"
    return "runner" if probe_ms > 500 else "unsettled"


def main():
    host = sys.argv[1]
    probe = wakes(f"{host}/probe.log")
    for sid, s in ss.sessions(f"{host}/path.jsonl", 0).items():
        w = ss.slowest(s)
        if not w:
            continue
        a, b = w[2]["unix_ms"], w[3]["unix_ms"]
        x, y = max(((x["unix_ms"], y["unix_ms"]) for x, y in zip(s, s[1:]) if a <= x["unix_ms"] < b), key=lambda g: g[1] - g[0])
        gap = y - x
        held, woke = stalled(probe, x, y)
        server_ms = gap - SAMPLE_MS
        p = longest_late(probe, a - SAMPLE_MS, b)
        print(f"path {sid}: window {a / 1000:.1f}..{b / 1000:.1f} ({(b - a) / 1000:.1f} s, {w[1] / 1e6:.2f} MB/s);"
              f" server's longest gap {gap} ms (late {server_ms} ms), probe's longest late {p} ms: {verdict(p, server_ms)};"
              f" probe past due {held:.0f} ms of that gap ({held / gap:.0%}), {woke} wakes in it")


if __name__ == "__main__":
    main()
