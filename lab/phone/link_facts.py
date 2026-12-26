#!/usr/bin/env python3
"""Sitting C's three facts, read at the server for one half (one link): the loss mix, the rate's falls and the buffer,
and the delay's noise on quiet samples, from viewer_cells.py's rows, the server's path rows (WTPACS_PATH_TELEMETRY),
its loss trace (WTPACS_LOSS_TRACE) and its CC trace (WTPACS_CC_TRACE), one server process a file. Every definition is
the sitting's page's: lab/phone/README.md §Sitting C's facts. Standard library only.

  link_facts.py ROWS --path PATH --loss LOSS --cc CC --link mobile|wifi [--offset SECONDS]
"""
import argparse
import bisect
import json
import statistics

from controllers import EARLY_S, LATE_S

LOSS_THRESH = 0.02
INITIAL_WINDOW_B = 12_000  # quinn's Cubic default, 14720 clamped to 2–10 datagrams of 1200 B
WAKE_US = 100_000
WINDOW_US = 10_000_000
PRIOR_US, LONG_FALL_US = 2_000_000, 2_000_000
FALL, BACK = 0.5, 0.8
LEAST_EVENTS, LEAST_OPENS = 20, 6
KINDS = {"jump": "fill", "read": "read"}


def q_star_us(min_rtt_us):
    """RFC 9406 §4.2's RttThresh as the candidate clamps it: min RTT ÷ 8 within 4–16 ms."""
    return min(16_000, max(4_000, min_rtt_us / 8))


def queue_us(rtt_us, min_rtt_us):
    return rtt_us - min_rtt_us


def may_skip(e):
    """The upper bound's event: one the candidate's rule could leave uncut."""
    return (not e["persistent"] and e["lost_bytes"] > 0 and e["min_rtt_us"] > 0
            and queue_us(e["rtt_latest_us"], e["min_rtt_us"]) < q_star_us(e["min_rtt_us"]))


def met_queue(e):
    return e["min_rtt_us"] > 0 and queue_us(e["rtt_latest_us"], e["min_rtt_us"]) >= q_star_us(e["min_rtt_us"])


def grouped(lines, key):
    out = {}
    for line in lines:
        r = json.loads(line)
        out.setdefault(r[key], []).append(r)
    return out


def owner(opens, at_s, offset_s):
    at = at_s - offset_s
    return next((o for o in opens if o["at"] - EARLY_S <= at <= o["at"] + o.get("seconds", 0) + LATE_S), None)


def round_starts(rows):
    """The rows each round starts at: the first, then each row whose last acknowledged packet was sent at or after the
    round's start row, or on rows without `rtt_latest_us` the first row one start-row srtt later."""
    starts = [0]
    for i in range(1, len(rows)):
        r, s = rows[i], rows[starts[-1]]
        if "rtt_latest_us" in r:
            ended = r["rtt_latest_us"] is not None and r["t_us"] - r["rtt_latest_us"] >= s["t_us"]
        else:
            ended = r["t_us"] >= s["t_us"] + s["srtt_us"]
        if ended:
            starts.append(i)
    return starts


def within_bound(rows, events):
    """Per event, whether its round's lost bytes through it stayed within 2 % of the round's starting in-flight; None for
    an event before the first row. An event follows the last row whose cumulative `lost` is under the events' running sum."""
    starts, losts = round_starts(rows), [r["lost"] for r in rows]
    total, round_lost, out = 0, {}, []
    for e in events:
        total += e["lost_bytes"]
        row = bisect.bisect_left(losts, total) - 1
        if row < 0:
            out.append(None)
            continue
        start = starts[bisect.bisect_right(starts, row) - 1]
        round_lost[start] = round_lost.get(start, 0) + e["lost_bytes"]
        out.append(round_lost[start] <= LOSS_THRESH * rows[start]["in_flight"])
    return out


def rates(rows):
    """(t_us, delivered bytes a second over one srtt back, a queue standing) per row with a row one srtt before it."""
    out, j = [], 0
    for i, r in enumerate(rows):
        back = r["t_us"] - r["srtt_us"]
        while j + 1 < i and rows[j + 1]["t_us"] <= back:
            j += 1
        if i == 0 or r["srtt_us"] <= 0 or rows[j]["t_us"] > back:
            continue
        rate = (r["delivered"] - rows[j]["delivered"]) * 1e6 / (r["t_us"] - rows[j]["t_us"])
        standing = r["min_rtt_us"] > 0 and queue_us(r["srtt_us"], r["min_rtt_us"]) >= q_star_us(r["min_rtt_us"])
        out.append((r["t_us"], rate, standing))
    return out


