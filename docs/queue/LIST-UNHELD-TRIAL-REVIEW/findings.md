# LIST-UNHELD-TRIAL-REVIEW: findings (2026-12-25, blind)

Reviewed: `claude/list-unheld-trial` at `ce02abf54` (draft PR 856 into `claude/messages-by-metrics` `d9b23a625`) against its brief,
§Reviews and `docs/design/evidence/list-without-a-hold.md`. The reviewer wrote none of the work.

## Checked, and what held

* **Protocol before the rows (read).** The page's §1–2 were pushed at `d2094590d` (01:27:54 UTC); the first counted row is in
  `4066148f7` (01:42:37). `unheld.jsonl` is absent from `d2094590d`'s tree. Every later change to the page is an addition
  (`git diff d2094590d ce02abf54` on the page has no removed line): §1–2 were not rewritten after the rows. The prediction paragraph
  says it was written after one pilot visit each of A\* and I; that is disclosed.
* **Order (read).** Every link × cell × round holds the four arms once, in a rotation that puts each arm in each position once over
  the 4 rounds. Round 0's r150 BURST was rerun whole, as the page says.
* **The numbers recompute (measured, by the reviewer).** `summary.py` on `unheld.jsonl` prints the page's table. An independent
  script over the raw rows (not `summary.py`) gives the same medians: r150 JUMP I 3 562 / A\* 1 879 ms; r40 RETURN messages I 27 / A 20,
  n = 3 for I (one VOID); r40 BURST sum I 15 264 / A\* 11 644 ms. The refutation code in `summary.py` (added at `258bde439`, after
  rows) applies the page's §2 bar as written: x > 1.05, slowest > 1.1 × the best other arm's, a step over 3 s where that arm has none,
  the sum > 1.1 × A\*'s, messages on RETURN over A's, a failed visit.
* **Server tests (measured).** `cargo test --features lab-levers` in `server/`: 209 + 8 + 1 + 5 pass. Mutants redone: the walk
  not passing over an open frame (`planner.rs:214`, `if false && …`) fails `with_want_skips_open_an_open_frame_is_written_once…`;
  an acknowledged frame never closed (`link.rs:169`) fails `…an_acknowledged_frame_named_again_is_written_again`. Both caught.
* **Outside the brief (read).** The server change is behind `lab-levers` but for `Media::send` gaining the frame index; `main.rs`
  adds the flag to the parse-or-refuse lists. Nothing in the product's behaviour changes.

## B1 · r40 BURST's x, and likely its sum, are the I arm's page, not the list

*Read:* `client/transport/ts/frame-session.ts` `deliver` (line 155): a frame that lands whole is handed on only when the current
want's `pending` holds it (`owed`); `want` (line 291) rebuilds `pending` from the newest order and keeps only frames already
arriving **and** pending. So a frame the server started (and, by the owner's rule, finishes) that a newer want no longer names is
thrown away when it lands; if a later want names it again, the server writes it again. Today's asks settle a waiter per ask, so arm
A keeps such a frame: the arms are not equal but for the message here.
*Measured (the rows):* every r40 BURST I visit writes 39 frames, 3 of them twice (6 562 935 B twice), the same in all 4 rounds;
round 0's server asks show frame 18 written at +16.6 s and again at +21.5 s, frame 23 at +20.0 s and +26.8 s, with 16–20 among the frames
skipped as open in between. That the twice-written frames are the page's drops is derived (the code read, the rows' pattern), not shown by a test. x is 1.000 in every RETURN, SCROLL and JUMP cell, so only BURST is touched (r150 BURST x 1.027, 1.026–1.084).
*Derived:* 6.56 MB at 20 Mbit/s is 2.6 s of the link; r40 BURST's sum less that is about 12.6 s, under the 12.8 s bar
(1.1 × A\*'s), so the sum's refutation there may not survive either; its slowest step against A\*+ is not separable from these rows.
*Effect on the verdict:* none. I stays refuted on messages (RETURN, both links, outcome 3) and on r150 JUMP by its started bytes
(the rule itself), with x = 1.000 in those cells. What is wrong is the page's attribution: §3 counts x as the list's ("cause not
separated"), §4 counts r40 BURST in "6 of 8", and the owner's paragraph says the list "sent some images twice". The page's own
re-check of the loser (CLAUDE.md §Measurement) did not find this, so the correction is owed in place.
*Fix:* LIST-UNHELD-TRIAL-FIX (appended): the cause shown by a page test, the page corrected in place; no rerun is needed for the
verdict.

## Minor

* **m1 · a mutant lives (measured).** `link.rs:160`: a frame whose stream the page stops is never taken out of `OpenFrames`
  (`open.end` removed there): all tests pass. The walk would then pass over it for ever and a later want of it fails at 60 s. No
  visit of the trial stopped a stream (no failed visit), so no row is touched. Folded into the fix row: one test, mutated.
* **m2 · the messages refutation is a count (theory).** RETURN's 27 wants against A's 20 asks is 938 B against 740 B up a visit;
  A\* sends 3. It refutes by the pre-registered bar, and the verdict rests on it; the owner's paragraph could say it is a count,
  not a cost a reader feels.
* **m3 · history.** A 78 MB rows file sits in the branch's history before `d121af027` (the worker's result says so); not rewritten
  (never force-push), but a merge carries it.
* **m4 · r150 is a link the controller overruns** (a median 66 000 datagrams dropped a visit): stated in the page's scope; the
  r150 refutations are of an unheld arm on that link, as the page says.

## Verdict

The verdict stands: **the list unheld does not replace today's messages** (outcome 3 by the messages up on RETURN, outcome 2 by
r150's jump), within the page's scope (one container, the relay at 20 Mbit/s, r40 and r150, 2.15 MB frames). One blocker on the
page's attribution (B1), fixed by LIST-UNHELD-TRIAL-FIX and checked by its review. Not merged (the row says so).
