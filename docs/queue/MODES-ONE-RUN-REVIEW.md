state: done
started: 2026-12-06 07:49 UTC
heartbeat: 2026-12-06 07:53 UTC
by: 8QWtqSvg
outputs: findings here; recomputation script MODES-ONE-RUN-REVIEW/recompute.py; MODES-ONE-RUN-FIX, -FIX-REVIEW, GROUP-HOLD-LOSS, -REVIEW appended. claude/modes-one 0cc0ff82f read, nothing pushed to it, not merged
## Resume

Done 2026-12-06 07:53 UTC. Nothing to resume. Next: MODES-ONE-RUN-FIX (B1, page text only), then its review; GROUP-HOLD-LOSS.

## Result

Blind review of `claude/modes-one` `0cc0ff82f` (`lab/modes/`, `docs/client/evidence/one-mode.md`) against `docs/design/modes.md` §6
(`f9d5f9be6`) and the code at `claude/release-2026-12-07` `972b5fe3b`. Read, and the rows recomputed; no visit re-run. Fixtures as
the run's (`dbts_b1-q8-g1`, `-g8`, exact `dbts_b1`, `usb_cine_long-q8-g8`, `uscine_crc1-q8-g8`; one 4-vCPU host, software decode).
**One blocker (B1, page text only); every call recomputed and confirmed; a product defect owes a row.**

**Verdicts recomputed** (*derived*): `summary.mjs` re-run reproduces `summary-1206*.txt` byte for byte; an independent Python
recomputation (own bootstrap, 4 000 draws, seed 7; `MODES-ONE-RUN-REVIEW/recompute.py`) gives the same call on every measure, cell,
form and arm, in both rows files. The verdict holds: on demand's removal not proposed (H worse than F, intervals clear of 0:
`g1` LOSS R +1 376 [1 058, 1 580], B +2 005 [1 322, 2 330]; `g1` CLEAN B +335 [240, 423]); R3 off (V worse on `g1` R LTE +388
[142, 514], B LTE +1 047 [338, 1 688], CLEAN R, T, B).

**The harness against §6.3** (read): R is 37 steps 1..37 at 106 ms from first picture + 0.5 s, only the last held to its `shown` or
5 s; T 15 steps 36..22; a step's wait ends at its slice's first `shown` after the step, else at the next step's actual time, the
last capped: as §6.3. B: four bursts of 8 at 40 ms, 405 ms between a burst's last step and the next's first; the four burst-ends'
waits summed; slices passed over all 32 steps: as the brief. C: due from the click, frame k at click + k periods, on time when its
`shown` lands by due + one period, the rate the page's own (`viewer.js:324`, 25 and 32.9/s in the rows): as §6.3.
`summary.mjs` applies §6.5 as written: tolerance max(30, 5 % of P, |AA - P|), *unresolved* where the interval holds 0, counts
beyond one frame, the joint call, a cell without P judged against F.

**H** (`headfirst.patch`): line for line the head-first part of `WINDOW-V1-KEPT-READ/stamps.patch` (`headChain`, `pump`'s skip,
`setWant`, both `delete`s, `?headfirst=1`), the trace marks left out. **Could it stall** (*theory*): yes at `g8`, until the next
want: every decoder mid-group outside the chain takes no keyframe (`holdsAGroup`) and their frames are skipped, so the head's
keyframe has no decoder; and a chain frame failed by `fail()` (orphaned, lost) never leaves the chain. Not at `g1` but by the
second path. **Measured**: no sign in the rows: H's `g8` R and T sums lie in F's range (LTE R 4 943-8 663 vs 7 024-8 396 ms).

* **B1** (blocker; `docs/agents/reviews.md`: "The run reports every cell against its prediction, misses included"). The page
  reports no cell against §6.4. Misses the rows show (*derived* from `summary-1206.txt`): F on LOSS predicted a tie or worse,
  better on `g1` R, T, B; F on CLEAN predicted worse or a tie, better on `g1` B and `g8` R; F on C CLEAN "a tie at best", better
  by 2 frames; V on LTE predicted a tie, worse on `g1` R and B; V on CLEAN ×1.1-1.2, a tie on `g8`; V on X up to ×2, ×3.75
  CLEAN; packets F ×0.4-0.7, measured ×0.50 (X), ×0.63-0.85 (B, `g1` RT LOSS and CLEAN), ×0.98-1.02 (RT LTE, `g8` LOSS, both
  clips); V ×1.3-1.9, measured ×0.98-1.11 on RT and clips, ×1.18-1.25 B, ×2.8-3.14 X. The LOSS theory in the verdict was written
  after its miss: label it so. Fix: a table, cell × arm, predicted, measured, met or missed.
* **m1**: T starts one period (106 ms) after R's last slice is shown or capped (`run.mjs:104,125`), not "at once" (§6.3); the page
  says "once R's last slice is shown". The same for every arm; no call moves. Say it.
* **m2**: the long clip (515 frames at 25/s, 20.6 s) never wraps in C's 20 s: its c2 is frames 250-499, not "the second loop";
  the wrap is timed on the short clip only. Say it.
* **m3**: §6.5.1 says that where H is not worse than F "its fix is queued": `g8` R on LTE and the long clip's cine on CLEAN; no row
  and no reason. H also beat F by 1 920 ms [1 094, 2 189] on `g8` T on LTE, where F lost to P by ~2 s: H against P is unmeasured.
  Queue it or say why not.
* **m4**: H's `g8` CLEAN R "the claim is wrong there" rests on +2 slices passed (interval [-3, 5]: counts take no interval) with the
  wait unresolved (+186 [-29, 454]) and not re-run once as §6.5 asks of an unresolved time; H's `g1` RT CLEAN re-check is in the
  rows but not on the page. Mark the first provisional, list the second.
* **m5**: the 3 failed P/AA visits are dropped from the medians (`summary.mjs:53`); a failure is the default's worst outcome. No call
  moves (F ties there, and counting them would only favour F). Say it.

**The failed visits** (`g8` LOSS RT, P rounds 2, 14, AA round 10, all "frame 18 of its group did not decode"): **a product defect,
and a row is owed** (GROUP-HOLD-LOSS, appended). *Theory*, from the code at `972b5fe3b`: frame 19 fails by `orphaned`
(`downloader.js:161,175-177`) when frame 18's record is gone (acked, `:930`) and no decoder stands at 19; `holdsAGroup` (`:147`)
counts a decoder's group only while `d.next` has a record, and under loss an ended run's frame on the wire loses its record
(`:458,476`), so a keyframe takes that decoder and 19 arrives orphaned. The view then withholds slice 19 for the session
(`controller.js:412`). This is WINDOW-REFETCH-DIAGNOSIS's cause (b) (12-01), named there and never closed; its fix closed (a) only.

No owner decision is asked.

**For the owner, in plain words.** I checked the run that asked whether the viewer can drop its "on demand" setting. I re-did
every number from the raw rows with my own code and got the same answer: on demand stays, because on the lossy link it is
faster when reading straight through single-frame volumes, and the "download ahead" option stays off because it made reading
slower. The tools measure what the plan said, with two small timing details the write-up should state. What is missing is the
comparison with the predictions written before the run: several of them were wrong (the lossy link was expected to tie and
did not), and a run must say where its theory missed, so that is one fix to the write-up, no new runs. Separately, the three
failed visits are a real bug in the viewer: on a lossy link a slice in the middle of a group can be lost for the whole
session, because a decoder is handed a new group before the old one is finished. A row to fix it is queued.
