state: done
started: 2026-12-03 13:29 UTC
heartbeat: 2026-12-03 13:33 UTC
by: hj95VpQ6
outputs: findings in this file; the check docs/queue/LIST-ONE-ROW-REVIEW/list-review.mjs; rows LIST-ONE-ROW-FIX and -FIX-REVIEW appended; reviewed claude/list-one-row 1443db310
## Resume
Done. Next is LIST-ONE-ROW-FIX (appended), then LIST-ONE-ROW-FIX-REVIEW. The push of the review's line to `docs/lines/client.md`
on `claude/list-one-row` was refused here (another row's branch); LIST-ONE-ROW-FIX writes it.
## Result
**One blocker (B1), two nits.** Reviewed `claude/list-one-row` 1443db310 against `claude/eval-release` c5b811b9b, blind to the author's claims.

* **B1, an exact series whose pair the viewer refuses can no longer be opened from the list (measured).** `rowsOf` folds an exact series into a study
  when a view's `pairOf` resolves to it, without the viewer's `checkPair`. Its only links then run through that view, and every one is refused.
  The review check served `ref`, an exact series with no `xxh3-64` digests, and `ref-q8-g8`, a view of it. On the parent's list, `/?series=ref` opened it:
  `received 4, exact 0, ..., no digest 4`. On the branch, `ref` is one row, "AV1 view · exact series", and its exact-series link,
  `/?series=ref-q8-g8&delivery=exact`, shows `error: refused: exact series "ref" has no xxh3-64 frame digests, so no frame of it could be shown as lossless`.
  The brief requires that "a refused one still behave[s] as before". The demo's sets carry digests, so the demo itself does not hit this.
  The fix (recommended): admit a view into a study only where `checkPair(view, exact)` passes as well as `pairOf`. A refused pair then keeps its two rows,
  as before. Add a test, mutate it, and extend `series-check` with the case.
  The alternative: point "exact series" at `/?series=<exact>` directly. That opens a refused exact series too, but it drops the `?delivery=` the brief names.
* N1 (nit): two views with the same groups and the same Q (a different depth) get the same words. The demo's sets do not hit this (one Q; G 1 and 8).
* N2 (nit): in `client/README.md`, the inserted parenthesis splits the sentence. "…LIST-ONE-ROW), and the viewer under `?series=` shows a link back…"
  now reads as part of the list's clause.
* Passed. `list.test.mjs` and `pair.test.mjs` pass. 16 mutants of `list.js` (this review's own: the level filter, the exact-only and preview-only checks,
  the single-view and groups/Q words, the exact and level links, the try/catch, the size cell, the study's views kept as rows, the lone view's note,
  the level found by name, the study's name linked, the views list kept to one) are each killed. `series-check.mjs` passes, and it fails with the
  parent's `list.js` (`/ links`). The review check, on the branch and on the parent, opened every link of: a DBT family (exact, level, G 1 and G 8 views: one row,
  four links, the exact link 4/4 exact, the resolution preview `delivery level ... htj2k-level 4` on a 70 px canvas), an ultrasound family
  (exact and one view, no level: "AV1 view · exact series", exact 4/4), a lone series, an orphan view and a malformed view (each its own row,
  the same status as on the parent). The host of one series opened at `/` with no way back (series-check).
* Fixtures and limits: the contract's grey frame (160×160, 16-bit), 4 frames a series. The views are metadata over HTJ2K bytes, so an AV1 link opens
  (`codec av1`) and decodes nothing, on the branch as on the parent. Its URL, `/?series=<view>`, is the parent's, unchanged. No real AV1 view: the
  demo's sets need `lab/av1/data`, which is not in this container. One server, loopback, headless Chromium on SwiftShader, one 4-core container.
  The full gate was not run: the PR's own run is `--quick`, GATE OK, 598 s. Not timed: the list is not on a frame's path.
* In plain words: the new list folds a breast volume's four files into one row with a link for each way to open it. That works for every family tried.
  It has one gap. Before, any exact series on the host could be opened from the list. Now, if the viewer refuses to pair an exact series with its view
  (for example, the exact series lacks the per-frame fingerprints that prove a frame lossless), the list still folds it under that view. Every link then
  ends in a refusal, so that series can no longer be opened from the list. The fix is small: fold a view in only when the viewer would accept the pair.
