# ONE-CONNECTION-TRIAL-FIX-REVIEW: findings

Blind review (this session wrote none of the trial, its review or its fix) of `claude/one-connection-trial` at `d3d7d3a6d`
(PR 747, into `claude/exact-pauses-fill`) against `docs/queue/ONE-CONNECTION-TRIAL-REVIEW/findings.md`, by §Reviews of
`docs/queue-measure-2026-12-22.md`, 2026-12-23. Verdict: **ready to merge: `claude/one-connection-trial`, `d3d7d3a6d`**. Not merged.

## Closed (each figure recomputed from `lab/exact-race/rows/one-connection-1223*.jsonl` and the committed summaries)

* **B1.** The verdict now rests on the press alone: C against PR, X LOSS +375 [−93, +656] n 7 and X DEEP18 +3 [−395, +109] n 10,
  both `tie` in `one-connection-1223-vs-PR.txt`; the rule quoted on the page ("at least two of LOSS, DEEP18, LTE") is the term
  used. The derived subtraction recomputes: first picture against PR, LOSS +182, DEEP18 +102 (same summary); 375 − 182 = 193,
  [−93 − 182, 656 − 182] = [−275, +474]; 3 − 102 = −99, [−497, +7]; labelled derived. J1 is the briefed design's further cost,
  the first picture the stand-in's (labelled theory, not separated), the jump-first variant owes no trial because X has no jump.
  The plain words say the same. An independent check (derived, this review): the per-round paired difference of
  (press − first picture), C against PR, own bootstrap, gives LOSS +84 [−191, +594] n 7 and DEEP18 −169 [−638, +70] n 10: ties
  too, so the verdict does not hang on the interval-shift shortcut.
* **B2.** J1 LTE against PR +116 [+95, +327] n 4, and +134 [+95, +327] n 5 with the top-up: as the two summaries give. The
  derived-against-measured sentence: DEEP18 0.82 and CLEAN 0.13 inside, LTE 0.12 under 0.34, LOSS 1.35 over: as the summary
  gives. The owner's range "about 0.1 s … 0.8 to 1.3 s": matches. `docs/lines/transport.md`'s line "+0.1–1.3 s" likewise.
* **m1.** Voids REL 19, PR 33, C 21 (recounted); PR LOSS X voided presses 1 212, 1 255, 1 260, 1 320 ms against a kept median
  of 1 259 (n 8): as written.
* **m2.** C's kept X visits with a frame sent twice: LOSS 7 of 11, DEEP18 9 of 12, CLEAN 6 of 10, LTE 1 of 3 (23 of 36); at most
  three frames, 1 390 756 bytes: as written. `docs/client/design.md`'s line "none of the 4.2 MB P with R sends twice" follows
  from m2 (the old "nothing" was wrong) and is in scope.
* **m3.** Last row 2026-12-23T14:47:45Z; "14:48" is right to the minute.

## Nothing else changed

`git diff fd044a96b d3d7d3a6d`: three files, the evidence page's Results, Predictions-checked, Verdict and For-the-owner lines
the findings name, one line of `docs/client/design.md`, one of `docs/lines/transport.md`. Nothing above §Results, no row, no
summary, no code. No stale wording left ("all three", "0.4 to 1.3", "+253", "at least half", "14:45", "owing a trial").

## Checks on the merged tree

`d3d7d3a6d` merged `--no-ff` onto `origin/claude/exact-pauses-fill` in a scratch tree (clean): every line doc within 12 288
bytes (`docs/lines/transport.md` 12 286), comment budget ok, `check_links.py` 3 unresolved (the base's three). Not run here:
the whole `scripts/gate.sh` (docs-only diff; CI runs no gate on a PR into this base).

## Minor (no fix row; for the end-of-file gatherer)

* **m1.** `docs/lines/transport.md` still says "review owed" for one connection; at merge it becomes "reviewed". The file is 2
  bytes under its cap, so the wording change must trim elsewhere.
