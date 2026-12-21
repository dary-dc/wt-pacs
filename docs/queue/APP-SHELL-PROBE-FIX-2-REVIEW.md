state: started
started: 2026-12-21 17:05 UTC
heartbeat: 2026-12-21 17:08 UTC
by: d7HTXWW5
outputs: (none yet)

## Plan

Decided by the brief: a blind second-round review of PR 584 (`claude/app-shell-probe`, the fix at a5d2568b9); not merged;
a blocker left open ends the row `blocked` for the owner. Steps, simplest first: (1) read the diff from 1b7707083 whole,
before the fix's Result; (2) each of B1, m1, m2, n1 of `APP-SHELL-PROBE-FIX-REVIEW.md` checked closed at its lines;
(3) the SDK and both builds redone from the README, unit tests, the merged manifests' targetSdkVersion read; (4) `node
smoke.mjs` redone, and mutants of this review's own on the m2 stand-ins and the target-level row field; (5) W2 read
against §9.4 of `docs/native/evidence/app-shell-options.md` as written; (6) anything else the diff changed beyond the
brief. Rules out: a phone run, timed claims, edits to the PR. Findings in §Findings here.

## Resume

2026-12-21 17:08 UTC: build redone from README: SDK android-37.0 + build-tools 35.0.0, both APKs (1,303,620 / 1,303,612 B), 6 tests pass, merged manifests + aapt2 badging targetSdk 37, compileSdk 37, cleartext only in allowed. Next: node smoke.mjs, m2 mutants, plain compileSdk=37 check, findings.
2026-12-21 17:06 UTC: diff 1b7707083..a5d2568b9 read whole (worktree /tmp/claude-0/probe); drafts: README 'Desktop smoke test' para lost its blank line (joins list item 3), 'judged at' target unsourced, n1 mapping omits I0. Next: SDK per README to ~/android-sdk, gradle build+tests with mirror init, manifests, smoke, mutants.
2026-12-21 17:05 UTC: claimed. Next: the brief.

## Result
