state: done
started: 2026-12-28 06:15 UTC
heartbeat: 2026-12-28 07:11 UTC
by: kZPxi5mx
outputs: claude/scheme-check-sampler-write f3e669d03d, PR 1092, runs 52238189320 52242810659

## Resume

2026-12-28 07:09 UTC: Run 52242810659 rows pushed: hand-off >=100 ms in 2 of 351 (157, 123 ms), row_write up to 757 ms off the worker; next: results section, fix row SCHEME-CHECK-SAMPLER-HANDOFF and review, gate by hand, line doc, done
2026-12-28 06:51 UTC: Step (2) taken by the rule: writer thread 8c7103b40b (reading 13c30a83d5, same push, commit before the code); run 52242810659 in progress; next: download scheme-check-stall-ios27 to docs/app/evidence/scheme-check-stops-short/runs/52242810659-8c7103b40-ios27/, append_row and row_write counts, python3 scratch windows read, results for both runs, line doc, done
2026-12-28 06:49 UTC: Run 52238189320 rows pushed: write alone >=100 ms in 4 of 466 rows (max 234 ms), none in a slow window; by the rule step (2) is taken; next: writer thread in server/telemetry/src/path.rs, test mutated, push (runs the job again), then results for both runs
2026-12-28 06:39 UTC: Run 52238189320 ios job running since 06:21; next: download scheme-check-stall-ios27 to docs/app/evidence/scheme-check-stops-short/runs/52238189320-104b34d4a-ios27/, count append_row >=100 ms in host/ticks.log, python3 lab/viewer-shell/ios/busy_windows.py <dir>/host, results, line doc, done
2026-12-28 06:29 UTC: Gate log pushed (server steps by hand); draft PR 1092; run 52238189320 in progress; next: download scheme-check-stall-ios27 to docs/app/evidence/scheme-check-stops-short/runs/52238189320-104b34d4a-ios27/, count append_row >=100 ms, busy_windows.py, results
2026-12-28 06:18 UTC: Protocol 5a9234798b pushed before the run; run 52238189320 at 104b34d4a7 in progress; next: download scheme-check-stall-ios27 to docs/app/evidence/scheme-check-stops-short/runs/52238189320-104b34d4a-ios27/, count append_row >=100 ms in host/ticks.log, python3 lab/viewer-shell/ios/busy_windows.py <dir>/host, results section; gate; draft PR into claude/iphone-scheme-check-stall
2026-12-28 06:16 UTC: Code 7e6bab3d69 on claude/scheme-check-sampler-write (open once, write timed alone, test mutated x3); next: the same CI job with SLOW=6 VISITS=24 on this branch, then compare append_row lines to run 52233365271
2026-12-28 06:15 UTC: claimed. Next: the brief.

## Result

Done. claude/scheme-check-sampler-write f3e669d03d, draft PR 1092 into claude/iphone-scheme-check-stall; runs 52238189320 (step 1) and 52242810659 (step 2); readings pushed before each run (5a9234798b; 13c30a83d5 in the same push as its code, its commit first).
Change, under telemetry only: the path sampler's rows go to one writer thread that opens each path once and writes each row in one write; append_row now times the hand-off on the worker, row_write the write.
Measured (one xcode-27 runner, one run per form, not interleaved): append_row at 100 ms or more: 27 of 269 rows, max 1 050 ms (open-write-close, run 52233365271); 4 of 466, max 234 ms (file opened once, the write alone); 2 of 351, max 157 ms (the hand-off). By the rule fixed before the run, step 1's 4 rows took step 2.
The write itself still reaches 757 ms, now off every runtime worker; no slow window's longest gap holds a write over 25 ms after either form (two of six did before). Late samples (gaps >= 500 ms): 25.6, 17.4, 14.3 %, one run each, not claimed.
Reference stalled 96-97 % in both runs: the runner question stays undecided.
Test: eight sessions' rows land whole and in order; fails with a thread per row and with the row not handed; a split write survives it (one writer: no in-process interleave; the old concurrent-append test kept). Step 1's form failed it on no append mode, a split write, a truncating open.
Gate: server steps by hand (wasm-pack absent), green: docs/queue/SCHEME-CHECK-SAMPLER-WRITE/gate.log; CI's gate does not run on this base. Merges clean onto claude/iphone-scheme-check-stall; line docs within 12 288 bytes.
Appended: SCHEME-CHECK-SAMPLER-HANDOFF (the two slow hand-offs: the process held, or serialize on the writer) and its review.
Fixtures: dbts_a1, iOS 27.2 simulator, one xcode-27 runner (3 cores) per run, loopback relay, SLOW=6, VISITS=24 (stops at visits 4 and 3); behaviour only, no iPhone's time.
For the owner: our measuring code used to stall the server's own work for up to a second while saving its log. It now hands the log to a separate helper, so the server's work no longer waits on the disk; the helper still waits sometimes, but out of the way. Two small pauses remain, probably the test machine itself, and a short follow-up checks that.
