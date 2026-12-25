state: done
started: 2026-12-25 14:25 UTC
heartbeat: 2026-12-25 14:34 UTC
by: 3pkLYNNz
outputs: review of claude/page-failures-shown 0a6d99cc0, PR 883; findings in docs/queue/PAGE-FAILURES-SHOWN-REVIEW/

## Plan

Decided: whether `claude/page-failures-shown` 0a6d99cc0 (PR 883) stands as its brief asks, and whether each failure the page shows reads right to a reader. Not merged (the row's merge rule).
1. Diff against `claude/release-v0` 851d5130c: nothing outside the brief changed; no new lever in the product (only `client/transport/*.test.mjs`, `client/viewer/failure-check.mjs`, `run_check.sh`, `lab/viewer/*`, docs).
2. Rerun the claims: the node tests; `run_check.sh`'s failure check if this container can build what it needs, else say what did not run.
3. Redo three mutants (one node, two browser where they run), each test failing on it.
4. Read each failure message the check asserts as a reader would; look for a simpler form of the check.
5. Verdict: blockers as fix rows with their reviews, or none; minors listed. Ends with the plain-prose explanation for the owner.

## Resume

2026-12-25 14:29 UTC: 14:40 UTC: claims rerun on 0a6d99cc0: failure-check.mjs 3 of 3 (vendor fetched, release build); cache.test ok; downloader.test 10 of 11 ok, one run failed under the cargo build's load (its FAIL line lost to tail). Next: three mutants, reader-read of each message, verdict
2026-12-25 14:25 UTC: claimed. Next: the brief.

## Result

Done, no blocker: `claude/page-failures-shown` 0a6d99cc0 (PR 883) stands; not merged (the row's rule). Findings: `docs/queue/PAGE-FAILURES-SHOWN-REVIEW/findings.md`.
Rerun (measured, one Linux container, Playwright's Chromium, SwiftShader, the check's own series): `failure-check.mjs` 3 of 3; `cache.test.mjs` ok; `downloader.test.mjs` 23 of 24, one failure beside a cargo build, not reproduced.
Mutants (`mutants.log`): four redone, each failing its test, one new (the restore without `prepare()`: picture off by 252).
Scope: tests, the check, one `run_check.sh` line, two lab modules, docs; no product file, no new lever.
Gate did not run here (no transport WASM build, nothing installed); CI did not run (no check runs on 0a6d99cc0).
Reading (measured, screenshots in the findings dir): the author's five misreadings confirmed. New: a refused frame is not seen on a phone (412 px, the bar hidden, the slice reads `1 / 3 · …` for good) nor at 800 px (the error past the status line's cut); the failed check's mark ends "X, not shown". Added as readings 6 to 8 to PAGE-FAILURES-SHOWN-FIX (not started), with the visible text asserted at 412 and 800 px.
Minors m1 to m4 in the findings.
Ready to merge: `claude/page-failures-shown`, 0a6d99cc0, once the gate runs green on it.
For the owner: the new tests do what they say: each breaks when the code it guards is broken. Looking at the page itself, the worst case is a frame that cannot be decoded: on a phone the reader sees a black slice marked as still loading, with no word that it failed, and on a laptop the error is cut off the end of the status line. That and a confusing "not shown" wording are added to the fix row already queued.