def falls(samples):
    """Each fall of the rate under half the median of the 2 s of queue-standing samples before it, its depth (lowest ÷
    that median) and its time back to 80 % of it, None when it was not back by the samples' end."""
    standing = [(t, x) for t, x, s in samples if s]
    out, prior, first, i = [], [], 0, 0
    while i < len(standing):
        t, x = standing[i]
        while first < i and standing[first][0] < t - PRIOR_US:
            prior.pop(bisect.bisect_left(prior, standing[first][1]))
            first += 1
        ref = statistics.median(prior) if prior else None
        if ref and x < FALL * ref:
            k, low = i, x
            while k < len(standing) and standing[k][1] < BACK * ref:
                low = min(low, standing[k][1])
                k += 1
            out.append({"at_us": t, "depth": low / ref, "back_us": standing[k][0] - t if k < len(standing) else None})
            for _, y in standing[i:k]:
                bisect.insort(prior, y)
            i = k
            continue
        bisect.insort(prior, x)
        i += 1
    return out


def standing_us(rows, samples):
    """Window-limited time: the gaps up to each row with a queue standing, gaps over WAKE_US left out."""
    standing = {t for t, _, s in samples if s}
    return sum(b["t_us"] - a["t_us"] for a, b in zip(rows, rows[1:]) if b["t_us"] in standing and b["t_us"] - a["t_us"] <= WAKE_US)


def percentiles(values):
    if not values:
        return None
    v = sorted(values)
    at = lambda p: v[min(len(v) - 1, int(p * len(v)))]
    return {"n": len(v), "p50": at(0.5), "p90": at(0.9), "p99": at(0.99), "max": v[-1]}


def void(o, sessions, conns, events, link):
    """Why an open is not counted, by the page's §What voids an open, or None."""
    if not o["ok"]:
        return "failed"
    if not sessions and not conns:
        return "no session in the clock rule's window"
    rows = [r for s in sessions for r in s]
    if any(r.get("dropped_since_last", 0) > 0 for r in rows):
        return "path rows dropped"
    lasts = [max(s, key=lambda r: r["t_ms"]) for s in sessions]
    if sum(r["sent_bytes"] for r in lasts) > 0 and not conns:
        return "no CC rows"
    if sum(r["congestion_events"] for r in lasts) > len(events):
        return "loss rows missing"
    if link == "mobile" and ((o.get("device") or {}).get("wifi") or (o.get("deviceAfter") or {}).get("wifi")):
        return "Wi-Fi up on the mobile half"
    if link == "wifi" and any(len({(r["client_family"], r["client_address"]) for r in s}) > 1 for s in sessions):
        return "the client's address changed"
    if o.get("visibility", "visible") != "visible":
        return "hidden at its end"
    return None


def per_open(rows, path_lines, loss_lines, cc_lines, link, offset_s=0.0):
    opens = [r for r in rows if r.get("kind") == "open" and r.get("cell") in ("C", "warm-up")]
    sessions, conns, events = {}, {}, {}
    for s in grouped(path_lines, "session_id").values():
        o = owner(opens, min(r["unix_ms"] for r in s) / 1000, offset_s)
        if o:
            sessions.setdefault(id(o), []).append(sorted(s, key=lambda r: r["t_ms"]))
    by_conn_events = grouped(loss_lines, "conn")
    for conn, cs in grouped(cc_lines, "conn").items():
        if "unix_ms" not in cs[0]:
            raise SystemExit("refused: CC rows without unix_ms (B13's): their sessions cannot be placed in an open")
        o = owner(opens, min(r["unix_ms"] for r in cs) / 1000, offset_s)
        if o:
            conns.setdefault(id(o), []).append((cs, sorted(by_conn_events.get(conn, []), key=lambda e: e["now_ns"])))
    out = []
    for o in opens:
        if o["cell"] != "C":
            continue
        mine = conns.get(id(o), [])
        evs = [e for _, es in mine for e in es]
        out.append({"open": o, "kind": KINDS[o["arm"]], "sessions": sessions.get(id(o), []), "conns": mine,
                    "void": void(o, sessions.get(id(o), []), mine, evs, link), "hidden_unknown": "visibility" not in o})
    return out


