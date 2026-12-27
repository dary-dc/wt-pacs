# VIEWER-PAGE-CACHE-HOLD-FIX-REVIEW: findings

Blind review of `claude/viewer-page-cache-hold-fix` at `82a68ffc00` (PR 1065): the `beforeunload` close in
`client/viewer/viewer.js` and `View.close()` made idempotent, design and rows in `docs/transport/evidence/admission.md`
§2026-12-27 "ending a left page's sessions". The reviewer wrote none of it (the fix's status file: `by: LdfLWXmD`).

## Protocol of the review's own runs (pre-registered 2026-12-27 07:20 UTC, before its counted run)

Workflow `.github/workflows/page-cache-hold-fix-review.yml` on `claude/viewer-page-cache-hold-fix-review`, the same
job as the fix's (GitHub `ubuntu-24.04`, Chromium 141 under playwright 1.56.1), two steps:

1. `lab/page-cache-hold/interleave.sh 30`, seed 20261228: the fix `da2e3de60c` against a narrower mutant `6badada991`
   that keeps the `beforeunload` listener and its touch reload but drops its `view.close()`. Its rows label the mutant
   `unchanged`. *Prediction:* the mutant is refused 1 s after the leave in about two thirds of its runs, as the
   unchanged page was (20 of 30); the fix in 0. A mutant refused in 0 of 30 says the listener's presence, not the
   close, gave the place back, and the design's theory is refuted.
2. `lab/page-cache-hold/touch-during-leave.mjs 30`: a stand-in page (not the product's viewer: no view, no session,
   only the fix's listener) left by a link whose next page answers 1.5 s later, a tap or a key 300 ms into the wait.
   *Prediction* (from a run here on Chromium 159, 3 and 5 a cell): without the listener the next page is reached 30 of
   30; with it 0 of 30, the reload replacing the navigation the reader asked for.

Behaviour only: no time from the runner is quoted.
