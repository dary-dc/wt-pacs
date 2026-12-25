# PHONE-SWITCH-FRAMES-OWED-FIX-2-REVIEW: findings

Blind review (this session wrote none of the work), 2026-12-25, of `claude/phone-switch-frames-owed` `0f89aa534` (draft PR
827 into `claude/release-v0`) against PHONE-SWITCH-FRAMES-OWED-FIX-2's brief and PHONE-SWITCH-FRAMES-OWED-FIX-REVIEW's B1,
M1, m1 to m4. Read: `lab/phone/viewer_cells.py` (`losing`, `loss_at`, `around_loss`, `void`, `owed_at_least`,
`across_loss`, `owed_rule`, `owed_enough`, `run_open`), `client/transport/downloader.js` (`arrivals`, `record`,
`addToFill`, `arrived`, `landed`, `keepAhead`, `again`, `bytesAgain`, the `telemetry` answer),
`client/transport/ts/frame-session.ts` (the wire ring), `client/view/controller.js` and `client/viewer/viewer.js` (the
report's `view`), `client/view/presets.js`, the page `docs/client/evidence/frames-owed-at-a-network-loss.md` §2–4 and §7,
the emulator's run-4 and run-5 rows. Labels: *stated*, *measured* (rerun here, this container), *derived*, *theory*.
Nothing run on a phone or an emulator.

## Answer to the attack

**Can the count bound call valid a round whose owed frames were all on the phone at the loss: not from fresh reads, under
the page's named residue assumption; yes from a stale one** (M1). *Derived* from the client: `arrivals.frames` is
module-wide in the downloader and only grows (`arrived()`, never reset across re-dials or recycles); it counts every
frame whose last byte came, duplicates and late frames of ended runs included, so the difference can only over-count
arrivals (conservative). `linkOwed` counts records in state `wire`; a record leaves `wire` without an arrival only to
the cache read or a kept copy, and `keepAhead` deletes its record; the records that return to `wire` (`again`,
`bytesAgain`, a refused cache read) hold no bytes on the phone. Both arms have `keepMs: 0`, so no keep part is in the
count. The wire ring allocates when empty (`WireBuffers.take`), so it never stalls the read. The `before` poll may be
early with no harm (the bound holds for any first poll before the loss). The `after` poll must be read **at** its time:
see M1.

**Is any void reason left that follows the outcome: yes, the failed open** (B1). Rules 1–5 do not follow the outcome
(the loss's events, the clock checks and the poll grid are the driver's and the phone's, not the reader's wait). Rule 6
voids a round only when every frame owed at the first poll arrived by the second; in run 5 the second poll started
214–322 ms after the loss's latest (*measured* from the rows), so a void by rule 6 asks a new path to deliver all of them
inside that, below §5's predicted switch of 0.32–0.74 s (*theory*): the lean is real but small, and named (m1). A failed
open is dropped before any rule is read.

## Blocker

**B1. An open that fails at or after the loss leaves the verdict, and the driver runs on until 10 others pass.**
`owed_rule` and `owed_enough` read only `r["ok"]` rows; `run_open` sets `failure` from the page's status `error: …`
(which `viewer.js` shows for a frame the downloader failed, e.g. "the session was lost and could not be re-dialled"), any
uncaught error, a step not painted in time, or the loss's own poll not answered in 10 s (`losing`'s `failure`). Each of
those, after Wi-Fi went, is the outcome *pays*, the worst one. They appear only in the read's head as a count over all
cells ("N opens, M failed"), not in the arm's line nor against "rides out"; and a failed row keeps neither its polls nor
its switches (`row.update(lost())` runs only on the path that did not raise; the `finally` discards the join), so it
cannot even be told apart from a failure before the loss. *Derived*: an arm whose loss broke the page in 4 of 14 opens
reads "rides out the loss" from the other 10. Not seen on the emulator (no cell O open failed in runs 1–5, *measured*).
*Fix, simplest:* keep the loss's join in a failed row; a cell O open whose failure came after the `disable` was issued
is counted in its arm, *nearby* as not riding out and *on demand* as a step unpainted, and listed by its failure; one
that failed before it is a miss, listed by reason in the arm's line; `owed_enough` counts the former. *What it removes:*
the one exclusion that follows the outcome.

