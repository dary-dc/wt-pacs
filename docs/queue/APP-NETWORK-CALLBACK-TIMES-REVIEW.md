state: done
started: 2026-12-24 21:37 UTC
heartbeat: 2026-12-24 21:43 UTC
by: z1pexymc
outputs: docs/queue/APP-NETWORK-CALLBACK-TIMES-REVIEW/findings.md on claude/work-ledger; reviewed claude/app-network-callback-times 33bb68470 (PR 830), not merged; fix row APP-NETWORK-CALLBACK-TIMES-FIX appended

## Plan

Decided: whether PR 830 (`claude/app-network-callback-times` 33bb68470) is ready to merge into `claude/release-v0`, or which fix rows it needs.
1. The clocks first: does `D_os` subtract two stamps of one clock? Read where each event's time comes from (the app's Logger, logcat's ConnectivityService line, `ip monitor` through phone_net.py) and how callback_times.py joins them; any step, zone or source offset between them is a blocker.
2. The page: pushed (18462c23e) before the first counted run (8605873c5's CI run); decision, outcomes, void rule as written; rows say what the page says.
3. The reader: rerun its test, redo mutants by hand on the void rules and the D_os subtraction; recompute the emulator's counts from the committed rows.
4. Claims inside fixtures (an emulator: behaviour only, no time quoted as a phone's); nothing outside the brief changed (gate.sh, phone_net.py); a simpler form looked for.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-24 21:41 UTC: 22:05 UTC: clocks, rows, mutants done (4 survivors); B1 move to no network counted unheard when onLost precedes the line; M1 the join unchecked (A11 logd clock). Next: findings.md and fix rows, then done.
2026-12-24 21:40 UTC: 21:58 UTC: clocks read (liblog main and A12: CLOCK_REALTIME; A11 and older: by persist/ro.logd.timestamp, could be monotonic); emulator rows: 111 clock rows logcat-minus-wall 0-1 ms; pre-registration and counts checked. Next: mutants by hand, a monotonic-stamp sitting through the reader, findings.md in docs/queue/APP-NETWORK-CALLBACK-TIMES-REVIEW/
2026-12-24 21:37 UTC: claimed. Next: the brief.

## Result

Blocked from merge: one blocker, so not ready to merge; APP-NETWORK-CALLBACK-TIMES-FIX and its review appended. Findings: `docs/queue/APP-NETWORK-CALLBACK-TIMES-REVIEW/findings.md`.
The two clocks: one clock on Android 12+ (liblog main `21819e996178` and android-12.0.0_r1 stamp `CLOCK_REALTIME`) and on the emulator (111 clock rows, logcat stamp minus the app's wall_ms 0 to 1 ms, measured from the committed rows). On Android 11 and older the log's clock follows `persist.logd.timestamp`/`ro.logd.timestamp` and can be the boot clock (source, android-11.0.0_r1).
B1: a move to no network whose onLost precedes the decision line (the order the run itself showed at Wi-Fi off, 8 of 8) is counted unheard, and the page's table sends unheard to "§2's cover reopened".
M1: the reader never checks the clock join its rows carry; a boot-clock log voids every switch as "app neither in front nor in its service"; the test sets the logcat stamp equal to wall_ms, so using the wrong stamp survives (up to 0.23 s on these rows).
m1 the second line is system_server's, not the app's; m2 D_os's anchor (first of two lines 89-285 ms apart) unstated; m3 three mutants survive (step 5→50 ms, window 10→1 s, the callback-time watch check).
Checked right: page pushed before the first run; reader rerun reproduces switches.jsonl and summary.json; behaviour counts recomputed; workflow as §CI machines asks; merges clean onto release-v0 c5089e005; line doc 11 607 bytes. The whole local gate was not run here; the line doc is the fix row's to update.
In plain words: the tool compares two times on the phone, and on modern Android they come from the same clock, so the comparison holds; on older Android it may not, and the tool should check that itself. It also miscounts one case (Wi-Fi off with nothing to fall back to) in a way that would wrongly reopen the decision. Both are small fixes before the phone run.
