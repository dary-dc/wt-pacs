state: done
started: 2026-12-28 03:33 UTC
heartbeat: 2026-12-28 04:09 UTC
by: uEdtUqZ7
outputs: claude/iphone-scheme-check-stall 0f0ac5afe7, PR 1084, run 52218094606; rows SCHEME-CHECK-RUNTIME-BUSY and its review

## Resume

2026-12-28 04:09 UTC: Results c0843b9205, line doc pushed; merges clean onto claude/iphone-named-buffer-link, line doc 12 287 bytes; next: append SCHEME-CHECK-RUNTIME-BUSY and its review to docs/queue-measure-2026-12-22.md, then done
2026-12-28 04:07 UTC: Run 52218094606 rows pushed; by the rule: unsettled (runner 3, unsettled 3, on time 1); next: results section, the next row appended, line doc, done
2026-12-28 03:58 UTC: Waiting on run 52218094606 (ios job, started 03:40); then download scheme-check-stall-ios27 into docs/app/evidence/scheme-check-stops-short/runs/52218094606-f34edd757-ios27/, read with tick_windows.py
2026-12-28 03:49 UTC: Waiting on run 52218094606 (ios job); then download scheme-check-stall-ios27 into docs/app/evidence/scheme-check-stops-short/runs/52218094606-f34edd757-ios27/, read with tick_windows.py
2026-12-28 03:39 UTC: Gate log pushed (server tests by hand, wasm-pack absent); waiting on run 52218094606; then download scheme-check-stall-ios27, commit to docs/app/evidence/scheme-check-stops-short/runs/52218094606-f34edd757-ios27/, read with tick_windows.py
2026-12-28 03:37 UTC: Tickers pushed f34edd7573, run 52218094606 started; next: gate, then wait for the run (gh api repos/dary-dc/wt-pacs/actions/runs/52218094606), download artifact scheme-check-stall-ios27, read with tick_windows.py
2026-12-28 03:36 UTC: Protocol pushed 798e1efbe3 on claude/iphone-scheme-check-stall; next: push the tickers (server/telemetry/src/ticks.rs, tick_windows.py, workflow WTPACS_TICKS_PATH), wait for the run, read with python3 lab/viewer-shell/ios/tick_windows.py <run>/host
2026-12-28 03:33 UTC: claimed. Next: the brief.

## Result

Done. Unsettled by the rule fixed before the run; the runtime provisional. claude/iphone-scheme-check-stall 0f0ac5afe7 (PR 1084), run 52218094606.
Protocol 798e1efbe3 pushed before the run's push at f34edd7573. Two 50 ms tickers in server/telemetry/src/ticks.rs (a std::thread, a runtime task), on only when WTPACS_TICKS_PATH is set, built only with telemetry; read by lab/viewer-shell/ios/tick_windows.py, checked before the run on run 52212068537 (runner, runtime, sampler each 11 of 11 by stand-in logs).
Run: 9 visits, all whole, 7 slow sessions. By the rule: runner 3 (thread 54 to 97 % past due), unsettled 3 (thread 37 to 45 %, task 85 to 92 %), server on time 1: no class reaches two thirds. The prediction (runner everywhere) refuted in five of six.
Derived: the thread ticker is late everywhere (median 152 ms, past due 77 % of the run, as the Python probe), the task less (median 19 ms, 55 %); in the three unsettled windows the task was late well over its background while the thread was not; the sampler's own write is not the sole cause. Theory: a thread that only sleeps is held by macOS timer coalescing, not the CPU.
Tests: the ticker test passes and fails on two mutants (the task's lines dropped, renamed); series-server tests with and without telemetry, server-telemetry tests pass; the gate's prerequisite step needs wasm-pack, absent here (not installed), so the gate ran by hand for the server parts only; browser, native, decoder steps not run; CI's gate did not run (the PR is into claude/iphone-named-buffer-link).
Merges clean onto claude/iphone-named-buffer-link; line doc 12 287 of 12 288 bytes.
Appended: SCHEME-CHECK-RUNTIME-BUSY (a reference thread on a timer not coalesced, append_row's own time, the workers' busy time) and its review.
Fixtures: dbts_a1, iOS 27.2 simulator, one xcode-27 runner (3 cores), loopback relay, one run; behaviour only, no iPhone's time.
For the owner: we put two timers inside the server to see whether the test machine or our server makes the slow moments. The answer is still not clear: even the server's own simple timer was late most of the time, which looks like the machine saving power on idle timers rather than being busy. The server's main work loop did look late in half the slow moments when the plain timer was fine, so our server is the likely cause there, but that needs one more run with a better timer before we change anything.
