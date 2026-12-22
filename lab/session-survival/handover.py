#!/usr/bin/env python3
"""A phone's network switched under a live WebTransport session: does the session move, or die and get re-dialled, and
how long does the reader wait. docs/transport/evidence/connection-migration.md §5. Standard library only.

  handover.py run --base URL --out rows.jsonl [--rounds 4] [--arms built] [--seed N] [--fill 60] [--pace 500]
                  [--to-mobile-at 8] [--to-wifi-at 20] [--settle 20]
  handover.py summary rows.jsonl path-rows.jsonl [h3-rows.jsonl]

`run` drives Chrome on the phone over adb; `summary` joins its rows with the server's path rows
(WTPACS_PATH_TELEMETRY_PATH) by wall clock and prints one line a round, an outcome a switch; with http3-get's rows, the
HTTP/3 fetch beside the fill as well (docs/transport/evidence/http3-switch.md).
"""
import argparse
import json
import os
import random
import statistics
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "phone"))
import devtools  # noqa: E402

NOW = "performance.timeOrigin + performance.now()"
IN_FLIGHT_MS = 2000  # an ask this long before the switch may still have bytes on the wire when it comes
CLOCK_SLACK_MS = 2000  # the phone's clock (switches) may lead the host's (moves) by this much; docs §5


def wifi(adb, on):
    subprocess.run([adb, "shell", "cmd", "wifi", "set-wifi-enabled", "enabled" if on else "disabled"], check=True)


def ready(page):
    try:
        return devtools.evaluate(page, "!!globalThis.__wtpacsReady")
    except RuntimeError as e:
        if "execution context" in str(e):  # a new tab before its page has loaded
            return False
        raise


def one_round(adb, port, url, to_mobile_at, to_wifi_at, budget_s):
    tab = devtools.open_tab(port, url, adb)
    page = devtools.Page(tab["webSocketDebuggerUrl"])
    try:
        start = time.monotonic()
        while not ready(page):
            if time.monotonic() - start > 30:
                raise RuntimeError("the page never dialled")
            time.sleep(0.2)
        network = devtools.evaluate(page, "navigator.connection ? navigator.connection.type : null")
        switches = []
        for to, at_s in (("mobile", to_mobile_at), ("wifi", to_wifi_at)):
            time.sleep(max(0, start + at_s - time.monotonic()))
            switches.append({"to": to, "at": devtools.evaluate(page, NOW)})
            wifi(adb, to == "wifi")
        while not devtools.evaluate(page, "!!globalThis.__wtpacsDone"):
            if time.monotonic() - start > budget_s:
                return {"network": network, "switches": switches, "result": None}
            time.sleep(0.5)
        return {"network": network, "switches": switches, "result": devtools.evaluate(page, "globalThis.__wtpacsResult")}
    finally:
        wifi(adb, True)
        page.call("Page.close")


def arm_orders(arms, rounds, seed):
    """Each round's arms: shuffled by `seed` when given, else rotated by one a round."""
    rng = random.Random(seed)
    return [rng.sample(arms, len(arms)) if seed is not None else arms[r % len(arms):] + arms[:r % len(arms)]
            for r in range(rounds)]


def run(a):
    devtools.forward(a.adb, a.port)
    with open(a.out, "a") as out:
        for r, order in enumerate(arm_orders(a.arms.split(","), a.rounds, a.seed)):
            for arm in order:
                url = f"{a.base}/lab/session-survival/index.html?variant={arm}&fill={a.fill}&pace={a.pace}"
                began = time.time() * 1000
                row = one_round(a.adb, a.port, url, a.to_mobile_at, a.to_wifi_at, a.fill * a.pace / 1000 + 90)
                row.update({"round": r, "arm": arm, "began": began, "ended": time.time() * 1000})
                out.write(json.dumps(row) + "\n")
                out.flush()
                print(f"round {r} {arm}: network {row['network']}, "
                      f"{'done' if row['result'] else 'not done in budget'}", flush=True)
                time.sleep(a.settle)


