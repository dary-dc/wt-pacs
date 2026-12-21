# H3-PHONE-CELL-BUILD: gaps in the rule, reported (the rule is not edited)

1. **No move to read.** The dry run (nginx 1.29.8, Chromium 158 headless, relay rebinds) logged "quic no available client ids
   for new path" at every rebind and no "quic migrated to path". nginx asks for an unused client connection ID for a new path
   (`ngx_event_quic_migration.c`); Chromium's session pool sets none (`quic_session_pool.cc`; quiche's default path holds
   `EmptyQuicConnectionId()`): theory. If it holds on Android, the rule's H1-H3 prediction (S `moved` at most switches with one
   worker) fails and the two-worker control (check (i)) has no moves to lose. The owner decides whether the sitting runs S as
   written.
2. **The Alt-Svc GET.** "every GET before its first switch reports `h3`" read as leaving out the first GET, which is TCP by
   design on a first visit.
3. **`fell back` against `died`.** The rule lists both for a switch; a GET over `h2` after the switch reads `fell back` first.
4. **The host check's port change.** No HTTP/3 client on the lab host can change port: no Chromium there, and Alpine's
   libcurl (3.22: 8.14.1-r4; 3.23: 8.23.0-r0) depends on no `libnghttp3` (APKINDEX, read 2026-12-21). The check can show S starts
   with its phone configuration, answers, writes and labels both logs, and stops; the migration line on a port change is the
   dry run's (loopback, and it found none).
5. **The gate.** `scripts/gate.sh` stops at its prerequisites in the worker's container (no `wasm-pack`); `gate.yml` does not
   run on `claude/h3-phone-cell` or on PRs into `claude/migration-official`. The lab steps it holds and the link and comment
   checks were run alone: `lab-steps.log`.
6. **W's swap.** The rule's W S S W blocks swap 4434 between W's migration server and S; W's server is run by the sitting's
   own driver (not in the repository), so `h3.sh phone` refuses a taken 4434 and logs its own start and end, and the README
   gives the order.
