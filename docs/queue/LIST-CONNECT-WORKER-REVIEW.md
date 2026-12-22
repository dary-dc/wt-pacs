state: done
started: 2026-12-22 19:28 UTC
heartbeat: 2026-12-22 19:34 UTC
by: e5CEN9vV
outputs: docs/queue/LIST-CONNECT-WORKER-REVIEW/findings.md; reviewed claude/list-connect-worker ca89b2c07, PR 634; EXACT-CONNECT-WORKER appended

## Plan

Blind review of `claude/list-connect-worker` (`ca89b2c07`, PR 634) against LIST-CONNECT-WORKER's brief and §Reviews.
1. Read the diff from its base `55da266aa`; check nothing outside the brief changed (client view/viewer, stale-port test, line doc).
2. Rerun the claims: `lab/page-open/stale-port.mjs` at `cf6b51270` (the from-the-list case fails) and at `ca89b2c07` (3 cases ok).
3. Redo the mutant (the new `terminate()` removed) and add mine: terminate only on one path; terminate on success too.
4. Look for the simpler form; check the removed `terminate()` in `viewer.js` leaves no path with a leftover worker (refusal before connect).
5. Client unit tests and comment budget; merge-tree against today's `claude/release-v0` for conflicts.
Ends "ready to merge: claude/list-connect-worker, <commit>" or fix rows with their briefs. Not merged.

## Resume

2026-12-22 19:28 UTC: plan pushed; diff read (4 files, in brief). Next: rerun lab/page-open/stale-port.mjs at cf6b51270 and ca89b2c07, mutants, unit tests
2026-12-22 19:28 UTC: claimed. Next: the brief.

## Result

* Verdict: no blocker. ready to merge: `claude/list-connect-worker`, `ca89b2c07` (draft PR 634 into `claude/release-v0`); not merged. Findings: `docs/queue/LIST-CONNECT-WORKER-REVIEW/findings.md`.
* Claims rerun (measured): `lab/page-open/stale-port.mjs` at `ca89b2c07` ok in all three cases, 3 of 3 runs, 0 downloaders left; the new test on the base client fails "from the list" with 1 left.
* Mutants: the new `terminate()` removed, or kept on only one of the two paths: each killed. Terminating on success too survives this test and the client unit tests (n1).
* Fixtures and limits: one headless Chromium on loopback, a synthetic AV1 view's metadata and transport file, nothing listening; no series server, no phone, no other browser; the success path not exercised.
* Scope: four files, all in the brief; the removed `terminate()` in `connectView` leaves no path with a live downloader (read). Merges cleanly into `claude/release-v0` `524e57ed0`.
* Checked: client unit tests pass, comment budget ok, link check unchanged (3, as the base). Not run: the whole gate (no WASM client build here; `gate.log`); CI does not run on this branch, the merge's push does.
* m1 (read, not measured): `View.connectExact` has the same leftover when the lossless connect fails; the simpler form, `terminate()` in `#join`'s rejection, covers both. Action: EXACT-CONNECT-WORKER and its review appended.
* Line doc: none changed (a review has no output branch); `docs/lines/release.md` on the PR's branch already names the review owed.

For the owner, plainly: the fix does what it says. A page opened from the list whose connection fails no longer leaves a background download worker running. I reran the browser test and it passes. I also broke the fix on purpose in three ways, and the test caught each one. It is safe to merge. The same leftover worker most likely also happens when the lossless copy of a series fails to connect. That is queued as its own small fix with a test. Nothing needs your decision.
