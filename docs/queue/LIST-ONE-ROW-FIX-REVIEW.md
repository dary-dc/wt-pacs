state: done
started: 2026-12-03 14:15 UTC
heartbeat: 2026-12-03 14:32 UTC
by: ivHQ8sqZ
outputs: findings in this file; LIST-ONE-ROW-FIX-REVIEW/branch-400779f46.txt and parent-c5b811b9b.txt (the review's check, every link opened); reviewed claude/list-one-row 400779f46
## Resume
Done. No blocker: nothing appended. Not merged (the owner's word). The line doc on claude/list-one-row still ends "Waiting: LIST-ONE-ROW-FIX-REVIEW";
this row does not push to another row's branch, so whoever next touches that branch (or the PR's opener) adds "re-reviewed, B1 closed, no blocker".
Owed by someone who can: the draft PR from claude/list-one-row into main, body docs/queue/LIST-ONE-ROW/pr-body.md (LIST-ONE-ROW's Resume).
## Result
**B1 closed, no blocker; nothing else moved.** Reviewed `claude/list-one-row` 400779f46 against the reviewed 1443db310 and the parent c5b811b9b, as a session that wrote neither.

* **B1, in a browser (measured).** `LIST-ONE-ROW-REVIEW/list-review.mjs` re-run on the branch and on the parent's `list.js`: `ref` (no digests) and `ref-q8-g8` are
  again two rows, and `/?series=ref` gives the parent's status exactly, `received 4, exact 0, not exact 0, no digest 4`. `lone`, `bad`, `orph-q8-g8` and `ref-q8-g8`
  give the same status line on branch and parent; the DBT family is one row of four links (exact 4/4; resolution preview `htj2k-level 4`), the ultrasound family one row of two.
* **The test kills its mutant (measured).** In `list.test.mjs`: the `checkPair` line removed, fails; the level check removed or turned into the old `lossy` check, fails.
  The `meta.has` guard removed survives, an equivalent mutant as the fix row says (`checkPair` throws on a missing series and the throw is caught).
  The dropped `m.lossy === undefined` condition is covered: `checkPair` refuses an exact series with `lossy` ("is not an HTJ2K series").
* `series-check.mjs` passes on the branch and fails with 1443db310's `list.js` (`/ links`: `ref` one row, "AV1 view · exact series"), as the fix row says.
* **Nothing else moved.** 1443db310..400779f46 touches `list.js`, `list.test.mjs`, `series-check.mjs`, `client/README.md` (N2's split, one clause for a refused pair) and
  `docs/lines/client.md`, all in the brief's scope. The viewer reads the same `/series/<id>/metadata` through the same `checkPair`, so the list folds exactly the pairs the viewer opens.
* Nits, the author's call, none blocking: N1 left as stated; N3 (new) the `meta.has` guard is redundant with `checkPair`, kept for reading.
* Gate (measured): `scripts/gate.sh --quick` on 400779f46, **GATE OK in 694 s**; skipped by name: the native window check, numpy-based checks, the stacks end to end and the two
  ingests (no fetched data, no ingest build), Firefox and the cross-codec arm, `check_equivalence --local` (no nginx).
* Fixtures and limits: the contract's grey frame (160×160, 16-bit), 4 frames a series; the views are metadata over HTJ2K bytes, so an AV1 link decodes nothing (on branch
  and parent alike); one server, loopback, headless Chromium on SwiftShader, one 4-core container. No real AV1 view, phone, GPU or link. Not timed: the list is not on a frame's path.
* In plain words: the list's first version put a view under its exact series even when the viewer would refuse to show that pair, so such an exact series could no longer
  be opened from the list. The fix asks the viewer's own pairing rule first. Opened in a browser, that series is again its own row and opens exactly as before the list
  changed; every other kind of series behaves as before, and the test fails if the rule is taken out. Ready for the owner's word on the PR into `main`.
