#!/usr/bin/env python3
"""The restart after idle against its parent: per variant, link, cell, loss and arm, the stop's wait and the down queue's
overflow after the restart. docs/transport/evidence/restart-after-idle.md

  python3 lab/restart-after-idle/read.py ROWS_DIR
"""
import gzip, json, os, statistics, sys

ROWS = sys.argv[1]
WINDOW_NS = 400_000_000
LATE_MS = 1590  # r40 FLICK: the p50 stop of both arms (~1516) plus most of a round trip


def restart(raw):
    """The end of the idle before the gesture (the idle before the gesture), the peak queued and the overflow
    drops in the 400 ms from it and in the 2 s from it; None without the relay's logs."""
    try:
        q = [tuple(map(int, l.split()[:2])) for l in gzip.open(f"{raw}/queue.log.gz", "rt")]
        drops = [int(l.split()[0]) for l in open(f"{raw}/drops.log") if l.strip()]
    except OSError:
        return None
    if len(q) < 1000:
        return None
    # The first silence over a second followed by a flight; the closing's probes back off in silences of their own.
    i = next((i for i in range(1, len(q) - 1000) if q[i][0] - q[i - 1][0] > 1e9), None)
    if i is None:
        return None
    t0 = q[i][0]
    peak = max(b for t, b in q[i:] if t - t0 < WINDOW_NS)
    return peak, sum(t0 <= d < t0 + WINDOW_NS for d in drops), sum(t0 <= d < t0 + 5 * WINDOW_NS for d in drops)


cells = {}
for variant in ("m-par", "m-fix"):
    for line in open(os.path.join(ROWS, f"{variant}.jsonl")):
        r = json.loads(line)
        loss = r["loss"].split("--loss ")[1].split()[0] if r["loss"] else "0"
        key = (r["link"], r["cell"], loss, r["arm"], variant)
        raw = os.path.join(ROWS, "raw", f"{r['cell']}-{r['link']}-{loss}-{r['round']}-{r['arm']}-{variant}")
        cells.setdefault(key, []).append((r, restart(raw)))

print("link cell loss arm variant | visits | stop p50 ms (steps[-1]) | late | overflowed in 400 ms | in 2 s | peak kB p50 (max)")
for key in sorted(cells):
    vs = cells[key]
    stops = [r["steps"][-1] for r, _ in vs if r.get("steps") and not r.get("stepError") and not r.get("error")]
    rs = [x for _, x in vs if x]
    late = f"{sum(s > LATE_MS for s in stops)}/{len(stops)}" if key[:2] == ("r40", "FLICK") else "-"
    peaks = [p for p, _, _ in rs]
    print(" ".join(key), "|", len(vs), "|", round(statistics.median(stops)) if stops else "-", "|", late, "|",
          f"{sum(a > 0 for _, a, _ in rs)}/{len(rs)}", "|", f"{sum(b > 0 for _, _, b in rs)}/{len(rs)}", "|",
          f"{round(statistics.median(peaks) / 1000)} ({round(max(peaks) / 1000)})" if peaks else "-")

print("\nr40 visits late or dropping in the 2 s: variant round loss arm | stop ms | packets queued in the 400 ms | drops, first and last ms")
for key in sorted(k for k in cells if k[0] == "r40"):
    for r, x in cells[key]:
        raw = os.path.join(ROWS, "raw", f"{r['cell']}-r40-{key[2]}-{r['round']}-{r['arm']}-{key[4]}")
        if not os.path.exists(f"{raw}/queue.log.gz"):
            continue
        q = [tuple(map(int, l.split()[:2])) for l in gzip.open(f"{raw}/queue.log.gz", "rt")]
        i = next(i for i in range(1, len(q) - 1000) if q[i][0] - q[i - 1][0] > 1e9)
        t0 = q[i][0]
        sent = sum(t - t0 < WINDOW_NS for t, _ in q[i:])
        ds = [round((int(l.split()[0]) - t0) / 1e6) for l in open(f"{raw}/drops.log") if l.strip()]
        ds = [d for d in ds if 0 <= d < 2000]
        if r["steps"][-1] > LATE_MS or ds:
            print(key[4], r["round"], key[2], key[3], "|", r["steps"][-1], "|", sent, "|", len(ds), ds[:1], ds[-1:])
