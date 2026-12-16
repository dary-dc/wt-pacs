# docs/lines/proposals.md: the map of removed sections

From `claude/release-v0` `71550b59b` (142 397 bytes, 1 522 lines) to `claude/line-docs-proposals` `9e83f135c` (4 136
bytes, *measured*, wc -c). One line per removed section, by the old file's lines: "done at <PR>" with where its verdict
now lives, or "moved to <place>". Every section was written on `claude/proposals` (PR 358, merged into `main` 11-13),
`claude/dav1d-lazy`, `claude/oq-integrity` or `claude/demo-simplify`; the whole text stays at `git show
71550b59b:docs/lines/proposals.md`, which the scripts in `lab/proposals/` cite by section. Open items are named, with
where each now stands; checks are by name and keyword, PR states by `gh api` 2026-12-16 about 03:10 UTC.

* l.1–6, the header (branches `claude/proposals`, `claude/oq-integrity`, `claude/demo-simplify`): rewritten; the new
  header names this map.
* l.7–50, §Consolidated (one row per proposal, 11-13): moved to the new §One view (row per proposal to its evidence
  file). Its open rows, each checked: P1, P2, P3, P6, I1 open cells moved to their evidence files (One view); I2 done at
  I2-RUN (`state: done`; not adopted, `docs/client/evidence/integrity-model.md`); I3 done at OQ-INTEGRITY-FIXES
  (`state: done`); S1, S3–S7 done (`docs/reviews-2026-11-13.md` §4), S2 and S5 then the owner's; S3/S6's
  CLEAN-2-REVIEW dropped, carried by `claude/unified` (`queue-2026-11-14.md` l.1137); FS1–FS11 (PR 366, merged);
  FD1–FD3 (PR 383, merged) decided as the cache (`docs/client/design.md` §Decided, 2026-12-01); H1 done at HTJ2K-A1-RUN,
  H2 decided as the resolution preview, H3 withdrawn (PR 324 closed unmerged); N1 decided (the deploy uses the host
  network, §Decided 2026-12-01); F1 decided (only a lost ask asked again) and PR 378 open, moved to new §PRs; F2 PR 376
  and 377 open, moved to new §PRs; T1 decided (telemetry sampled), TELEMETRY-COST dropped (`queue-2026-11-14.md`
  l.1136), PR 370 in `client.md` §PRs. *Named, not proposed* (Cubic's startup, decode-bound fill): done, in
  `congestion-controller.md` and `fill-bound-on-phone.md`.
* l.51–62, §The next wave: P6-RULE3 never queued, its open question moved to new §Owed runs
  (`dav1d-fetched-on-need.md` rule (3)); HTJ2K-A1 done (HTJ2K-A1-RUN, -REVIEW, -BUILD, -BUILD-REVIEW status files);
  BBR-IW-READ never queued, moved to new §Owed runs (`congestion-controller.md` l.43); TILES-STEP held, never queued
  (`queue-2026-11-14.md` §Trimmed 2026-11-18), moved to new §Owed runs.
* l.63–111, §Optimize's preamble (rig, fixtures, rules): done at PR 358; folded with each P into its evidence file.
* l.112–217, §P1: done at PR 358; `docs/client/evidence/congestion-controller.md` (folded from `5b4c3341` §P1).
* l.218–370, §P2: done at PR 358; `decode-speed-of-the-optimal-quality-picture.md`.
* l.371–462, §P3: done at PR 358; `wake-before-lossless.md`.
* l.463–533, §P4: done at PR 358, withdrawn; cited only at `71550b59b` (new §One view says so); its BBR form R4 in
  `congestion-controller.md`.
* l.534–602, §P5: done at PR 358, withdrawn; `measurement-noise-floor.md`.
* l.603–702, §P6: done on `claude/dav1d-lazy` `7cf46ef7`; `dav1d-fetched-on-need.md`.
* l.703–730, §Integrity's preamble: done on `claude/oq-integrity` `39a7bdd3`; `optimal-quality-reconstruction-digest.md`.
* l.731–814, §I1: the same; built as PR 368 (open draft, in `client.md` §PRs).
* l.815–857, §I2: done at I2-RUN; `integrity-model.md` l.222–229.
* l.858–880, §I3: done at OQ-INTEGRITY-FIXES; the label's rule in `docs/client/design.md` §Decided.
* l.881–889, §Integrity: what is not proposed: named only, nothing open; at `71550b59b`.
* l.890–910, §Sources: carried by the evidence files that folded §Integrity.
* l.911–1024, §Simplify (S1–S8): done; state in `docs/reviews-2026-11-13.md` §4.
* l.1025–1059, §Red team: done at PR 358; folded into `measurement-noise-floor.md`, `wake-before-lossless.md`,
  `congestion-controller.md`.
* l.1060–1073, Corrections to §P6: `dav1d-fetched-on-need.md` (folded from it).
* l.1074–1087, Corrections to §Integrity: `optimal-quality-reconstruction-digest.md` (folded from it).
* l.1088–1115, Corrections to §Simplify: done; S-items' state in `docs/reviews-2026-11-13.md` §4.
* l.1116–1137, §Round 2's preamble: done at PR 358; with each R in its evidence file.
* l.1138–1148, §R0: `measurement-noise-floor.md`.
* l.1149–1257, §R1: done at PR 358; `decode-speed-of-the-optimal-quality-picture.md` (cites it) and
  `optimal-quality-reconstruction-digest.md` l.76; TILES-STEP its held follow-up (above).
* l.1258–1336, §R2: `congestion-controller.md`.
* l.1337–1389, §R3: `wake-before-lossless.md`.
* l.1390–1442, §R4: `congestion-controller.md`; its unexplained cause moved to new §Owed runs.
* l.1443–1511, §R5: `dav1d-fetched-on-need.md`.
* l.1512–1522, MEASURE-1's data read: nothing proposed; Cubic's overflow in `congestion-controller.md`, P2's failed
  page runs FIX-2's and REVIEW-2's, B0 the audit's; at `71550b59b`.

Kept in the new file: PRs 375, 376, 377, 378 (open drafts, heads not ancestors of `71550b59b`); the two open questions
and TILES-STEP; one wait for the owner (closing those four after the next phone round). Also changed:
`docs/lines/README.md`'s sentence on what is cited from this file.
