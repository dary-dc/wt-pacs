# APP-NETWORK-CALLBACK-TIMES-REVIEW: findings

Blind review, 2026-12-24, of `claude/app-network-callback-times` at `33bb68470` (draft PR 830 into `claude/release-v0`
`c5089e005`, merges clean). The reviewer wrote none of the work. Read against the brief, §Reviews and the page
`docs/native/evidence/network-callback-times.md`.

## The two clocks (attacked first)

`D_os` = the app's `wall_ms` (`System.currentTimeMillis()`, read first in the callback) minus the decision line's
`logcat -v epoch` stamp (liblog's, in system_server). Ip's stamp enters only `wifi_address_gone_s`, never `D_os`.

* **Source, main** (re-fetched 2026-12-24, `system/logging` main `liblog/logger_write.cpp`, sha256 `21819e996178`, the
  page's): `if (LIKELY(timestamp == nullptr)) { clock_gettime(CLOCK_REALTIME, &ts);` and Java's `Log` reaches it through
  `__android_log_logd_logger(...) { __android_log_logd_logger_with_timestamp(log_message, nullptr); }`. Same at
  `android-12.0.0_r1` (`1122c0ab9339`): `clock_gettime(CLOCK_REALTIME, &ts);`. `logprint.cpp` main (`69d149e25ef2`)
  prints the entry's own seconds for `epoch` unless `monotonic_output`. So on Android 12 and later: **one clock**.
* **Source, Android 11 and older** (`system/core` `android-11.0.0_r1` `liblog/logger_write.cpp`, `cb8ce3f71e0b`):
  `clock_gettime(android_log_clockid(), &ts);` and (`liblog/properties.cpp`, `f7ac09afeb6b`) `"persist.logd.timestamp",
  ... "ro.logd.timestamp", ... return (tolower(do_cache2_char(&clockid)) == 'm') ? CLOCK_MONOTONIC : CLOCK_REALTIME;`.
  On such a phone with either property `m`, the line's stamp is the boot clock, not the app's wall clock (*theory*).
* **Measured on the emulator's rows** (run 51665989757, this reviewer's read of `phone-net.jsonl`): every app row
  carries both the app's `wall_ms` and its own logcat stamp. The 111 `clock` rows: logcat stamp − `wall_ms` 0 to 1 ms.
  So one clock there, to logcat's 1 ms. All 234 app rows: 0 to 230 ms, the large ones `available` rows, whose fields
  make a binder call (`getNetworkCapabilities`) after the clocks are read (*derived*: `Rows.kt` reads both before `fields()`).

Verdict: the same clock on Android 12+ and on this emulator; not guaranteed on 11 and older. The reader never checks
the join, though its own rows carry the check (M1).

## Blocker

**B1. A move to no network is counted "unheard" when its `onLost` precedes the line, and the page's table sends
"unheard" to "§2's cover reopened".** `heard()` takes the default's `onLost` for `to is None`, but `switches()` looks
only at `at <= t`. The run itself showed `onLost` before the line at Wi-Fi off in 8 of 8 (−63 and −34 ms in the two
read here). Hand-made rows: `watched() + [app(-60,"default.lost"), os_switch(0, None)]` →
`{'to': None, 'heard': False, 'void': None}`, summary `unheard: 1`. On a phone, Wi-Fi off with no mobile data would
reopen the decision from a reader artefact. The row's fix (four rules after the run) handled Wi-Fi's own loss but not
this. Simplest form: for `to is None`, take the default `onLost` within `LOSS_BEFORE_S` before the line as heard, its
`d_os_s` negative, kept out of `k` (it is not a move to a network); a test on the emulator's order, mutated.

## Major

**M1. The clock join is unchecked, and a log on the boot clock is voided with a wrong reason.** With the line on the
boot clock (Android ≤ 11, property `m`), hand-made rows give `'void': 'app neither in front nor in its service'`: no
wrong number, but a phone sitting lost and its reason misleading. And the test's `app()` writes the logcat stamp equal
to `wall_ms`, so a reader taking the app row's logcat stamp in place of `wall_ms` passes every test (mutant survived),
though on these rows that moves `D_os` by up to 0.23 s, more than the 0.19 s bound. Simplest form: the reader voids
the sitting ("the log's clock is not the app's wall clock") when a `clock` row's logcat stamp − `wall_ms` is outside
0 to a few ms; the test's `app()` gives the logcat stamp a delay; the phone's run records `ro.build.version.sdk`,
`persist.logd.timestamp` and `ro.logd.timestamp`.

## Minors

* m1. The page: the second line is "for the app's own (`TRACK_DEFAULT`)"; the rows say `uid/pid:1000/642`
  (system_server) in 48 of 48 lines; no line names the app's uid.
* m2. The page does not say `D_os` is anchored on the first of the two lines, which come 89 to 285 ms apart on the
  emulator (*behaviour*): the 0.367 s switch is 0.082 s from the second line, so the anchor alone would move the
  emulator's `k` from 2 to 1. The pre-registered anchor stands (the first is the decision); the reader could print the gap.
* m3. Mutants that survive although the page lists them as killed or claims the rule: `STEP_MS` 5 → 50 (only 4 and
  1000 ms tested), `MATCH_S` 10 → 1, and the watch check at the callback's time removed.

## Checked and right

Page pushed at `18462c23e` (20:58:54) before the first run (51665989757 at `8605873c5`, 20:59:25); decision,
prediction and table unchanged after the run, the reader's four later rules disclosed. The reader rerun on the
committed rows gives `switches.jsonl` and `summary.json` exactly. The behaviour claims recomputed: front 8 and service
8 heard and valid, neither 8 void and unheard; Wi-Fi's `onLost` before the line 6 of 8, its address after 8 of 8. No
emulator time is quoted as a phone's (its `k` = 2 is not given as a result). The workflow: push to its branch only,
`contents: read`, actions pinned by commit, no secret. Outside the brief only `scripts/gate.sh` (one test line) and
`phone_net.py` (`TZ=UTC`, `rule`, the tag), each needed. Comment budget ok; both tests pass here; the line doc 11 607
bytes, under 12 288. The local gate was not run whole (the previous row's container lacked the WASM package).
