#!/usr/bin/env python3
"""A phone's network switched under a live WebTransport session: does the session move, or die and get re-dialled, and
how long does the reader wait. docs/transport/evidence/connection-migration.md §5. Standard library only.

  handover.py run --base URL --out rows.jsonl [--rounds 4] [--arms built,fetch,fetch-fill] [--seed N] [--fill 60]
                  [--pace 500] [--series usb_cine] [--fetch-origin URL] [--to-mobile-at 8] [--to-wifi-at 20] [--settle 20]
  handover.py summary rows.jsonl path-rows.jsonl [h3-rows.jsonl]
  handover.py fetch-summary rows.jsonl access.log error.log
  handover.py lab-get-summary rows.jsonl lab-get-rows.jsonl
  handover.py trial rows.jsonl path-rows.jsonl lab-get-rows.jsonl [--drops emulator_networks-rounds.jsonl]

`run` drives Chrome on the phone over adb, or with `--app` an app's web view; `summary` joins its rows with the server's path rows
(WTPACS_PATH_TELEMETRY_PATH) by wall clock and prints one line a round, an outcome a switch; with http3-get's rows, the
HTTP/3 fetch beside the fill as well (docs/transport/evidence/http3-switch.md). `fetch-summary` does the same
for the fetch arm from S's two logs (`h3.sh phone`, addresses labelled): docs/transport/evidence/h3-fetch.md §The rule for
the phone's cells with S; `lab-get-summary` from the product server's lab GET rows instead
(docs/transport/evidence/frames-over-http3.md). `--pace 0` is a fill: W's as one `want`, the fetch arm's as one ranged
GET; the arm `fetch-fill` is the fetch arm's fill whatever the pace. `trial` reads the phone's trial of that fill against
WebTransport at its best (docs/transport/evidence/frames-over-http3.md §The phone cell).
"""
import argparse
import calendar
import json
import math
import os
import random
import re
import statistics
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "phone"))
import devtools  # noqa: E402
import emulator_networks  # noqa: E402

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


def one_round(adb, port, url, to_mobile_at, to_wifi_at, budget_s, app=None):
    tab = devtools.open_tab(port, url, adb, app)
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
        if app:  # the app's one web view stays; its page is left, as a closed tab's is
            page.call("Page.navigate", url="about:blank")
            page.ws.sock.close()
        else:
            page.call("Page.close")


def cellular_down(adb, timeout_s):
    """Waits until no cellular network is up, so the next drop is a switch; the seconds waited and who held it."""
    start = time.monotonic()
    while True:
        dump = emulator_networks.dumpsys(adb)
        up = emulator_networks.net_of(emulator_networks.parse(dump), "CELLULAR") is not None
        if not up or time.monotonic() - start > timeout_s:
            return {"cellular_wait_s": round(time.monotonic() - start, 1), "cellular_up": up,
                    "cellular_holders": emulator_networks.cellular_holders(dump)}
        time.sleep(1)


def arm_orders(arms, rounds, seed):
    """Each round's arms: shuffled by `seed` when given, else rotated by one a round."""
    rng = random.Random(seed)
    return [rng.sample(arms, len(arms)) if seed is not None else arms[r % len(arms):] + arms[:r % len(arms)]
            for r in range(rounds)]