def verdict(row, path_rows):
    """A round's outcome at each switch, over the sessions the round opened (a dead one's server half outlives its round
    by the idle timeout): `moved` (a session's address changed at the server, no re-dial), `died` (re-dialled),
    `kept` (neither: the switch did not reach the session); `void` for the whole round. A move before the first switch's
    span is listed, with its host time and session, in `unclaimed_moves`."""
    res = row["result"]
    if res is None or row["network"] not in (None, "wifi"):
        return {"outcomes": ["void"], "why": "not done" if res is None else f"started on {row['network']}"}
    first = {}
    for p in path_rows:
        first[p["session_id"]] = min(first.get(p["session_id"], p["unix_ms"]), p["unix_ms"])
    seen = {}
    for p in sorted(path_rows, key=lambda p: p["unix_ms"]):
        if row["began"] <= first[p["session_id"]] <= row["ended"] and p["unix_ms"] <= row["ended"]:
            seen.setdefault(p["session_id"], []).append(p)
    changes = [(b["unix_ms"], s) for s, r in seen.items() for a, b in zip(r, r[1:]) if a["remote"] != b["remote"]]
    at = [s["at"] for s in row["switches"]]
    ends = at[1:] + [float("inf")]
    switches = []
    for s, start, end in zip(row["switches"], at, ends):
        redials = sum(start <= t < end for t in res["resumedAt"])
        moved = sorted({sid for t, sid in changes if start - CLOCK_SLACK_MS <= t < end - CLOCK_SLACK_MS})
        waits = [f["at"] - f["askedAt"] for f in res["frames"]
                 if start - IN_FLIGHT_MS <= f["askedAt"] < end - IN_FLIGHT_MS]
        switches.append({
            "to": s["to"],
            "outcome": "died" if redials else "moved" if moved else "kept",
            "moved_sessions": moved,
            "redials": redials,
            "longest_wait_ms": round(max(waits)) if waits else None,
        })
    unclaimed = sorted([t, sid] for t, sid in changes if t < at[0] - CLOCK_SLACK_MS)
    before = [f["at"] - f["askedAt"] for f in res["frames"] if f["askedAt"] < at[0] - IN_FLIGHT_MS]
    return {
        "outcomes": [s["outcome"] for s in switches],
        "sessions": len(seen),
        "failed": len(res["failures"]),
        "wait_before_ms": round(statistics.median(before)) if before else None,
        "unclaimed_moves": unclaimed,
        "switches": switches,
    }


def h3_verdict(row, h3_rows):
    """The HTTP/3 fetch beside the fill at each switch: `ended` before it, `failed` in error before the next switch, else
    `carried`, with the parts of the body that landed after it; `moves` are the peer-address changes at the server, in the
    switch's span, of the connections that took a request in the round (Chromium reuses one across rounds); `void` the
    whole round when not read."""
    res = row["result"]
    h3 = res and res.get("h3")
    if not h3 or row["network"] not in (None, "wifi"):
        return {"h3": "void"}
    asked = {p["conn"] for p in h3_rows if "request" in p and row["began"] <= p["unix_ms"] <= row["ended"]}
    peers = {}
    for p in sorted((p for p in h3_rows if "remote" in p and p["conn"] in asked), key=lambda p: p["unix_ms"]):
        peers.setdefault(p["conn"], []).append(p)
    changes = [b["unix_ms"] for r in peers.values() for a, b in zip(r, r[1:])]
    at = [s["at"] for s in row["switches"]]
    switches = []
    for s, start, end in zip(row["switches"], at, at[1:] + [row["ended"] + CLOCK_SLACK_MS]):
        after = [b for t, b in h3["parts"] if t >= start]
        outcome = "ended" if h3["endedAt"] < start else "failed" if h3["error"] and h3["endedAt"] < end else "carried"
        switches.append({"to": s["to"], "h3": outcome, "parts_after": len(after),
                         "moves": sum(start - CLOCK_SLACK_MS <= t < end - CLOCK_SLACK_MS for t in changes)})
    return {"h3_bytes": h3["bytes"], "h3_error": h3["error"], "h3_connections": len(peers), "h3_switches": switches}


def summary(a):
    rows = [json.loads(l) for l in open(a.rows) if l.strip()]
    path_rows = [json.loads(l) for l in open(a.path_rows) if l.strip()]
    h3_rows = [json.loads(l) for l in open(a.h3_rows) if l.strip()] if a.h3_rows else None
    for row in rows:
        h3 = h3_verdict(row, h3_rows) if h3_rows is not None else {}
        print(json.dumps({"round": row["round"], "arm": row["arm"], **verdict(row, path_rows), **h3}))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--adb", default=os.path.expanduser("~/opt/platform-tools/adb"))
    ap.add_argument("--port", type=int, default=9222)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--base", required=True, help="the static host the phone reaches on both networks")
    r.add_argument("--out", required=True)
    r.add_argument("--rounds", type=int, default=4)
    r.add_argument("--arms", default="built", help="comma-separated; an arm may add query flags: built&change=recycle")
    r.add_argument("--seed", type=int)
    r.add_argument("--fill", type=int, default=60)
    r.add_argument("--pace", type=int, default=500, help="ms between asks")
    r.add_argument("--to-mobile-at", type=float, default=8, help="s after the dial")
    r.add_argument("--to-wifi-at", type=float, default=20, help="s after the dial")
    r.add_argument("--settle", type=float, default=20, help="s for Wi-Fi to come back between rounds")
    s = sub.add_parser("summary")
    s.add_argument("rows")
    s.add_argument("path_rows")
    s.add_argument("h3_rows", nargs="?", help="http3-get's stdout")
    a = ap.parse_args(argv)
    run(a) if a.cmd == "run" else summary(a)


if __name__ == "__main__":
    main()
