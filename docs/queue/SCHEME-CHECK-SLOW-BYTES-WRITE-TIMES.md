state: done
started: 2026-12-28 01:58 UTC
heartbeat: 2026-12-28 02:29 UTC
by: bEQFwp1B
outputs: claude/iphone-scheme-check-stall 0ff7ceecea, PR 1084, run 52206518625; fix row SCHEME-CHECK-RUNNER-STALL-PROBE

## Resume

2026-12-28 02:24 UTC: Run 52206518625 ended at visit 2 with 4 slow sessions; rows committed with lab/viewer-shell/ios/slow_sessions_logs.py and slow_sessions_runner.py. Reading: S in each, the runner's ps sampler stalled over 8 s in 13 of 15 windows (chance 0.3-0.4). Next: results section and verdict in docs/app/evidence/scheme-check-stops-short.md, the fix row (a fine runner-lateness probe) on the queue file, line doc, ledger done.
2026-12-28 02:03 UTC: Protocol dfd847690f pushed, then 09b9163989 (stop at two slow sessions, lab/viewer-shell/ios/slow_sessions.py); run 52206518625 in progress on claude/iphone-scheme-check-stall. Pre-run: 11 of 26 sessions slow in 52200230052. Next: when the run ends, gh api .../actions/runs/52206518625/artifacts, fetch scheme-check-stall-ios27, commit to docs/app/evidence/scheme-check-stops-short/runs/52206518625-09b916398-ios27/, read each slow session, results section, verdict, fix row or why none.
2026-12-28 01:58 UTC: claimed. Next: the brief.

## Result

Done. Slow sessions (under 0.3 MB/s for over 3 s; lab/viewer-shell/ios/slow_sessions.py) are common, not rare: 11 of 26 path sessions in 52200230052 (11 of 24 visits), read before the run.
Protocol dfd847690f pushed before run 52206518625 at 09b9163989 (VISITS=48, stop at two slow sessions). It stopped at visit 2 with 4 slow sessions, both visits whole. Rows: docs/app/evidence/scheme-check-stops-short/runs/52206518625-09b916398-ios27/.
Against W/S/R, 15 sessions over two runs: ~~S in 11, W by its threshold in 2~~ S in 9, W by its threshold in 4 (inside the same stalls; corrected 2026-12-28 by SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES-FIX, B1), cwnd/RTT under 1 MB/s in 2 (loopback RTT 0.17 to 2.2 s). R in none.
P3 held in all 15: each window's longest server sample gap was 0.79 to 13.6 s. Around 13 of the 15 windows the runner's own ps sampler, which shares nothing with the server, also went over 8 s without a sample. Chance gives 3.3 and 1.7 of those; P(at least 9 of 11) is 0.0005 and ~~P(4 of 4) 0.03~~ (derived); 52206518625's 4 windows are two stalls, P about 0.14 to 0.17, no evidence on its own (corrected 2026-12-28, M1).
Verdict, provisional (the sampler takes one sample every 3 to 5 s): the runner stalls, and the server stalls with it. No server fix is due on this evidence.
Fix row: SCHEME-CHECK-RUNNER-STALL-PROBE and its review. A 50 ms lateness probe beside the server will settle it, and the check's rows will name a stalled runner.
Fixtures: dbts_a1, iOS 27.2 simulator, one xcode-27 runner (3 cores), loopback relay. Behaviour only, no iPhone's time.
Not counted: run 52209186671, started by a push of the scripts, cancelled before its visits. Commit 0ff7ceecea's message says "S in 12"; the page's count is 11. Gate --quick --no-browser --parts lab OK. CI's gate did not run (PR 1084's base).
For the owner: in the test runs the server sometimes sent slowly. We checked whether the server was to blame. Each time, a separate tool on the same test machine froze at the same moments, so the test machine itself was pausing, not our server. We will confirm this with a finer timer before calling it settled. No change to the server is needed so far.
