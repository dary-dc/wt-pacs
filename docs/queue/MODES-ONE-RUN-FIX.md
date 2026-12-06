state: done
started: 2026-12-06 08:10 UTC
heartbeat: 2026-12-06 08:13 UTC
by: JBJgThZ3
outputs: claude/modes-one 6d444fa14 (docs/client/evidence/one-mode.md, docs/design/modes.md, docs/lines/client.md; page text only, nothing run, not merged); HEAD-FIRST-AGAINST-P appended
## Resume

Done 2026-12-06 08:13 UTC. Nothing to resume. Next: MODES-ONE-RUN-FIX-REVIEW (a session that wrote none of the run or this fix);
HEAD-FIRST-AGAINST-P (appended here, lab only). Claimed at 08:10, three minutes before the review's push (07:53) was 20
minutes old; the review was already done, so nothing it fed moved.

## Result

`claude/modes-one` `0cc0ff82f` -> `6d444fa14`, page text only; no row, call or verdict changed; links, personal paths and the
comment budget checked (the rest of the gate untouched: no code changed).
* **B1 closed**: `one-mode.md` §Predictions against the rows, two tables (F and V against P), every cell and form of
  `modes.md` §6.4 with the call from `lab/modes/summary-1206.txt` and *met* or *missed* (derived). Misses: F on LOSS (`g1` R,
  T, B better), F's bursts on all forms, F `g8` R on LTE and CLEAN, F's first picture on `g1` RT CLEAN (better), the long
  clip's cine on CLEAN; V `g1` R and B on LTE, V `g8` R and T on CLEAN (tie, not slower); packets: all V's, all F's but X on
  LTE and CLEAN and B on LOSS. The LOSS mechanism in the verdict is labelled theory written after its miss.
* **m1** T's start one period after R's last slice (`run.mjs:104,125`); **m2** the long clip's second 10 s are frames
  250-499, no wrap; **m3** H's two "not worse" cells: no product fix queued since H was never timed against P (and can stall
  at `g8`, the review's theory): HEAD-FIRST-AGAINST-P appended, its call pre-registered in its brief; **m4** `g8` CLEAN R
  marked provisional, H's `g1` RT CLEAN re-check listed; **m5** failed and void visits dropped from medians, said, no call moves.
* `modes.md` lines 10 and §7, `docs/lines/client.md` In flight and Last verified follow.

No owner decision is asked.

**For the owner, in plain words.** Before the one-mode run, the plan wrote down what we expected each setting to do. The
review asked that the write-up compare those guesses with what happened, and now it does, cell by cell. The guesses were right
about the big losses of "on demand" (turning back on LTE, video on lossy links), and wrong about the lossy link, where on
demand was actually faster for single-frame volumes; the explanation for that was written after seeing it, and is now marked
so. Several byte savings were also smaller than guessed. Nothing in the verdict changes: on demand stays, the download-ahead
option stays off. One of the "the plan is wrong here" cells rests on thin evidence and is now marked provisional, and one
follow-up measurement (the "decode the reader's frame first" idea against the default) is queued instead of a product change.
