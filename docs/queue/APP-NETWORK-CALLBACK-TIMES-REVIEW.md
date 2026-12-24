state: started
started: 2026-12-24 21:37 UTC
heartbeat: 2026-12-24 21:41 UTC
by: z1pexymc
outputs: (none yet)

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
