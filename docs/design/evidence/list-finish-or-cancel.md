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
| cancel | freed at once | the frame from the start: warm 48.4–60.9 µs a frame; cold, 2.15 MB at the workstation's ~840 MB/s is ≈ 2.6 ms (**derived**), 1.5–4.2 ms the cold gaps on mmap (`disk-access.md`) | what was sent of it, *F*/2 on average where the server holds the queue | stock quinn: `SendStream::reset`, "Restore the portion of the send window consumed by the data that we aren't about to send"; the server clears the bit; **the page has no path for a reset stream**: its read throws and `session.ts` `pumpFramedStream` drops it without a word, the frame's waiter neither delivered nor failed until its timeout; the page must learn the frame is to be wanted again |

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
