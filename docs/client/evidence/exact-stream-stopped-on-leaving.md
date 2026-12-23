# The exact frame's stream stopped when the reader leaves its slice: its trial

The work ledger's row (`claude/work-ledger:docs/queue-measure-2026-12-22.md`), 2026-12-23. The arm owed by
[`one-connection-for-both-series.md`](one-connection-for-both-series.md) §Under the new goal §5 (U:§5) once E failed J1
against PR ([`exact-frames-as-further-indexes.md`](exact-frames-as-further-indexes.md), the two-downloader advocate's). The
cancel is the one U:§3 counts. Labels: **read** (code), **derived** (arithmetic on what is cited), **measured** (rows here),
**theory**.

## The decision

*Decides:* whether stopping the exact frame's stream when the reader leaves its slice (PRS) takes J1 (a jump to the last slice
100 ms after the press) below PR's (two downloaders, the fill paused with its streams stopped while an exact frame is owed)
without costing the press, and at what bytes sent for each byte needed.

| outcome, by the rule below | leads to |
| --- | --- |
| J1 below PR's on at least one decided form, slower beyond the margin on none; the press and the link bytes pass on every decided form | PRS proposed to the owner over PR, its lines counted (below) |
| J1 no faster than PR's on every decided form (no gain), or slower on any | PR stays as it is; the cancel is not built into the product |
| the press or the link bytes fail on a decided form | PR stays; the failing reading named |
| a form not decided (under 8 paired kept rounds, or an interval of the press or J1 still over twice its margin at 48 rounds) | the verdict holds on the forms decided and names the rest |

## Predictions (theory) and what refutes them

* **The press ties PR** on every form: in X the reader never leaves the slice, so no cancel is sent and PRS runs PR's code.
  Refuted by: the press's interval's upper end at or over the margin on a decided form.
* **J1 below PR's on DEEP18 and LOSS**, by up to the exact frame's remaining time on the link less the queue already holding
  it: the exact frame (2 113 277 B) takes 0.94 s at 18 Mbit/s and 0.85 s at 20 (U:§3, derived), so 100 ms after the press most
  of it is still at the server; under PR the jump's frame shares the link with it (PR's J1 medians in E's count: DEEP18 827
  ms, LOSS 1 196, measured there). **A smaller gain on LTE** (0.34 s a frame; a 3 300-packet queue). **No gain on CLEAN**
  (0.19 s a frame at 90 Mbit/s: by the jump and the stop's half round trip, nearly all of it has left). Refuted by: J1 not
  below PR's on DEEP18 or LOSS when decided.
* **Bytes sent for nothing** (the exact frame stopped, its bytes thrown away), U:§3 derived: about the press-to-jump time ×
  the rate plus what is in flight, up to the frame: at 100 ms 1.1 MB CLEAN (capped at the frame), 0.63 LTE, 0.25 LOSS, 0.23
  DEEP18, plus the stop's half round trip and the bytes in flight. A reader who comes back pays the 2.11 MB again. **Link bytes
  in XJ not above PR's**: PR sends the whole exact frame for a reader who left (kept for a return); PRS sends part of it.
  Refuted by: PRS's link bytes in XJ above PR's beyond their interval.

## What was built (PRS under the lab key `stopOnLeave`, PR's tree otherwise)

At `b16e8beb5` on `claude/pr-stop-on-leave` (from `claude/one-downloader-trial` `2f051f131`, where PR is the lab key `pause: "stop"`). The wire needed nothing: a stop on a media stream ends that stream only, and the server drops the
rest of its frame (`docs/WIRE.md` §FoD messages, read).

| part (U:§3) | where | its test, mutated |
| --- | --- | --- |
| a cancel on `requestFrame`: the ask rejected as cancelled, its stream stopped at once or when its head comes | `frame-session.ts` `cancelFrame` | `aCancelledAskStopsItsStream`; the stop not called, the later head not stopped, the waiter left armed: each fails |
| the consumer's side: the ask rejected at once, the downloader told | `consumer.js` `cancel` | `aCancelRejectsAndTellsTheDownloader`; the unasked frame's cancel sent, rejected as lost, the waiter kept (asked again refused): each fails |
| its release in the downloader: the record let go, nothing failed to the consumer, asked again on the wire | `downloader.js` `ask`, the `cancel` message | `aCancelledAskIsReleased`; the release removed, the record kept, the key ignored: each fails |
| a third outcome in `#fetchExact`: the slice still asked, the fill's pause lifted, asked again only when shown | `controller.js` `show`, `#left`, `#askExactAhead` | `the stopOnLeave key cancels an exact ask when the reader leaves its slice`, `stopOnLeave asks a pressed slice again on return while the left slice's ask is cancelled`, `stopOnLeave never asks a left slice while it is only near`; no cancel, no third outcome, re-asked while near, `#fetching` kept, `#left` asking nothing: each fails |

**Counted** (source lines, tests and comments left out; `git diff -U0 2f051f131 b16e8beb5 -- client`, read): **+30 −3**, of
which 5 are the lab key's (its entry, the controller's field, its two hand-offs, the downloader's check). Nothing in the server.
Over the WebSocket the stop is not built: its one stream carries every frame, so a stop there would end the session, as PR's
`endStream({ stop })` would; the trial is QUIC only.

## The trial

* **Arms**, Williams order (`lab/order.mjs`): **REL** (reference), **PR** (`pause: stop`), **PRS** (`pause: stop`,
  `stopOnLeave`), the release's send window on every server. E is not an arm (decided against PR on J1).
* **Cells**: nearby **X** (the press 1 s after frame 0 shown) and **XJ** (the press, then J1 100 ms later, to the last slice).
  The rig of E's trial (`lab/exact-pauses/run.mjs`): LOSS, DEEP18, LTE, CLEAN; BBR on every leg; no relay; the link relay
  (`lab/scripts/link_impair.py`) without its byte count; bytes on the link from quinn's `udp_tx_bytes`, the view's session and
  the exact one's summed. **One change, pre-registered here** (`REFILL_XJ=1`): XJ also waits for the refill's end, now the last
  data packet of either port, so the exact frame PR keeps sending is counted whole and XJ's link bytes are a full visit's.
* **Readings**: the press to *✓ Lossless* (`xMs`); J1 (`jumpMs`); link bytes in XJ, the fill done (`linkBytes`); the exact
  session's bytes (`exactUdpTxBytes`) and whether its stream was stopped (`exactStops`, quinn's `stop_sending_rx`); the first
  picture, the refill end, link bytes in X and the servers' CPU reported, not ruled.