def run(a):
    devtools.forward(a.adb, a.port, devtools.webview_socket(a.adb, a.app.split("/")[0]) if a.app else
                     "chrome_devtools_remote")
    with open(a.out, "a") as out:
        orders = [o.split(",") for o in a.order.split(";")] if a.order else arm_orders(a.arms.split(","), a.rounds, a.seed)
        held_in_a_row = 0
        for r, order in enumerate(orders):
            for arm in order:
                began = time.time() * 1000
                pace = 0 if arm == "fetch-fill" else a.pace
                url = f"{a.base}/lab/session-survival/index.html?variant={arm}&fill={a.fill}&pace={pace}"
                if arm.startswith("fetch"):
                    url += f"&arm=fetch&series={a.series}&tag=r{r}-{int(began)}"
                    url += f"&s={a.fetch_origin}" if a.fetch_origin else ""
                budget = a.fill * max(pace, a.fill_ms / a.fill) / 1000 + 90
                held = cellular_down(a.adb, a.cellular_down_s) if a.cellular_down_s else {}
                held_in_a_row = held_in_a_row + 1 if held.get("cellular_up") else 0
                if held_in_a_row:
                    print(f"round {r} {arm}: cellular still up after {held['cellular_wait_s']} s, held by "
                          f"{', '.join(held['cellular_holders']) or 'no package named'}: close it", flush=True)
                if a.held_stop and held_in_a_row >= a.held_stop:
                    sys.exit(f"stopped before round {r} {arm}: cellular up at {held_in_a_row} tries in a row")
                row = one_round(a.adb, a.port, url, a.to_mobile_at, a.to_wifi_at, budget, a.app)
                row.update({"round": r, "arm": arm, "began": began, "ended": time.time() * 1000, **held})
                out.write(json.dumps(row) + "\n")
                out.flush()
                print(f"round {r} {arm}: network {row['network']}, "
                      f"{'done' if row['result'] else 'not done in budget'}", flush=True)
                time.sleep(a.settle)


