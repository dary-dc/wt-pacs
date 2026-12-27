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

## Results

**The design against its sources** (read again 2026-12-27 by this reviewer). The HTML standard's *unload a document*
is quoted verbatim: "Fire a page transition event named pagehide…" then "Update the visibility state of oldDocument
to "hidden"." So `visibilitychange` is ruled out as written. *Beginning navigation*: "Let unloadPromptCanceled be the
result of checking if unloading is canceled…" runs in its in-parallel steps before the document state is made and the
response fetched, as the design says. The 204/205/`Content-Disposition: attachment` sentence is verbatim. web.dev's
*bfcache* is verbatim. The design leaves out the clause before "avoid": "it is still unreliable", which the kept
`pagehide` close covers. Candidates (2) and (3) are ruled out on the costs named. No source is misread.

**The fix's rows, reread from the artifact.** Artifact 17959247841 of run 52066942528 is byte-identical to
`lab/page-cache-hold/rows-52066942528.tsv`. Recomputed: unchanged page refused 20 of 30, restored 9, one more not
restored; fix refused 0 of 30, restored 30 of 30. Other ways of leaving: no FAIL line in any row. The design and its
protocol (`e7d4ca85be`, 06:08:29) came before the counted run (06:09:07, on `dea04a9074`), and are unchanged after it.
CI on PR 1065 at `82a68ffc00`: gate native, lab, product, deploy and parts green.

**The mutant redone** (run 52073278683, `ff6f211d9a`, Chromium 141.0.7390.37 under playwright 1.56.1, GitHub
`ubuntu-24.04`, seed 20261228; rows `lab/page-cache-hold/review-rows-52073278683.tsv` on
`claude/viewer-page-cache-hold-fix-review`; label `unchanged` is the mutant). The mutant keeps the `beforeunload`
listener and drops only its `view.close()`. Mutant: refused 1 s after the leave 18 of 30, restored 8, 4 more not
restored. Fix: refused 0 of 30, restored 30 of 30. The prediction held. The close is what gives the place back, not
the listener's presence. Scope as the fix's: loopback, one page at a time, `--max-sessions-per-address 1`, a leave by
`goto` to `about:blank`.

**B1 (blocker): the touch reload cancels a leave the reader asked for.** The fix adds `pointerdown` and `keydown`
listeners at `beforeunload` that call `location.reload()`. Until the next page commits, the old page still gets
input, and a reload started then replaces the reader's navigation. Stand-in `lab/page-cache-hold/touch-during-leave.mjs`
(the fix's listener alone on a plain page; no view, no session: not the product's viewer; a link whose next page
answers 1.5 s later; a tap or a key 300 ms into the wait). Same run, Chromium 141
(`lab/page-cache-hold/touch-52073278683.tsv`): without the listener the next page was reached 30 of 30 (tap) and 30
of 30 (key); with it 0 of 30 and 0 of 30, and the viewer reloaded instead. Here on Chromium 159 the same, in 3 and
5 runs a cell. *Theory*: a reader whose next page is slow to come (a phone on a poor link, mobile first) and who taps
or presses a key while waiting is sent back to the viewer. No test covers this path (the design says so).
What the listener serves: a navigation that does not unload. The viewer starts none (*read*: its only link is the
list's, `/`; the report button downloads through `a.download`, which fired no `beforeunload` here on Chromium 159).
Simplest form: drop the two listeners and their comment, and keep the `beforeunload` close and the idempotent
`View.close()`. A page left by a navigation that did not unload then stays shown with no session, as any closed view;
that case is not one the product makes.

**Minor m1.** The design says "a leave that fires no `beforeunload`" stays on the `pagehide` close. Which leaves those
are on a phone is not measured, and the design says so. No action.

**Line doc.** `docs/lines/release.md` is 12 283 bytes on the fix merged onto `claude/release-v0` (cap 12 288). The
review adds nothing there: the fix row's line covers it.

**Verdict:** not ready to merge. B1 gets the fix row VIEWER-PAGE-CACHE-HOLD-FIX-2 and its review.
