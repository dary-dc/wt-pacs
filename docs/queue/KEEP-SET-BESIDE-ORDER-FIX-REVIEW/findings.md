# KEEP-SET-BESIDE-ORDER-FIX-REVIEW: findings

Blind review, 2026-12-22 21:50–21:55 UTC, session t5EbAj9Z (the row was written by BAbS5S6X). PR 670, draft into `claude/release-v0`,
`claude/keep-set-beside-order-fix` at `3a2d7d7e5` (parent `claude/keep-set-beside-order` `d7fcae08b`, PR 666, reviewed ready). The
branch merges into `claude/release-v0` without conflict (`git merge-tree`). Read against the brief, the row's plan and §Reviews.

## Measurement (*measured*, recomputed from the raw rows with my own reader, `recompute.py` → `recompute.txt`)

* Order of commits: the bound `c2b5899b1` 21:27:33, the protocol `808802da3` 21:28:18, the counted rows `af474e9c6` 21:43:54. The
  locating finding (`ea3796a01`, 21:16) precedes the protocol, as the brief asks, and is not a counted run.
* The rows are what the page says: 5 count rounds an arm (10 rows each, cold and reopen, all shown and filled), 7 time rounds an arm
  (28 rows); `run.sh`'s seeds give the arm order `run.log` shows.
* Recomputed top-down from each profile (split.py walks bottom-up): reopen own part parent 9.1 / 9.1 / 8.8 / 9.4 / 9.0 % (median 9.1),
  change 5.8 / 4.8 / 5.8 / 6.1 / 5.2 % (median 5.8); reads 7.9 → 7.5 %; whole 17.0 → 13.2 %. Reopen `owed` from coverage: parent
  median 128 415, change 20 504; cold 600 both. The locate profile: busy 1 539, `serveKept` 223 = own 120 + reads 103. All as
  `read.txt`, `finding.md` and cache-plan.md §11.19 print them.
* Decision: 5.8 > 9.1 / 2 = 4.55, and the change's highest (6.1) is above the parent's lowest half (4.4): "above half", not
  adopted, robustly. The slowdown rule is met by no cell (cold fill 1732 / 1575 = 1.0997 in 5 of 7, under 10 %; cold first
  picture 1.125 in 4 of 7). The verdict is the protocol's.
* Claims stay inside the fixture (one 600-frame 512² 12-bit lossless HTJ2K CT-like series, loopback, 4-core container, headless
  Chromium, default preset); the "about 65 ms" is derived (322 samples × 200 µs). Neither arm below its best: one harness, the
  parent reviewed ready.

## Code (*measured* where a test ran)

* The diff from the parent is the review's m2–m4 and docs only: the tried bound was reverted (`5b285e0a1`), not left behind;
  `downloader.js` differs by m3 alone (a loop into a `Set`, the same `unqueue` calls in the same order; `has` for `includes`).
* Tests rerun at `3a2d7d7e5`: downloader (S1–S16), consumer, cache green. The parent's `downloader.js` under the branch's tests:
  green, so m3 changes no tested behaviour.
* Mutants: A, the `keptForWant` order term removed (the row's): S16 fails. Mine: B, a left frame not added to `left`; C, the ask
  queue not scanned; D, a left frame not put back into `order`: each fails S8 or S16 or the new-want tests.
* Simpler form looked for: none simpler than m3's loop. Nothing outside the brief changed; m4's row is `claude/release-v0`'s.
* Gate: `--quick` stops at its prerequisite (the WASM client not built here); comment budget green; links show the parent's same 3
  unresolved; the three client transport test files green by hand (`gate.log`). No CI run on the branch (not `claude/release-*`).

## Blockers

None.

## Minor (no verdict moves)

* **n1.** §11.19 does not say its protocol's two predictions were refuted (`owed` ≤ 20 000, measured 20 504; own part ≤ 3.9 %, measured
  5.8 %), nor that the parent's own part ran at 9.1 % against the finding's 7.8 %: the Result says "refuted, narrowly", the evidence
  does not. The same omission m1 named for §11.18. One sentence, at the coordinator's merge or never: the table holds the numbers.
* **n2.** Cold profiles are n = 4 an arm, not 5: `locate.mjs` writes a profile only when `serveKept` was sampled, and in `parent-1`
  and `change-3` it was not; `run.log` also shows two `ENOTEMPTY` crashes of the exit cleanup after the rows were written. Neither is
  a miss of the judged quantity (reopen, n = 5), but neither is said. Nothing to do: the cold visit is not judged.

ready to merge: claude/keep-set-beside-order-fix, 3a2d7d7e5 (not merged here; the row says not merged).
