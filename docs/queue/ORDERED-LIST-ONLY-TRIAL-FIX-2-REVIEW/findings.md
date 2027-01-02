# ORDERED-LIST-ONLY-TRIAL-FIX-2-REVIEW: findings

Blind review (`queue-measure-2026-12-22.md` §Reviews) of ORDERED-LIST-ONLY-TRIAL-FIX-2: `git diff 93db9c20d5 382e57a91e`
on `claude/ordered-list-only-trial` (PR 1114, draft, into `claude/ordered-list-only`), against
`docs/queue/ORDERED-LIST-ONLY-TRIAL-FIX-REVIEW/findings.md` (B1, m1, m2), by a session that wrote none of the trial, its
reviews or its fixes, 2027-01-02. No run. Every figure below is recomputed from
`lab/want-message/rows/lists-only-against-today.jsonl` at `382e57a91e` (1 800 rows, unchanged by the diff) by this
review's own [`review.py`](review.py) (`python3 -I review.py rows.jsonl`, output [`review.txt`](review.txt)), not the
fix's `check.py` nor the earlier reviews' scripts. Definitions as the page's rule: a step never shown counts 15 s; pairs
by round, both visits not VOID; the interval is the 95 % t interval of the pairs' mean; a frame "landed in a wait" has
its `lastByte` in `[stepAt, stepAt + step + 1 ms]`.

## What holds (checked, measured)

* **Scope of the diff.** `lists-only-against-today.md` (§4 *Where the host saturates*, the f230 FLICK row and its note,
  predictions 2, 4 and 5, §5, Scope) and one line of `docs/lines/transport.md`. Rows, rig, rule, §1–§3 and every W
  figure untouched. One clause beyond the brief's list, prediction 2's "that is claimed (§4)", follows from B1 (f230
  FLICK's L6 − L2 is no longer claimed) and is right. The ledger copy `docs/queue/ORDERED-LIST-ONLY-TRIAL/page.md`
  equals the branch page but for its provenance line.
* **B1 closed.** Cells with an arm past one in four (VOID of 10, T, L6, L2), all of them: f140 NORMAL 2, 5, 3; f140
  SMALL 0, 7, 3; f230 FLICK 1, 0, 3; f230 SMALL 1, 2, 4. No fifth cell. The page names these four with these counts.
  f230 FLICK: L6 − T −156 ms [−168, −127] on 9 pairs, T 329 and L6 173 ms medians, as the table keeps; L2, L2 − T and
  L6 − L2 "not claimed" in the table, its dated note, prediction 4 ("−0.16 s (L6 …)"), §5 and Scope. f140 NORMAL not
  claimed in prediction 5, §5 and Scope.
* **m1 closed.** c725 FLICK: L6 and L2 each land 3 frames in 9 visits, 2 in 1. JUMPS 2nd: L6 4 in 2 visits (3 in 6,
  2 in 2), L2 never 4 (3 in 9); 3rd: L6 4 in 1, L2 never. L6 − L2 +1 ms [−74, +108] and +1 [−64, +132]: as written.
* **m2 closed.** f140 L6 − L2 gains: FLICK −44.5 [−75, −30], JUMPS 1st −70, RETURN 2nd −17 [−27, −10], BURST 4th–6th
  −341.5, −237, −194 ms: six steps, "17 ms to 0.34 s"; the losses JUMPS 2nd +24 and 3rd +27 unchanged.

## Blocker

None.

## Minors (for the gathering row)

* **m1. The transport line doc is over its size on the merged tree.** `docs/lines/transport.md` is 12 389 bytes at
  `382e57a91e` and on `claude/ordered-list-only` with the branch merged (`--no-ff`, no conflict), over the gate's
  12 288 (its step "every line doc in docs/lines/ is at most 12 288 bytes"): 12 276 on the target, 12 280 at
  `25abf4bb7f`, 12 347 after the first fix, 12 389 after this one. The gate's step fails there until the line doc is
  trimmed by about 100 bytes (`queue-measure-2026-12-22.md` §Rules: a minor, no fix row for it alone).
* **m2. §5's "On r150, c725 and f230 (but f230 FLICK, not claimed)"** leaves out f230 SMALL, also not claimed (§4,
  Scope); wording only, no figure moves.

## Verdict

**Holds.** B1, m1 and m2 of the fix review are closed in the page's words, each changed figure recomputed from the rows,
nothing else changed. Not merged (the brief). LIST-ONLY-W-DEFAULT's needs on this line are met by this row's `done`.

Fixtures and limits as the trial's: simulated links through one user-space relay, synthetic fixtures (dbts_b1's sizes,
trivial decode), one 4-core container, Chromium headless, `bbr-bound`, ten rounds; no phone.

**For the owner, in plain words.** The second correction is right: the page now names all four places where the test
machine was overloaded and stops claiming the figures there, and the two smaller wording fixes match the rows. None of
this moves the window choice, which can now proceed. Two small things remain for the tidy-up row: the transport work
note has grown about 100 bytes past the size the checks allow, and one sentence lists the not-claimed figures at the
230 Mbit/s line incompletely.