def fact_1(opens):
    events = upper = estimable = estimate = persistent = no_bytes = withheld = 0
    for o in opens:
        sums_agree = all(not cs or cs[-1]["lost"] == sum(e["lost_bytes"] for e in es) for cs, es in o["conns"])
        withheld += not sums_agree
        for cs, es in o["conns"]:
            bound = within_bound(cs, es)
            for e, b in zip(es, bound):
                events += 1
                persistent += e["persistent"]
                no_bytes += e["lost_bytes"] == 0
                upper += may_skip(e)
                if sums_agree and b is not None:
                    estimable += 1
                    estimate += may_skip(e) and b
    share = estimate / estimable if estimable else None
    outcome = (None if share is None else "under 10 %" if share < 0.10
               else "30 % or more" + ("" if events >= LEAST_EVENTS else f", under {LEAST_EVENTS} events") if share >= 0.30 else "between")
    return {"events": events, "persistent": persistent, "no bytes lost (ECN)": no_bytes, "upper bound": upper,
            "upper bound, share": upper / events if events else None, "estimate": estimate, "estimable events": estimable,
            "estimate, share": share, "opens with the estimate withheld (lost sums differ)": withheld, "estimate's outcome": outcome}


def row_loss(opens):
    shares, per_round, sent, lost = [], [], 0, 0
    for o in opens:
        for s in o["sessions"]:
            periodic = [r for r in s if not r.get("closed")]
            for a, b in zip(periodic, periodic[1:]):
                d_sent, d_lost, d_ms = b["sent_packets"] - a["sent_packets"], b["lost_packets"] - a["lost_packets"], b["t_ms"] - a["t_ms"]
                if d_sent > 0 and d_ms > 0:
                    shares.append(d_lost / d_sent)
                    per_round.append(d_lost * b["rtt_us"] / (d_ms * 1000))
            sent += s[-1]["sent_packets"]
            lost += s[-1]["lost_packets"]
    return {"lost / sent": lost / sent if sent else None, "per path row, lost / sent": percentiles(shares),
            "per round, lost packets (derived: a row's losses × rtt_us ÷ its span)": percentiles(per_round)}


def fact_2(fills):
    found, minutes_us, buffers, all_rates = [], 0, [], []
    for o in fills:
        open_rates, deepest = [], None
        for cs, es in o["conns"]:
            samples = rates(cs)
            found += falls(samples)
            minutes_us += standing_us(cs, samples)
            open_rates += [x for _, x, s in samples if s]
            queued = [queue_us(e["rtt_latest_us"], e["min_rtt_us"]) for e in es if met_queue(e)]
            if queued:
                deepest = max(deepest or 0, max(queued))
        all_rates += open_rates
        if deepest is not None:
            rate = statistics.median(open_rates) if open_rates else None
            buffers.append({"ms": deepest / 1000, "bytes (derived: × the open's median rate)": rate and deepest * rate / 1e6})
    minutes = minutes_us / 60e6
    long_falls = [f for f in found if f["back_us"] is None or f["back_us"] >= LONG_FALL_US]
    return {"window-limited minutes (derived)": minutes, "falls": len(found), "falls lasting 2 s or more": len(long_falls),
            "falls a minute": len(found) / minutes if minutes else None,
            "long falls a minute": len(long_falls) / minutes if minutes else None,
            "upper bound a minute when none (rule of three)": 3 / minutes if minutes and not found else None,
            "depths": percentiles([f["depth"] for f in found]), "times back, s": percentiles([f["back_us"] / 1e6 for f in found if f["back_us"] is not None]),
            "not back by the end": sum(f["back_us"] is None for f in found),
            "buffer per fill open with a queued event": buffers, "largest buffer, ms": max((b["ms"] for b in buffers), default=None),
            "median rate, bytes a second": statistics.median(all_rates) if all_rates else None}


