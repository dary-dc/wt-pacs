state: done
started: 2026-12-04 11:46 UTC
heartbeat: 2026-12-04 11:50 UTC
by: sc65nLaZ
outputs: findings here (one blocker B1; M1-M4; N1); EXACT-LEVERS-FIX and -FIX-REVIEW appended to docs/queue-2026-11-30.md; nothing merged. Read: claude/exact-levers 931d6d89d, its rows as committed, floors.py re-derived by hand and rerun.
## Resume

Done. EXACT-LEVERS-FIX is due (text and summary only; no rerun asked). Analysis scripts used here are not committed: they are a few
lines each over the committed rows, given as commands under each finding.

## Result

Blind review of EXACT-LEVERS (`claude/exact-levers` `931d6d89d`): the floors re-derived, the stages read from the rows, the fill's cost,
and whether any gain is the harness's. Scope: the 640 presses committed in `lab/exact-levers/rows/` (one cloud host, `dbts_b1` and its
view Q 8 G 1, loopback and an 18 Mbit/s relay at 46 ms with a 20 ms and an 800 ms queue); nothing rerun.

**What holds** (checked):

* The floors (*derived*): re-derived by hand from the same model, then `floors.py` rerun: rest first 1.10 s, rest 38 400 B 1.04 s, rest
  grown 1.00 s, during 2.11 s, paused 1.98 s at the 20 ms queue. The backlog's size (14 or 15 view frames) changes no floor: the exact frame
  ends before the backlog drains either way.
* The stages from the rows (*measured*, medians, ms): every figure the README quotes reproduced (first press during: base wire 3188 at
  20 ms, 4270 at 800 ms; rest first 1216; second at rest 1003-1013, the host sustaining 18 Mbit/s; first decode 91 against 43 warm on
  loopback at rest). Every Δ in the README's table reproduced from the rows with its own `summary.mjs`.
* **No lever's gain is the harness's.** Every arm restarts the pair with `EXACT_SERVER_ARGS` (empty for base), so the 38 400 B start is the
  only server difference; the press's position after the jump is the same in every arm (step to press 22-27 ms on press 1, 436-555 ms on
  press 2 during); press to ask equal across arms; the 38 400 B start wins 9 of 10 rounds at 20 ms and 10 of 10 at 800 ms, the pause 10 of
  10 at 800 ms. Tests pass (downloader, decoder, controller, summary); one mutant run here (the pause's guard in `serveWant` removed) is killed.

**B1 (blocker): the verdict calls the 38 400 B start "no cost" against its own resolved cost, and treats the pause's cost of the same kind
the other way.** At the 800 ms queue the 38 400 B start delays the view's refill end by **+202 ms [+102, +596]** (*measured*, first press
during; 10 of 10 rounds), resolved, in the README's own cost paragraph; the verdict says "ready to be on ... no cost but bytes moved earlier".
The pause's view delay (+369 there, +876 at 20 ms) is also bytes moved from the view to the exact frame, and the verdict counts it as a cost
("not ready to be on by the brief's rule, which needs no cost"). One rule must judge both: either a view delay bought by the exact frame is
a cost (then the 38 400 B start is a small trade at the deep queue, -165 ms on the press against +202 ms on the view, and no resolved cost at
20 ms: +80 [-185, +287]), or it is the order Amendment 12 decided (the exact frame before the background download), and then it is no cost
for the pause either. Which reading holds is the owner's; the README, the status file's verdict and the plain words say both, side by side,
and EXACT-RACE-RUN's "levers that earned it" follows the one stated.

**M1: the view's cost is censored by the next jump, and the three levers together have no cost stated.** `run.mjs` counts a view frame only
before the next jump (`t < next`), and the next jump comes 3 s after the label; at 20 ms, 9 of 50 first-press loads were cut before their 15
view frames (all three 5 of 10, pause 1, 38 400 B 1, warm 1; base none), so their `viewDoneMs` is a lower bound. Taking the cut loads at
their cut time: pause +932 [+666, +1123] (reported +876), all three **+208 [+120, +320]** (reported nowhere; the summary's +175 [+59, +320]),
38 400 B +145 [-185, +305]. The plain words' "together, 3.3 s to 2.4 s on the short queue" needs its cost beside it (the view's refill at least
0.2 s later), and the cut loads named as a lower bound. Also, in the cut loads the second jump starts with the first's view refill still on
the wire, so press 2 during at 20 ms is not the same condition across arms; say so or leave press 2 during at 20 ms out of the verdict.

