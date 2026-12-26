# LIST-SMALL-JUMP-CAUSE-REVIEW: findings

Blind review (§Reviews of `queue-measure-2026-12-22.md`), 2026-12-26, of `claude/list-small-jump` at `336701659` (PR 1027,
into `claude/list-bounded`), the row's commits `15b75448a..336701659` on `aedff3378`. The reviewer wrote none of it.

**Verdict: ready to merge: `claude/list-small-jump`, `336701659`.** No blocker on the branch. One finding the standing
rule "a problem found gets its action the same day" requires an action for (F1): appended as its own cause row and
review, since it is common to every arm and not this branch's repair. Minors m1-m4 for the row that gathers minors.

## What was checked, and how

* **Order (measured, `git log`).** §1 theory and §2 protocol `15b75448a` 18:37:38; stamps rig `76acc8122` 18:40:12;
  first counted stamps row 18:40:23 (row `t`). §3 repair and predictions `87cb6748a` 19:08:00; first repair row 19:09:00.
  Both pages pushed before their first counted run. Arms interleaved in a rotating order each round (rows' `t`).
* **Rows recomputed** (independent script, not `jump_line.py`, from `rows/small-jump-repair.jsonl`, 54 rows, 0 void):
  medians r150 A4 787, LR-before 1134, LR 884.5; r40 B 156.5, LR-before 265, LR 143.5; slowest step back and fill as
  the table. Ratios with 20 000 resampled medians, seed 1: r150 LR/LR-before 0.780 (0.677-0.930), LR/A4 1.124
  (0.830-1.545); r40 LR/LR-before 0.542 (0.480-0.702), LR/B 0.917 (0.831-1.173). **All equal the page's.**
* **Code.** `cargo test -p series-server --features lab-levers --lib`: 234 passed, 4 ignored (this container).
  Mutant: `Ranks::take` restored to the old rule (rank = count of frames taken in the want): the renamed test
  `a_new_want_ranks_its_frames_by_their_place_and_pauses_the_rest` fails; restored, it passes. Stamps in `link.rs` are
  `#[cfg(feature = "lab-levers")]` on the product's ask path, and inside the lab-only `send_ranked`: no product path changes.
  `comment_budget.sh` ok.
* **Merged tree.** `claude/list-small-jump` merges into `claude/list-bounded` without conflict; line docs within 12 288
  bytes (transport.md 12 283). The PR also carries `claude/list-every-gesture`'s commits (PR 951, still open into the
  same base): merging 1027 first merges 951's work too.
* **Gate.** `scripts/gate.sh --quick --no-browser` stops at its prerequisites here (no `transport_wasm_bg.wasm`, no WASM
  toolchain in this container; nothing installed). CI does not run on PRs into `claude/list-bounded`. Not run: the
  browser steps, the decoders.

## F1 (the rule's action, appended as a row): the begin, 75-1 090 ms past the one way, unexplained, in every arm

The page says "*Not explained:* at r150 the begin, 150-280 ms after the gesture in every arm (medians)". Read per visit
(**measured**, the same rows; ms from the gesture to frame 599's `ask written`, r150, one way 75 ms): A4 112-1 166
(3 of 12 over 800: there the begin is most of the 1.1-1.3 s wait), LR 80-699, LR-before 87-350. r40: 24-45 (one way 20).
The server has no stamp of the message's arrival, so the message up and the walk are not told apart. Today's product (A4)
pays it, so it is not the list's, and the Result neither appends a row nor says why nothing is to be done.
Row appended: LIST-JUMP-BEGIN-CAUSE and its review.

## Minors (for the gathering row; no fix row for them alone)

* **m1 test gap.** `take`'s unplaced branch ("a frame it does not name below every one it names", reached by an ask's
  step under `--rank-by-want` without a want on the wire, arm R): mutant `k = self.unplaced - 1` (an unnamed frame ties
  the want's head) passes all 7 `lab_levers` tests. Simpler form, which would also remove a field: insert the unnamed
  frame into `place` at `place.len()` (`*place.entry(frame).or_insert(n)`), dropping `unplaced`.
* **m2 wording.** `protocol-metrics.md` and the PR body say LR "ties today at r150"; the rows show LR/A4 0.83-1.54, an
  interval that holds the 1.49 x loss the row set out to repair. "Cannot be told apart from today, nor shown not slower"
  is what the rows give; the page's plain-words paragraph says it rightly.
* **m3 pre-registration wording.** §3's amendment (more r150 rounds) says "before any ratio was read as a verdict"; the
  6-round ratio and interval were read (Resume 19:28: 0.85, straddles). The 6-round point estimate already passed the
  pre-registered test (0.853 < 0.9; recomputed: 0.589-1.072), so the verdict does not move; the sentence should say the
  extension followed reading the interval.
* **m4 rows' label.** Every row says `"fixture": "dbts_b1"` (`run.mjs`'s default when `FIXTURE` is unset) while the
  fixture is the 600 x 50 000 B series at `DIR=/tmp/sm`; the page lists "JUMP on `dbts_b1`" as not run. The README's
  command should set `FIXTURE` and name how `/tmp/sm` is made.
* **n1 observer.** Under DEBUG each held frame's task polls quinn each 1 ms until sent once (up to 600 tasks), on 3 of 4
  cores shared with Chromium; the same in every arm, LR-before included, so ratios stand; a frame reset before it is sent
  stamps "sent once" at the reset's acknowledgement.

## For the owner, in plain words

The row found why a jump to the end of a series of small images was slower under the new list: our test server put the
image you jumped to behind the ones it was already sending. Its fix is right, its numbers recompute exactly, and its test
catches the old mistake, so the branch can be merged. One thing it saw but did not chase: in every design, today's
included, the server starts sending the jumped image a variable time after the jump, sometimes most of a second; a new
row now looks for where that time goes.
