#!/usr/bin/env python3
"""`D_os` per switch of the default network, from phone_net.py's rows: the OS's decision (ConnectivityService's
`Switching to new default network` line) to the app's first default-network callback for it, both on the phone's wall
clock. docs/native/evidence/network-callback-times.md §The reader

  callback_times.py phone-net.jsonl [...] > switches.jsonl    the summary on stderr
"""

import json
import re
import statistics
import sys
from datetime import datetime, timezone

APP_TAG = "NetworkCallbacks: "
SWITCH = "Switching to new default network"
# The longest a callback may come after its switch, and Wi-Fi's onLost or address loss before it.
MATCH_S = 10.0
LOSS_BEFORE_S = 5.0
# The most the app's wall-minus-boot offset may move between its rows around a switch, in ms.
STEP_MS = 5.0
# The most a `clock` row's logcat stamp may come after its `wall_ms` on one clock, in ms.
JOIN_MS = 5.0
K_LIMITS_S = ((1, 0.19), (2, 1.1))


def netid(line: str):
    """The network a switch moves to: `using null` is none; the netId of `network{N}` after `using`, else the first."""
    tail = line.split(" using ", 1)[1] if " using " in line else line
    if tail.strip().startswith("null"):
        return None
    m = re.search(r"network\{(\d+)\}", tail) or re.search(r"network\{(\d+)\}", line)
    return m.group(1) if m else "?"


def ip_wall_ms(line: str):
    """`Timestamp: Thu Dec  4 20:50:33 2026 123456 usec`, printed in UTC (phone_net.py runs ip with TZ=UTC)."""
    m = re.match(r"Timestamp: (.+?) (\d+) usec$", line.strip())
    if not m:
        return None
    t = datetime.strptime(" ".join(m.group(1).split()), "%a %b %d %H:%M:%S %Y").replace(tzinfo=timezone.utc)
    return t.timestamp() * 1000 + int(m.group(2)) / 1000


def events(rows):
    """The phone's rows as (wall_ms, kind, fields), in time order: app rows, OS switches, Wi-Fi address losses; a logcat line
    (its time is in it) repeated by a second log of one buffer is read once."""
    out, seen = [], set()
    stamp = None
    for r in rows:
        line = r.get("line", "")
        if r.get("source") == "logcat":
            if line in seen:
                continue
            seen.add(line)
        if r.get("source") == "logcat" and APP_TAG in line:
            try:
                app = json.loads(line.split(APP_TAG, 1)[1])
            except ValueError:
                continue
            out.append((app["wall_ms"], "app", {**app, "log_ms": r["phone_ms"]}))
        elif r.get("source") == "logcat" and SWITCH in line and "phone_ms" in r:
            out.append((r["phone_ms"], "switch", {"to": netid(line)}))
        elif r.get("source") == "ip" and "line" in r:
            t = ip_wall_ms(line)
            if t is not None:
                stamp = t
            elif stamp is not None and re.match(r"Deleted \d+: wlan\S*\s+inet ", line):
                out.append((stamp, "loss", {}))
    return sorted(out, key=lambda e: e[0])


def watching(apps, at_ms):
    """Whether the app was in front or in its service at `at_ms`, by its last state rows before it."""
    front = service = False
    for t, a in apps:
        if t > at_ms:
            break
        front = {"front.resumed": True, "front.paused": False}.get(a["event"], front)
        service = {"service.start": True, "service.stop": False}.get(a["event"], service)
    return front or service


def offset_ms(a):
    return a["wall_ms"] - a["boot_ns"] / 1e6


def heard(a, to):
    """The default callback that tells the app of a move to `to`: its onAvailable, or for no network its onLost."""
    if to is None:
        return a["event"] == "default.lost"
    return a["event"] == "default.available" and (to == "?" or a["net"] == to)


def registrations(apps):
    """Each default onAvailable that answers a registration (the first after the service starts), not a switch."""
    out, fresh = set(), False
    for _, a in apps:
        if a["event"] == "service.start":
            fresh = True
        elif a["event"] == "default.available" and fresh:
            out.add(id(a))
            fresh = False
    return out


