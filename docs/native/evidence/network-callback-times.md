# How long after Android's default network moves does an app's network callback come (`D_os`)?

Pre-registered 2026-12-24 by the session that builds the logger and the reader, before any run (this commit is the
page's pre-registration; the run's commit comes later). Labels: **source** (quoted verbatim, fetched 2026-12-24, the
file's sha256 first 12 hex digits), **theory** (follows from sources, not checked), **measured** (a run timed it,
named), **behaviour** (an emulator showed what happened and in what order; no time from it is a phone's).

## What it decides

`first-version.md` §2 (on `claude/native-shared-switch-parts` at `e7f5e5df7`) sets how many frames the native client
holds ahead (*nearby*'s depth `k`) by `D_os`, the time from the OS's decision to the app hearing it, and has no row for
it: "**`k = 1` covers 0.32–0.74 s + `D_os` while `D_os` < 0.19 s, `k = 2` while `D_os` < 1.1 s**".

| outcome on the phone (valid Wi-Fi-lost switches, the largest `D_os`) | leads to |
| --- | --- |
| every one < 0.19 s | `k = 1` for the first version on Android |
| some 0.19–1.1 s | `k = 2` |
| some ≥ 1.1 s, or a watched switch never heard | §2's cover reopened: `k` from the rows, the dial not on the callback alone |

The largest, not the median: a reader waits at the worst switch. Fewer than 5 valid switches: the verdict is
**provisional**.

**Prediction** (*theory*): tens of milliseconds — the decision is logged in the same method that goes on to tell the
apps (below), and the callback crosses one binder hop to an app whose process is running. `k = 1`. Refuted by any
valid switch at 0.19 s or more.

## The events and their clock

All three are the phone's wall clock (`CLOCK_REALTIME`) on Android 12 and later, so their differences need no offset
(on Android 11 and older the log's may not be: below, and the reader checks it):

* **The OS's decision**: ConnectivityService's line, logged at the switch's start (*source*, AOSP
  `packages/modules/Connectivity` main, `service/src/com/android/server/ConnectivityService.java`, `2cca74235bee`,
  `makeDefault`, with `DBG = true`):
  `log("Switching to new default network for: " + nri + " using " + newDefaultNetwork);`
  where the network prints as (`NetworkAgentInfo.java`, `de9bfa980eaf`) `"NetworkAgentInfo{" + "network{" + network + "}  handle{"`.
  Its time is liblog's (`system/logging` main, `liblog/logger_write.cpp`, `21819e996178`):
  `clock_gettime(CLOCK_REALTIME, &ts);` — what `logcat -v epoch` prints. Android 11 and older chose the clock by a
  property (*source*, `system/core` `android-11.0.0_r1`, `liblog/logger_write.cpp`, `cb8ce3f71e0b`):
  `clock_gettime(android_log_clockid(), &ts);` and (`liblog/properties.cpp`, `f7ac09afeb6b`) `"persist.logd.timestamp",`
  … `"ro.logd.timestamp",` … `return (tolower(do_cache2_char(&clockid)) == 'm') ? CLOCK_MONOTONIC : CLOCK_REALTIME;`
  — the boot clock, not the wall clock, on such a phone with either property `m` (*theory*; re-fetched 2026-12-24).
* **Wi-Fi's address going** (for `S`, the loss to the decision, not part of `D_os`): `ip -timestamp monitor`, whose
  stamp is (iproute2 main, `lib/utils.c`, `695f5d26f901`) `gettimeofday(&tv, NULL); tm = localtime(&tv.tv_sec);` —
  wall clock, in the local zone, so phone_net.py runs it with `TZ=UTC`. It is the time `ip` read the message, after
  the kernel's change (*theory*: an upper bound by the read's delay). The phone's `ip` may be an older iproute2; its
  line format is checked by the run.
* **The app hearing it**: the logger's row, `System.currentTimeMillis()` (wall) read first in the callback, beside
  `SystemClock.elapsedRealtimeNanos()` (boot time, never stepped).

The wall clock can be stepped (the network's time may be set when a network comes): a step between the decision and
the callback moves `D_os` by the step. The app's two clocks catch it: their difference, between its last row before the
switch (a `clock` row every second) and the callback's, moving by more than 5 ms voids the switch (*theory*: the
two reads' jitter is about 1 ms, `currentTimeMillis` being whole ms).

## The logger and the reader

`lab/devices/network-callbacks/`: one activity and one foreground service, no library. The service registers the
default-network callback and a callback for Wi-Fi and logs `onAvailable`, `onLost` and a capabilities change (only
when the transports or validation change) under the logcat tag `NetworkCallbacks`, and its own start and stop; the
activity logs when it is resumed and paused. A foreground service, because an app in the background without one can be
cached and frozen, and its callbacks then wait (*theory*).

`lab/devices/callback_times.py` reads phone_net.py's rows (`lab/devices/README.md` §The phone's network log):

* a **switch** is a ConnectivityService line naming a network other than the last one named (repeated lines for one
  network, one per request, are one switch); `using null` is a move to no network;
* its **`D_os`** is the first default `onAvailable` for that network after the line, within 10 s, before the next
  switch and before the service starts again (a new registration's `onAvailable` answers the registration, not the
  switch); for a move to no network, the default's `onLost` from 5 s before the line (and after the previous switch)
  on, so its `D_os` may be negative, and it is kept out of `k`: the app hears a loss first (§Results);
* `D_os` is anchored on the **first** of a switch's lines, the decision; the reader prints the second's gap
  (`second_line_s`);
* beside it, for a switch away from Wi-Fi only: Wi-Fi's `onLost` and its IPv4 address going, each relative to the line;
* **void**: the app neither resumed in front nor in its service at the switch or at its callback; the wall clock
  stepped (above); a default `onAvailable` that neither a switch nor a registration explains ("no OS event"); every
  switch of a sitting where a `clock` row's logcat stamp is not 0 to 5 ms after its `wall_ms` ("the log's clock is
  not the app's wall clock": the join the difference rests on, checked on the sitting's own rows). A watched switch
  with no callback is **unheard**, kept and counted apart;
