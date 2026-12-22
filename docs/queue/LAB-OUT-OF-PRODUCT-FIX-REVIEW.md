state: done
started: 2026-12-22 22:09 UTC
heartbeat: 2026-12-22 22:14 UTC
by: LjSKHnDF
outputs: findings docs/queue/LAB-OUT-OF-PRODUCT-FIX-REVIEW/findings.md; ready to merge claude/lab-out-of-product fa51d36bc (PR 637)

## Plan

Decided: blind review of PR 637's fix commits b1c7a996f..fa51d36bc on `claude/lab-out-of-product` against the FIX brief (m1 to m5).
1. m1: `git grep` for any caller of `lab/frame-clock/sources.js` (LAB_SOURCES, sources.js, raf/channel/wait clocks) at fa51d36bc and on
   `claude/release-v0`; check the deleted test's gate step is gone and the doc pointers name b1c7a996f, which holds the files.
2. Diff b1c7a996f..fa51d36bc file by file: nothing outside m1, m3, m4, m5 (and the line doc, the PR body).
3. Rerun: cargo test --lib both builds; node steps touched; check_lab_absent.sh; comment_budget.sh; m5 mutant (drop the cfg'd field).
4. CI on the branch read via the API. Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-22 22:10 UTC: 2026-12-22 22:20 UTC: m1 checked (no caller at fa51d36bc; b1c7a996f holds both files), diff read: only m1,m3,m4,m5 + line doc. Next: cargo test --lib both builds in /tmp/wt-fix (server/), node clock/view tests, check_lab_absent, comment budget, m5 mutant.
2026-12-22 22:09 UTC: claimed. Next: the brief.

## Result

Done. Blind review of PR 637's fix, `claude/lab-out-of-product` b1c7a996f..fa51d36bc: m1, m3, m4, m5 closed, m2 falls with m1, nothing else changed, no blocker.
m1 checked again (read): no caller of `raf`, `channel`, `wait` or `lab/frame-clock/sources.js` at fa51d36bc or on `claude/release-v0` 524e57ed0; every `play` passes `timeout` or `posted`; b1c7a996f holds the deleted files, so the pointers hold.
Rerun (measured, a cloud container, Node 22): cargo test --lib 159 default, 177 lab-levers; m5's two mutants each fail a build; clock, view, view-worker, frame-clock and viewer-lever tests, check_lab_absent and comment budget pass; merges with release-v0 cleanly.
Not run: scripts/gate.sh (no wasm-pack, docker or browser here); no CI run exists on fa51d36bc. n1 (a nit: clock.js's line carries history) in `docs/queue/LAB-OUT-OF-PRODUCT-FIX-REVIEW/findings.md`. Line doc not touched: this row pushes to no branch but the ledger.
ready to merge: `claude/lab-out-of-product`, fa51d36bc (PR 637).
For the owner, in plain words: the cleanup of PR 637 did only what its review asked — the unused playback-clock variants are gone with nothing left calling them, and two notes and one line of server code were tidied. It is ready for your word to merge into the release.
