#!/usr/bin/env python3
"""callback_times.py's claims, on hand-made phone_net.py rows: `D_os` is the app's first default onAvailable for the
switch's network after ConnectivityService's line, on one wall clock; repeated lines for one network are one switch; a
switch the app was neither in front for nor in its service for, one across a wall-clock step, and a callback no OS
event explains are void, and a whole sitting whose log is not on the app's wall clock; a switch never heard is counted
apart; a move to no network is heard by the default's onLost, even before the line, and sets no `k`; ip's UTC timestamps place Wi-Fi's address loss; `k`
follows docs/native/evidence/first-version.md §2's limits.
Run: python3 lab/devices/callback_times_test.py"""

import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import callback_times as ct  # noqa: E402
import phone_net  # noqa: E402

T0 = 1797000000000.0
BOOT_OFFSET_MS = T0 - 50_000
failed = 0


def check(ok, what):
    global failed
    print(("ok: " if ok else "FAIL: ") + what)
    failed += not ok


def app(at_ms, event, step_ms=0.0, log_after_ms=3.0, **fields):
    """An app row; logcat stamps it `log_after_ms` after the app's own wall-clock read, as liblog's write follows it."""
    row = {"event": event, "wall_ms": T0 + at_ms, "boot_ns": int((T0 + at_ms - BOOT_OFFSET_MS - step_ms) * 1e6), **fields}
    log_ms = T0 + at_ms + log_after_ms
    return {"source": "logcat", "phone_ms": log_ms, "line": f"{log_ms / 1000:.3f}  4321  4321 I NetworkCallbacks: {json.dumps(row)}"}


def os_switch(at_ms, to):
    using = "null" if to is None else f"NetworkAgentInfo{{network{{{to}}}  handle{{1}}  ni{{MOBILE CONNECTED}}}}"
    line = f"{(T0 + at_ms) / 1000:.3f}  1000  1200 D ConnectivityService: Switching to new default network for: [ NetworkRequest [ REQUEST id=1 ] ] using {using}"
    return {"source": "logcat", "phone_ms": T0 + at_ms, "line": line}


def ip_loss(at_ms):
    from datetime import datetime, timezone
    t = datetime.fromtimestamp((T0 + at_ms) / 1000, timezone.utc)
    stamp = f"Timestamp: {t.strftime('%a %b')} {t.day:2d} {t.strftime('%H:%M:%S %Y')} {t.microsecond} usec"
    return [{"source": "ip", "line": stamp}, {"source": "ip", "line": "Deleted 30: wlan0    inet 10.0.2.16/24 brd 10.0.2.255 scope global wlan0"}]


def watched(at_ms=-1000):
    return [app(at_ms, "service.start"), app(at_ms + 1, "front.resumed")]


def read(rows):
    return ct.switches(ct.events(rows))


FAKE_LOGCAT = """#!/bin/sh
case "$*" in
  *logcat*" -T "*) n=$(echo "$*" | sed 's/.* -T \\([0-9]*\\).*/\\1/'); tail -n "$n" "$(dirname "$0")/buffer" ;;
  *logcat*) cat "$(dirname "$0")/buffer" ;;
esac
"""


def logged(buffer):
    """phone_net.py's rows from a fake adb whose logcat holds `buffer`, honouring `-T N` (the last N lines) as logcat does."""
    with tempfile.TemporaryDirectory() as tmp:
        adb = Path(tmp) / "adb"
        adb.write_text(FAKE_LOGCAT)
        adb.chmod(0o755)
        (Path(tmp) / "buffer").write_text("".join(r["line"] + "\n" for r in buffer))
        out = Path(tmp) / "net.jsonl"
        end = phone_net.start([str(adb)], out, every_s=3600)
        time.sleep(0.5)
        end()
        return [json.loads(l) for l in out.read_text().splitlines()]


