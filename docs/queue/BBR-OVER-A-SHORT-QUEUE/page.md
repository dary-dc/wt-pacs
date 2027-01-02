# What window `bbr-bound` keeps over a queue shorter than the round trip, and the simplest fix

*Question* (BBR-OVER-A-SHORT-QUEUE, `docs/queue-list-2026-12-30.md`; from LIST-SMALL-FRAMES §2.2): every r150 visit of both list
trials overflowed the relay's 170-packet queue under `bbr-bound`. What window does the controller keep against R × m + B? Does
PR 1108's 2 R × m still overflow? What does it cost the reader and the network, by gesture and frame size? And what is the simplest
fix, or why is there none? Written 2027-01-02 by this row's session. Plan as the brief gives it: theory and the rows first, then a model
only where the rows cannot answer. **There is no new run on a link.** Labels: **read** (code), **sourced** (quoted), **measured** (rows),
**model**, **derived**.

Fix: `claude/bbr-bound-delivered` `6c9a782fb4`, draft PR 1117 into `claude/ordered-list-only`. Its evidence is in
`docs/transport/evidence/bound-over-a-short-queue.md` there (the same findings, shorter). Files here: `drops.py` → `drops.txt`, `steps.py` → `steps.txt` (rows),
`run.sh`, `wsim.rs`, `wsim_bound.rs` → `model.tsv` (model), `mutants.txt`, `gate.log`, `draft-ietf-ccwg-bbr-04.txt` (fetched
2027-01-02, sha256 `2647ced7…24ab9`).

## 1 · The window, read (quinn-proto 0.11.19, the server at `claude/ordered-list-only` `457c6c401b`)

* **quinn paces from the window, not from BBR's rate.** `connection/pacing.rs:92`: "let new_tokens = window as f64 * 1.25 *
  elapsed_rtts;". BBR's `pacing_rate` only reaches `metrics()`. So in flight rises to the window, and **the queue it stands is
  window − R × m** (derived).
* **BBR's window** (`congestion/bbr/mod.rs`): in ProbeBw `get_target_cwnd(2.0)` + `max_ack_height`, that is 2 R̂ m + h. In
  Startup `self.cwnd += bytes_acked` on every ack, and it never shrinks. `window()` applies the recovery window only
  `&& self.mode != Mode::Startup`. Startup ends only on a bandwidth plateau, three rounds without 25 % growth
  (`check_if_full_bw_reached`). A loss changes neither window nor mode. `BbrConfig` has one setting, `initial_window`, so **option (b),
  an existing setting, does not exist**.
* **`bbr-bound`** (`server/src/transport/loss_bound.rs`): after a round that loses over 2 %, the window is capped at
  0.85 × `inflight_hi`. `inflight_hi` = max(in-flight when the round closes, 0.7 × BDP), and each clean round regrows it by 1, 2, 4… packets.