* **The pilot**, before the count, its findings written here first: each arm, XJ, DEEP18 and CLEAN, three visits: every visit
  completes and PRS's exact session shows a stop where the exact frame was still owed at the jump. Not counted.
* **Rounds**: 12 of each cell, form and arm; then, form by form, rounds added in the same order while the press's or J1's
  interval against PR is wider than twice its margin, up to 48 a form; voids counted by arm and form.
* **The rule** (`lab/stop-on-leave/rule.py`): PRS's round-paired median Δ against PR in the same cell and round, its 95 %
  bootstrap interval (10 000 resamples); the margin 10 % of PR's median. **The press** (X) passes if the interval's upper end
  is under the margin. **J1** (XJ) is **below** PR's if the upper end is under 0, **slower** if the lower end is over the
  margin, **no gain** otherwise. **Link bytes** (XJ, fill done) pass if the interval's lower end is at or under 0. A form short
  of 8 paired kept rounds, or whose press or J1 interval stays wider than twice its margin at 48 rounds, is **not decided**.
* **Bytes sent for each byte needed** (reported, derived): link bytes in XJ over the bytes the reader needed, the series'
  view frames (the release's median link bytes on CLEAN X, as E's page takes them); and the stop's bytes for nothing, PRS's
  exact session where its stream was stopped.

## The pilot (2026-12-23, before the count; not counted)

Run at `b16e8beb5` with `lab/one-bundle/log.patch`, servers built `--features lab-levers`, `REFILL_XJ=1`. Rows:
[`pilot-1223.jsonl`](../../../lab/stop-on-leave/rows/pilot-1223.jsonl) (REL, PR, PRS; XJ; DEEP18 and CLEAN; 3 rounds: 18).
**Measured**: every visit completed, none void, every fill done. PRS's exact session showed a stop in each of its 6 visits
(`stop_sending_rx` 2 on DEEP18, 1 on CLEAN) and sent 254 kB of the exact frame on DEEP18 and 0.75-1.21 MB on CLEAN, against
2.16-2.18 MB under REL and PR, whose exact frame finished after the jump. Nothing is restated before the count.

## Fixtures and limits

* `dbts_b1-q8-g8` (50 frames, 2560 × 3328, 10-bit, 23 206 924 B) and its exact series `dbts_b1` (107 407 602 B of frames),
  coded here by `scripts/demo-series.sh`. One series.
