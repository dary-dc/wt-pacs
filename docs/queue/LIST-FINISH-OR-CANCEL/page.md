<!-- The evidence file docs/design/evidence/list-finish-or-cancel.md on claude/list-finish-or-cancel at a3f56f996, copied here as the row's page; its relative links resolve on that branch. -->

# A frame written and no longer wanted: finish, pause or cancel

*Question:* is there a link, a frame size and a gesture where pausing or cancelling a frame the reader has left saves the
reader enough to be worth its code? *Decides:* finish stays the rule (`docs/queue/LIST-DESIGN/page.md` draft 2 §4,
decided by the owner 12-30 to be tested); or pause, or cancel, replaces it, named with the case that pays and how common it
is. Written 2026-12-30 on `claude/list-finish-or-cancel` (from `claude/list-losses-traced` `bf0ae817b`). Labels: **read**
(code, rows), **sourced** (quoted), **theory**, **derived**, **model** (the stand-in of
[`list-losses-traced.md`](list-losses-traced.md) §2: an order, never a reader's time).

The three, for a frame written and not all sent when a list arrives that does not open with it:

| | what happens to its unsent bytes | if the reader comes back to it |
| --- | --- | --- |
| **finish** (the spec) | sent, in turn | it is there, or on its way |
| **pause** | ranked under every later write until the list names it again, then sent at its new place | nothing lost |
| **cancel** | dropped (`RESET_STREAM`); its bit cleared | written again from the start: a disk read, a copy, and what was sent of it sent again |

## 1 · Theory: the wait after a jump, and what each costs

Let *F* be a frame's bytes, *R* the link's rate, *U* the unsent bytes of the frame in progress when the jump's list reaches
the server, *Q* what the network already holds (the controller's), *d* the one-way delay. **Theory:**

* finish: W = 2*d* + (*U* + *b* + *Q* + *F*) / *R*, *b* ≤ L the other frames' unsent bytes;
* pause and cancel: W = 2*d* + (*Q* + *F*) / *R*: what is already sent cannot be taken back.

The saving is (*U* + *b*) / *R*. *U* is up to *F*, *F*/2 on average for a jump at a uniform moment, **where the server
holds the queue** (the congestion window near the path's bytes in flight: a shallow network buffer, or `bbr-bound`). Where
the window is far over it (Cubic on a deep buffer) what is written is in flight at once and *U* → 0: neither pause nor
cancel can reach bytes that have left. The saving, ms, mean / most (**derived**, *F*/2*R* and *F*/*R*):

| frame | 5 Mbit/s | 20 | 100 | 300 |
| --- | --- | --- | --- | --- |
| 50 kB (the rows' small frames) | 40 / 80 | 10 / 20 | 2 / 4 | 1 / 1 |
| 164 kB (`ct_lidc`, exact) | 131 / 262 | 33 / 66 | 7 / 13 | 2 / 4 |
| ≈ 0.5 MB (a DBT slice lossy, *derived*; `dbt12_ea1141` exact, 499 kB) | 400 / 800 | 100 / 200 | 20 / 40 | 7 / 13 |
| 2.15 MB (`dbts_b1`, exact) | 1 720 / 3 440 | 430 / 860 | 86 / 172 | 29 / 57 |
| 4.81 MB (`ffdm_d`, exact) | 3 846 / 7 693 | 962 / 1 923 | 192 / 385 | 64 / 128 |

Exact sizes are the sets as ingest coded them (`docs/adr/disk-access.md`, the 2026-09 read-path run) and `dbts_b1`'s
(`docs/transport/evidence/stacks.md`). No lossy series is served in the repository: the lossy row is a DBT slice's ≈ 9.3 MB
raw (`docs/av1/series.md`) at the 15–25:1 that Canada's CAR advises for mammography
(`docs/client/evidence/rules-for-showing-lossy-pictures.md`), 0.37–0.62 MB, **derived**.

**The threshold.** "0.1 second is about the limit for having the user feel that the system is reacting instantaneously"
(J. Nielsen, *Usability Engineering*, 1993; nngroup.com, "Response Times: The 3 Important Limits", **sourced**). A mean
saving over 100 ms: exact DBT (2.15 MB) at 20 Mbit/s and under; FFDM at 100 and under; a 0.5 MB frame at 20 just, at 5;
CT only at 5; small frames never. At 300 Mbit/s nothing reaches it.

**What each costs** (**read**, quinn-proto 0.11.19 as carried, `patched/quinn-proto`, and the server at `bf0ae817b`):

| | server memory | disk read again | bytes sent for nothing if the reader comes back | code |
| --- | --- | --- | --- | --- |
| finish | the frame until acknowledged, as today | none | none | none new |
| pause | each paused frame's unsent bytes stay in quinn and its pooled buffer (`media/frame_pool.rs`), up to *F* each, against the 10 MB send window: four paused 2.15 MB frames hold most of it, and a write past it waits | none | none; a frame the reader never returns to is still sent, later | `set_priority` on a queued stream, which stock 0.11.19 only stores (`stream.priority = priority;`) — moved by the carried `quinn-proto-0.11.19-requeue-on-priority.patch`; the limit must leave paused bytes out, and quinn gives only the connection's total (`unsent_stream_bytes`, the carried patch), so a per-stream count is a new patch; a resume step in the walk; and it undoes "no rank changed afterwards" (spec §4) |
| cancel | freed at once | the frame from the start: warm 48.4–60.9 µs a frame; cold, 2.15 MB at the workstation's ~840 MB/s is ≈ 2.6 ms (**derived**), 1.5–4.2 ms the cold gaps on mmap (`disk-access.md`) | what was sent of it, *F*/2 on average where the server holds the queue | either the page's stop (`STOP_SENDING`), which the wire already has and the server already obeys (`link.rs` `write_frame`, "The server drops the rest of that frame", `docs/WIRE.md`), at half a round trip more sent; or the server's `SendStream::reset` in stock quinn, "Restore the portion of the send window consumed by the data that we aren't about to send"; the server clears the bit; **the page has no path for a reset stream**: its read throws and `session.ts` `pumpFramedStream` drops it without a word, the frame's waiter neither delivered nor failed until its timeout; the page must learn the frame is to be wanted again |

## 2 · L: the least that keeps the link full

**Theory.** After the buffer falls under L the next frame must be in it before the link drains it: L ≥ *R*ₛ × *t*, *t* the
loop's wake plus the read (unless read ahead, spec §4) plus the write call, *R*ₛ the pacer's rate, at most 5/4 of the window
a round trip (quinn's pacer), so 1.25 *R* at full window. And one send can take a whole batch: 24 segments of 1 452 B a
`sendmsg` (the carried `quinn-0.11.11-mtu-gso.patch`), 35 kB, so L under that empties the buffer in one call.

| rate | *t* = 1 ms (warm, or read ahead; the build's loop re-reads its bound every 1 ms) | *t* = 5.2 ms (cold 4.2 ms + 1) | the batch |
| --- | --- | --- | --- |
| 5 Mbit/s | 0.8 kB | 4 kB | 35 kB |
| 20 | 3 kB | 16 kB | 35 kB |
| 100 | 16 kB | 81 kB | 35 kB |
| 300 | 47 kB | 244 kB | 35 kB |

(**derived**, 1.25 *R* × *t*; the wake is **not measured**.) So 64 kB holds to 100 Mbit/s warm and cold-but-for-the-tail;
at 300 Mbit/s it needs the next frame read ahead (47 kB) or ~250 kB cold.

**The congestion window's growth.** quinn grows the window only while the connection is not application-limited, and it
calls it so whenever a transmit found nothing to send: `self.app_limited = buf.is_empty() && !congestion_blocked;`, and
Cubic's `on_ack` begins `if app_limited ... { return; }` (**read**). An L that keeps the buffer from emptying keeps the
window growing as today's deep buffer does; bytes in flight are not in the buffer, so a larger window asks nothing more of L.

**Who counts.** quinn's own `send_window` counts bytes "retained from application writes" until acknowledged: in flight
plus unsent. To make it L it must be set to in-flight + L before every write (the lab's `--send-window-follows-cwnd` sets
cwnd + two frames), and a write past it waits inside quinn with the frame half written: "written whole" (spec §1) fails and
the loop blocks in the write, which is how the build's TURN-CLOCK landed 19 first (`list-losses-traced.md` §1). The server
reading `unsent_stream_bytes` (the carried patch, read today by `link.rs` `begin_after`) is one comparison with a constant:
**the simpler; named.**

## 3 · The model's arms, and predictions written before they run

`lab/want-message/model/`, as `list-losses-traced.md` §2, with one rule added: `stale`, "finish" (the spec, unchanged: T
and S give every one of the 42 cells' stops and landings of `arms.jsonl` identically), "pause" or "cancel", acting on a
list as it arrives. Arms: **S** (the spec), **S+pause**, **S+cancel**, **S+deep** (the spec with L at quinn's 10 MB send
window, so the fitted window binds: today's depth), **S+deep+cancel**, and **T** (today). All seven gestures on the three
links, at the rows' frames (2.08–2.20 MB) and at constant 0.5 MB and 164 kB (`FRAME=`).

*Seen before these were written:* one smoke run, r40 JUMPS and FLICK at the rows' frames, to check that the arms work:
JUMPS S 1 397, pause and cancel 958 ms; FLICK S 1 482, pause and cancel 1 457 (with the list acted on only when the limit
let a write happen, pause and cancel gave 1 381; that was a fault of the new rule, fixed before these were written).

**Predictions (theory, from §1):**

1. **r40 and r150, 2 MB frames:** pause and cancel each take ≥ 300 ms off S's JUMPS mean; FLICK, RUN, TURN-CLOCK and
   BURST no slower than S by more than 20 ms, some faster by up to one frame (0.86 s). Pause and cancel give the same stops
   (with no loss the reset frame's sent bytes are not needed before it is wanted again).
2. **c725:** every stop of pause and cancel within 20 ms of S's: at most 13 kB is unsent at a write there.
3. **Bytes:** S and S+pause 1.000 sent for each byte needed on every 2 MB cell; S+cancel over 1.000 where a cancelled
   frame is wanted again (JUMPS, FLICK, TURN-CLOCK, BURST at r40 and r150), under 1.15.
4. **Depth:** S+deep slower than S on JUMPS at r40 and r150 by over 1 s; the shallow buffer's share of the gain, (S+deep −
   S) / (S+deep − the faster of pause and cancel), ≥ 0.7 there. At c725 S+deep = S: no gain to share.
5. **Size:** at 0.5 MB pause and cancel take under 200 ms off S's JUMPS mean at r40 and r150; at 164 kB under 70 ms.
6. **Memory:** S+pause's most held (written, not acknowledged) ≥ S's; S+cancel's ≤ S's.

*Refuted by:* any of these numbers outside its bound. **The rule, fixed here:** pause or cancel replaces finish only if,
in the model or theory, it saves ≥ 100 ms on the mean stop of a gesture on a link and frame size the repository serves, and
costs no other cell over 20 ms; between the two, the one with fewer bytes for each byte needed and less code. If the model
leaves pause against cancel open, step 4 of the brief: a trial on the server, written, not run.

## 4 · Results (model, 2026-12-30)

Run at `3df52648f`, the predictions' commit: `node lab/want-message/model/run.mjs ARMS=T,S,S+pause,S+cancel,S+deep,S+deep+cancel
[FRAME=500000|164000]`, read by `finish.py` into [`finish-rows.txt`](../../../lab/want-message/model/finish-rows.txt),
[`finish-500k.txt`](../../../lab/want-message/model/finish-500k.txt), [`finish-164k.txt`](../../../lab/want-message/model/finish-164k.txt)
(raw: the `.jsonl` beside them). One visit a cell and arm; the model has no randomness. **Model** throughout.

The stop, ms (JUMPS and BURST their means; a held frame 0), at the rows' 2.08–2.20 MB frames:

| link, cell | T | S (finish) | pause | cancel | S+deep | S+deep+cancel |
| --- | --- | --- | --- | --- | --- | --- |
| r40 JUMPS | 3 145 | 1 397 | **958** | **958** | 2 561 | 1 038 |
| r150 JUMPS | 3 182 | 1 434 | **1 059** | **1 059** | 2 598 | 1 139 |
| r40 FLICK | 4 097 | 1 482 | 1 814 | **990** | 4 976 | 1 276 |
| r150 FLICK | 4 207 | 1 592 | **1 146** | **1 086** | 5 086 | 1 146 |
| r40 RUN | 3 813 | 1 189 | 1 529 | **990** | 3 813 | 1 126 |
| r150 RUN | 3 923 | 1 299 | 1 735 | **1 086** | 3 923 | 1 271 |
| r40 BURST | 2 153 | 842 | 897 | **572** | 1 861 | 629 |
| r150 BURST | 2 171 | 860 | 932 | **638** | 1 880 | 712 |
| r40 TURN-CLOCK | 0 | 0 | 0 | 0 | 0 | 0 |
| r150 TURN-CLOCK | 0 | 0 | 0 | **1 081** | 0 | 1 502 |
| c725 JUMPS | 563 | 676 | 676 | 675 | 676 | 675 |
| c725 FLICK | 739 | 909 | 909 | 907 | 909 | 907 |
| c725 BURST | 274 | 274 | 274 | **414** | 274 | 414 |

NORMAL and, at c725, RUN and TURN-CLOCK are held frames in every arm; SMALL (50 kB frames) moves under 30 ms in any arm
but S+deep. Bytes sent for each byte needed: S and pause 1.000 on every r40 and r150 cell; cancel 1.03–1.16 on JUMPS, FLICK,
RUN, BURST, **1.47 and 1.64** on TURN-CLOCK r40 and r150, 1.10–1.32 at c725 (S's own 1.18 on c725 TURN-CLOCK is the frames
let go and named in `again`, as in `list-losses-traced.md` §4). Most held, written and unacknowledged: S 2.5–2.8 MB at r40
and r150, cancel the same, **pause 5.6–6.0, the whole fitted send window**; 8 MB (the window) in every arm at c725.

At 0.5 MB, JUMPS: S 413 and 450, pause and cancel 291 and 392 (−122, −58 ms); FLICK r40 536 → 315 (−221), r150 446 → 411;
BURST −32 and −69; c725 every arm alike. At 164 kB the most saved is 80 ms (FLICK r40, 261 → 181), JUMPS −31 and −54, and
cancel costs BURST +56 and +116 ms (1.33 and 1.45 bytes a byte).

**The predictions.** 1: JUMPS −439 and −375 ms, **held**; "no slower than S by more than 20 ms" and "pause and cancel the
same" **refuted**: pause is slower on RUN (+340, +436), FLICK r40 (+332) and BURST (+55, +72); cancel on TURN-CLOCK r150
(+1 081). 2 (c725 within 20 ms): **refuted** for cancel on BURST (+140); held elsewhere. 3: S and pause 1.000, **held**;
cancel under 1.15, **refuted** (1.64). 4: S+deep +1 164 ms on JUMPS at both, **held**; the share 0.73 (r40) and 0.76 (r150),
**held**; c725 S+deep = S, **held**. 5: **held** (−122 and −58 at 0.5 MB; −31 and −54 at 164 kB). 6: **held**.

**Why each loses (model, read from its writes).** Pause: the paused frames stay written and unacknowledged, so they fill
quinn's send window (6.0 MB held of 6.0) and the next write waits in it; with the window at 20 MB, pause's RUN is 990 and
1 086, FLICK 990 and 1 086, BURST 693 and 727 (all under S), holding 12–20 MB. Cancel: at TURN-CLOCK r150 the reader turns
back onto a frame cancelled as it was passed, now sent again whole (17 cancels, 1.64 bytes a byte); at c725 the cancelled
frames' bytes had already left into the 725 ms queue, so the cancel saves nothing and the frame is sent again.

**The loser re-checked once for its implementation** (not pre-registered, labelled): *pause what the new list names,
cancel what it does not* ([`recheck-rows.jsonl`](../../../lab/want-message/model/recheck-rows.jsonl)): JUMPS as pause,
TURN-CLOCK 0 and c725 BURST 274 (cancel's two losses gone), but RUN still 1 529 and 1 734: the listed frames paused still
fill the window. Pause loses to the send window, not to its code.

A measured neighbour on the product, other fixtures: stopping the fill's streams at the exact frame's press (`STOP_SENDING`)
sent 4.2–4.6 MB twice on two links and was faster in one cell (`docs/client/evidence/exact-frame-behind-the-fill.md`).

## 5 · Verdict, with its scope

**Finish stays the rule** (by §3's rule, fixed before the run). The case that pays exists: exact frames of about 2 MB and up
on links of 20 Mbit/s and under, where the server holds the queue, on a jump, a flick, a run or a burst: 0.2–0.5 s a stop
(model), 0.43 s on average (theory, 2.15 MB at 20 Mbit/s), 0.96 s for a 4.8 MB mammogram. But neither way takes it without
a loss elsewhere over the rule's 20 ms: cancel costs 1.1 s when the reader turns back onto a frame it cancelled, and up to
1.64 bytes sent for each byte needed; pause costs 0.3–0.4 s on a run and a flick at the send window the server can hold, and
pays only with ×5–8 the memory a session holds (12–20 MB). At 0.5 MB the most either saves is 0.22 s (a flick at 20 Mbit/s),
at 164 kB 80 ms, at 100 Mbit/s and over nothing past 0.2 s even in theory (4.8 MB) and nothing at all where the network
holds the queue (c725: everything written is already in flight).

**The shallow buffer alone takes about three quarters of the gain**: of the jump's wait that the deep buffer adds over pause
or cancel, L = 64 kB removes 0.73 (r40) and 0.76 (r150), 1.16 s of 1.60 and 1.54. The last quarter, 0.38–0.44 s, is the frame
in progress, the price of finishing at 20 Mbit/s with 2 MB frames.

How common that case is: **not known**. The repository has no census of readers' links or of which series are served
exact; the rows' links are three simulated ones. Theory and model leave no choice open between pause and cancel (both
fail the rule), so no trial is written (the brief's step 4).

## 6 · Scope

The model of `list-losses-traced.md` §2, unchanged for T and S (42 of 42 cells identical), with its limits: one visit a cell,
no loss, no disk or decode time, the window and round trip fixed from the rows, the send window fitted (6 MB r40 and r150,
8 MB c725); `dbts_b1`'s 50 frames padded to 2.08–2.20 MB, and the same path at constant 0.5 MB and 164 kB (frame sizes, not
those series' gestures), 600 frames of 50 000 B for SMALL; three simulated links (20 Mbit/s with 40 and 150 ms, 103 Mbit/s
with a 725 ms buffer), `cubic-restart`'s window and not the deployed `bbr-bound`; 5 and 300 Mbit/s in theory only. The
lossy size is derived, no lossy series being served. No time from the model is a reader's. A cancel on a link with loss,
where a cancelled frame's retransmissions also stop, is not modelled.

## For the owner, in plain words

You decided that an image already being sent finishes even if the reader has moved on, and asked whether stopping or
pausing it would ever be worth the code. In a simulation of the written design, it would only matter for large lossless
images (about 2 MB and up, the tomosynthesis and mammography slices) on slow links (20 Mbit/s and under): there, jumping,
flicking or scrolling fast would wait about a quarter to half a second less. Everywhere else the gain is under a fifth of a
second, and on a fast link nothing. But each way of getting that gain loses somewhere else: cancelling throws away the half
sent image, so turning back onto it waited over a second more and sent up to 64 % more data; pausing keeps the half sent
images in the server's memory, and at today's memory limit that blocks new images, so a fast scroll got slower; it only wins
if each reader's connection may hold five to eight times the memory. The small buffer of the design already removes about
three quarters of what a deep buffer would make a jump wait. So finishing stays. Whether slow links and large lossless images
are common enough among your readers to revisit this is the one thing we cannot tell from here.

## Proposed lines for `LIST-DESIGN/page.md` (not edited there)

* **§8 item 1**, in place of its text: "Finish, pause or cancel: **finish** (decided 12-30, tested in
  `list-finish-or-cancel.md`). Either other way saves 0.2–0.5 s a stop only for exact frames of ~2 MB and up at 20 Mbit/s
  and under (model), and loses elsewhere: cancel 1.1 s when the reader turns back onto a cancelled frame, up to 1.64 bytes a
  byte; pause 0.3–0.4 s on a run at the send window a session can hold."
* **§8 item 2**, add: "L: 1.25 × the rate × (the wake and the read), and not under one `sendmsg` batch (35 kB): 64 kB to
  100 Mbit/s; at 300 Mbit/s the next frame read ahead (47 kB) or ~250 kB cold. The server counts it (`unsent_stream_bytes`),
  not quinn's send window. The shallow buffer takes 0.73–0.76 of a jump's gain over a deep one (model, 2 MB, 20 Mbit/s)."
