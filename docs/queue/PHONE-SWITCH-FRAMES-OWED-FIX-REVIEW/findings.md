# PHONE-SWITCH-FRAMES-OWED-FIX-REVIEW: findings

Blind review (this session wrote none of the work), 2026-12-24, of `claude/phone-switch-frames-owed` `f84ca683c` (draft PR
827 into `claude/release-v0`) against PHONE-SWITCH-FRAMES-OWED-FIX's brief and PHONE-SWITCH-FRAMES-OWED-REVIEW's B1, B2,
m1. Read: `lab/phone/viewer_cells.py` (`losing`, `loss_at`, `around_loss`, `void`, `page_clock`, `across_loss`),
`lab/devices/phone_net.py` (`clock_row`), `client/transport/downloader.js` (`record`, `addToFill`, `arrived`, the
`telemetry` answer), `client/transport/ts/frame-session.ts` (the stream reads), the page
`docs/client/evidence/frames-owed-at-a-network-loss.md` §2–3 and §7, the emulator's run-4 rows. Labels: *stated*,
*measured* (rerun here, this container), *derived*, *theory*. Nothing run on a phone or an emulator.

## Answer to the attack

**Can a round the new rule calls valid still have had every wanted frame on the phone at the loss: no, under the one
named assumption** (*derived*). Valid needs a poll ending at or before the loss's earliest with `linkOwed` > 0 and a poll
starting 0.2 s after its latest with the same `bytes`. `bytes` grows by a whole frame at `arrived()`, `linkOwed` counts
records in state `wire` (every frame of a fill run is recorded so by `addToFill`, every ask by `record`), and the stream is
read eagerly in the downloader's worker (`readInto`: a BYOB read resolving at `min`, no consumer backpressure on the read).
So those frames were not whole in the page at the loss, and could be whole on the phone only if Chrome held their last
bytes past 0.2 s plus the poll grid: the page's residue assumption, labelled *theory*. Rule 5's own error runs toward
void, not valid; but it runs toward void **by the outcome** (B1).

**Is the clock join's error inside the margin it claims: yes for the clocks it names, no for a step of the phone's wall
clock** (M1). `date +%s.%N` is read between two host reads and `ip -timestamp` stamps with the same wall clock, so the
interval holds the stamp to the check's spread (*derived*; 88–125 ms wide on the emulator, *measured* from run 4's rows).
`ip`'s read lag moves the true removal *earlier* than the interval, which is the safe side for both "owed" (a frame owed
later was owed earlier) and the residue (more drain time); the page names the lag but not its direction (m3).

## Blocker

**B1. Rule 5 voids a round by how fast bytes return, which is what the verdict measures.** *Derived*: `void()` drops a
round when any frame lands between the last poll before the loss and the first ≥ 0.2 s after it; with the 100 ms poll grid
that demands no frame for 0.4–0.65 s around the address removal (run 4's void round: bytes flat at +236 ms, risen in the
poll at +336 to +358 ms after the earliest; the latest + 0.2 s is +325 ms, so §7's "inside the rule's 0.2 s" is not
shown). A frame landing then comes from the old path's tail or from a fast new path. Voiding the fast-new-path rounds
leaves the valid set enriched in slow recoveries: *nearby*'s verdict is biased toward *pays* and *on demand*'s waits
upward, against §5's refutation of "under 1.36 s"; and if the phone's old path carries up to its address removal, §3
itself predicts *nearby* gives no valid round, so the sitting's 0.65 GB buys no verdict. *Fix, as simple and with no
rate:* the bound the fields already give. Of the `linkOwed` frames at the poll before the loss, at most
`linkFrames(after) − linkFrames(before)` arrived by the poll 0.2 s after it; the rest were not whole on the phone at the
loss under the same residue assumption. Valid iff `linkOwed(before) − (linkFrames(after) − linkFrames(before)) > 0`
(new asks between only make it conservative); rule 5 as "bytes came across the loss" goes, rule 6 becomes this. Run 4's
void round reads 153 − 1 = 152 owed at least, valid; its valid round 151 − 0. *What it removes:* a void reason that
correlates with the outcome.

## Major

**M1. An inverted loss interval passes as valid.** `loss_at` caps the latest at the receipt but never checks the earliest
against it: a forward step of the phone's wall clock between the clock check and the removal (or a zone misrounded by
15 min, a phone off by over 7.5 min) gives `lo > hi`; `around_loss` then may pick a "before" poll later than the "after"
one, `bytes` cannot rise between them and the round is valid (*derived*; not seen in run 4). *Fix:* void when `lo > hi`,
or when the clock checks either side of the removal disagree on the offset by more than their spreads; one test, mutated.

## Minor

* **m1.** Mutant `before["view"]["linkOwed"]` → `after[...]` in rule 6 survives the 63 tests (*measured*): a round with
  frames asked only after the loss would be counted. B1's rewrite needs that test anyway.
* **m2.** Mutant "keep `stamp` across a non-`Timestamp` line" in `loss_at` survives (*measured*): a test with a
  continuation line between a stamp and a later `Deleted` line kills it.
* **m3.** Page §2: say that `ip`'s read lag puts the true removal earlier than the interval, the safe side for the rule.
* **m4.** Page §7, run 4: "frames again at 336 ms, inside the rule's 0.2 s" — the rows show them between +236 and
  +358 ms; the latest + 0.2 s is +325 ms.

## Rerun and holding

`lab/phone/viewer_cells_test.py` 63 passed; `client/viewer/telemetry.test.mjs` 16 passed; `client/transport/
downloader.test.mjs` ok (*measured*, this container). Mutants redone here, 19: 17 killed (both poll bounds, the drain,
its value, rule 5 off and `>=`, rule 6 off, the receipt cap, the earliest from the check's later read, the first removal
only, the 1 s window off, the farthest clock check, removals before the command, any interface, zone 0), 2 survive (m1,
m2). The FIX brief's B2 is followed (polls every 100 ms from before the command until the enable, loss from
`phone_net.py`'s events with the join and its error per row, *nearby* at the first picture, recovery and margin per row);
`LOSS_AFTER_RETURN_S`, `FASTEST_FILL` and the single read are gone. Page §2–3 amended in place, dated, before any counted
run (none exists). The emulator runs quote no time. Nothing outside the brief changed (cell, tests, page, README, line
doc). `scripts/gate.sh` not run here (no built WASM client in this container, as the fix row also found).

## Verdict

Not ready to merge: B1, M1. Fix row PHONE-SWITCH-FRAMES-OWED-FIX-2 and its review appended.

## For the owner, in plain words

The test now reads the phone's own record of when Wi-Fi went and asks the page ten times a second what it still waits for,
and the way it does so is sound. But it throws away every try in which pictures started arriving again quickly after
Wi-Fi went, and quick recovery is exactly the good result the test is looking for, so what is left would make the reader
look worse than it is, and on the phone it may leave no tries at all. The fix counts instead how many of the awaited
pictures were still missing a fifth of a second later, which says the same thing without throwing those tries away.
