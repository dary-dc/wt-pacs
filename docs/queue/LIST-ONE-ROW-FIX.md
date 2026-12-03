state: done
started: 2026-12-03 13:56 UTC
heartbeat: 2026-12-03 14:12 UTC
by: hzJRQucm
outputs: claude/list-one-row 400779f46 (65d84a003 the fix and its test, 9bcce4c0b and ff5af3f00 series-check, 400779f46 README N2 and the line doc); no PR (the brief)
## Resume
Done. Next is LIST-ONE-ROW-FIX-REVIEW (a session that wrote neither), then the owner's word. Not merged by a row.
## Result
**B1 closed; N2 fixed, N1 left.** On `claude/list-one-row` 400779f46, over the review's 1443db310.

* The fix: `rowsOf` folds a view into its exact series' row only where `pairOf` names a served series **and** `checkPair(view, exact)`
  passes, the viewer's own rule. A refused pair keeps its two rows: the exact series linked by its id, the view as "AV1 view of <exact>".
* Test (measured): `list.test.mjs` gains a refused pair (an exact series without digests, one of another `sourceFingerprint`); the fixtures'
  exact metadata now carries what `checkPair` needs. Mutants: the `checkPair` line removed, fails; the level check removed, fails; the
  `meta.has` guard removed, passes (equivalent: `checkPair` throws on a missing series too; kept so the line reads without that knowledge).
* `series-check.mjs` serves `ref` (no digests) and `ref-q8-g8`: two rows, and `/?series=ref` fills `received 4, exact 0, no digest 4`, as on the
  parent. It passes on the branch and fails on the unfixed `list.js` (`/ links`: `ref` one row, "AV1 view · exact series").
* The review's own check (`LIST-ONE-ROW-REVIEW/list-review.mjs`) re-run on the branch: `ref` and `ref-q8-g8` each their own row; the DBT
  family one row, four links (exact 4/4, the resolution preview `htj2k-level 4`); the ultrasound family one row; lone, orphan and malformed
  each their own row, as the review saw them.
* N2: `client/README.md`'s sentence split, the list's clause ends before the way back. N1 (two views alike but for depth read alike) left:
  the demo's sets have none.
* Gate (measured): `scripts/gate.sh --quick`, GATE OK in 562 s, its usual skips (no ingest build, numpy, DICOM data, nginx, Firefox).
* Fixtures and limits: the contract's grey frame (160×160, 16-bit), 4 frames a series; the views are metadata over HTJ2K bytes, so an AV1
  link decodes nothing. One server, loopback, headless Chromium on SwiftShader, one 4-core container. Not timed: the list is not on a frame's path.
* In plain words: the new list put a breast volume's files under one row, but it also put a view under its exact series when the viewer
  would refuse to show that pair, so that exact series could no longer be opened from the list. Now the list asks the viewer's own pairing
  rule first; a pair it refuses stays as two rows, exactly as before the change, and everything else is unchanged.
