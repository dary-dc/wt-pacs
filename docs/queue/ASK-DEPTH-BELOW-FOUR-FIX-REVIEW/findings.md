# ASK-DEPTH-BELOW-FOUR-FIX-REVIEW: findings (2026-12-25, blind)

Read: `claude/ask-depth-below-four` `72c082e7f` (PR 874, closed, draft, into `claude/ask-depth-by-link` `db6ba13f3`, which it
contains); rig `claude/ask-depth-below-four-metrics` `5cd51786c`, rows `lab/want-message/rows/ask-floor.jsonl` (96) and
`ask-floor-rerun.jsonl` (32); ledger `3b7b342a4`. Recomputation by this session's own script (not the rig's `interval.py`), then
`interval.py` as a second reading.

## Held

* **Pre-registration before the first new row (measured, GitHub's activity log).** The page's rerun section `f29899896` pushed
  08:04:25Z, the rig's `interval.py` `8b82f3c20` 08:04:10Z; the first rerun row is stamped 08:05:09.162Z. The rig after `8b82f3c20`
  changes only the rows file. Rule, bars, draws and seed unchanged after the push; the Results are appended.
* **Rows as the page says.** 48 r150 rows of the two cells, rounds 0–11, none failed, none `VOID`; depth 4 before every gesture,
  4 at the end on F4 and 2 on F2 in every visit. Arms by `lab/order.mjs`'s Williams order (F4 first in even rounds, F2 in odd).
* **Interval recomputed.** Own bootstrap (20 000 draws, each arm resampled on its own): SCROLL-JUMP 0.861, 0.742–0.936 (bar 0.90);
  SCROLL 1.079, 1.075–1.102 (bound 1.10); the same under seeds 2 and 3. `interval.py` with and without `--all` gives the same.
  The page's 8-new-alone figures (0.846, 0.713–0.985; 1.079, 1.076–1.102), the without-round-4 figures (0.883, 0.708–0.958;
  1.080, 1.076–1.106), the per-visit ranges and the slowest step (median 1.81 against 3.18 s) all recomputed equal.
* **Verdict the rule's.** Neither interval lies wholly on one side of its bar, so not settled; by the rule the floor stays 4,
  `ASK_FLOOR` removed, PR 874 closed (read: `closed`, not merged), the reason on the page. No round past 12.
* **Both mutants redone** at `65d60f13e` (the m1 test): `ASK_FLOOR = 2` exit 0; `= 1` fails `aShortTripHoldsTheFloor` (depth 1);
  `= 4` fails it and the two other floor tests (depth 4). Extra, this session's own: `= 3` fails the whole-number test (depth 3).
  At `72c082e7f`: no `ASK_FLOOR`; `downloader.test.mjs` exit 0.
* **Nothing outside the brief.** `72c082e7f` against `db6ba13f3`: no change under `client/`, `server/`, `lab/`; only the page,
  ARCHITECTURE's and the ADR's one line each ("a floor of 2 not settled in twelve rounds") and the line doc (12 282 bytes,
  within 12 288). Earlier claim struck through and corrected in place; m2's 4-gaps line on the page. Comment budget ok.
* **Gate.** `scripts/gate.sh --quick --brief` stops at its prerequisites here (no transport WASM build; not installed, by the
  procedure): `gate.log`. CI did not run (PR 874 closed, into `claude/ask-depth-by-link`).

## Minors (no fix row: doc wording, gathered at the end by the file's rule)

* **m1.** `scripts/check_links.py` at `72c082e7f` reports 7 unresolved against the base's 5 (the first review read "the same 7
  as the base"; the base `db6ba13f3` has 5). The two added are page lines 228 and 303, backticked paths on other branches
  (`docs/design/evidence/list-without-a-hold.md`, `lab/want-message/rows/ask-floor.jsonl`), already at `1883b4de6`. The step is
  red on the base already; the merge would add two more.
* **m2.** PR 874 is closed by the rule, so the page's negative result and the two corrected lines reach `claude/ask-depth-by-link`
  only if the coordinator merges this docs-only branch (or reopens PR 874). The base holds no wrong claim without it: the
  floor's claim was only ever on this branch.

ready to merge: claude/ask-depth-below-four, 72c082e7f (docs only, into claude/ask-depth-by-link).