* **Against the path** (derived; R = 2.5 MB/s, B = 170 packets ≈ 246 KB at ~1 450 B): r40 holds 100 + 246 = 346 KB, r150
  375 + 246 = 621 KB. ProbeBw never drops when 2 R̂ m + h ≤ R m + B, which with an exact R̂ means a queue at least m long.
  At r40 that is 200 KB against 346 KB, which fits. **At r150 it is 750 KB against 621 KB (PR 1108's exact sampler): it still overflows, by
  129 KB every round.** Startup doubles its window every round and overflows any queue short of several BDPs. The bound
  closes a lossy round on an in-flight that has already overshot, so it keeps 0.85 × that, still past the path, and its regrowth
  doubles back past the path within 7 clean rounds (2^k − 1 ≥ 64 packets of headroom, ≈ 1.4 s at r150).

## 2 · The rows (measured)

Fixtures: ORDERED-LIST-TRIAL `44aaa7deb7` (T, TS, D) and ORDERED-LIST-ONLY-TRIAL `382e57a91e` (T, L6, L2), r40 and r150
only, non-VOID. Both ran the Python relay, headless Chromium in one 4-core container, `--congestion bbr-bound --initial-window-bytes 240000`, and quinn's
published sampler. The frames are 2.08–2.20 MB, and 600 × 50 KB for SMALL. Times run from the first frame's ask. `drops` are the relay's episodes
of server→client drops.

* **r150: every visit, every cell, every arm.** The first drop comes at 0.53–1.36 s. Its median is 0.68–0.79 s under the list and 0.99–1.14 s today,
  because the list asks for everything at once. Medians by cell and arm: **693–1 409 packets dropped in the first 2 s**, 79–238
  in the next 3 s, then 0 to 1 721 to the visit's end. The 0 is today's SMALL, whose four owed asks idle the link. **Dropped per packet sent:
  4.9–12.1 %** (median by cell and version, `steps.txt`).
* **r40:** the drops come in Startup, first at 0.30–0.46 s (medians), in 0 of 10 to 10 of 11 visits a cell. Almost none come later, except
  SMALL under the list (3.5 % of packets). r40's later drops are the published sampler's. The model below loses nothing at r40 with PR 1108.
* **The reader's cost, by frame size.** For the first gesture of each visit (`steps.txt`), split by whether a drop episode overlapped it
  (not randomised):

  | r150 | no drop under way | a drop under way | the link's own time (derived) |
  | --- | --- | --- | --- |
  | JUMP, 2.1 MB, list · today | 1 014 (26) · 1 010 (24) | 1 089 (5) · 1 252 (8) | 2.1 MB ÷ 2.5 MB/s + 150 ms ≈ 1 000 |
  | JUMPS · RETURN, list | 1 059 (27) · 1 009 (13) | 1 326 (4) · 1 112 (7) | ≈ 1 000 |
  | SMALL, 50 KB, list · today | — | 699 (28) · 646 (32) | the frames ahead; 86–112 ms over them (LIST-SMALL-FRAMES) |

  A 2 MB jump clear of the drops pays nothing measurable. With a drop under way it pays +75 to +270 ms (n 4–8). A 50 KB jump's
  wait is mostly frames ahead, and about 100 ms of its median is the loss round, on top of a wait of a few hundred ms. Scrolls (FLICK, RUN,
  OPEN-SCROLL) overlapped drops in every r150 visit, so the rows have no clean split for them.
* **The network's cost:** 5–12 % of the downlink's packets at r150 are dropped and sent again (above). SMALL's bytes per byte needed, as the page counts
  them, stay 1.00–1.07 at r150 (`rows.txt` of LIST-SMALL-FRAMES), because the relay's drops are resent below the frames.

## 3 · The model (where the rows cannot answer)

The rows cannot show PR 1108's sampler or a changed bound. `wsim.rs` (BBR-BANDWIDTH-SAMPLE-FIX-2's) runs quinn-proto's own BBR, pacer and
loss rules beside a pretend link and receiver: MTU 1 200, so 170 packets are 204 KB and r150 holds 579 KB. The receiver sends an ACK every 2 packets, the
ack delay is 25 ms and W is 6 MiB. `wsim_bound.rs` is the server's `bbr-bound` with its rules unchanged, plus two switches. Arms: published (u) and PR 1108
(n). The runs are deterministic: each arm ran twice in the order u n u n, and the two runs are equal. Loss over 0–2 s · 2–12 s:

| | `bbr` | `bbr-bound` | bound by delivered bytes | and regrown 1 packet a round |
| --- | --- | --- | --- | --- |
| r150 u | 37 · 59 % | 11 · 2.5 % | 9.7 · 1.8 % | 9.7 · 0.1 % |
| r150 n | 51 · 43 % (window 752 KB) | 31 · 4.7 % | **22 · 2.0 %** | 22 · 0.0 % |
| r40 u | 41 · 57 % | 6.1 · 5.0 % | 4.2 · 11 % | 3.2 · 0.2 % |
| r40 n | 0 · 0 | 0 · 0 | 0 · 0 | 0 · 0 |