def app_started_before_the_log():
    """The app's start, logged before phone_net.py starts, is in its log: the switch after it is watched and valid; with no
    start row anywhere it stays void; two logs of one buffer read as one, and only logcat's lines, which carry their time."""
    rows = logged(watched() + [os_switch(0, "101"), app(120, "default.available", net="101", transports="CELLULAR")])
    switches = read(rows)
    check(len(switches) == 1 and switches[0]["void"] is None and switches[0]["d_os_s"] == 0.12,
          f"the app started before the log: its switch valid ({switches})")
    switches = read(rows + rows)
    check(len(switches) == 1 and switches[0]["void"] is None, f"two logs of one buffer: one switch, nothing void ({switches})")
    switches = read(watched() + ip_loss(-150) + [os_switch(0, "101"), app(120, "default.available", net="101", transports="CELLULAR"),
                                                os_switch(3000, "100"), app(3050, "default.available", net="100", transports="WIFI")]
                    + ip_loss(5850) + [os_switch(6000, "102"), app(6100, "default.available", net="102", transports="CELLULAR")])
    check(switches[2].get("wifi_address_gone_s") == -0.15, f"ip's same line under a later timestamp is a second loss, not a repeat ({switches[2]})")
    switches = read(logged([os_switch(0, "101"), app(120, "default.available", net="101", transports="CELLULAR")]))
    check(len(switches) == 1 and switches[0]["void"] == "app neither in front nor in its service",
          f"no start row anywhere: void ({switches})")


