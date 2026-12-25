# Does the one list replace today's messages, with nothing held back?

*Decides:* whether the ordered list of frames still wanted (one `want`, each replacing the last) replaces today's asks
and runs. Built and pre-registered 2026-12-25 on `claude/list-unheld-trial` (from `claude/messages-by-metrics`), the
design in [`../protocol-metrics.md`](../protocol-metrics.md) §6 and §7.5. Labels: **read**, **source**, **derived**,
**theory**, **measured**. Nothing here is product code: the server's part is a `lab-levers` flag, the page's a lab key.

## 1 · "Started", and what the server may hold started

**The owner's rule, built as said:** a new list drops only the frames the server has not started; a started frame
finishes and nothing interrupts it.

* **Started** is the first byte of the frame's envelope written into its stream (`Media::send` calls `OpenFrames::start`
  just before `write_all_chunks`, read). A disk read ahead is not a start. A frame stays **open** until the page's QUIC
  has acknowledged all of its stream (`stopped()` yields) or the page stops it; `--want-skips-open` makes the walk pass
  over open frames, in its place and in the names it reads ahead (`Planner::walk_step`).
* One frame is past the rule (read): the loop serves one frame at a time and reads the channel only between frames, so
  a frame whose read or stream open is under way when a want arrives is written though the want no longer names it. At
  most one frame a want.
* **Reads dropped unsent** are counted as the frames named to the reader ahead (at most `TILE_SLOTS − 1` = 3 a read, the
  fill reader's one) that the session never wrote: `ahead_unwritten` on the server's `session written` line. It is an
  upper bound on what was read from disk and not sent: a slot already holding a frame is not read again (read).
* No re-rank: each frame is ranked below the one before (`take_ask_priority`), so a started frame is never overtaken.
  §6's "re-rank an open frame to its place" is not built: it would delay a started frame, which the owner's rule
  forbids.

**What the server may hold started and unsent, and a jump's wait** (derived; rate 20 Mbit/s, RTT 40 or 150 ms, frames of
2.15 MB as `dbts_b1`'s median, 0.861 s on the link):

| bound on started, unsent | what it is | a jump's wait, the jumped frame not started (theory) |
| --- | --- | --- |
| **quinn's 10 MB** send window (today's, no hold) | unacknowledged and unsent together; whole frames, so about 4 frames of 2.15 MB written ahead | RTT + S/rate + Tf with S ≈ 10 MB − in flight: r150 about 0.15 + 3.8 + 0.86 ≈ **4.8 s** at most, r40 about **4.7 s**; on average half of S has left when the jump comes |
| **one frame** (a small bound, not built) | the server starts the next frame only once the last is all handed to the network | RTT + ≤ Tf + Tf: r150 ≤ **1.9 s**, r40 ≤ **1.8 s**, close to A's (D − 1) frames ahead |
| **a round trip's bytes** (rate × RTT, not built) | 100 kB at r40, 375 kB at r150 | RTT + RTT + Tf: r150 ≈ **1.2 s**, r40 ≈ **0.9 s** |

At small frames (50 kB, 20 ms) 10 MB is 200 frames, more than the window of 15 the page wants, so S is the window's
unlanded frames, at most 0.75 MB: ≤ 0.3 s at r150 (derived). quinn offers no count of a connection's unsent bytes (read:
`send_window` counts unacknowledged and unsent together, protocol-metrics §3.2), so a bound on unsent alone is not a
lever here; the held arm A*+ bounds both.

## 2 · Protocol (pre-registered before the first counted row)

