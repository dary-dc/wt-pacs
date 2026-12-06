state: done
started: 2026-12-06 03:11 UTC
heartbeat: 2026-12-06 06:11 UTC
by: K4o8XV5s
outputs: claude/exact-race-run e0483bf5e (from claude/exact-race 29dfdaa7a): pre-registration 78f36efff, race.py e055cbf05, rows lab/exact-race/rows/race-*-1206.*, results and verdict 682161e6f, docs/lines/client.md cf17754cb. No PR (lab). EXACT-RACE-RUN-REVIEW appended.
## Resume

Done. Run by YpsAfDFB to 06:04 (every cell's rows, results, verdict pushed; the status file left at 04:57); resumed as stalled at
06:10 by K4o8XV5s, which re-ran `race.py` over the six race files (output identical to `rows/race-1206.race.md`), wrote the line doc
and closed the row. Nothing left; EXACT-RACE-RUN-REVIEW is due.

## Result

A at its best (`pauseIw`: the pause, the 38 400 B start) against C at its best (`Cpause`), `base` the anchor; 10 Williams rounds a
cell, both loads, `--after 6000`; 720 rows, every exact frame exact. Total press to *Lossless*, median, C - A [95 %] (*measured*):
- first press during a download: 18 Mbit/s 46 ms 20 ms queue 2367 -> 1196 ms (-50 %); 800 ms queue 2077 -> 1165 (-44 %); 103 Mbit/s
  46 ms, 5/20/360 ms queues: -43, -47, -39 % (0.64-0.74 s -> 0.37-0.41 s). Rule passed on every counted cell.
- second press during: -50 % on 18 Mbit/s 20 ms; -3 % and +2 % on the deep queues; -28 % and -35 % on 103 Mbit/s short queues with
  intervals above -20 %: rule failed on four of five.
- at rest: first press -5 to -37 %; second press equal but +30 ms [+9, +38] on 103 Mbit/s 5 ms queue (unexplained; the lab relay is
  the untested candidate). The view's refill never later by more than 37 ms, earlier by 0.2-1.0 s where A's pause holds it.
- floors: every counted stage within 0.92-1.33 times its floor. Not counted: 103 Mbit/s 92 ms (the host carries 1.40-1.44 times
  its floor in every arm, *corrected* from 1.42-1.44; A bimodal, unexplained); 18 Mbit/s 1 % loss (the lab C fails every load: it does not re-dial one session
  for both series, a lab build fault); 218 and 600 Mbit/s not run.
Verdict: **not decided** by the rule (provisional, reading B). Fixtures: one 4-core cloud host, headless Chromium, the userspace
link, `dbts_b1` with its view at Q 8 G 1; no phone, no loss cell, no ultrasound, no second exact series, no memory.

In plain words, for the owner: the lossless frame came about twice as fast when it shared the view's line (C) instead of its own
(A), on every simulated link the test machine could carry, the first time you press while the view is still downloading; the
view's other slices finished later under C once, by 0.04 s (103 Mbit/s, the deepest buffer, the second press), and 0.2 to 1.0 s
sooner on three links. *(Corrected 2026-12-06 by EXACT-RACE-RUN-FIX: this read "it was never slower for the view's other slices".)* On a second press the two came close, which is why the rule written beforehand does not
call it yet, and the one case where C could lose, a link dropping packets, broke the test version of C rather than measuring it.
The next step is that test version re-dialling properly, then the loss cells. Owner question, none yet: which press the rule should
weigh (the first, as the floors were drawn, would make C the candidate apart from the +30 ms) is asked once the loss cells exist.

## Addendum (YpsAfDFB, 2026-12-06 06:20 UTC)

The status file went stale while the cells ran (04:57 to 06:04): this session's lapse, not a stall; K4o8XV5s's close stands.
After it: `e0483bf5e` corrects the README's "the view's refill never later by more than 37 ms" (also in the Result above): resolved
later once, +37 ms (103 Mbit/s 360 ms, press 2); +106 ms at rest on the 5 ms queue, not resolved. `scripts/gate.sh --quick` green at
`682161e6f` plus that text (skipped by the gate, by name: the viewer's cross-codec arm and Firefox, the stacks end to end, the
native painter and window checks, nginx, the decoders' rebuild and absence checks). Appended: EXACT-RACE-C-REDIAL (the lab C
re-dialling one session for both series) and EXACT-RACE-LOSS (the two loss cells, by a session that built neither).
