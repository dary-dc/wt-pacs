state: done
started: 2026-12-28 04:58 UTC
heartbeat: 2026-12-28 05:10 UTC
by: 8PgvqnuD
outputs: review of claude/fill-frames-sent-twice f5b937970b (PR 1090): B1, not ready to merge; findings docs/queue/FILL-FRAMES-ASKED-THEN-ACKED-REVIEW/findings.md; rows FILL-FRAMES-ARRIVAL-TEST-HELD(-REVIEW) appended

## Plan

Decided: blind review of claude/fill-frames-sent-twice at f5b937970b (PR 1090) against the brief and its plan; nothing merged.
1. M1's six frames: reread their ask-arrival and serve times from run 52209410254's rows; recompute the 0.15-2.57 s.
2. The cause (writes wait on quinn's send window; asks decided between writes) read against the server's source at 7116106679.
3. The fix db93d4a3d7 read: simplest form, what it removes (forget_acked), nothing outside the brief changed.
4. Each new test run on the fix and on 7116106679; the stated mutants (M1-M3, D) redone.
5. Run 52221653610's counts recomputed from its rows (twice-sent frames 5 vs 11; asked-before-whole 0 vs 4; 12/12 whole; byte medians).
6. Pages: corrections dated with the old lines kept; m4 note; WIRE.md/design lines.
Ends "ready to merge: claude/fill-frames-sent-twice, <commit>" or blockers with fix rows; findings in docs/queue/FILL-FRAMES-ASKED-THEN-ACKED-REVIEW/findings.md.

## Resume

2026-12-28 05:05 UTC: parent 7116106679: arrival test fails (carried 2 times), D fails the stop test 3/3; arrival test flaky at the tip under load (6 of 48, the ask taken before frame 1's write: Ok((0, true))); next: tip mutants MA-MC, six frames' times, source read, findings
2026-12-28 05:01 UTC: counts of 52221653610 recomputed from counts.txt (equal); tip built in /tmp/tgt; the arrival test failed once of 11 runs at the tip with its 3 siblings; next: full-suite repeats for the failure message, parent and mutant runs, six frames' times, source read
2026-12-28 04:58 UTC: claimed. Next: the brief.

## Result

Done. Blind review of claude/fill-frames-sent-twice f5b937970b (PR 1090): one blocker, not ready to merge. Findings: docs/queue/FILL-FRAMES-ASKED-THEN-ACKED-REVIEW/findings.md.
Rechecked: the six frames' times, reread from run 52209410254's rows (six.py), equal the page's table; waits 0.153 to 2.574 s. The cause read against the source: quinn-proto 0.11.19's default send window of 10 000 000 B, ASKS_AHEAD 8, and send_frame awaited whole. The fix read: underway is quinn's stopped() pending. Nothing outside the brief was changed, and no simpler form was found.
Tests: at 7116106679 the arrival test fails ("frame 0 carried 2 times"); mutant D fails the stop test 3 of 3. At the tip, three mutants are each caught. Run 52221653610's counts recomputed: 11 against 5 frames twice, 4 against 0 asked before whole, 9 and 12 of 12 visits whole, byte medians 1.042x both. Two "ask answered" lines.
Merged onto bd8c3db96f: no conflict. cargo test 196 and telemetry 202 passed; comment budget and line docs ok. Not run: scripts/gate.sh stops at its prerequisites (no WASM build). CI ran no check on the tip.
B1 (measured, a 4-core container): the arrival test fails its precondition with no change to the tip. It failed 6 of 48 runs six at a time, and 1 of 11 runs of the an_ask group. Each time the cause was Ok((0, true)): the ask landed during frame 1's read, before the server was held in frame 1's write. Rows FILL-FRAMES-ARRIVAL-TEST-HELD and its review are appended.
m1: base's predicted range of 0 to 4 missed, since visit 18 had 5. m2: 1 210 936 B, not 1 210 937.
For the owner: the server change is right. When the page asks for a frame the server is already sending, the server now remembers that the moment the ask arrives, so the copy in flight answers it. One new test is unreliable on a busy machine: the server sometimes handles the ask a moment sooner than the test expects. The test then fails even though the server behaved correctly. A short row fixes the test before the merge.