**Rig.** `lab/want-message/run.mjs` at the commit that pushes this page, one 4-core cloud container, headless Chromium
(Playwright's), the product's viewer `?view=worker`, `series-server` built with `lab-levers`, one userspace relay a
visit (`lab/scripts/link_impair.py`, 20 Mbit/s each way, a 170-packet queue, no loss). A stand-in for a phone's link;
no time here is a phone's.

**Arms** (the page's lab options; the server):

| arm | page | server |
| --- | --- | --- |
| **A** | today's (`askDepth` 4) | quinn's 10 MB |
| **A\*** — A at its best | `askDepth` = D_min, ⌈0.95 (1 + RTT/Tf)⌉ (`docs/adr/client-window-depth.md`): 1 at r40, 2 at r150 on 2.15 MB; 3 and 9 on 50 kB | quinn's 10 MB |
| **A\*+** | as A\* | `--send-window-bytes` C+'s: 162 500 B at r40, 1 750 000 B at r150 |
| **I** — the list unheld | `wantOnWire: "lessArriving"` (C+'s page: the want as ranges, less the frames whose head has arrived) | quinn's 10 MB, `--want-skips-open` |

*Not at its best, named:* A\* lacks `fill_ended` (PR 667, on `claude/fill-written-once`, not in this base); it changes x
only for a jump during a list, measured there 1.00 (protocol.md). I lacks §6's page re-send rule for a frame skipped as
open after the page let it go (§3.1); every skip is logged (`want skipped an open frame`) and a frame owed and never
landed fails its step at 60 s, so the case shows as a miss.

**Cells.** On `dbts_b1`'s 50 sizes as padded HTJ2K (2.08–2.20 MB, 107 MB): **JUMP** (500 ms after the decode part is
held, to frame 49), **RETURN** (1 … 30, then 3; each step 100 ms after its frame is shown), **SCROLL** (1 … 49),
**BURST** (six bursts of five frames 30 ms apart, 1 … 30: five steps inside r150's round trip; the step's wait from its
last input to that frame's paint). On 50 frames of **50 000 B** (`FRAME_BYTES=50000`), r150 only: **RETURN** and
**BURST**. **Groups of 8 are not run:** a group length on this intra-coded fixture never starts the view (one pilot
visit, no paint in 180 s); the cell needs a coded-group (AV1) series in this rig, not built.

**Order.** Links r40, r150; 4 rounds; inside each link and cell the arms in `lab/order.mjs`'s seeded order for the
round. Commands:

```bash
BASE=$PWD DIR=/tmp/wm RUNS=4 ARMS=A,A*,A*+,I CELLS=JUMP,RETURN,SCROLL,BURST OUT=lab/want-message/rows/unheld.jsonl NODE_PATH=$(npm root -g) node lab/want-message/run.mjs
BASE=$PWD DIR=/tmp/wm-small FIXTURE=small-50k LINKS=r150 RUNS=4 ARMS=A,A*,A*+,I CELLS=RETURN,BURST OUT=lab/want-message/rows/unheld-small.jsonl NODE_PATH=$(npm root -g) node lab/want-message/run.mjs
python3 lab/want-message/summary.py lab/want-message/rows/unheld.jsonl
```

**Measures, per visit:** each step's wait; the cell's sum (JUMP: the jump); the slowest step and steps over 3 s; first
picture (`fillMs`); messages and bytes up during the gestures; **x**, bytes written ÷ bytes of distinct frames written;
**x taken**, bytes written ÷ bytes the page took; `ahead_unwritten`; frames skipped as open; the page's landing of each
frame, the server's asks written, its `session path` line, the relay's drops (7.4's observables; PACE-IN-FOURS was
running, not done, when this was written, so both arms record them and nothing of its is applied).

**Predictions and refutations** (theory; §6's bar). **I is refuted** in a cell by any of: x over 1.05 (median); a
slowest step over the best other arm's by more than 10 %, or a step over 3 s where that arm has none; the sum of the
steps (JUMP: the jump) over A\*'s by more than 10 %; a frame owed and never landed; a stall or a carrier change; messages
up on RETURN over A's. **Today's messages are refuted** where I is not refuted and beats A\* by more than 10 % on the
sum or the slowest step.

*Predicted (theory, written after one pilot visit each of A\* and I on r150's JUMP and BURST, 3.9 s against 1.9 s on
the jump):* I loses JUMP on both links by about the bound of §1, its 10 MB written ahead; on RETURN and SCROLL its x is
under 1.05 and its steps near A's unheld (r150: some over 3 s, protocol-metrics §7.4's fours); on BURST it keeps less
of the reader's newest frame ahead of what it started. On the small frames S is under 0.3 s and I ties A\* or beats A.

**Outcomes and what each leads to.** (1) I refuted nowhere: the list replaces today's messages on this evidence
(the owner decides). (2) I refuted only where its started bytes delay the reader (JUMP, BURST): the rule costs a jump
the bytes started; the next step is a bound on started bytes (§1's one frame or a round trip), a row of its own, and
today's messages stay meanwhile. (3) I refuted on x, a lost frame, a stall or messages: the list as built does not
replace today's messages.

## 3 · Results (2026-12-25)

*Run notes.* The protocol was pushed at `d2094590d`; the counted rows began after it. The run was stopped once, mid round 0,
to keep the relay's drops as bursts (a visit drops tens of thousands of datagrams; the rows had reached 78 MB); round 0's
r150 BURST, cut at three arms, was left out and run again whole. Rows: [`lab/want-message/rows/unheld.jsonl`](../../../lab/want-message/rows/unheld.jsonl)
(128 visits, `4b1367263`) and [`unheld-small.jsonl`](../../../lab/want-message/rows/unheld-small.jsonl) (32, `8f1bcc7f5`); the table is
`summary.py`'s. One visit VOID (r40 RETURN I, the relay's own timing check); none failed.

**Fixtures and where the rig saturates.** One 4-core cloud container, headless Chromium, `dbts_b1`'s sizes as padded
HTJ2K, the userspace relay at 20 Mbit/s with a 170-packet queue and no loss of its own. The relay **drops on overflow**:
every r150 visit, a median 66 000 server datagrams a visit (about three in five, as PACE-IN-FOURS measured under the
server's default controller), and 25 of 64 r40 visits, the rest none. So r150 is a link overrun by every unheld arm, and
r40's waits are bimodal by whether the visit dropped (r40 JUMP: I 0.90 s in the three visits without drops, 2.81 s in the
one with). Nothing here is a phone's time; the arms are compared only with each other, interleaved.

**Measured**, medians of 4 visits (r40 RETURN I: 3); wait is the jump (JUMP) or the sum of the steps, in ms:

| link | cell | A | A\* | A\*+ | I | slowest step A · A\* · A\*+ · I | I's x | I refuted by |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| r40 | JUMP | 1 728 | 902 | 1 497 | 900 | — | 1.000 | nothing |
| r40 | RETURN | 12 281 | 12 215 | 14 554 | 11 978 | 990 · 1 452 · 1 493 · 872 | 1.000 | messages up 27 against A's 20 |
| r40 | SCROLL | 26 506 | 26 740 | 32 524 | 26 540 | 852 · 1 512 · 1 493 · 870 | 1.000 | nothing |
| r40 | BURST | 13 966 | 11 644 | 12 103 | 15 264 | 4 570 · 5 442 · 4 025 · 5 264 | 1.084, the server walk's | the sum 1.31 × A\*'s (1.16 × without the second copies, derived); slowest 1.31 × A\*+'s (not separable from them) |
| r150 | JUMP | 3 542 | 1 878 | 1 548 | **3 562** | — | 1.000 | the jump 1.90 × A\*'s, 2.30 × A\*+'s, over 3 s |
| r150 | RETURN | 13 251 | 13 256 | 13 885 | 14 856 | 2 535 · 1 800 · 1 207 · 2 712 | 1.000 | the sum 1.12 × A\*'s; slowest 2.25 × A\*+'s; messages 27 against 20 |
| r150 | SCROLL | 27 109 | 29 336 | 30 755 | 26 684 | 3 145 · 1 778 · 1 271 · 2 606 | 1.000 | slowest 2.05 × A\*+'s |
| r150 | BURST | 14 128 | 12 535 | 9 846 | 15 764 | 4 006 · 3 715 · 3 098 · 5 210 | 1.027, the server walk's | the sum 1.26 × A\*'s; slowest 1.68 × A\*+'s |

Beside them (measured): I's want is about 35 B on the wire (938 B for 27 on RETURN, 1 225 B for 35 on SCROLL); the
first picture is a tie but for the held arm (r150 JUMP: A\* 14.3 s, I 14.7 s, A\*+ 20.8 s); I names to the reader about
6.4 MB a visit it never writes (`ahead_unwritten`, an upper bound on reads not sent; A and A\* 0); I passed over 14–101
open frames a visit and no frame owed failed to land; x of A\* is 1.070 on r40 BURST, the jump during a list that
`fill_ended` (not in this base) removes.

**The small frames (50 kB, r150) say nothing:** 22 of 32 visits VOID by the relay's timing check, and by the cell's own
design the whole 2.5 MB series is in hand 1.5 s into the visit, before the first gesture, so the steps are paint
(136–144 ms for 31 steps in every arm). §4's link idle at four asks is not tested here; a cell that gestures while a
long small-frame series is still arriving is owed. It cannot change the verdict below: I is refuted in other cells.

**The prediction against the rows.** As predicted, I lost r150's JUMP by its started bytes: 3.56 s, inside §1's 4.8 s
bound, about 1.7 s over A\* (two frames of 2.15 MB). Not predicted: on r40 without drops the jump ties A\* (0.90 s), since
the server had nothing started when the jump came; and I's x went over 1.05 on r40 BURST, from frames written twice that
are the server walk's, not the list's (*Correction*, below; this sentence said the cause was not separated, then the page's).

**Each loser re-checked once for losing to its build.** I's r150 waits are those of an unheld arm on a link the
controller overruns (A unheld has steps over 3 s there too); its JUMP loss is the owner's rule itself, a started frame
not overtaken (§1); its messages up are its send rule, one want a change of the window, and §7.3 derives no saving from
the head rule on one-frame steps; its x on BURST is the server walk's (*Correction*, below; this said "not explained", then "its page's"). A\* lost r40's slowest steps to A (1 452–1 512 against
852–990 ms): its D_min of 1 on 2.15 MB frames at 40 ms, by the ADR's formula, leaves one frame in flight, which the
unloaded formula does not charge for; that loss is A\*'s build, so today's messages are judged against A as well as A\*.

*Correction (2026-12-25), the frames written twice; its cause retracted the same day.* **Measured (the rows):** all 18 frames I wrote twice on BURST (r40:
frames 18, 23 and 28 in each of the 4 visits; r150: 1 to 3 a visit) were handed on to the view once, and the copy handed
on was the first: named at the burst's first want, its last byte before the second write. The second write followed the
first copy's landing, by 1.3–2.7 s on r40 and 0.75–3.6 s on r150 but for one (r150 round 2, frame 16: 70 ms, inside half
a round trip). This said each was named again after its first copy was in the page's hands, the I arm's page wanting
it again. *Retracted 2026-12-25, a debug visit (r40
BURST, I, the downloader's wants logged; [`list-with-a-bound.md`](list-with-a-bound.md) §2):* the page never named a
frame after it landed. **Read and measured:** frame 18 was begun 16.5 s after the first want logged; the page's last want naming it went at
18.35 s, while it was still owed; it landed at 20.44 s; the server's walk reached it at 21.98 s, after its stream had
closed, and wrote it again; no want after its landing named it. The walk read "open" when it reached a frame, not when
the want came, and the want stays until the next (C+'s send rule sends none on a landing). **The cause is the server's
walk**, not the page: fixed in `planner.rs` (`a2372eeb8`: a frame acknowledged whole is passed over by the want it
came under and by any want arriving within a round trip of its acknowledgement; one the page stopped is not), a test
mutated on two mutants, 0 frames twice in 8 visits (BURST and RETURN, r40 and r150, 2 rounds, I only; `list-with-a-bound.md`
§2). *Corrected 2026-12-25 (LIST-BOUNDED-THEORY-REVIEW's m1):* this described the intermediate `6abf83126` ("since
the want came", one visit each of r40 and r150 BURST) as the fix; that one still wrote a frame twice when a want crossed
its acknowledgement. **Not the cause:** the two candidates named, a frame acknowledged before the page read its head
(above) and `deliver` (`client/transport/ts/frame-session.ts`) throwing away a frame the server had started and a newer
want left out (shown by a test in `client/transport/ts/test/run.ts`, which fails when such a frame is handed on), would
each have the second copy handed on, named at the second want; the rows refute both for these frames. **Derived**
(`lab/want-message/twice.py`), each second copy's link time at 20 Mbit/s taken off the first step whose last frame the
server wrote after it: r40 BURST's sum is about 13 500 ms, 1.16 × A\*'s, still over the bar's 1.1; its slowest about
4 390 ms against 1.1 × A\*+'s 4 025, a margin a derivation cannot settle; r150 BURST stays refuted on both (14 790, 4 770).
So x counts against no arm here, and r40 BURST is refuted on its sum alone.

## 4 · Verdict (scope: this rig, 2.15 MB frames, r40 and r150, the server's default controller)

*Corrected 2026-12-25 on a re-reading ([`list-with-a-bound.md`](list-with-a-bound.md) §1), each point checked against
the rows:* **(a)** the bar was A\*, which does not ship; against **A, which ships** (and is PR 839's depth-by-link on
these frames, its floor of 4), I ties r150's JUMP (3 562 against 3 542 ms) and both SCROLLs (26 540 / 26 506; 26 684 /
27 109), ties r40's JUMP, is mixed on RETURN (−2 % r40, +12 % r150 on the sum) and loses r150's BURST (+12 % on the
sum, +30 % on the slowest step). *Corrected 2026-12-25 (LIST-BOUNDED-THEORY-REVIEW's B1):* this said it "halves r40's
JUMP (900 against 1 728)" and "loses BURST" on both links; the 1 728 is a median over two A visits the relay dropped
(2 418, 2 512 ms) and two it did not (901, 1 038), against I's three drop-free 899–901 and one dropped 2 814: a tie both
ways (`list-with-a-bound.md` §1 point 1). r40 BURST's loss (+9 % sum, +15 % slowest) was the walk's second copies:
about 13 500 ms without them (derived, §3) and 13 832 at the walk's fix against A's 13 966. A\*'s own gain on large frames did not settle in its
later trial (depth 2 against 4, 12 rounds: 0.861, 95 % 0.742–0.936 against a 0.90 bar; `ask-depth-by-link.md`).
**(b)** The jump's loss is the server's unbounded begun bytes, which A at depth 4 shares (A's r150 jump is the same wait):
two things changed between A\* and I, the message and the bound; outcome (2) named a bound on begun bytes as the next
step. **(c)** Messages up decide nothing by §1 of `protocol-metrics.md` (T), though its §6 listed them among the
refutations; on one-frame steps no send rule saves a message (its §7.3), so the 27 against 20 says nothing of the list.
**(d)** The x of BURST was the server walk's (§3). **(e)** r150 was overrun by the default controller for every unheld
arm; `--congestion bbr-bound` removes it. **(f)** Small frames and groups of 8 did not run. *So the verdict below holds
only as written for its scope:* the list **unheld** does not beat today's messages on this rig; nothing here refutes
the list as a message. What is refuted is a list with no bound on what the server has begun, on an overrun link.

**The list unheld does not replace today's messages** (outcome 3). Its grounds: the messages up on RETURN (27 against
A's 20, both links) and r150's jump, waiting behind the frames the server had started (1.90 × A\*'s). Refuted in 6 of 8
cells, none on bytes: on messages (RETURN, both links), and on waits wherever the link was overrun or the reader jumped
while frames were started (r150, every cell; r40 BURST on its sum, 1.16 × A\*'s once the page's second copies are taken
off, derived). *Corrected 2026-12-25:* this counted x 1.084 on r40 BURST as the list's; it is the page's (§3,
*Correction*). Not refuted on r40 JUMP and SCROLL, where it ties A and A\*.
By the pre-registered rule today's messages are refuted on one measure, r40 SCROLL's slowest step (I 870 against A\*'s
1 512 ms); A, today's at depth 4, has 852 there, so that loss is A\*'s build (above), not the messages'. On r40 JUMP I
ties A\* (900 against 902 ms). The cost the owner's rule brings is measured: a jump waits behind what the server started,
up to quinn's 10 MB, 1.9 × A\*'s jump at r150; a bound on started bytes would shorten it (§1, theory) but holds the
server back, which this trial was built to avoid.

*For the owner, in plain words.* We built your list the way you asked: the server keeps only the newest list, drops the
images it has not begun, and always finishes one it has begun, with nothing held back. Then we raced it against today's
messages on the same test links. It did not win anywhere and lost in most places. On the test link with the longer delay (150 ms), when the reader
jumps, the image they want waits behind the images the server had already begun, about 3.6 s against 1.9 s for today's
messages tuned to the link. It sends more messages up than today's, one each time the screen's set of images changes,
and on quick bursts it was slower. (*Corrected 2026-12-25:* against today's messages as they ship, not as tuned, it
tied everywhere but the bursts on the slow link and one of the step-by-step tests (*corrected 2026-12-25:* this said
"tied or won": its one win, the short link's jump, was the test link dropping packets, not the list); its loss on a jump is the server running ahead
with nothing to bound it, which today's messages share; the extra messages are a few hundred bytes and our own rules
say they decide nothing.) (*Corrected 2026-12-25:* this said the list sent some images twice on quick bursts.
It did, because the test server sent again an image it had already delivered when it reached it in the list, not
because our page asked again, as a first correction said. Fixed in the test server.) On the short-delay link (40 ms) it was as good as today's, not better.
So today's messages stay. Two things this test showed beyond the question: setting today's ask depth from the link
halves a jump's wait (0.9 s against 1.7 s at 40 ms, 1.9 against 3.5 at 150 ms; *corrected 2026-12-25:* at 40 ms only on
the runs where the test link dropped packets, where today's at depth 4 took 2.4–2.5 s and the tuned depth 0.9 s; on clean
runs both took 0.9–1.0 s), which the depth-by-link work
already under way builds; and the test link drops most of the server's packets under its default sending, which the
controller test already queued looks into. The small-image test did not work as designed and is owed if you still want it.