def away_from_wifi(cb):
    return "WIFI" not in (cb.get("transports") or "")


def switches(evs):
    """One row per OS switch, then one void row per default onAvailable that neither a switch nor a registration explains."""
    apps = [(t, e) for t, k, e in evs if k == "app"]
    moves, second = [], {}
    for t, to in ((t, e["to"]) for t, k, e in evs if k == "switch"):
        if moves and moves[-1][1] == to:
            second.setdefault(moves[-1][0], t)
        else:
            moves.append((t, to))
    joined = clocks_joined(apps)
    losses = [t for t, k, _ in evs if k == "loss"]
    rows, used = [], registrations(apps)
    for i, (at, to) in enumerate(moves):
        until = min(moves[i + 1][0] if i + 1 < len(moves) else float("inf"), at + MATCH_S * 1000)
        restart = next((t for t, a in apps if at < t < until and a["event"] == "service.start"), until)
        since = max(at - LOSS_BEFORE_S * 1000, moves[i - 1][0] if i else float("-inf")) if to is None else at
        cb = next(((t, a) for t, a in apps if since <= t < restart and heard(a, to)), None)
        row = {"at_ms": at, "to": to, "heard": cb is not None}
        if at in second:
            row["second_line_s"] = round((second[at] - at) / 1000, 4)
        if cb:
            used.add(id(cb[1]))
            row["d_os_s"] = round((cb[0] - at) / 1000, 4)
            row["transports"] = cb[1].get("transports")
        if cb and away_from_wifi(cb[1]):
            loss = [t for t in losses if at - LOSS_BEFORE_S * 1000 <= t < until]
            if loss:
                row["wifi_address_gone_s"] = round((loss[0] - at) / 1000, 4)
            wifi = next((t for t, a in apps if at - LOSS_BEFORE_S * 1000 <= t < until and a["event"] == "wifi.lost"), None)
            if wifi is not None:
                row["wifi_lost_s"] = round((wifi - at) / 1000, 4)
        row["void"] = void(apps, at, cb) if joined else "the log's clock is not the app's wall clock"
        rows.append(row)
    for t, a in apps:
        if a["event"] == "default.available" and id(a) not in used:
            rows.append({"at_ms": t, "to": a["net"], "heard": True, "void": "no OS event"})
    return rows


def clocks_joined(apps):
    """Whether every `clock` row was stamped by logcat 0 to JOIN_MS after the app read its wall clock."""
    return all(0 <= a["log_ms"] - a["wall_ms"] <= JOIN_MS for _, a in apps if a["event"] == "clock")


def void(apps, at, cb):
    if not watching(apps, at) or (cb and not watching(apps, cb[0])):
        return "app neither in front nor in its service"
    if cb is None:
        return None
    before = [a for t, a in apps if t <= at]
    if not before:
        return "no app row before the switch"
    if abs(offset_ms(cb[1]) - offset_ms(before[-1])) > STEP_MS:
        return "wall clock stepped"
    return None


def k_for(d_os_s):
    return next((k for k, limit in K_LIMITS_S if d_os_s < limit), None)


def summary(rows):
    kept = [r for r in rows if r["void"] is None]
    heard = [r for r in kept if r["heard"] and r["to"] is not None]
    valid = [r for r in heard if away_from_wifi(r)]
    out = {"switches": len(rows), "valid": len(valid), "valid_to_wifi": len(heard) - len(valid), "void": len(rows) - len(kept),
           "unheard": sum(not r["heard"] for r in kept), "to_none": sum(r["heard"] and r["to"] is None for r in kept)}
    if valid:
        d = sorted(r["d_os_s"] for r in valid)
        out.update(d_os_min_s=d[0], d_os_median_s=statistics.median(d), d_os_max_s=d[-1], k=k_for(d[-1]))
    return out


def main():
    rows = []
    for path in sys.argv[1:]:
        with open(path) as f:
            rows += [json.loads(l) for l in f if l.strip()]
    out = switches(events(rows))
    for r in out:
        print(json.dumps(r))
    print(json.dumps(summary(out)), file=sys.stderr)


if __name__ == "__main__":
    main()
