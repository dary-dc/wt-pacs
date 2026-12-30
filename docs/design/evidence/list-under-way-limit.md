# The list's limit on what is under way

*Question:* which limit on what is **under way** (written and not acknowledged: in the QUIC send buffer, the network's queue
or on the link) gives the reader the wait of a short network queue and keeps the link full, whatever the congestion
controller and the frame's size, with the least code? *Decides:* §4 step 2 of `docs/queue/LIST-DESIGN/page.md` (draft 5,
`claude/work-ledger` `3354fc97e`) and what its limits' build builds. Written 2026-12-30 on `claude/list-under-way-limit`
(from `claude/list-two-gains` `6b5bc3e41`). Labels: **sourced** (quoted), **read** (code), **theory**, **derived**,
**model** (the stand-in of [`list-losses-traced.md`](list-losses-traced.md) §2 with the changes of
[`list-two-gains.md`](list-two-gains.md) §3 and §3 here: an order, never a reader's time).

## 1 · Theory, written before any run of this page

**Words.** R is the link's rate, m its shortest round trip, a the receiver's acknowledgement delay (0 to 25 ms in Chromium,
[`list-two-gains.md`](list-two-gains.md) §5), F a frame's size, C what the controller lets be in flight, U what is under way.

**What a full link needs.** A byte stays under way from its write until its acknowledgement returns: at least m + a. So the
link stays busy only if U, at its lowest, is at least **R × (m + a)**. Everything under way beyond R × m is **only waiting**:
in the QUIC send buffer or the network's queue, ahead of whatever is written next (**theory**).

**What is ahead at a jump.** Frames are written whole and the one being sent finishes (§4 of the spec, decided), so ahead
of the new frame are **(1)** the rest of the frame being sent, up to F, and **(2)** what the limit lets be under way
besides it, less the pipe: U − R × m. Term (1) is the finish rule's, the same under every limit. Term (2) is the limit's
(**derived**).

| link | R, B/ms | m, ms | C | R × m | R × (m + 25 ms) |
| --- | --- | --- | --- | --- | --- |
| r40 | 2 500 | 40 | 290 kB | 100 kB | 163 kB |
| r150 | 2 500 | 150 | 530 kB | 375 kB | 438 kB |
| c725, Cubic-like | 12 875 | 26 | 11 MB (quinn's window, 8 MB, binds first) | 335 kB | 657 kB |
| c725q, short queue | 12 875 | 26 | 0.99 MB | 335 kB | 657 kB |

(The model's links, `model.mjs` `LINKS`, fitted to the rows: [`list-losses-traced.md`](list-losses-traced.md) §2.)

**The candidates**, simplest first, each with L = 64 kB on quinn's unsent bytes as the spec has it:

| candidate | what it lets be under way | what the server keeps | a patch? |
| --- | --- | --- | --- |
| **none**, L alone | C + L + the frame being written | nothing new | L's (built) |
| **four frames** | four frames not acknowledged whole | the frames written and not acknowledged whole: the build's `OpenFrames` already holds them (**read**, `open_frames.rs`) | no |
| **1 MB, counted by frames** | the sizes of the frames not acknowledged whole, under 1 MB before a write | as four frames, with sizes | no |
| **quinn's send window, 2 MB** | 2 MB written and not acknowledged, byte for byte; a write waits inside the frame | nothing: a setting | no |
| **rate × shortest round trip** | 2 × R̂ × m̂ bytes, R̂ = in flight / smoothed round trip (Little's law), m̂ = quinn's `min_rtt` | in flight, which quinn does not expose (**read**) | yes, as L's |

**Sourced.** quinn-proto 0.11.19 `TransportConfig::send_window`: "Maximum number of bytes to transmit to a peer without
acknowledgment". quinn 0.11.11 `Connection::set_send_window`: "See [`proto::TransportConfig::send_window()`]" — it can be set
on a live connection. The count is byte-exact over each stream's acknowledged prefix (**read**, `send_buffer.rs` `ack`:
`unacked_len` falls as the acknowledged range reaches its base). `PathStats`: "rtt: Current best estimate of this
connection's latency", "min_rtt: Minimum RTT seen on this path, ignoring ack delay", "cwnd: Current congestion window of
the connection"; `RttEstimator::min`, "Minimum RTT registered so far for this estimator", never raised again after the
first sample (**read**, `paths.rs` `update`). RFC 9002 §5.2: "If the path's actual RTT increases, however, the min_rtt will
not adapt to it". RFC 9438 §5.8: "A flow is application limited if it is currently sending less than what is allowed by
the congestion window. [...] CUBIC does not increase its congestion window if a flow is application limited." RFC 9002 §7.8:
"When bytes in flight is smaller than the congestion window and sending is not pacing limited, the congestion window is
underutilized. [...] the congestion window SHOULD NOT be increased in either slow start or congestion avoidance."

**Each candidate (theory):**

* **None.** Term (2) is C − R × m: 76 and 62 ms at r40 and r150, 51 ms at c725q, **0.6 s at c725** (quinn's 8 MB). It
  depends on the controller entirely; that is promise 5's failure.
* **Four frames.** Term (2) is up to 3F − R × m, so it follows the frame's size, not the link. Full only if 3F ≥ R × (m + a):
  F ≥ 54, 146 and 219 kB at r40, r150 and c725, so **50 kB frames idle the link** on every link. With 2.1 MB frames
  it never binds where C is smaller (r40, r150, c725q), and at c725 3 × 2.1 MB = 6.3 MB, 0.46 s waiting; 4.8 MB frames
  never bind at all.
* **1 MB counted by frames.** Term (2) about 1 MB − R × m: 52 ms at c725, and nothing new where C + L is under it. But a
  frame larger than 1 MB holds the count over 1 MB alone until its last byte is acknowledged, so the next is written only
  then: **the link idles about m + a after every such frame**: 40 to 65 ms at r40 and 150 to 175 ms at r150 against a 2.1 MB frame's 840 ms.
* **quinn's send window, 2 MB.** Term (2) is 2 MB − R × m, 129 ms at c725, nothing new elsewhere. Full while
  2 MB ≥ R × (m + a): up to 314 Mbit/s at 51 ms. Byte-exact, so no idle per frame. A frame over 2 MB is never wholly in
  quinn: "written" in the spec becomes "begun", and the rest waits in the server's write; the finish rule already treats a
  begun frame as written, so nothing else moves.
* **Rate × shortest round trip.** Capped at 2 × R × m, the round trip settles where in flight / srtt × m × 2 = in flight,
  so srtt = 2m and term (2) is R × m: 26 ms at c725. Full while a ≤ m. It re-measures within a round trip.

**When the rate falls to a fifth** with the controller's window kept (Cubic-like): term (1) and every fixed term (2) take
five times as long (none: 3.1 s; four frames of 2.1 MB: 2.4 s; 1 MB: 0.36 s; 2 MB: 0.75 s; besides the frame, 0.82 s for 2.1 MB), the
rate-following one stays m. Under a short-queue controller its window follows the rate and every candidate keeps its order.
**When the round trip rises** (×3, a longer path): a fixed count of bytes is full only if it covers the new R × (3m + a)
(1.33 MB at c725: 2 MB does, 1 MB does not); the rate-following one with quinn's `min_rtt`, which never rises, wants
srtt = 2m where srtt is now ≥ 3m, so its limit shrinks each round trip to L: **the link nearly idle** until its own,
expiring minimum (more code) catches up.

**With the controller or against it.** A limit under C leaves Cubic application-limited, which by RFC 9438 §5.8 freezes its
window: it does not fight it, it takes the queue's length from it. Under a short-queue controller (C ≈ R × (m + 51 ms)) a
limit over C never binds. The rate-following candidate is BBR's own in-flight bound (2 × bottleneck rate × round-trip
floor) written again in the server: it duplicates a controller.

## 2 · Predictions, written before any run of this page

The model with the arms of §3 (T, today; S, the spec with L alone; S+4f, S+1MB, S+w2MB, S+rate), its cells, the links r40,
r150, c725, c725q, frames of 50 kB, 250 kB, `dbts_b1`'s 2.08–2.20 MB and 4.8 MB, each in three conditions: as is, the rate to
a fifth at the gesture's middle shown step, the one-way delay × 3 there; and 0.5 % loss at c725 and c725q.

1. **S+4f = S** within 5 % on every 2 MB gesture cell (it never binds), c725 included; it **idles the link** on 50 kB
   frames on every link (SMALL and every 50 kB cell with frames to write).
2. **S+1MB** gives c725's 2 MB FLICK and JUMPS within 10 % of S at c725q (401, 337 ms), and **idles the link** after every
   frame over 1 MB on every link; on r150's 2 MB gestures it is slower than S.
3. **S+w2MB** gives c725's 2 MB FLICK, JUMPS and BURST as [`list-two-gains.md`](list-two-gains.md) §4 did (400, 337, 217 ms),
   moves no cell at r40, r150 or c725q by more than 5 %, and idles the link in no cell and condition.
4. **S+rate** gives c725's 2 MB stops within 10 % of S+w2MB's or under them, and **idles the link for over a second** after
   the round trip rises at c725.
5. **The rate to a fifth at c725:** the stop of a gesture whose wanted frame comes after the drop ranks S+rate ≤ S+w2MB ≤
   S+1MB < S ≈ S+4f.
6. **Loss at c725** (Cubic-like, the window cut): every arm's stop nearer its c725q figure, the order of prediction 5 kept.
7. **Never behind today** (T) by more than 5 % or a frame's time on a 2 MB gesture: S+w2MB and S+rate in every condition;
   S+1MB not at r150.
