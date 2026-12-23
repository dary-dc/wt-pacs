state: done
started: 2026-12-23 00:39 UTC
heartbeat: 2026-12-23 02:21 UTC
by: 6xmhqkew
outputs: claude/flaky-checks-fix 47e0cb773, PR 699

## Resume

2026-12-23 02:10 UTC: container restarted at row 38 of final/; resumed with SKIP=38 ./run.sh /tmp/fcf/tip-4a4e1d1cd /tmp/fcf/fix5 rows 40 20261227 (same order). Next: final table in README, gate --brief log, done
2026-12-23 02:03 UTC: PR 699 (draft into claude/release-gather-fixes); line doc e793d9e5e. final/ run in progress; next: final table, gate --brief log, HALF-RTT-FLAKE row, done
2026-12-23 02:02 UTC: 574c88dc9 pushed (goodbye test raw QUIC; mutation finish-without-acks fails 3/3). raw/: ask 0/40 vs 9/40 (p 0.001). Running final/run.sh /tmp/fcf/tip-4a4e1d1cd /tmp/fcf/fix5 rows 40 20261227. Next: README table, line doc, half-RTT row appended, PR, done
2026-12-23 01:43 UTC: af1bced46 pushed: raw-QUIC observer + written watch (screen 12/12 clean under full suite; M1 fails 3/3; no note → never wrote it). arrival/ rows: 47d81f9bb 12/40 vs 12/40 (not fixed). Next: raw/run.sh before vs /tmp/fcf/fix4, 40 interleaved, seed 20261226; README; GOODBYE-CLOSE-FIX row; line doc; PR
2026-12-23 01:18 UTC: 47d81f9bb pushed (arrival-based: relay passes 600 datagrams; M1 ask→fill priority fails 3/3). Running arrival/run.sh /tmp/fcf/tip-4a4e1d1cd /tmp/fcf/fix2 rows 40 20261225 in the ledger tree. Next: README of results, goodbye fix row appended, line doc, PR
2026-12-23 01:12 UTC: f7f5e989a (log-witness waits) did NOT fix: after/rows.rows shows ask fails ~same as before; cause is the client observer lagging under load (finish order degrades to stream-ID order). Uncommitted next attempt: relay passes 600 server datagrams after the loss and the test asserts which frames arrived whole (arrival-based). Next: finish after/ run, build, mutate, rerun 40 interleaved
2026-12-23 00:59 UTC: f7f5e989a pushed: ask test waits on 'fill written'/'ask written' log lines (mutated: ask priority→fill fails 3/3; no fill log → never logged). Load: tip full 8/30, no629 0/30, alone 0/30 (load/tip.rows, uncommitted). Next: 40 interleaved before/after (/tmp/fcf/tip-4a4e1d1cd vs /tmp/fcf/fix)
2026-12-23 00:48 UTC: b2d18a115 pushed (telemetry-check waitForURL); stand-in rows in docs/queue/FLAKY-CHECKS-FIX/navigation. Uncommitted: pipeline.rs 'fill written' debug + ask test waits on server log lines (current_thread). load run in progress (load/tip.rows); next: build, 40 interleaved runs before/after
2026-12-23 00:42 UTC: running load test on tip binary: docs/queue/FLAKY-CHECKS-FIX/load/run.sh (arms full/no629/alone, 30 each, seed 20261223) in /tmp/wt-ledger; next: fix ask test's sleeps, goodbye test, telemetry-check.mjs waitForURL
2026-12-23 00:39 UTC: branch claude/flaky-checks-fix at 4a4e1d1cd (from claude/release-gather-fixes); next: cause of both server tests' flakes (load vs behaviour), then telemetry-check.mjs wait on viewer URL
2026-12-23 00:39 UTC: claimed. Next: the brief.

## Result

Done. PR 699 (draft into `claude/release-gather-fixes`), `claude/flaky-checks-fix` 47e0cb773; evidence and raw rows in `docs/queue/FLAKY-CHECKS-FIX/README.md`.
Cause (measured, one 4-core container, debug, whole-suite runs, failure counts only): load from #629's two wire tests (8/30 with them, 0/30 without, 0/30 alone, p 0.002), meeting the tests' WebTransport client library (read: wtransport 0.7.2 holds at most four incoming streams waiting for a header, and drops unhanded streams at a close). Not the server: its behaviour did not move with #629.
Fixes: the ask-priority test dials raw QUIC, waits until the server has handed the fill and the ask to QUIC (test-only watch in link.rs), and its relay drops what was sent before each count; the goodbye test dials raw QUIC. Final, 40 interleaved runs each: ask test 9/40 before, 0/40 after (p 0.001); goodbye 0/40 both (5 in 330 earlier runs before the fix).
Two attempts that did not fix it (log-line waits 11/40 vs 15/40; datagram-count observer 12/40 vs 12/40) are recorded with their rows.
telemetry-check.mjs waits for the viewer's URL with the list link's click (CI run 51202852143); a stand-in fails the old wait 3/3 with CI's TypeError, passes the new 3/3.
Mutated: ask at fill priority fails 3/3; the watch's note removed fails; Link::finish without its ack wait fails the goodbye test 3/3.
Gate here: stopped at its WASM prerequisite (no wasm-pack in this container, not installed); server tests default and --features telemetry pass, lab-levers builds, comment budget ok. CI's gate does not run on this branch (push trigger is `claude/release-*`): it runs when the review merges it.
Appended: HALF-RTT-FLAKE and its review (that test failed 1 of 90 runs, cause not read). Owed: FLAKY-CHECKS-FIX-REVIEW.
For the owner: two server tests failed now and then because the client library the tests read through reorders or drops streams under load, not because the server did; the tests now read through the server's raw QUIC mapping, which hands over each frame as it arrives.