def main():
    os.environ["TZ"] = "Asia/Kolkata"
    time.tzset()
    rows = read(watched() + ip_loss(-150) + [app(-100, "wifi.lost", net="100"), os_switch(0, "101"), os_switch(2, "101"),
                                            app(120, "default.available", net="101", transports="CELLULAR")])
    check(len(rows) == 1, f"two lines naming one network are one switch ({rows})")
    r = rows[0]
    check(r["void"] is None and r["d_os_s"] == 0.12, f"D_os is the first matching callback after the line, 0.12 s ({r})")
    check(r.get("wifi_address_gone_s") == -0.15, f"Wi-Fi's address loss read from ip's UTC timestamp, 0.15 s before ({r})")
    check(r.get("wifi_lost_s") == -0.1, f"onLost(Wi-Fi) before the switch kept, negative ({r})")

    rows = read(watched() + [app(-900, "default.available", net="99"), os_switch(0, "101"), app(50, "default.available", net="100"),
                             app(300, "default.available", net="101")])
    check(rows[0]["d_os_s"] == 0.3, f"a callback for another network is not the switch's ({rows[0]})")
    check(rows[1]["void"] == "no OS event", f"a default onAvailable no switch explains is void ({rows[1:]})")

    rows = read(watched() + ip_loss(-150) + [app(-100, "wifi.lost", net="100"), os_switch(0, "100"),
                                            app(30, "default.available", net="100", transports="WIFI")])
    check("wifi_address_gone_s" not in rows[0] and "wifi_lost_s" not in rows[0], f"Wi-Fi's loss is not a switch to Wi-Fi's ({rows[0]})")
    check(ct.summary(rows)["valid"] == 0 and ct.summary(rows)["valid_to_wifi"] == 1, "k is not taken from a switch to Wi-Fi")

    rows = read(watched() + [app(-990, "default.available", net="100")])
    check(rows == [], f"the onAvailable that answers the registration is no switch's, nor void ({rows})")
    rows = read(watched() + [os_switch(0, "101"), app(100, "service.stop"), app(200, "service.start"), app(220, "default.available", net="101")])
    check(not rows[0]["heard"], f"a callback from a registration made after the switch does not hear it ({rows[0]})")

    rows = read(watched() + [app(-50, "default.available", net="101"), os_switch(0, "101"), app(200, "default.available", net="101")])
    check(rows[0]["d_os_s"] == 0.2, f"a callback before its switch is not its D_os ({rows})")

    rows = read(watched() + [app(-500, "front.paused"), app(-400, "service.stop"), os_switch(0, "101"), app(90, "default.available", net="101")])
    check(rows[0]["void"] == "app neither in front nor in its service", f"neither in front nor in its service: void ({rows[0]})")
    rows = read(watched() + [app(-500, "front.paused"), os_switch(0, "101"), app(90, "default.available", net="101")])
    check(rows[0]["void"] is None, f"in the background with its service running: valid ({rows[0]})")
    rows = read([os_switch(0, "101"), app(90, "default.available", net="101")])
    check(rows[0]["void"] == "app neither in front nor in its service", f"no state row before the switch: void ({rows[0]})")

    rows = read(watched() + [app(-10, "clock"), os_switch(0, "101"), app(90, "default.available", step_ms=1000, net="101")])
    check(rows[0]["void"] == "wall clock stepped", f"a wall-clock step between the app's rows around a switch: void ({rows[0]})")
    rows = read(watched() + [app(-10, "clock"), os_switch(0, "101"), app(90, "default.available", step_ms=4, net="101")])
    check(rows[0]["void"] is None, f"4 ms of the two clocks' jitter is not a step ({rows[0]})")
    rows = read(watched() + [app(-10, "clock"), os_switch(0, "101"), app(90, "default.available", step_ms=20, net="101")])
    check(rows[0]["void"] == "wall clock stepped", f"a 20 ms step is past the 5 ms threshold ({rows[0]})")

    rows = read(watched() + [app(-500, "front.paused"), os_switch(0, "101"), app(50, "service.stop"), app(90, "default.available", net="101")])
    check(rows[0]["void"] == "app neither in front nor in its service", f"watched at the switch, not at its callback: void ({rows[0]})")
    rows = read(watched() + [os_switch(0, "101"), app(2000, "default.available", net="101")])
    check(rows[0]["heard"] and rows[0]["d_os_s"] == 2.0, f"a callback 2 s after its switch is within the 10 s window ({rows[0]})")
    rows = read(watched() + [os_switch(0, "101"), app(10_500, "default.available", net="101")])
    check(not rows[0]["heard"], f"a callback past 10 s does not hear the switch ({rows[0]})")

    on_boot_clock = -(T0 - BOOT_OFFSET_MS) - 3
    for log_after, joined in ((0, True), (5, True), (-1, False), (6, False), (on_boot_clock, False)):
        rows = read(watched() + [app(-10, "clock", log_after_ms=log_after), os_switch(0, "101"), app(90, "default.available", net="101")])
        want = None if joined else "the log's clock is not the app's wall clock"
        check(rows[0]["void"] == want, f"a clock row logged {log_after} ms after its wall_ms: void {want} ({rows[0]})")

    rows = read(watched() + [os_switch(0, "101"), os_switch(150, "101"), app(200, "default.available", net="101")])
    check(rows[0]["d_os_s"] == 0.2 and rows[0].get("second_line_s") == 0.15, f"D_os from the first line; the second's gap printed ({rows[0]})")

    rows = read(watched() + [os_switch(0, "101"), os_switch(20_000, None), app(20_040, "default.lost", net="101")])
    check(not rows[0]["heard"] and rows[0]["void"] is None, f"a switch whose callback never came is unheard, not void ({rows[0]})")
    check(rows[1]["to"] is None and rows[1]["d_os_s"] == 0.04, f"no default: heard by the default's onLost ({rows[1]})")
    s = ct.summary(rows)
    check(s["valid"] == 0 and s["void"] == 0 and s["unheard"] == 1 and s["to_none"] == 1 and "k" not in s, f"a move to no network sets no k ({s})")
    order_at_wifi_off = read(watched() + [os_switch(0, "100"), app(30, "default.available", net="100", transports="WIFI"), app(10_000, "default.lost", net="100"), os_switch(10_060, None)])
    check(order_at_wifi_off[1]["heard"] and order_at_wifi_off[1]["d_os_s"] == -0.06,
          f"no default: an onLost 60 ms before the line hears it, negative ({order_at_wifi_off[1]})")
    check(ct.summary(order_at_wifi_off)["unheard"] == 0 and "k" not in ct.summary(order_at_wifi_off), "an onLost before the line: heard, kept out of k")
    rows = read(watched() + [os_switch(0, "100"), app(1000, "default.lost", net="100"), os_switch(7000, None)])
    check(not rows[1]["heard"], f"an onLost more than 5 s before the line does not hear it ({rows[1]})")
    rows = read(watched() + [app(-100, "default.lost", net="99"), os_switch(0, "100"), os_switch(2000, None)])
    check(not rows[1]["heard"], f"an onLost before the previous switch is not this one's ({rows[1]})")

    rows = read(watched() + [os_switch(0, "101"), app(100, "default.available", net="101"),
                             os_switch(5000, "100"), app(5600, "default.available", net="100")])
    s = ct.summary(rows)
    check(s["valid"] == 2 and s["d_os_max_s"] == 0.6 and s["d_os_median_s"] == 0.35 and s["k"] == 2, f"the summary takes k from the largest ({s})")
    check([ct.k_for(x) for x in (0.18, 0.19, 1.09, 1.1)] == [1, 2, 2, None], "k = 1 below 0.19 s, 2 below 1.1 s, none past")
    check(ct.netid("for: x using NetworkAgentInfo{network{104}  handle{9}}") == "104" and ct.netid("for: x using null") is None, "the switch's netId after `using`")
    check(ct.ip_wall_ms("Timestamp: Thu Dec  4 20:50:33 2026 123456 usec") == 1796417433123.456, "ip's padded day read as UTC with its microseconds, whatever this host's zone")
    app_started_before_the_log()
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
