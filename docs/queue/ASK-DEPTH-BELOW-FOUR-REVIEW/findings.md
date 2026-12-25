# ASK-DEPTH-BELOW-FOUR-REVIEW: findings (2026-12-25, blind)

Read: `claude/ask-depth-below-four` `1883b4de6` (PR 874, draft, into `claude/ask-depth-by-link` `db6ba13f3`, which it contains);
rig `claude/ask-depth-below-four-metrics` `da8d4410e`, rows `lab/want-message/rows/ask-floor.jsonl` (96) and `ask-floor-small.jsonl` (3);
ledger `cce1c408a`. Recomputation: `pair.py`-style script of this session's own (not the rig's `summary.py`), kept below as its numbers.

## Held

* **Page before the first counted row (measured, GitHub's activity log).** `b2ea2007e` (§The floor below four) was pushed as the branch's
  creation at 2026-12-25 05:39:51Z; the first counted row is stamped 05:40:00.038Z. The section is unchanged after it but for the
  appended Results.
* **Medians recomputed from the rows.** Every cell's median wait, slowest step, `x taken` (bytes written over bytes the downloader took)
  and end depth equal the page's table to the stated rounding. 96 rows, none failed, none `VOID`; the depth before every gesture 4.
* **Mutant redone.** `ASK_FLOOR = 4` restored: 2 failed (`bigFramesTimedTakeTheFloor`, depth 4; `aCoarseClockKeepsTheDepthWhole`,
  depth 4). Unmutated: `downloader.test.mjs` exit 0.
* **Correction in place.** `WANTED-LIST-IN-PRODUCT.md`'s Result: the old sentence struck through and the corrected one beside it,
  dated and attributed; the owner paragraph's jump now against the depth by the link (its review's m3).
* **Nothing outside the brief.** The product diff is one constant and its use; the line doc's one other edit is a comma (size).
  The simpler form: one constant, no flag. Comment budget ok; `docs/lines/client.md` 12 288 bytes (at the limit); links: the same 7
  unresolved as the base. The gate stops at its prerequisites in this container (no `wasm-pack`; not installed, by the procedure);
  CI did not run on PR 874 (no check run on `1883b4de6`).

## B1 (blocker): the floor is admitted on two margins the rows do not settle

The brief asks that the floor not be chosen on a margin the rows cannot settle. F2 is admitted by two conditions, and four rounds
settle neither (measured: the per-round ratios, F2 over F4 of the same round, interleaved; *derived*: a resampled 95 % interval of the
ratio of medians, 20 000 draws with replacement within each arm, seed 1):

| condition (pre-registered) | median ratio | per round 0–3 | resampled 95 % | all 16 pairs |
| --- | --- | --- | --- | --- |
| r150 SCROLL-JUMP F2/F4 at most 0.90 | 0.857 | 0.889 · 0.836 · **0.916** · 0.634 | 0.641–**0.931** | 0.608–0.966 |
| r150 SCROLL F2/F4 at most 1.10 (rule-out) | 1.087 | 1.061 · 1.074 · **1.120** · 1.094 | 1.064–**1.112** | 1.055–1.120 |

The first rests on F4's round 3 (5 526 ms; its other three 3 911–4 248): without it the medians give 0.88. "No visit overlap", the
page's settlement, shows F2 under F4, not under 0.90 of F4. The second is inside its bound by 0.013 with one round over it. Settled for
contrast: r40 SCROLL-JUMP 0.59–0.75, r150 RETURN 0.93–0.98. F1's rule-out holds on bytes (1.266 against 1.170 on all four visits).
Fix row appended: ASK-DEPTH-BELOW-FOUR-FIX, more rounds of the two r150 cells, F4 against F2, a settlement rule pre-registered.

## Minors (go with the fix row)

* **m1.** `ASK_FLOOR = 1` passes every test: at 150 ms and 400 ms frames the formula itself gives ⌈0.95 × 1.375⌉ = 2, and the coarse
  clock gives ⌈0.95 × 2⌉ = 2, so no test holds the floor at 2 against the candidate ruled out, though the test is named for the floor.
  A fixture where the formula gives 1 (e.g. a 15 ms trip, 400 ms frames: ⌈0.986⌉ = 1) would.
* **m2.** The brief asked the floor to apply "once 8 gaps and one head are timed"; the change and the run keep PR 839's 4 gaps. The
  page states 4 but not that it departs from the brief, nor why (the simpler: no second constant). Say so on the page.