## Major

**M1. A stale `after` view inflates the bound.** The poll's report reads `visit.telemetry`, refreshed by
`view.telemetry().catch(() => visit.telemetry)` (`client/viewer/viewer.js`, the report button): if the view's call
rejects, the report carries the last answer, possibly the `before` poll's own. Then `linkFrames(after)` is from before
the drain, the difference shrinks, and a round whose owed frames all landed in the 0.2 s is valid with
`owed_at_least = linkOwed(before)` (*derived*). Not seen: in run 5's 776 polls `openMs − view.at` is at most 8 ms, inside
each poll's own span (*measured* from the rows). *Fix:* void (rule 5) when the `after` poll's `openMs − view.at` exceeds
that poll's span, the view not read in it; one test, mutated.

## Minor

* **m1.** Page §3, *what it does to the arms*: the lean is called "slight" without its size; give it as the delivery of
  every owed frame within the second poll's start after the loss (214–322 ms after its latest in run 5), against §5's
  0.32 s switch floor (*theory*).
* **m2.** Page §7: run 4's re-read recomputes each row's `loss` from `rows-o-phone-net.jsonl` by the new `loss_at`; the
  command or script that does it is not given (reproduced here with a ten-line script: same output, *measured*).
* **m3.** Page §2 calls `linkOwed` "the frames asked of the link whose bytes have not come"; it counts every record in
  state `wire`, fill frames recorded before their run is sent included. The bound's claim (not on the phone) holds for
  them; the wording should say "wanted of the link".

## Rerun and holding

`lab/phone/viewer_cells_test.py` 68 passed; `client/viewer/telemetry.test.mjs` 16 passed; `client/transport/
downloader.test.mjs` ok (*measured*, this container). Mutants of the new code redone here, 21, all killed: rule 6's `<=`
to `<`, the difference dropped, its sign, `linkOwed` from the after poll, the inverted check off and as `>=`, the
missing-clocks check off, `clocksApart` as `>=` and off, one side's half spread only, spreads doubled, no `abs`, each
side's clock check by the other bound or the other end, the after side from the first removal, a full spread for a half,
the drain at 0, the `linkFrames` check off, the row's owed as `linkOwed(before)`. Run 5's `--read` reproduces
`emulator-5/read.txt` byte for byte; run 4's, with each loss recomputed from its events, reproduces
`read-by-the-count-bound.txt` (*measured*). The FIX-REVIEW's B1, M1, m1–m4 are each closed as briefed. Nothing outside
the brief changed (cell, tests, page, raw rows, workflow mutant, line doc). The simpler form: none found; the bound is
one subtraction. `scripts/gate.sh --quick --no-browser --parts lab` green at `0f89aa534` (`gate.log` beside this file; the fetch's rate test and the link profile's namespace test skipped); the full gate not run (no built WASM client here).

## Verdict

Not ready to merge: B1, M1. Fix row PHONE-SWITCH-FRAMES-OWED-FIX-3 and its review appended.

## For the owner, in plain words

The new count is sound: when it says pictures were still on their way at the moment Wi-Fi went, they were, as long as
the page read its own counters at that moment. Two holes remain. First, a try in which the viewer broke after Wi-Fi went
(an error on screen, a step that never painted) is thrown away and replaced by another try, so the worst outcome can
never count against "rides it out"; it must count. Second, if the page's counter read fails and it reuses an older
reading, the count can say pictures were owed when they had arrived; such a try should be thrown out. Neither happened on
the emulator. A third fix round is appended.