* the summary's `k` is from the valid switches away from Wi-Fi, the largest `D_os`;
* a logcat line read twice (two logs of one buffer, below) is read once; its time is in the line. `ip monitor`'s lines
  carry none and are all kept.

**The app's start is in the log (2026-12-26).** The watch rule needs the app's `service.start` or `front.resumed` row
before the switch. phone_net.py asked logcat for `-T 1`, and logcat's own help (AOSP `system/logging`,
`logcat/logcat.cpp`, blob `7e79c6d7`) reads: "-T N Print most recent <count> lines (does not imply -d)." An app started
before the log therefore had its start cut off and every switch void; the sitting put the line back by hand.
phone_net.py now drops `-T`: logcat prints its buffer from the oldest line it holds and then follows (*derived*: "-d
Dump the log and then exit (don't block)", so without it, it dumps and blocks). The app's start is in the log while
logcat's circular buffer still holds it; once rotated out, no start row is seen and the switch stays void. Switches
from before the sitting are in the log too, each read by the same rules, its `at_ms` placing it. Checked by
`callback_times_test.py` through phone_net.py and a fake logcat that honours `-T N`: the app started before the log,
valid (fails on the reader and logger at `f238db911`); no start row anywhere, void; two logs of one buffer, one
switch; ip's repeated line under a later stamp, a second loss. Mutated: `-T 1` and `-T 2` restored, the repeat check
removed, it applied to ip's lines, the watch rule always true; all killed.

Checked by `lab/devices/callback_times_test.py` on hand-made lines (in `scripts/gate.sh`), each claim mutated: 17
mutants, all killed (repeated lines kept as switches, the callback window opened before the switch, any network
accepted, the watch check, the step threshold, the void "no OS event", the app rows' clock, ip's zone, `k`'s bound and
its taking the smallest, the move to no network, the service's stop, the registration's `onAvailable` taken as a
switch's, a callback after the service restarts, Wi-Fi's loss given to a switch to Wi-Fi, `k` from switches to Wi-Fi).
The last four were added after the emulator run below showed the cases (2026-12-24); the rows were read again with them.
**Corrected 2026-12-24** (the blind review): three mutants of rules claimed here survived — the step threshold at
50 ms, the window at 1 s, the watch check at the callback's time removed — and a reader timing the app's rows by
logcat's stamp in place of `wall_ms` passed too (the test's two stamps were equal); a move to no network whose
`onLost` came before the line was counted unheard. The fix's tests kill those and 11 more (the `onLost` window's three edges, a move to no
network in `k`, the clock join's check and its three bounds, the window at 20 s, the second line's gap and an anchor on
it): 15 mutants, all killed; the new tests of the loss, the join and the gap fail on the reader before the fix.

## The emulator run (behaviour)

`.github/workflows/network-callback-times.yml`, on a push to this row's branch: an Android 16 emulator (API 36,
`google_apis`, x86_64) on GitHub's Linux runner; `lab/devices/network-callbacks/emulator_run.py` turns Wi-Fi off and on
(`svc wifi`) in three app states, four rounds, the states in a seeded order (seed 20261224): **front**, **service**
(sent home, its service running), **neither** (sent home, the service stopped). It shows whether each event exists and
in what order: the line is logged, `ip monitor` is allowed to `adb shell`, the callbacks come for every switch, and the
void rule marks **neither**'s switches void and no other's. Expected (*theory*): front and service, every switch heard
and valid; neither, every switch void.

## On the phone

