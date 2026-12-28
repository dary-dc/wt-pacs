# SCHEME-CHECK-SAMPLER-HANDOFF-REVIEW: findings (2026-12-28)

Reviewed: `claude/scheme-check-sampler-handoff` at `1285a596e9` (draft PR 1093 into `claude/scheme-check-sampler-write`, `f3e669d03d`, a fast-forward).
Brief: blind, §Reviews; the two hand-offs re-read from `ticks.log`; the step to (2) taken only by its rule; nothing outside `telemetry` changed.

## Checks

* **Re-read with my own reader** (`reread.py` here, not the branch's script; interval unions; a ticker's share past due and its share outside its 50 ms sleep kept apart; 2 000 seeded 140 ms windows as the base), over `runs/52242810659-8c7103b40-ios27/host` (*measured*):
  157.1 ms ending 1798441513090: reference 99 %, thread 68 %, task 23 %, probe 82 %; 123.1 ms ending 1798441598510: 100 % on all four. Base: reference 99 %, thread 79 %, task 50 %, probe 78 %. Both within 1 point of the page's table. 351 hand-offs, median 0.0 ms, 4 at 10 ms or more: as the page says.
* The 123 ms one's figures from the raw lines: the probe's next wake 1798441598978, 659.1 ms past due (468 ms after the end); one reference stall of 590.0 ms ending 1798441598977 covers it; `cpu.log` 1798441589 to 605, median gap 3 s, longest 14, 16, 35 s. All hold.
* The branch's own `handoff_windows.py` rerun: its output is the page's table, line for line.
* **The step to (2):** not taken, by the rule fixed in the brief before the reading (reference stalled over most of each); the page names the rule's limit (the reference stalls over every window of the run).
* **Nothing outside `telemetry`:** no file under `server/` changed; the diff is the evidence page, `docs/lines/app.md` and the new lab reader.
* Gate `--quick --parts lab` green on `1285a596e9` (`gate.log` here); the product part not run (no file of it changed), CI did not run. `docs/lines/app.md` is 12 278 of 12 288 bytes; the comment budget holds.

No blocker. **Ready to merge: `claude/scheme-check-sampler-handoff`, `1285a596e9`.**

## Minors (for the gathering row; none changes the verdict)

* **m1 (a claim not corrected in place).** `scheme-check-stops-short.md` §The sampler's write still says the 123 ms hand-off "lies inside a 118 ms stall of the reference". `ticks.log`: that 118.4 ms stall ends at 1798441598387, where the hand-off starts; the 590.0 ms stall ending 1798441598977 is the one that covers it, as the new section says. One page gives two answers.
* **m2 (a label).** The writer thread's 9 slow writes, "the same held runner (*measured*)": for 4 of the 9 (ending 1798441481423, 481684, 523761, 570064) the thread ticker's not-run share is all outside its sleep with 0–1 % past due, and the probe's too for 2 of them. That is the reading `SCHEME-CHECK-SERVER-TICK-FIX` leaves open (a stalled write or one thread descheduled). *Derived*, not measured; the conclusion (off the workers, nothing to do) holds either way.
* **m3 (what one cell hides).** The reference's 100 % in the 157 ms window is 11 stalls of 10–48 ms with short runs between; in the 123 ms window it is one 590 ms stall. The table shows both as 100 %. The split supports the page's derived reading (others ran, one worker did not); one clause would show it.
* **m4.** `handoff_windows.py` has no test (the earlier lab readers it imports have none either); the independent re-read above stands in for one here.