def client(path_row):
    """Where the server saw the client: its address's number, port and family (server/telemetry/src/path.rs); rows
    written before 2026-12-22, such as rows/dry-*, hold the address as `remote`."""
    if "remote" in path_row:
        return path_row["remote"]
    return path_row["client_address"], path_row["client_port"], path_row["client_family"]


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
    changes = [(b["unix_ms"], s) for s, r in seen.items() for a, b in zip(r, r[1:]) if client(a) != client(b)]
    at = [s["at"] for s in row["switches"]]
    ends = at[1:] + [float("inf")]
    switches = []
    for s, start, end in zip(row["switches"], at, ends):
        redials = sum(start <= t < end for t in res["resumedAt"])
        recycles = sum(start <= t < end for t in res.get("recycledAt") or [])
        moved = sorted({sid for t, sid in changes if start - CLOCK_SLACK_MS <= t < end - CLOCK_SLACK_MS})
        waits = [f["at"] - f["askedAt"] for f in res["frames"]
                 if start - IN_FLIGHT_MS <= f["askedAt"] < end - IN_FLIGHT_MS]
        switches.append({
            "to": s["to"],
            "outcome": "died" if redials else "recycled" if recycles else "moved" if moved else "kept",
            "moved_sessions": moved,
            "redials": redials,
            "recycles": recycles,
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


ACCESS = re.compile(r'^(?P<msec>[\d.]+) (?P<proto>\S+) (?P<status>\d+) \d+ \S+ "\S+ (?P<uri>\S+)" "[^"]*" (?P<addr>\S+) (?P<port>\d+)$')
MIGRATED = re.compile(r"^(?P<when>\d{4}/\d\d/\d\d \d\d:\d\d:\d\d) \[info\] .*quic "
                      r"(?:migrated to path seq:\d+ addr:(?P<addr>\S+)|no available client ids for new path)")


def access_addresses(lines):
    """{(tag, g): "label:port"} from S's access log: the client address each GET was answered at."""
    found = {}
    for line in lines:
        m = ACCESS.match(line.strip())
        q = m and re.search(r"[?&]tag=([^&]+)&g=(\d+)", m["uri"])
        if q:
            found[(q[1], int(q[2]))] = f"{m['addr']}:{m['port']}"
    return found


def migrations(lines):
    """[(unix_ms, address)] of nginx's "quic migrated to path" lines, and (unix_ms, None) of each new path it refused for want
    of a client connection ID; nginx stamps whole seconds, UTC in the container."""
    found = []
    for line in lines:
        m = MIGRATED.match(line)
        if m:
            when = calendar.timegm(time.strptime(m["when"], "%Y/%m/%d %H:%M:%S")) * 1000
            found.append((when, m["addr"] and m["addr"].replace("[", "").replace("]", "")))
    return found


def verdict_fetch(row, addresses, moves):
    """A fetch round's outcome at each switch, as the rule defines it: `fell back` (a GET over another protocol than h3
    after the switch), `died` (a retried GET, or a GET at a client address no move explains), `moved` (nginx logged a
    move in the switch's span), `kept` (none), in that order. `void` for the whole round: unfinished, started off Wi-Fi, an
    answered GET missing from the access log, or a GET before the first switch not over h3 (the first, Alt-Svc's, excepted)."""
    res = row["result"]
    if res is None or row["network"] not in (None, "wifi"):
        return {"outcomes": ["void"], "why": "not done" if res is None else f"started on {row['network']}"}
    at = [s["at"] for s in row["switches"]]
    gets = [g for g in res["gets"] if g["kind"] != "alt-svc"]
    if any(g.get("ok") and (res["tag"], g["g"]) not in addresses for g in gets):
        return {"outcomes": ["void"], "why": "not in these logs"}
    before = sorted({str(g.get("protocol")) for g in gets if g["startedAt"] < at[0]} - {"h3"})
    if before:
        return {"outcomes": ["void"], "why": f"a GET before the first switch over {', '.join(before)}"}
    address = lambda g: addresses.get((res["tag"], g["g"]))
    moves = [(t, a) for t, a in moves if row["began"] <= t <= row["ended"]]
    switches = []
    for s, start, end in zip(row["switches"], at, at[1:] + [float("inf")]):
        in_span = [g for g in gets if start <= g["startedAt"] < end]
        seen = {address(g) for g in gets if g["startedAt"] < start} - {None}
        logged = [a for t, a in moves if start - CLOCK_SLACK_MS <= t < end - CLOCK_SLACK_MS]
        moved_to = set(logged) - {None}
        new = sorted({address(g) for g in in_span} - seen - moved_to - {None})
        retried = sum(1 for g in in_span if g.get("retry"))
        other = sorted({g["protocol"] for g in in_span if g.get("protocol") not in (None, "h3")})
        waits = [f["at"] - f["askedAt"] for f in res["frames"]
                 if "askedAt" in f and start - IN_FLIGHT_MS <= f["askedAt"] < end - IN_FLIGHT_MS]
        switches.append({
            "to": s["to"],
            "outcome": "fell back" if other else "died" if retried or new else "moved" if moved_to else "kept",
            "moved_to": sorted(moved_to),
            "refused_paths": logged.count(None),
            "new_addresses": new,
            "retried": retried,
            "protocols": other,
            "longest_wait_ms": round(max(waits)) if waits else None,
            "longest_silence_ms": silence(res, start, end),
        })
    return {
        "outcomes": [s["outcome"] for s in switches],
        "failed": len(res["failures"]),
        "bad_frames": len(res.get("shaMismatch", [])),
        "unclaimed_moves": sorted([t, a] for t, a in moves if a and t < at[0] - CLOCK_SLACK_MS),
        "switches": switches,
    }


def silence(res, start, end):
    """The longest gap between frames' arrivals, the first ask standing for the first, that overlaps `start` to `end`."""
    arrivals = sorted([res["issuedAt"]] + [f["at"] for f in res["frames"]])
    gaps = [b - a for a, b in zip(arrivals, arrivals[1:]) if a < end and b > start]
    return round(max(gaps)) if gaps else None


def usual_gap(res, before):
    """The longest gap between frames' arrivals before `before`: the longest the try's own pace makes, as a silence is."""
    arrivals = sorted(f["at"] for f in res["frames"] if f["at"] < before)
    gaps = [b - a for a, b in zip(arrivals, arrivals[1:])]
    return round(max(gaps)) if gaps else None


def decide(tries, fill="fetch-fill"):
    """The phone cell's pre-registered reading of `tries` ({round, arm, outcomes, extra}: the wait each switch added): the
    best WebTransport arm is the one with the shortest median wait added at the drop; the fill is refuted if it died or
    fell back at most of its drops, or if, paired by round with that arm, its wait added at the drop was not shorter in
    most rounds, unless the paired differences' median lies within two standard errors of nought (then not decided)."""
    counted = [t for t in tries if t["outcomes"] != ["void"]]
    drop = {(t["round"], t["arm"]): t["extra"][0] for t in counted if t["extra"][0] is not None and not t.get("drop_void")}
    back = {}
    for t in counted:
        if len(t["extra"]) > 1 and t["extra"][1] is not None:
            back.setdefault(t["arm"], []).append(t["extra"][1])
    medians = {}
    for (_, arm), s in drop.items():
        medians.setdefault(arm, []).append(s)
    medians = {arm: statistics.median(v) for arm, v in sorted(medians.items())}
    best = min((arm for arm in medians if arm != fill), key=medians.get, default=None)
    fills = [t for t in counted if t["arm"] == fill and not t.get("drop_void")]
    lost = sum(t["outcomes"][0] in ("died", "fell back") for t in fills)
    diffs = [drop[(t["round"], fill)] - drop[(t["round"], best)] for t in fills
             if (t["round"], fill) in drop and (t["round"], best) in drop]
    shorter = sum(d < 0 for d in diffs)
    median = statistics.median(diffs) if diffs else None
    se = 1.25 * statistics.stdev(diffs) / math.sqrt(len(diffs)) if len(diffs) > 1 else math.inf
    if not fills or not diffs:
        verdict = "void"
    elif lost * 2 > len(fills):
        verdict = "refuted: the fill died or fell back at most drops"
    elif abs(median) <= 2 * se:
        verdict = "not decided at this n"
    elif shorter * 2 <= len(diffs):
        verdict = "refuted: not shorter than the best WebTransport arm in most rounds"
    else:
        verdict = "holds"
    return {"best": best, "drop_median_ms": medians, "back_median_ms": {a: statistics.median(v) for a, v in sorted(back.items())},
            "fill_drops": len(fills), "fill_lost": lost, "paired_rounds": len(diffs), "shorter": shorter,
            "median_difference_ms": median, "standard_error_ms": None if math.isinf(se) else round(se), "verdict": verdict}


def trial(a):
    rows = [json.loads(l) for l in open(a.rows) if l.strip()]
    path_rows = [json.loads(l) for l in open(a.path_rows) if l.strip()]
    addresses, moves = lab_get_logs(json.loads(l) for l in open(a.lab_get_rows) if l.strip())
    drops = [json.loads(l) for l in open(a.drops) if l.strip()] if a.drops else [{}] * len(rows)
    tries = []
    for row, net in zip(rows, drops):
        v = verdict_fetch(row, addresses, moves) if row["arm"].startswith("fetch") else verdict(row, path_rows)
        at = [s["at"] for s in row["switches"]]
        spans = zip(at, at[1:] + [float("inf")])
        silences = [silence(row["result"], start, end) for start, end in spans] if v["outcomes"] != ["void"] else []
        base = usual_gap(row["result"], at[0]) if silences else None
        extra = [None if s is None or base is None else s - base for s in silences]
        tries.append({"round": row["round"], "arm": row["arm"], "outcomes": v["outcomes"], "silences": silences,
                      "usual_gap": base, "extra": extra, "drop_void": bool(net.get("drop_void"))})
        print(json.dumps(tries[-1]))
    print(json.dumps(decide(tries)))


def fetch_summary(a):
    rows = [json.loads(l) for l in open(a.rows) if l.strip()]
    addresses = access_addresses(open(a.access_log))
    moves = migrations(open(a.error_log))
    for row in rows:
        if row["arm"] == "fetch":
            print(json.dumps({"round": row["round"], "tag": row["result"] and row["result"]["tag"], "arm": row["arm"],
                              **verdict_fetch(row, addresses, moves)}))

def lab_get_logs(rows):
    """The lab GET path's rows as `fetch-summary` reads S's logs: {(tag, g): the client address its request came from},
    and [(unix_ms, address)] of each connection's address changes."""
    addresses, moves, last = {}, [], {}
    for p in sorted(rows, key=lambda p: p["unix_ms"]):
        q = "request" in p and re.search(r"[?&]tag=([^&]+)&g=(\d+)", p["request"])
        if q:
            addresses[(q[1], int(q[2]))] = p["from"]
        if "remote" in p:
            if p["conn"] in last:
                moves.append((p["unix_ms"], p["remote"]))
            last[p["conn"]] = p["remote"]
    return addresses, moves


def in_flight(gets, at):
    """Whether a GET other than Alt-Svc's had been asked and not yet settled at `at`."""
    return any(g["kind"] != "alt-svc" and g["startedAt"] <= at < g.get("endedAt", float("inf")) for g in gets)


def lab_get_summary(a):
    """`fetch-summary`'s outcome a switch, and whether a GET was in flight at it: Chromium moves only a connection with a
    request open (docs/transport/evidence/h3-fetch.md §A network change)."""
    rows = [json.loads(l) for l in open(a.rows) if l.strip()]
    addresses, moves = lab_get_logs(json.loads(l) for l in open(a.lab_get_rows) if l.strip())
    for row in rows:
        if row["arm"].startswith("fetch"):
            v = verdict_fetch(row, addresses, moves)
            for s, out in zip(row["switches"], v.get("switches", [])):
                out["in_flight"] = in_flight(row["result"]["gets"], s["at"])
            print(json.dumps({"round": row["round"], "arm": row["arm"], **v}))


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
    for row in (r for r in rows if not r["arm"].startswith("fetch")):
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
    r.add_argument("--order", help="each round's arms, rounds split by ';', as a protocol writes them: in place of --arms, --rounds, --seed")
    r.add_argument("--fill", type=int, default=60)
    r.add_argument("--pace", type=int, default=500, help="ms between asks; 0, one fill")
    r.add_argument("--series", default="usb_cine", help="the fetch arm's series on S")
    r.add_argument("--fetch-origin", help="the fetch arm's server, when not the WebTransport URL's origin")
    r.add_argument("--fill-ms", type=float, default=0, help="how long a paced server takes over the fill, for the budget")
    r.add_argument("--to-mobile-at", type=float, default=8, help="s after the dial")
    r.add_argument("--to-wifi-at", type=float, default=20, help="s after the dial")
    r.add_argument("--settle", type=float, default=20, help="s for Wi-Fi to come back between rounds")
    r.add_argument("--cellular-down-s", type=float, default=0, help="before each try, wait up to this for cellular to go")
    r.add_argument("--held-stop", type=int, default=0, help="stop when this many tries in a row would start with cellular up")
    r.add_argument("--app", help="package/activity: each try's page in that running app's web view, not a browser tab")
    s = sub.add_parser("summary")
    s.add_argument("rows")
    s.add_argument("path_rows")
    s.add_argument("h3_rows", nargs="?", help="http3-get's stdout")
    f = sub.add_parser("fetch-summary")
    f.add_argument("rows")
    f.add_argument("access_log")
    f.add_argument("error_log")
    g = sub.add_parser("lab-get-summary")
    g.add_argument("rows")
    g.add_argument("lab_get_rows")
    t = sub.add_parser("trial")
    t.add_argument("rows")
    t.add_argument("path_rows")
    t.add_argument("lab_get_rows")
    t.add_argument("--drops", help="emulator_networks.py rounds' lines, one a try in order: a drop with cellular up is void")
    a = ap.parse_args(argv)
    {"run": run, "trial": trial, "summary": summary, "fetch-summary": fetch_summary, "lab-get-summary": lab_get_summary}[a.cmd](a)


if __name__ == "__main__":
    main()
