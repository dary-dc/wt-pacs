state: done
started: 2026-12-24 04:43 UTC
heartbeat: 2026-12-24 05:10 UTC
by: 1qaWXCfw
outputs: docs/queue/NEARBY-SMALL-WINDOW-FIX-REVIEW/findings.md; ready to merge: claude/nearby-small-window a5f5c27ee, PR 802; CI branch claude/release-nearby-small-window-fix-review

## Resume

2026-12-24 05:10 UTC: Still waiting on CI gate run 51512297573 (a5f5c27ee); then GATE_RESULT in findings.md and ledger.py done.
2026-12-24 05:01 UTC: Findings pushed (no blocker, m1-m3). Waiting on CI gate run 51512297573 on claude/release-nearby-small-window-fix-review (a5f5c27ee); then fill GATE_RESULT in findings.md and ledger.py done.
2026-12-24 04:49 UTC: 05:10: new test fails on 2ef69c294 3/3; mutants noserve/nolive/headret killed; rerun pushed 04:19:35 before first row 04:29:54, table recomputed; a5f5c27ee pushed to claude/release-nearby-small-window-fix-review for CI's gate. Next: wait gate run, write findings, done.
2026-12-24 04:45 UTC: 04:55: claimed; window tests pass at a5f5c27ee. Next: new tests on 2ef69c294's downloader, mutants, rerun page vs rows; findings in docs/queue/NEARBY-SMALL-WINDOW-FIX-REVIEW/findings.md
2026-12-24 04:43 UTC: claimed. Next: the brief.

## Result

No blocker. Ready to merge: claude/nearby-small-window, a5f5c27ee (PR 802; release-v0's tip 8d8f81d40 is its ancestor).
The new test "a want held by a re-dial asks no acknowledged frame again" fails on 2ef69c294's downloader 3 of 3 (frame 16 twice at W = 16) and passes at a5f5c27ee; every client/view, client/transport and lab/viewer Node test passes.
Mutants redone: want never served after the dial (killed by "... served once the session is back"), no wait on the session (killed by the re-dial test), the burst test's run-ended-at-every-want (killed by "a pass over a series in groups ..."), so removing the burst test loses no kill.
Rerun: protocol 7305958d1 pushed 04:19:35 UTC, first row 04:29:54; 40 rows in order.py's order; summary.py's table and the page's first-pass figures recomputed independently, every cell holds.
Nothing outside the brief changed; comment budget ok; line docs in size. CI's gate on a5f5c27ee (pushed as claude/release-nearby-small-window-fix-review) green, run 51512297573; this container's gate stops at the WASM prerequisite.
Minor: m1 only the first slow pass crosses the link (later gestures read the cache); m2 P6 had no threshold; m3 the rerun pre-registered by the session that ran it, as its brief asked. docs/queue/NEARBY-SMALL-WINDOW-FIX-REVIEW/findings.md.
Fixtures and limits: one 64-frame 512 x 512 ultrasound cine (lossy-sourced, a function check), Node harness for the re-dial, headless Chromium rows not rerun here, one container; no phone.
The client line doc still says "review owed": left for the merge, since pushing to the reviewed branch would move the commit reviewed.
For the owner, in plain words: the fix for pictures fetched twice when the connection re-opens while you move is real, its test catches the old code, and the slow-link check was done honestly; it can be merged.
