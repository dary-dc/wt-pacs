# RELAY-FIRST-PICTURE-CAUSE-FIX-REVIEW: findings (2026-12-26, blind)

Reviewed: `claude/relay-first-picture` `576abb791..471d87fbf` (PR 1002, base `claude/page-whole-phone-kit`), against
`RELAY-FIRST-PICTURE-CAUSE-REVIEW/findings.md` (B1, m1-m3) and the fix row's plan. This session wrote neither the study,
its review nor the fix.

## What holds

* **Scope.** `git diff --stat 576abb791 471d87fbf`: `relay-first-picture.md`, `page-whole-phone-cost.md`,
  `docs/lines/app.md` only; no code, no rows, no workflow. The pre-registered prediction's text is kept, one dated
  pointer added ("that row is corrected above, 2026-12-26").
* **Every restated number recomputed** from `run-51977163871/first-picture.jsonl` at `471d87fbf` (*derived*, one emulator):
  `dial` to the last byte, (a) − (b): +2, +94, −21, +22 ms, mean +24.25; the page's last byte less the relay's
  "frame read": 46, 39, 25, 43 ms; the relay's "page's socket" before (a)'s `sessionOpen`: 4, 2, 6, 4 ms ("2 to 6");
  within an arm (max − min over 4 rounds): to `dial` 621 (b) / 143 (a), decode (`decoded` − `last byte`) 184 / 340,
  paint (`painted` − `at the view`) 178 / 288; widest first-picture gap 421 ms ("0.42 s"). The segment rows
  (−42..−75, +44, +145, +29, +97) and first-picture (a) − (b) (−212, −4, +384, −421) unchanged and as the rows give them.
* **B1 (1)** closed: the `dial`-to-last-byte row added as the like-for-like share, and the `sessionOpen` cut explained
  from the theory table's own `onopen` step. **B1 (2)** closed: the theory row struck through and corrected in place,
  dated; the verdict corrected in place quoting its first reading; the slow-link line withdrawn by its reason, labelled
  *theory*; the plain words say a first reading was wrong. `page-whole-phone-cost.md`'s "29 to 145 ms" likewise, dated.
* **m1-m3** as written: the (b)-first order in 3 of 4 rounds in the fixtures; per-arm ranges; the dry run's spread *theory*.
* **Merge** onto `claude/page-whole-phone-kit` `eebbe38fc` in a scratch tree: clean; line docs within 12 288 bytes;
  `check_links.py` 5 unresolved on the kit's tip and on the merge, none new. Gate not run (documents only); CI runs none
  on this branch.
* Nothing elsewhere in `docs/` still quotes the withdrawn 0.12 s, 0.24 s or 29-145 ms for this relay (`git grep`).

## Blocker

None.

## Minor

* **m1.** `docs/lines/app.md` reads "dial to last byte (a) − (b) +2 to +94 ms both signs": the range is −21 to +94
  (the rows: +2, +94, −21, +22). A line doc's wording: for the row that gathers minors, no fix row.

ready to merge: claude/relay-first-picture, 471d87fbf