def fact_3(reads, rate_b_s):
    quiet, wakes, minima, read_mins = [], [], [], []
    rows_seen = [r for o in reads for cs, _ in o["conns"] for r in cs]
    if rows_seen and "in_flight_at_send" not in rows_seen[0]:
        return {"owed": "CC rows without in_flight_at_send (B13's)"}
    for o in reads:
        for cs, _ in o["conns"]:
            session_min = cs[-1]["min_rtt_us"]
            read_mins.append(session_min)
            windows = {}
            for a, r in zip([None] + cs, cs):
                if r["rtt_latest_us"] is None or r["min_rtt_us"] <= 0:
                    continue
                if a is not None and r["t_us"] - a["t_us"] > WAKE_US:
                    wakes.append(queue_us(r["rtt_latest_us"], r["min_rtt_us"]) / 1000)
                    continue
                if r["in_flight_at_send"] is None or r["in_flight_at_send"] > INITIAL_WINDOW_B:
                    continue
                quiet.append(queue_us(r["rtt_latest_us"], r["min_rtt_us"]) / 1000)
                k = r["t_us"] // WINDOW_US
                windows[k] = min(windows.get(k, r["rtt_latest_us"]), r["rtt_latest_us"])
            minima += [(m - session_min) / 1000 for m in windows.values()]
    q_ms = q_star_us(statistics.median(read_mins)) / 1000 if read_mins else None
    w_ms = INITIAL_WINDOW_B / rate_b_s * 1000 if rate_b_s else None
    noise = percentiles(quiet)
    out = {"quiet samples, ms over min RTT": noise, "wakes, ms over min RTT": percentiles(wakes), "q*, ms (derived: the read sessions' median min RTT)": q_ms,
           "W, ms (derived: 12 000 B ÷ the half's median fill rate)": w_ms, "10 s windows": len(minima)}
    if noise and q_ms is not None and w_ms is not None:
        above = sum(m > q_ms + w_ms for m in minima) / len(minima) if minima else None
        p90 = noise["p90"]
        out["windows whose minimum is over min + q* + W"] = above
        out["outcome"] = ("holds: p90 ≤ q*" if p90 <= q_ms else
                          "does not hold" if p90 > 2 * q_ms + w_ms or (above or 0) > 0.25 else
                          "not decided: q* < p90 ≤ q* + W" if p90 <= q_ms + w_ms else "between q* + W and 2 q* + W")
    return out


def read(rows, path_lines, loss_lines, cc_lines, link, offset_s=0.0):
    opens = per_open(rows, path_lines, loss_lines, cc_lines, link, offset_s)
    counted = [o for o in opens if o["void"] is None]
    by_kind = {k: [o for o in counted if o["kind"] == k] for k in ("fill", "read")}
    voids = {}
    for o in opens:
        if o["void"]:
            voids.setdefault(o["kind"], {}).setdefault(o["void"], 0)
            voids[o["kind"]][o["void"]] += 1
    f2 = fact_2(by_kind["fill"])
    return {"link": link, "counted opens": {k: len(v) for k, v in by_kind.items()}, "void opens": voids,
            "opens without a visibility record (hidden not detectable)": sum(o["hidden_unknown"] for o in opens),
            "counts, not shares": [k for k, v in by_kind.items() if len(v) < LEAST_OPENS],
            "fact 1, mix": {"fill": fact_1(by_kind["fill"]), "read": fact_1(by_kind["read"]), "both": fact_1(counted)},
            "fact 1, loss rate": {k: row_loss(v) for k, v in by_kind.items()},
            "fact 2, falls and buffer": f2, "fact 3, noise": fact_3(by_kind["read"], f2["median rate, bytes a second"])}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("rows")
    p.add_argument("--path", required=True)
    p.add_argument("--loss", required=True)
    p.add_argument("--cc", required=True)
    p.add_argument("--link", required=True, choices=("mobile", "wifi"))
    p.add_argument("--offset", type=float, default=0.0, help="the host's clock minus the laptop's, seconds")
    a = p.parse_args(argv)
    lines = {}
    for name in ("rows", "path", "loss", "cc"):
        with open(getattr(a, name)) as f:
            lines[name] = [line for line in f if line.strip()]
    rows = [json.loads(line) for line in lines["rows"]]
    print(json.dumps(read(rows, lines["path"], lines["loss"], lines["cc"], a.link, a.offset), indent=1))


if __name__ == "__main__":
    main()
