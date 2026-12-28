state: done
started: 2026-12-28 04:12 UTC
heartbeat: 2026-12-28 04:18 UTC
by: X8BCh2EX
outputs: docs/queue/SCHEME-CHECK-SERVER-TICK-REVIEW/findings.md on claude/work-ledger 679bf2c590; reviewed claude/iphone-scheme-check-stall 0f0ac5afe7 (PR 1084), not merged; rows SCHEME-CHECK-SERVER-TICK-FIX and its review

## Plan

Decided by the brief: a blind review of SCHEME-CHECK-SERVER-TICK on claude/iphone-scheme-check-stall 0f0ac5afe7 (PR 1084).
1. Addendum pushed before the run: 798e1efbe3's commit time against run 52218094606's head commit f34edd7573 and its start.
2. Rows are what the addendum says: host/ticks.log fields, the per-window reading in tick_windows.py against the addendum's text and threshold.
3. Recompute each ticker's past-due share per slow window from ticks.log against path.jsonl's longest sample gap, with an independent script; compare to the results table.
4. Built only with telemetry: ticks.rs and its call site behind cfg(feature = "telemetry"), no product path; build the server without the feature and grep the binary/objects.
5. Mutate the reading (a ticker always on time) and see the verdict move; redo the ticker test's mutants.
6. Nothing outside the brief changed: git diff 2b001fe80b..0f0ac5afe7 --stat.
Ends "ready to merge: branch, commit" or fix rows and their reviews. Findings in docs/queue/SCHEME-CHECK-SERVER-TICK-REVIEW/findings.md.

## Resume

2026-12-28 04:17 UTC: 04:40 UTC: series-server tests pass with and without telemetry; merge onto claude/iphone-named-buffer-link clean, line doc 12 287. B1 found: the reading counts the thread's time outside its sleep (its own writes) as on time, 1.5-2.2 s of each unsettled gap; with it the thread is 87-99 % in all six late windows (background 81 %). Next: findings.md, fix row and its review, note under SCHEME-CHECK-RUNTIME-BUSY, done
2026-12-28 04:16 UTC: 04:31 UTC: rows' counts hold; default build has no ticks (no WTPACS_TICKS_PATH string, no server-telemetry dep; with telemetry: present); ticker test passes, fails on task-lines-dropped, renamed, period x3, but passes with lateness always 0 and with the thread's due taken after its sleep (m1). Next: series-server tests with and without telemetry, then findings.md and done
2026-12-28 04:14 UTC: 04:22 UTC: plan pushed; addendum 798e1efbe3 pushed alone 03:36:10 before f34edd7573 03:36:26 (activity API); every share, median, p90, wake count, 3 s spans recomputed independently (/tmp scripts), all hold; reading mutants move the verdict (thread on time -> runtime 6, both -> sampler 6); pre-run stand-in checks reproduce 11/11. Next: rows.jsonl counts, build without telemetry, ticker test and its mutants, then findings.md and done
2026-12-28 04:12 UTC: claimed. Next: the brief.

## Result

Done, one blocker, not ready to merge: claude/iphone-scheme-check-stall 0f0ac5afe7 (PR 1084), run 52218094606.
Holds: protocol 798e1efbe3 pushed alone at 03:36:10, the run's push f34edd7573 at 03:36:26 (the branch's push log); every share, median, p90, wake count and the 250 spans recomputed by an independent script and as the page; the reading's mutants move the verdict (thread on time: runtime 6; both: sampler 6); the pre-run stand-in checks reproduce 11 of 11; the tickers are absent from a default build and present with telemetry; server tests pass with and without telemetry; merges clean onto claude/iphone-named-buffer-link, line doc 12 287 bytes.
B1: tick_windows.py counts only [due, wake]; the thread's time between a wake and its next sleep (its own writes) reads as on time. That time is 1.5 to 2.2 s of each of the three unsettled gaps. Counted, the thread is 87 to 99 % past due or outside its sleep in all six late windows, against 81 % over the run (derived, not pre-registered). The page's "runtime late while the thread was not held" and "points to the runtime, provisionally" do not hold.
Task wakes fall inside 7 of the thread's 8 longest such spans, so the process was not wholly frozen: likely the thread's own write stalled (theory).
Appended: SCHEME-CHECK-SERVER-TICK-FIX (the reading and the page corrected in place, no run) and its review; a note under SCHEME-CHECK-RUNTIME-BUSY (its reference thread must not write, or must time its writes; count its time outside sleep).
m1: the ticker test passes with lateness always 0.
Not run here: the whole gate (no wasm-pack); CI's gate does not run on a PR into that branch. Line doc not touched: the branch is not this row's.
Fixtures: dbts_a1, iOS 27.2 simulator, one xcode-27 runner (3 cores), loopback relay, one run of 9 visits; behaviour only, no iPhone's time.
Findings and scripts: docs/queue/SCHEME-CHECK-SERVER-TICK-REVIEW/.
For the owner: the earlier row said our server's main loop looked like the cause in half the slow moments. That came from a counting gap. The server's plain timer thread was also stuck in those moments, while writing its own log. So nothing yet points at our server. The most likely suspect is a stalled disk write on the test machine. The next run should time each write.
