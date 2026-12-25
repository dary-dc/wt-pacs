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