**M2: "with the 800 ms queue the floors are not floors" misnames which number is the floor.** The 7.61 s charges every slow-start round
the full 800 ms queue, so it is the *full-queue bound*, never a floor. The floor is the same model with the queue empty: **2.02 s** during,
**1.89 s** paused (`floors.py`'s `during` at 46 ms, *derived* here). Against it the base's first press during, 4.27 s, is 2.1 times its floor,
over the protocol's 1.5, and it is explained by what the row itself found: the view's flow keeps the queue occupied, so each round trip of
the exact session's slow start waits behind it, and the pause, which empties it, brings the press to 2.00 s, 1.06 times its paused floor.
So the deep-queue run is judged against a floor after all, and the pause's result there is the strongest check the row has. Correct in place.

**M3: the "during" press 1 is not where the README says.** It reads "presses as soon as the jump's own frame is painted, the other 14 on
their way"; the rows put press 1 22-27 ms after the jump on every link, before any view frame of the new part can have arrived at 18 Mbit/s
(470 KB is 0.21 s), because the harness waits for the quality label to read "AV1 view", which it already does from the fill. Press 2 comes
436-555 ms after its jump, once the label changed back from "✓ Lossless". So press 1 during is "at the jump", press 2 "after its first view
frame"; say so. No floor changes (above).

**M4: an unexplained stage, equal in every arm.** Press to ask is 1-3 ms on every press but press 2 during, where it is 96-110 ms on the links
and 122-140 ms on loopback (medians, every arm). Its floor is a message between threads, ~0. No Δ is moved by it, but by the protocol a stage
far over its floor is explained before the run counts; and if it is the product's (the view worker busy with the jump's frames), it is a
0.1 s on every press during a scroll that no lever here touches. Name it, or say it is not explained and where to look.

**N1:** the warm decode's cost on the fill is not resolved on loopback (+98), but the link cells bound it: initial fill +2 [-19, +40] and
+13 [-44, +47] ms (warm tile, 20 rows each, *measured*). Worth one line beside "not resolved".

Commands (from the branch's root): `python3 lab/exact-levers/floors.py 2148202 6574218 1878348`; the empty-queue floor,
`python3 -c "import sys; sys.path.insert(0,'lab/exact-levers'); import floors as F; print(F.during(2148202,6574218,2.25e6,0.046,12000), F.during(2148202,1878348,2.25e6,0.046,12000))"`;
the cut loads, rows with `when=during, order=1, viewFrames<15`, their bound `next jump's step - step`.

**In plain words, for the owner.** The row's numbers are right: every figure it quotes comes out of its rows, its arithmetic comes out the same
by hand, and none of the gains comes from how the test was run. Two things in how it reads them need fixing before the next row uses them.
First, starting the lossless line wider (38 400 bytes) makes the lossless picture arrive 0.17 s sooner on a link with a deep router queue, but
the view's other slices then finish 0.2 s later, because the two share one link; the row calls that "no cost", while it calls the same kind of
delay a cost when the pause causes it. Whether "the view waits for the lossless frame" counts as a cost is really a question about the order
you already set (the lossless frame first); the row should say both readings, the same for both levers. Second, the test moved to the next
slice 3 s after each lossless picture, which sometimes cut off the view's refill before it ended, so the view's delays are a little larger
than written, and the three changes together delay the view by at least 0.2 s, which the summary leaves out. A deep-queue result the row set
aside can in fact be checked: with the queue empty the lossless frame could arrive in 2.0 s; during a download it took 4.3 s, and pausing the
view brought it to 2.0 s, which confirms that the view's own traffic in the router queue is what the pause removes.
