# EXACT-PAUSES-FILL-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/exact-pauses-fill` `c79063c68`, draft PR 694, by §Reviews of
`docs/queue-measure-2026-12-22.md`. 2026-12-23.

## Checks

| check | how | outcome |
| --- | --- | --- |
| page before the first counted run | GitHub's activity for the branch: `4217b6dac` pushed 2026-12-22T22:25:20Z; first counted row `t` 22:30:16.860Z | held (measured) |
| nothing ran changed after the page | `git diff 4217b6dac c79063c68 -- client lab/exact-pauses/run.mjs lab/exact-pauses/summary.py`: empty | held |
| rows are what the page says | 1 120 rows = 112 (preset, cell, form, arm) × 10 rounds; arms per cell as the page's table (PK under wider only); every row's `prev` the one before it in its round; 0 error, 0 void | held |
| Williams order | each cell's round orders read; first-order carryover counts differ by at most one (6 arms over 10 rounds cannot balance exactly) | held |
| numbers recomputed | `summary.py` rerun, both outputs byte-identical to the committed `summary-1222.txt` and `summary-1222-vs-P.txt`; an independent round-paired bootstrap (seed 7, 20 000 draws) on nine headline cells agrees to the ms on the medians and within 8 ms on the bounds | held |
| tests | `client/transport/ts/test/run.mjs`, `downloader.test.mjs`, `controller.test.mjs` (80/80) green; `session.js` rebuilt to its pin | held |
| mutants redone | the step held (`if (!stepped) return` dropped); no serve at the resume; the controller never unpauses; a later head of a stopped fill not stopped: each fails its test | held |
| scope of the diff | client changes are behind the lab key `pause`; `endStream()`'s default is the old behaviour; `link_impair.py`'s tally keeps `promoted N` for its two parsers (`lab/proposals/{p3,r3}_summary.py`); comment budget ok | held |
| gate's skipped step | `scripts/check_links.py`: the same 3 unresolved links on `claude/release-v0` `origin` tip and on this branch | held |
| claims inside the fixtures | every result names one series, one 4-vCPU container, headless Chromium with software decode, the relay; no host cell; no phone time | held |

## Arms at their best

* **P** loses the press with its in-flight frames re-asked at the resume (1.6-2.3 MB twice on DEEP18). That resume costs
  bytes and refill only: it runs after the exact frame lands, so the press verdict holds against a resume that waited
  (read, `downloader.js` `pause(false)` → `serveWant`). P's refill cost (+0.73 s DEEP18) is an upper bound for P as such.
* **P with R** fails §5's first-picture term by its letter (+8 and +19 ms flags in cells it cannot touch before the
  press, read: `controller.js` pauses only in `#fetchExact`); the page says so and puts it to the owner as its outcome
  table directs. Agreed.
* **P′, B**: built as §5 names them; nothing found that holds either below its best.

## Minor (corrected on `claude/exact-pauses-fill-review` `cd686c6be`, draft PR 695 into `claude/exact-pauses-fill`)

* m1: "Against P … CLEAN −40 (hi −7 ms)" is P with R against the release; against P it is −14 [−81, +8], a tie.
* m2: one visit, P with R nearby X LOSS round 9, was pressed 787 ms late (`pressDelay` 787: the lossless button hidden
  at the press's time); unreported, counted; its 1 278 ms sits among its cell's, so no figure moves.
* m3: "the jumps … get faster too" (page, owner's paragraph) and "speeds jumps" (`design.md`): faster on DEEP18 and under
  wider on LOSS and LTE, ties on nearby LOSS, LTE, CLEAN. Now "as fast or faster".

## Verdict

No blocker. Ready to merge: `claude/exact-pauses-fill-review`, `cd686c6be` (`c79063c68` and the three corrections).