* Headless Chromium (Playwright's), software decode, one 4-vCPU cloud container: the browser and the servers on CPUs 0-2, the
  link relay on CPU 3 at FIFO priority. Times are this container's, between arms interleaved on it; a mechanism's numbers,
  **never a reader's wait**, and no phone, radio or lab host.
* **Not a stand-in**: PRS is the product's own client and server, the cancel under a lab key. What it lacks as a product: the
  WebSocket's stop (above). One jump, 100 ms after the press, to the far end; a reader who returns is not trialled.

## Results

**Measured** 2026-12-23 19:57 to 21:13 UTC, after this page (`9894f4fbd`) and its pilot (`9322a92ca`) were pushed; the tree
run was `b16e8beb5` with `lab/one-bundle/log.patch`, the runner `lab/exact-pauses/run.mjs` at `4b85aa7df`. 576 visits: 12
rounds of each cell, form and arm, then rounds added by the rule (CLEAN to 24, LOSS to the cap of 48); **no error, 8 void**
(the link relay's self-timing over its bound), dropped (REL 1, PR 4, PRS 3; LOSS 6, DEEP18 2). Rows:
[`count-1223.jsonl`](../../../lab/stop-on-leave/rows/count-1223.jsonl); the rule [`count-1223-rule.txt`](../../../lab/stop-on-leave/rows/count-1223-rule.txt);
summaries [against REL](../../../lab/stop-on-leave/rows/count-1223-vs-REL.txt), [against PR](../../../lab/stop-on-leave/rows/count-1223-vs-PR.txt).
Each figure: PRS's round-paired median Δ against PR, its 95 % bootstrap interval, n paired rounds; negative is faster.

| form | the press (X) | J1 (XJ) | link bytes (XJ, fill done): REL, PR, PRS for each byte needed; PRS − PR | the rule |
| --- | --- | --- | --- | --- |
| DEEP18 | −3 ms [−15, +76], n 12; margin 135: pass | **−113 ms [−186, −62]**, n 11; PR 811: **below** | 1.48×, 1.06×, **0.87×**; −1.90 MB [−2.09, −1.80]: pass | **decided: J1 below** |
| LTE | +5 [−32, +47], n 12; margin 58: pass | **−87 [−108, −21]**, n 12; PR 498: **below** | 1.53×, 1.53×, **1.32×**; −1.82 MB [−2.18, −1.71]: pass | **decided: J1 below** |
| CLEAN | −1 [−15, +21], n 24; margin 33: pass | −1 [−23, +11], n 24; margin 27: no gain | 1.48×, 1.48×, **1.37×**; −1.16 MB [−1.35, −1.03]: pass | **decided: no gain** |
| LOSS | −8 [−22, +10], n 46; margin 121: pass | −225 [−377, −117], n 45; margin 109; width 260 | 2.58×, 1.37×, **0.91×**; −3.76 MB [−4.37, −3.53]: pass | **not decided**: J1's interval over twice its margin at 48 rounds |

Each arm's median link bytes in XJ are put (derived) against the release's CLEAN X median, 9 670 087 B, as the X bytes
below are; that need holds the whole exact frame, which a reader who leaves never needs, so under 1.0× is possible: against
the fill alone (9 670 087 − 2 113 277 B for the frame = 7 556 810 B) PRS sends 1.11× DEEP18, 1.69× LTE, 1.75× CLEAN, 1.17×
LOSS. On LOSS J1's interval lies wholly below 0 all the same (reported, not ruled). **Against the release** (reported): PRS's J1
DEEP18 −264 ms [−296, −256], LOSS −455 [−494, −352], where PR's is −165 and −134; LTE −70 [−124, +36] and CLEAN −3 [−25, +14],
ties. Its press is PR's: DEEP18 −667, LOSS −1 426, LTE and CLEAN ties. The first picture ties the release's on every form.

**Bytes** (measured; as sent for each byte needed, derived). The stop sent of the exact frame, for nothing: DEEP18 and LOSS
254 kB, 0.12× of the 2 113 277 B frame: on DEEP18 0.12× of the 2.16 MB PR's exact session sends whole, on LOSS 0.08× of its
3.07 MB (retransmits); LTE 410 kB (0.19× of PR's 2.16 MB), CLEAN 1.05 MB (0.49×), in every PRS visit of XJ (a stop in each;
`stop_sending_rx` 2 in 8 visits and 1 in 3 on DEEP18, 2 in 26 and 1 in 21 on LOSS, 1 in each on LTE and CLEAN; why two, not
traced). A reader who comes back
pays the frame again: 1.12× to 1.49× of it against PR's 1.0×, which keeps it. A reader who does not, as here, is sent nothing
more by PRS and the whole frame by PR. In X nothing is cancelled: link bytes for each byte needed (the release's CLEAN X
median, 9 670 087 B, taken as needed, as E's page takes it) DEEP18 REL 1.00×, PR 1.07×, PRS 1.07×; LOSS 1.55×, 1.08×, 1.07×;
LTE 1.05× each; CLEAN 1.00× each, PR's and PRS's sent twice the same (4.18-4.64 MB a press on LOSS and DEEP18, PR's pause).
**The refill end** in XJ (reported): 0.23-1.02 s sooner than PR's on every form, the fill resuming at the jump. **CPU**: the
servers' ties PR's in X and is at or under it in XJ.

### The predictions against the run

* The press ties PR: **held** on every form.
* J1 below PR's on DEEP18 and LOSS: **held** on DEEP18; LOSS not decided (wholly below, not ruled). A smaller gain on LTE:
  −87 ms against DEEP18's −113, **held**. No gain on CLEAN: **held**.
* Bytes for nothing near U:§3's 0.23 DEEP18, 0.25 LOSS, 0.63 LTE, 1.1 MB CLEAN: **held** on DEEP18, LOSS and CLEAN; LTE's
  0.41 MB is under it. Link bytes in XJ not above PR's: **held**, under them on every form.

### The verdict, by the rule (scope: this container, the link relay, `dbts_b1`, the product's client and server under a lab key)

**PRS takes J1 below PR's on DEEP18 (−0.11 s) and LTE (−0.09 s)**, ties it on CLEAN, and is slower on no form; the press and
the link bytes pass on every decided form. LOSS is not decided (J1 wholly below, its interval over twice its margin). By the
outcome table, **PRS is proposed to the owner over PR**, at +30 −3 client lines and none in the server.
**E's verdict moved meanwhile**: corrected in place the same day, E's J1 at its fix beats PR's on DEEP18 and LTE and E goes to
the owner as the design ([`exact-frames-as-further-indexes.md`](exact-frames-as-further-indexes.md) §J1 traced), so this arm,
owed by E's first verdict, is now the choice if two downloaders are kept. PRS and E were never interleaved: this run does not
rank them (their medians, from two runs, are not compared).

### Corrected after review (2026-12-23)

A blind review of this branch found that a reader back on a pressed slice was not asked its exact frame again while the
slice they left was itself being asked (`show()` asks ahead before the cancel settles, and the cancel's `#left` asked nothing).
Fixed: `#left` asks ahead once the cancel settles, and loses its `#askedAhead` reset, which did nothing (one line in, one
out). The run above is unchanged by it (read, `lab/exact-pauses/run.mjs`): every counted visit pressed once and, in XJ, jumped
to the unpressed last slice, so `#left` had no other asked slice to ask, and REL and PR never cancel; nothing is rerun. The
bytes paragraph's LOSS ratio and stop counts and the table's link bytes as sent for each byte needed are corrected in place
above.

## Fixtures and limits (the run)

As §Fixtures and limits above: one container, headless Chromium, software decode, the link relay without its byte count,
`dbts_b1` (the view bundle coded here at 23 208 296 B); one jump, 100 ms after the press, to the far end; times are this
container's between interleaved arms, a mechanism's, never a reader's wait. Each form ran to its own round count, set by the
rule. The press reading in X runs PR's code under PRS (no leave), so its ties are a check on the rig as much as on the arm.
Nothing found here is a waste the product pays that has no row: PR's bytes sent twice a press are PR's pause's, already
measured ([`exact-frame-behind-the-fill.md`](exact-frame-behind-the-fill.md)); the release's frame 14 sent twice on LTE has
its fix queued (E's page, §Fixtures and limits (the run)); the bytes the stop sends for nothing are its price,
quoted above.

## For the owner

This was the follow-up to keeping two downloaders with the pause (P with R), whose one weak spot was this: if the reader presses
*Lossless* and then quickly jumps away, the lossless frame keeps coming down the link and the jump's picture waits for it.
This trial built the obvious cure in the product's own client under a lab switch: when the reader leaves the slice, its
lossless transfer is cancelled, and the background fill starts again at once. It needed about thirty lines in the client and
nothing in the server or on the wire. Measured here, the jump's picture came 0.11 s sooner on the slow, deep-buffered link and
0.09 s sooner on the LTE-like one; on the clean fast link the lossless frame is nearly done by the time of the jump, so it made
no difference; on the lossy link it looked faster still but stayed too noisy to call. Pressing *Lossless* itself is unchanged.
The price is a quarter to one megabyte of a lossless frame thrown away each time the reader leaves early, and paying it again
if they come back. By the rule set before the run, the cancel is worth adding to P with R. Meanwhile the one-downloader design was found to pass
after a fix in its build, so your choice is now between one downloader and P with R with this cancel; this run does not rank
those two against each other. One container, never a phone.