Beside the switches of the phone plan's network-change sitting (B), no minutes of its own: the APK installed and started shortly
before the sitting, so that its start is still in logcat's buffer when phone_net.py starts (its default tags include
`NetworkCallbacks`; its log begins at the buffer's oldest line), the reader over its rows afterwards. **Corrected
2026-12-26**: this read "started before the sitting, phone_net.py running", and phone_net.py's log then began at its
own start, after the app's: the reader voided every switch, and the sitting put the start line in by hand (§The logger
and the reader, *The app's start is in the log*). Recorded
before it: `adb shell getprop ro.build.version.sdk`, `getprop persist.logd.timestamp` and `getprop ro.logd.timestamp`
(on 30 or below with either `m`, the log is on the boot clock and the reader voids the sitting). The phone's
module may log the decision differently: a sitting whose rows hold no ConnectivityService line has no anchor and gives
no `D_os` (every callback "no OS event").

**iPhone**: unknown and not measured by this. Apple's path monitor reports an update with no system line an app can
read beside it, so the delay from the system's decision to the update has no anchor on that clock.

## Results

### 2026-12-24, the emulator (behaviour)

Run 51665989757 at `8605873c5` (GitHub's `ubuntu-24.04` runner; `google/sdk_gphone64_x86_64` Android 16, API 36,
`userdebug`; its `ip` is `iproute2-ss171113`); APK sha256 in [`SHA256SUMS`](network-callback-times/SHA256SUMS). Raw rows:
[`phone-net.jsonl`](network-callback-times/phone-net.jsonl), the states [`states.jsonl`](network-callback-times/states.jsonl),
the reader's [`switches.jsonl`](network-callback-times/switches.jsonl) and [`summary.json`](network-callback-times/summary.json)
(read again at the reader's final commit, and again with the fix: the summary unchanged, `second_line_s` added). 24 switches, 4 rounds × 3 states × Wi-Fi off and on.

* **Each event exists** (*behaviour*): ConnectivityService's line is logged at every switch, twice, both for
  system_server's own requests (`uid/pid:1000/642` in 48 of 48 lines, the first `REQUEST`, the second `TRACK_DEFAULT`;
  none names the app's uid), the second 0.012 to 0.285 s after the first (`second_line_s`, 24 of 24); the 0.367 s
  switch is 0.082 s from its second line, so the anchor alone would move these rows' `k` from 2 to 1: the first line,
  the decision, is the anchor as registered. The app's `clock` rows were logged 0 to 1 ms after their `wall_ms`
  (111 of 111): one clock here, to logcat's 1 ms (*measured*, the rows read again 2026-12-24, not rerun); `ip monitor` is
  allowed to `adb shell`, its stamps in the long form the reader parses; Wi-Fi's rules (`ip rule`) and address go in
  its rows too.
* **The void rule** (*behaviour*): **front** 8 and **service** 8 switches, every one heard, none void; **neither** 8,
  every one void, none heard (its callbacks unregistered with the service). Expected, and so.
* **The order at Wi-Fi off** (*behaviour*, 8 of 8 valid switches away from Wi-Fi): the default callback's `onLost`
  for Wi-Fi comes **before** the decision line, then the line, then `onAvailable` for mobile; Wi-Fi's IPv4 address
  goes **after** the line in 8 of 8; Wi-Fi's own callback's `onLost` comes before the line in 6 and after it in 2. A
  `svc wifi disable` tears Wi-Fi down first and the OS chooses after, so the app's first word of it is the loss, not
  the new default. `first-version.md` §1 has this as theory ("`onLost(Wi-Fi)` … can come before any `onAvailable`");
  here it is seen, on a clean disable only. Whether a phone's abrupt loss orders the same is the phone's run.

The workflow ran again at `c66b292ba` with the final reader (run 51667972224): the same counts, 24 switches, front and
service 8 each valid, neither 8 void and unheard; its rows are the artifact's, not committed.

No time from this run is a phone's: the reader prints a `k` for these rows, and it is not the first version's.

## Fixtures and limits

The reader's claims rest on hand-made lines modelled on the sources above, not on a phone's. The emulator's network
change is `svc wifi disable` (a clean disable, not a radio's loss), on a virtual Wi-Fi and modem; its order is
behaviour only. The decision line is the decision's log, not its effect in the kernel (`ip monitor rule` is logged for
that, unread). One phone, when it runs.

## For the owner, in plain words

When Wi-Fi drops, Android decides to move to mobile data and then tells the apps. How long that telling takes decides
how many images the app should keep ready ahead of the one you look at: under a fifth of a second, one is enough;
under about a second, two. Nobody has measured it. This adds a tiny app that writes down when it is told, next to the
moment Android wrote down its decision, both on the phone's own clock, and a reader that turns the two into that delay
and throws away any switch where the comparison cannot be trusted. It runs on the emulator now only to show the pieces
work; the number itself comes from the phone, alongside the switches already planned for it.
