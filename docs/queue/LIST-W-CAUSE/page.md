# What is ahead of a wanted frame, and what bounds it

*LIST-W-CAUSE, 2027-01-02, theory and the trial's rows; no new run.* Sources: ORDERED-LIST-ONLY-TRIAL's corrected page
(`docs/queue/ORDERED-LIST-ONLY-TRIAL/page.md`) and its counted rows, `lab/want-message/rows/lists-only-against-today.jsonl`
on `claude/ordered-list-only-trial` at `382e57a91e` (1 800 visits, rounds 0–9); the code on that branch; quinn-proto
0.11.19 from crates.io (the version `Cargo.lock` resolves), read. Scripts and their output beside this page:
[`ahead.py`](ahead.py) → [`ahead.txt`](ahead.txt), [`cwnd.py`](cwnd.py) → [`cwnd.txt`](cwnd.txt),
[`predict.py`](predict.py) → [`predict.txt`](predict.txt), each run as `python3 -I <script> <rows>`. F is a frame, 2.15 MB;
R the link's rate; m its round trip; C the controller's window; W quinn's send window. Labels: **measured** (the rows),
**read** (code or a page), **derived** (arithmetic on those), **theory**.

## 1 · The two claims, and which is incomplete

The trial (measured): at c55 W = 6 MiB puts one or two more frames before the wanted one than 2 MiB (+0.17 s on FLICK and
JUMPS's second step). LIST-IN-THEORY §4 (theory): "under a controller that keeps a short queue the server writes only
while unsent < L, so under way is at most C + L + a piece: a W over R (m + a) is never reached". The trial is right. The
theory is incomplete in two ways:

1. **Its C is not the controller's.** It takes C ≈ R (m + a), a short queue. quinn's BBR here keeps C at about 3.6 to
   4 × R·m (measured, `cwnd.txt`: median end-of-visit `path.cwnd` 1.22–1.30 MB at c725, where R·m is 0.335 MB, 2.54–2.63
   MB at c55, where it is 0.708 MB, 1.1–1.2 MB at f230, where it is 0.29 MB). The wrapper `bbr-bound` passes quinn's
   window through unchanged when no round loses over 2 % (read, `loss_bound.rs` `window()` and `cap()`), and no packet
   was lost at c725, c55 or f140 (measured, 600 L visits). quinn's ProbeBw target is "`gain × bdp`" plus
   "`self.ack_aggregation.max_ack_height.get()`" (read, `congestion/bbr/mod.rs` `get_target_cwnd`, `calculate_cwnd`).
   BBR-BANDWIDTH-SAMPLE-FIX found (model) that this BBR reads the rate at R/2 or less, one sample per packet where an
   ACK covers two or more, and its ack-height term then grows the window (c725's 63 MB in its model). These rows log no
   rate estimate, so that cause is **consistent with** the window measured here, not traced in it.
2. **Its "L + a piece" is L + a frame.** The loop checks room (unsent under L = 64 KiB) only before it starts a frame,
   then `write_all_chunks` hands quinn the whole frame and waits until quinn has taken it all. The loop does not read a
   new list until then (read, `server.rs` `steps`, `link.rs` `room`, `send`, `write_frame`). quinn takes bytes while
   `send_window − buffered_data` allows, where `buffered_data` is "outgoing data retained in send buffers, including
   acknowledged data" until a chunk is acknowledged whole (read, `streams/state.rs` `write_limit`). So at a stop, what
   is ahead of the wanted frame is **the bytes in the network, at most min(C, W), plus the frame the loop is writing,
   whether or not quinn has taken it yet**. In frames, at most ⌈min(C, W) ÷ F⌉ + 1.

Measured check of that bound (`ahead.txt`): at f140, where W binds, L6 had 4 frames (8.7 MB) ahead at 26 of 27 stops,
more than W. ⌈6.29 ÷ 2.15⌉ + 1 = 4. L2 had 2 frames: ⌈2.10 ÷ 2.15⌉ + 1 = 2. At c55, L2 had 2 frames at all 19 stops. L6 had
2, 3 or 4. It had 4 only when the end-of-visit round trip was 497 ms, that is, 6.4 MB in flight (497 ms × 103 Mbit/s).
That is W.

## 2 · At the stop: in flight, in the network queue, in the send buffer

With the link full, the bytes in flight are about rtt × R, and the network queue is that less R·m. End-of-visit values
(measured; the rows log no queue depth at the stop, and the relay's log enters them only as idle intervals). The frames
landed at the stop are measured.

| link, arm | frames ahead (visits) | end rtt, median (range) | in flight → queue (derived) | what bound it |
| --- | --- | --- | --- | --- |
| c55 L2 | 2 (19) | 165 ms (120–166) | 2.12 MB → 1.4 MB, 110 ms | W: rtt pinned at W ÷ R + m ≈ 163 ms |
| c55 L6 | 2 (9), 3 (9), 4 (2) | 169, 288, 497 ms | 2.2, 3.7, 6.4 MB → up to 5.7 MB, 440 ms | C, then W in the tail |
| c725 L2 | 1 (2), 2 (18) | 102 ms (61–166) | 1.3 MB → 1.0 MB, 76 ms | C (under W but in the tail) |
| c725 L6 | 1 (3), 2 (15), 3 (2) | 100 ms (60–238) | 1.3 MB; 3.1 MB in the visit with 3 ahead | C |
| f140 L2 | 2 (all) | 141 ms | 2.1 MB, no queue: the link is idle part of each round trip | W |
| f140 L6 | 4 (all but one) | 212 ms | 6.1 MB → 2.1 MB, 72 ms (W less R·m, 6.29 − 4.03 MB: 79 ms) | W |

**The QUIC send buffer** (read, derived): at most one frame, the one being written. Its unsent bytes stay under L only
between frames. During a frame they are whatever quinn has taken and not yet sent: up to F when W has room (L6 at c55),
and less than W − in flight when it has none (L2). Every earlier frame was wholly sent before the loop started the
next, so the rest of what is ahead is in the network. The send buffer is not where W's cost sits. The network queue is.

**Why c55 and not c725** (derived): C scales with the round trip (BDP × gain, plus the ack term). c725's median C,
about 1.25 MB, is under 2 MiB. Neither W binds there, and both arms have the same frames ahead. The two L6 visits with 3
ahead had 2.1–3.1 MB in flight, the same mechanism in the tail (the trial's +1 ms [−74, +108]). c55's round trip is 2.1
times longer, so its C, median 2.5–2.8 MB, is over 2 MiB. W = 2 MiB cuts the network queue to 1.4 MB, where 6 MiB lets C
fill it to 2–5.7 MB. Each extra frame costs F ÷ R = 0.167 s, and 173 ms was measured between landings.

**f140's +24 and +27 ms** (JUMPS's second and third steps, derived from `ahead.txt`): a stop waits x + n × i, where n is
the frames ahead, i the interval between landings and x the time to the first landing. L6 has 4 ahead at the link's rate
(i = 77–78 ms measured; F ÷ R = 75). L2 has 2 ahead at W's rate (i = 144–146 ms measured; F × 141 ms ÷ 2 MiB = 145 ms).
That gives 4 × 77.5 − 2 × 145 = +20 ms, and x (55 against 48 ms, medians) gives the rest: +27. The page's "two frames
more would be 0.15 s" left out that W = 2 MiB delivers each of its own frames at half the rate.

## 3 · PR 1108's ack-rate fix

*Theory, from PR 1108's model (BBR-BANDWIDTH-SAMPLE-FIX, -FIX-2, reviewed "holds"; the model's receivers, not this rig's
relay):* the estimate becomes the link's rate, and the ProbeBw window becomes 2 × BDP plus an ack height of about
12 kB. C would then be 1.43 MB at c55, 0.68 MB at c725, 0.59 MB at f230, 0.21 MB at r40, 0.76 MB at r150, and 8.05 MB
at f140. Every one but f140 is under 2 MiB. So:

* **At c55 it removes the W effect**: min(C, W) = C for every W of 2 MiB or more, 1.66 frames ahead on average in every
  arm, against 2.62 now at 6 MiB and 1.95 at 2 MiB: about −0.16 s for 6 MiB and −0.05 s for 2 MiB (`predict.txt`). The
  network queue falls to about one round trip (55 ms).
* **At c725 and f230** it takes about 0.3 frame off every arm alike (−0.05 s and −0.02 s) and changes no difference
  between arms.
* **At f140 it changes nothing**: 2 × BDP is over 6 MiB, so W binds in every fixed arm. BBR there stays in Startup held
  by W (FIX's model: 119–206 MB), which a window W caps anyway. That is the held-Startup patch's question, not W's.

It is a change to the controller. The design must not depend on it (the brief), so §4 gives each way's worst case with
the controller failing as well.

## 4 · Ways to bound what is ahead of a wanted frame (theory)

What is ahead is at most min(C, W, R·m + B) + F, where B is the network's buffer. **The worst case, any controller** (C
large, as under Cubic or this BBR) is (min(W, R·m + B) + F) ÷ R. The typical case, this BBR, is `predict.txt`'s mean n
× i (the check: it gives L6 − L2 +112 ms at c55, where the trial's frames ahead give +112 to +121 ms as a mean and +172/+174
as a median by round; +4 ms at f140 against +24/+27, where x is left out).

| way | W on r40 · r150 · c725 · c55 · f230 · f140 (MB) | worst case ahead, c725 and c55 · f230 · f140 | published BBR, against 6 MiB, c55 · f140 | its code | what it assumes of the controller |
| --- | --- | --- | --- | --- | --- |
| fixed 2 MiB | 2.10 everywhere | 0.33 s · 0.15 s · 0.15 s, and W caps f140 at 115 Mbit/s | −0.11 s · −0.00 s (the trial: −0.17 and −0.02 s; BURST's later bursts +0.19 to +0.34 s) | a constant | nothing |
| fixed 4 MiB | 4.19 | 0.49 s · 0.22 s · 0.22 s | −0.03 s · **−0.07 s** | a constant, the branch's old value | nothing |
| fixed 6 MiB | 6.29 | 0.66 s · 0.28 s · 0.29 s | 0 · 0 | a constant, the branch's value since LIST-ONLY-W-DEFAULT | nothing |
| from the handshake, W = 400 Mbit/s × (h + 25 ms) + 128 KiB, once | 3.38 · 8.88 · 2.68 · 4.13 · 1.88 · 8.38 | 0.38 / 0.49 s · 0.14 s · 0.37 s | −0.04 s · +0.07 s | one `set_send_window` after the handshake | nothing, but h read once (a queued handshake sets a larger W) |
| the loop re-reads the list between pieces and resets a frame the list dropped | any of the above | its W's row less the frame being written, F ÷ R: −0.17 s at 103 Mbit/s, −0.86 s at 20, −0.075 s at 230, at **every** stop where a frame was being written | about −0.17 s · −0.075 s on top of its W | the loop and `send`, a `reset` per dropped frame, the page to take a reset stream as a declined frame | nothing |

r40 and r150 are missing from the worst-case column because their 170-packet buffer, not W, bounds the queue (R·m + B
≈ 0.35 and 0.63 MB, under every W). Every way is the same there, and `predict.txt` predicts 0 for every arm on r40, r150
and f230 under either controller.

**What each gives, in words.**
* **2 MiB** bounds the queue best and starves every link whose R·m is over about 2 MiB − F's share: f140 at 115 Mbit/s,
  and any link whose R × (m + 25 ms) + 128 KiB is over 2 MiB.
* **4 MiB** fills f140 only just: 4.19 MB ÷ 0.141 s = 238 Mbit/s with the trial's measured 141 ms between a write and
  its window's return, and 197 Mbit/s by LIST-IN-THEORY §4's (W − 128 KiB) ÷ (m + 25 ms), where the prediction becomes −0.04 s. It is
  LINKS-BY-WHERE-THE-SERVER-IS's 71–88 % fill in six cells.
* **6 MiB** fills ≥ 89 % there and costs one frame more than 4 MiB at f140 (−0.07 s for 4 MiB). When the controller
  lets C past 2 MiB (c55 today), it costs up to two frames more than 2 MiB.
* **The handshake rule** sizes W to the round trip, so it is small near (c725 2.68 MB) and large far (f140 8.38 MB, one
  frame more than 6 MiB, +0.07 s). At c55 it is 4.13 MB, which is 4 MiB's result.
* **Re-reading the list between pieces** is the one way that takes a whole frame off the wait on every link under any
  controller. It is larger than any W effect here. It is a change to the design, not a W: LIST-DESIGN accepts "the frame
  being finished at a jump". It is the owner's to open, not LIST-W-ARMS's to run.

**The cause suggests no simpler W.** What W can bound is the network part. A W just large enough to fill the targeted
links (LINKS-BY-WHERE-THE-SERVER-IS's question) is the least queue a fixed W allows. Past that, the queue ahead is the
controller's. PR 1108 brings C under every W tested, on every link but f140.

## 5 · Predictions for LIST-W-ARMS (derived from §2 and `predict.txt`; sign and size)

Arms 2, 4 and 6 MiB and the handshake rule, today's controller, then PR 1108 as a second factor at c55 and c725 (where
§3 says it matters) and f140 (where it says it does not). The cells are FLICK, JUMPS, BURST, OPEN-SCROLL and RETURN.
Differences are against 6 MiB.

1. **r40, r150, f230:** every arm the same within the spread on every cell, under either controller. *Refuted by* a
   difference over the spread that is not traced to the host (f230 saturates it: trial §4).
2. **c725:** every arm the same within the spread. A visit with 3 ahead (C over 2 MiB) appears in 6 MiB and 4 MiB at
   most one in five, and never in 2 MiB. *Refuted by* a difference over the spread.
3. **c55, published BBR:** on FLICK, JUMPS's second and third steps and BURST's later bursts, 2 MiB −0.11 s on average
   (−0.17 s as a median by round), 4 MiB and the handshake rule −0.03 s (within the spread); 2 MiB never more than 2
   frames ahead, 6 MiB up to 4. *Refuted by* 2 MiB not faster, or by 4 MiB more than one frame (0.17 s) faster.
4. **c55 with PR 1108:** every arm the same within the spread, each faster than its own today: 6 MiB −0.16 s, 4 MiB
   −0.13 s, 2 MiB −0.05 s on those steps. End rtt about 110 ms, in flight about 2 × R·m. *Refuted by* 6 MiB − 2 MiB a
   loss beyond the spread, or an end rtt over 165 ms in most visits. If refuted, the rig's acknowledgements differ from
   PR 1108's model.
5. **f140, either controller:** JUMPS's second and third steps and FLICK, 4 MiB −0.07 s (−0.04 s if its fill falls
   short), 2 MiB −0.00 to −0.03 s (the trial: −0.02 s), the handshake rule +0.07 s. BURST's later bursts and OPEN-SCROLL: 2 MiB slower by
   0.19–0.34 s as measured, 4 MiB the same as 6 MiB within 10 % of the fill (238 against 230 Mbit/s). PR 1108 changes no
   f140 difference. *Refuted by* 4 MiB not faster than 6 MiB on JUMPS, or slower on the fill by over 10 %.
6. **RETURN:** the same mechanism at the return's second step, smaller because the return follows a quiet link. The
   same within the spread everywhere but f140, where 2 MiB is the slowest (the trial: 6 MiB faster than 2 MiB on the
   second step).

## 6 · Scope and limits

Everything measured is the trial's: simulated links through one user-space relay, no loss but the queue's, `dbts_b1`'s
sizes padded to 2.08–2.20 MB, a trivial decode, one 4-core container, headless Chromium, `bbr-bound` only, ten rounds.
f140 is past the one-in-ten saturation reading (the trial, §4). C and the queue are end-of-visit values, not the value
at the stop (no per-stop controller log exists). The frames ahead and their intervals are at the stop. PR 1108's
effect is its model's window, with the model's receivers, not this rig's. The handshake rule's 400 Mbit/s cap is
LINKS-BY-WHERE-THE-SERVER-IS §5's example. No phone. Small frames (50 kB) are not predicted: n there is mostly the
network part, and it is LIST-SMALL-FRAMES' question.

**Proposed line for LIST-DESIGN §W** (this row proposes; it does not edit the page), replacing "under a controller that
keeps the network queue short W is never reached, so it costs memory only": "What is ahead of a wanted frame is the
bytes in the network, at most min(C, W), plus the frame being written. W is never reached only while C + F < W.
quinn's published BBR keeps C at 3.6–4 × R·m (ORDERED-LIST-ONLY-TRIAL's rows), so at c55 W = 6 MiB lets one or two
frames more queue than 2 MiB. PR 1108 brings C to 2 × R·m (its model) (LIST-W-CAUSE)."

**Action** (the standing rule): the controller's excess already has its fix in PR 1108, under review. The frame being
written, the larger term, is an accepted design cost (LIST-DESIGN). This page names its size for LIST-DECISION-PAGE and
queues no build.

## For the owner, in plain words

When the reader stops on a frame, what the server has already committed to sending goes first. That is the frames
already on their way through the network, plus the one frame it is in the middle of writing. The earlier theory said the
send window never comes into play, because the congestion controller keeps the network's queue short. The trial's rows
show the controller does not do that. quinn's BBR keeps three and a half to four times what the path needs in flight. On
the cellular link with the server one country away, that is more than 2 MiB. So the window is what limits it: 2 MiB
holds one frame in the network, and 6 MiB lets two or three pile up, each costing about 0.17 s. On the near cellular
link the controller's amount is under 2 MiB, so the window never matters there. On the far fast link, 2 MiB delivers
fewer frames ahead but at half speed, which is why the 6 MiB cost there is only 24–27 ms. The pending BBR fix (PR 1108)
should, by its model, cut the controller's amount to about twice the path, under every window we test, and so remove
the 6 MiB cost on cellular. The design should not lean on that. Whatever the controller does, the window caps the
queue, and the frame being written costs a frame's time at every jump. Only re-reading the list mid-frame, a design
change for you to decide, takes that off. My prediction for the next run: 4 MiB is slightly better than 6 on the far
fast link, 2 MiB better on the neighbour-country cellular link until the BBR fix, and all the same elsewhere.