c725 (a 9.3 MB queue) loses nothing in any arm. Loss and window are the same for frames of 1.64 MB and 50 KB, because the controller does not
see the frame size (model). **A rate that falls to a quarter for 5 s and comes back** (`wsim_short_queue_rate_change`, r150 n): the link's use over
the 5 s after is 0.925 under `bbr-bound` and under the bound by delivered bytes. Regrown by 1 packet, it is **0.659**. The model's Startup loses less than
the rows do (11 % for u against about a quarter of the rows' first 2 s), so it shows the mechanism, not the rate.

## 4 · Options, simplest first, and the verdict

* **(a) Nothing, for the queue shorter than m.** A loaded RTT minus the idle one is ≈ 390 ms on cellular and ≈ 110 ms on Wi-Fi at their p10s (derived from the
  Ookla rows of `docs/transport/link-conditions.md`, sourced there: cellular "down phase 405 · 825 · 1 879 ms" against idle "17 · 26 · 52 ms";
  Wi-Fi "116 · 251 · 526 ms" against "5 · 10 · 26 ms"). These are tile means, which run narrower than single tests, and the two percentiles are not joint. r150's 98 ms
  queue behind 150 ms is under both p10s. 20 Mbit/s with a far server is itself the slow tail (LINKS-BY-WHERE-THE-SERVER-IS §6:
  "a slow reader and a far server", kept last). By the owner's rule on the links that count (12-31), **the r150 overflow is a tail's, and nothing
  is built for it alone.** The deep links that count (c725, c55, f20) dropped nothing in the rows, and nothing in the model.
* **(b) An existing setting:** none exists (§1).
* **(c) A change to `bbr-bound`, built because it costs nothing found.** Set a lossy round's `inflight_hi` from the bytes that round delivered,
  not from the in-flight when it closes. This is the draft's own Startup rule (draft-ietf-ccwg-bbr-04 §5.3.1.3, quoted): "it sets
  BBR.inflight_longterm to its estimate of a safe level of in-flight data suggested by these losses, which is max(BBR.bdp,
  BBR.inflight_latest), where BBR.inflight_latest is the max delivered volume of data (RS.delivered) over the last round trip." It **removes**
  the `in_flight` field and its store. With PR 1108 at r150 it takes loss from 31 to 22 % in the first 2 s and from 4.7 to 2.0 % after, and the use after a rate change is
  unchanged (model). Its cost: with the published sampler, r40's loss after Startup goes from 5.0 to 11 %, because the doubling regrowth runs longer. PR 1108 makes this
  moot. Tests: the new one fails on the parent, 3 of 3 mutants die (`mutants.txt`), and the server tests pass with and without telemetry (`gate.log`; the
  gate stops at its prerequisites here, and CI runs on PR 1117).
* **Not built:** regrowth by one packet (loss 0 %, but it gives up a third of the link after a rate change), and Startup's loss exit inside quinn
  (the draft's `BBRCheckStartupHighLoss`), a quinn-proto patch whose job the bound already does from outside. What remains at r150 is Startup's last
  doubling and the bound's doubling regrowth: 22 % of the first 2 s and 2.0 % after, in the model.
* **Earlier figures** (the standing rule): `docs/app`, `docs/native` and `docs/client` cite `bbr-bound` as measured with its old rule. None of those
  figures moves, because the new rule has not been run on a link, and no choice there rests on r150's drops.

**What would refute this:** a relay run of the fix against `bbr-bound` at r150 with PR 1108 whose drops past 2 s are not lower, or one with a
c725, c55 or f20 cell that loses where `bbr-bound` does not.

## For the owner, in plain words

On the slower test link, with a far server and a small network buffer, the server always sent more than the buffer could hold, in
every version and every visit. Most of the overflow came in the first second, while the connection was still speeding up. Our congestion
control's safety limit was set from the overshoot itself, so it kept too much in flight. I changed that limit to what the network
actually delivered, which is the rule the BBR standard's draft gives. The change removes a line of code, and in simulation it halves the
later losses without slowing anything down. It is on its own branch as a draft, off by default, and nothing is merged. The pending bandwidth-estimate fix
(PR 1108) alone does not stop the overflow on that link: it still keeps twice the round trip's worth in flight, and the buffer is smaller than
one round trip. A buffer that small behind a server that far is rare in the public speed data, so I propose nothing more for it. Large images lose
nothing visible; a small image's jump pays about a tenth of a second.
