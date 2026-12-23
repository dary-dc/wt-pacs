# PR-STOP-ON-LEAVE-TRIAL-FIX-REVIEW: findings (2026-12-23, blind)

Reviewed: PR 780, `claude/pr-stop-on-leave` at `3c720971d` (into `claude/one-downloader-trial`), the fix of `ca1304563`
against `docs/queue/PR-STOP-ON-LEAVE-TRIAL-REVIEW/findings.md` and the fix row's brief. This session wrote none of it.

## The code

* **Diff** (read, `git diff ca1304563 3c720971d`): `controller.js` one line (`#left` ends with `this.#askExactAhead()`, its
  `#askedAhead` reset gone), two tests in `controller.test.mjs`, one assert in `consumer.test.mjs`, the evidence page, the
  transport line doc. Nothing else; `consumer.js`, `downloader.js`, the TS session and `lab/` unchanged.
* **B1 closed** (measured): the probe's test `stopOnLeave asks a pressed slice again on return ...` passes at the fix and
  fails with `ca1304563`'s `controller.js` put back (82/83). Read: the stale `#askedAhead` left by the removed line can only
  block `#askExactAhead` while that slice is fetching; under `stopOnLeave` only the shown slice is asked, so it blocks nothing
  that would be asked; the same read covers a return before the cancel settles (`#left` then asks it).
* **M1, m1 closed** (measured): `mutants.py` (the review's 18, rerun here at `3c720971d`): 17 killed; 18 no longer applies
  (its text is the removed line, m2). M1's mutant (15) and m1's (8) killed by the new tests. Four mutants of the new line
  added (19 to 22): removing it, moving `#fetching.delete` after it, dropping `#askExactAhead`'s in-flight guard: killed;
  20, asking before `#pauseFill`, survives (n1).
* Tests rerun: consumer, downloader, controller 83/83, the TS session (`build.sh`, `test/run.mjs`), comment budget; the
  branch merged in a scratch tree onto `claude/one-downloader-trial` (`838814aba`, no conflict): every line doc within
  12 288 bytes, controller 83/83. `scripts/gate.sh --quick` stops at its prerequisites (no WASM client, no `wasm-pack`):
  `gate.log` here. No CI check run exists on `3c720971d` (the gate runs on `claude/release-*` pushes only).

## The page

* **m3 closed** (derived, own code on `lab/stop-on-leave/rows/count-1223.jsonl`): PRS's XJ exact bytes 254 101 B DEEP18
  (0.12× of PR's 2 157 351), 254 111 B LOSS (0.08× of PR's 3 068 698; 0.12× of the 2 113 277 B frame), LTE 0.19×, CLEAN
  0.49×; `exactStops` in counted PRS XJ visits: DEEP18 2 in 8, 1 in 3; LOSS 2 in 26, 1 in 21; LTE and CLEAN 1 in each: as
  the page.
* **m4 closed** (derived): XJ link bytes against the release's CLEAN X median 9 670 087 B: REL/PR/PRS DEEP18 1.48/1.06/0.87,
  LTE 1.53/1.53/1.32, CLEAN 1.48/1.48/1.37, LOSS 2.58/1.37/0.91; against the fill alone (7 556 810 B) PRS 1.11, 1.69, 1.75,
  1.17: as the page, the MB after.
* **No rerun** (read, `lab/exact-pauses/run.mjs` 202-229): one press, and XJ jumps to slice N−1 unpressed; `#left` there
  finds nothing owed with or without the fix. The pre-registered sections are untouched by the fix's commits.

## n1 (note, no action): `#left` resumes the fill and pauses it again when it asks

`#pauseFill()` then `#askExactAhead()` sends `pause(false)` then `pause(true)` when an ask follows; mutant 20 (the other
order) passes every test. `#fetchExact`'s own end has the same order, measured as PR; the fix follows it. Nothing to do here:
it changes nothing on the counted path, and a change belongs to PR's end too, not to this fix.

## Verdict

B1, M1, m1 to m4 closed, nothing else changed, no blocker. Ready to merge: `claude/pr-stop-on-leave`, `3c720971d`.
