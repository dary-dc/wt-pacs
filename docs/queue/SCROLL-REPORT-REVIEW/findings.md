# SCROLL-REPORT-REVIEW: findings on PR 574

Reviewed 2026-12-18 19:13 to 19:35 UTC, blind (this session wrote none of `claude/scroll-report`), at `0183df075` against
`claude/release-v0` `25a8a4f1b` (its merge base and tip at the review), by SCROLL-REPORT's brief in
`docs/queue-release-fixes-2026-12-18.md`.

**No blocker.** The review's merge was not pushed: the push of the merge commit to `claude/release-v0` was refused in
this session (see the status file), so the row ends `blocked` on that action only.

## What was checked

* The code read line by line: `client/viewer/telemetry.js` (`stepsOf`, `fromOf`, `choice`, `reportOf`'s bound),
  `viewer.js` (every caller of `show`: keys, wheel, slider, finger, the lab hooks; cine and the opening's `showFrame(0)`
  left out), the paint stamp's clock (`drawnMs + issuedAt` is the paint worker's epoch `drawn`, the same clock as the
  step's `now()`), `deploy/nginx/wt-pacs.conf.template` `$visit_kept`, `server/dev-server.py`, `deploy/visit_kept_test.py`.
* On the merged tree (`fb5eb19f9`, local): `telemetry.test.mjs` 13/13, `dev-server.test.py` 16/16, `visit_kept_test.py`
  2/2, `scripts/comment_budget.sh` ok.
* Mutants of this review's own (measured): dropping the comma in the bound, dropping the old *Don't send*, not clearing
  the last step after its paint, dropping the WebDriver test, the nginx automated line, the dev server's look-ahead:
  each fails a test. Dropping the 2048-step cap fails none (m1).
* The timed rows re-read from their raw lines (`lab/scroll-report/rows/waits-1218.jsonl`, 48 rows, 120 steps each): the
  per-round differences give the same medians, −0.08 ms off and +0.68 ms on (derived here with a separate script).
* The gate: `scripts/gate.sh --brief` stops at its prerequisites here (`client/transport/wasm/pkg/transport_wasm_bg.wasm`
  missing; wasm-pack absent and not installed): `gate.log`. The merged tree's gate is CI's run on the merge push, not run.

## Minor (none blocks)

* **m1** The memory cap `MOST_STEPS` (2048 steps) has no test: removing it passes every test.
* **m2** Telemetry on, 9 of 12 rounds were slower on this tree (mean +0.82 ms, median +0.68 ms [−0.10, +1.10] on a
  9 ms wait). A tie by the pre-registered rule, which counts any interval holding 0 as a tie; the protocol was
  pre-registered by the session that built the change, not by one that built nothing (`CLAUDE.md` §Measurement). The step
  record runs in both arms, so the on arm's gap, if real, is in what telemetry on adds (theory: the 1 s poll's report).
* **m3** A step's wait can be set by a cine paint: a reader steps to frame k, presses cine before k is painted, and
  cine's own paint of k (after wrapping) closes the step. Rare; the wait is then too long.
* **m4** `lab/visit-report/check.mjs` still asserts `schema === 3` and runs a WebDriver browser, whose reports the
  receivers now drop: the lab check fails as it stands. It is not in the gate.

## Plain words for the owner

The change does what the brief asked: each report now lists how the reader stepped through the slices and how long each
slice took to appear, says whether the visit is a person's, the team's or a lab run's, and the servers drop lab runs.
I found nothing wrong enough to stop it; four small gaps are listed above. I could not put it into the release branch
because this session was not allowed to push the merge; it is ready to merge as it stands.
