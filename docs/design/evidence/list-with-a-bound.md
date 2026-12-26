# Does the list, with a bound on what the server has begun, beat the messages we ship?

*Decides:* whether the ordered list of frames still wanted (one `want`, each replacing the last) is built in the
product in place of today's asks and runs. Written 2026-12-25 on `claude/list-bounded` (`claude/list-unheld-trial`
with `claude/pace-in-fours-controller` and `claude/ask-depth-by-link` merged in), after the unheld list's trial
([`list-without-a-hold.md`](list-without-a-hold.md)) and on the metrics of [`../protocol-metrics.md`](../protocol-metrics.md) §1.
Labels: **read** (code or a page here), **source** (quoted from outside), **derived** (arithmetic shown), **theory**,
**measured** (a run, named). Nothing here is product code. §1–§2 correct and explain; §3–§4 are theory written before
any counted run; §5 is the protocol, pre-registered by this push; §6 the lines.

## 1 · What in the last trial was the list's

Each point re-read against `lab/want-message/rows/unheld.jsonl` and `summary.py` (**measured**, medians of 4 visits).

1. **The bar was messages we do not ship.** The verdict compared I with A\* (`askDepth` 1 or 2). Against **A**, which
   ships, and which PR 839's depth-by-link is on 2.15 MB frames (its floor of 4 at every reading, `../../client/evidence/ask-depth-by-link.md`):
   r150 JUMP 3 562 against 3 542 ms (tie), r40 JUMP a tie (below), SCROLL 26 540 / 26 506 and 26 684 /
   27 109 (ties), RETURN −2 % (r40) and +12 % (r150) on the sum, BURST +12 % on r150's sum and +30 % on its slowest
   step. A\*'s own gain did not settle: depth 2 against 4 on r150's jump behind a scroll, 12 rounds, 0.861, 95 %
   0.742–0.936 against a 0.90 bar, and SCROLL 1.079 (the same page). **Kept, corrected.**
   *Corrected 2026-12-25 (LIST-BOUNDED-THEORY-REVIEW's B1):* this said I "halves r40's JUMP (900 against 1 728, I 0.52 ×)".
   The two medians are over visits the relay dropped and visits it did not (**measured**, `unheld.jsonl`, r40 JUMP, the
   jump's wait in ms and the relay's server→client bytes dropped):

   | arm | round 0 | 1 | 2 | 3 |
   | --- | --- | --- | --- | --- |
   | A | 2 418 (45 953) | 901 (0) | 1 038 (178) | 2 512 (41 809) |
   | I | 2 814 (49 115) | 899 (0) | 901 (0) | 900 (0) |

   Without drops they tie (A 901 and 1 038, I 899–901), and with them too (A 2 418 and 2 512, I 2 814): the 0.52 × was
   point 5's overrun landing on two A visits and one I visit. A's drop-free 0.90 s is RTT + Tf (derived): nothing was
   begun ahead of its jump. It also said I loses BURST on both links; on r40 its sum without the walk's second copies is
   about 13 500 ms (derived, [`list-without-a-hold.md`](list-without-a-hold.md) §3) and 13 832 at §2's fix (slowest 4 519;
   `walk-fixed.jsonl`, n = 2, not interleaved) against A's 13 966 (4 570): r40's loss was the walk's, r150's stands.
2. **The jump's loss is the server's begun bytes, not the message.** A at depth 4 loses r150's jump by the same wait
   (3 542 ms): behind up to three owed asks the server has begun, theory RTT + 3 Tf + Tf = 0.15 + 3.44 = 3.6 s
   (derived). I lost it behind quinn's 10 MB (§1 of that page). A\* bounds what is begun by construction, one or two
   frames; I bounded nothing; so A\* against I changed the message and the bound at once. **Kept, sharpened:** the
   bound, not the message, separates A\* from both A and I.
3. **Messages up refuted two cells on a metric that decides nothing.** `protocol-metrics.md` §1 makes them T; its §6
   nevertheless listed "messages up over A's on RETURN" among I's refutations, and the trial ran it as written. The
   page ran C+'s send rule (a want on every change of the window), not §6's; but on RETURN's one-frame steps §7.3
   derives the same count for every send rule, so §6's would not have saved one. **Kept, corrected:** the refutation
   stands as pre-registered and says nothing of the list; the bar here drops it.
4. **The frames written twice were the server's walk, not the page.** §2 below. **Refuted as stated** (it said the
   test page asked again; the page never did).
5. **r150 was overrun** by the default controller, about three datagrams in five dropped at the relay, every unheld
   arm; `--congestion bbr-bound` removes the fours (`../protocol-metrics.md` §7). **Kept.**
6. **The cells where theory favours the list never ran:** the small-frame cell was in hand before the first gesture,
   and groups of 8 never started the view on an intra-coded fixture. **Kept.**

## 2 · The frames written twice, explained and fixed

**Measured, one debug visit** (r40 BURST, arm I, the rig at `8f619539e` with the downloader's wants, sends and acks
logged into its rows, not committed; rows: [`rows/walk-twice.jsonl`](../../../lab/want-message/rows/walk-twice.jsonl)): 3
frames written twice (18, 23, 28; 6.56 MB), as in each counted r40 visit. Frame 18, in ms from the first want logged:
begun 16 515; last named by a want at 18 350, while still owed (`recs: wire`); landed and acknowledged by the page
20 442–20 445; **written again at 21 981**; no want after 20 442 named it. **Read:** `Planner::walk_step` tested
"open" when the walk reached a frame; a want stays until the next, and the page sends none on a landing; so a frame
begun before the want and acknowledged before the walk reached it was written again.

**Fixed** (`a2372eeb8`, `planner.rs`, `lab_levers.rs`, `link.rs`): a frame acknowledged whole is passed over by the
want it came under and by any want arriving within a round trip of its acknowledgement (`rtt` when it was begun), which
may have left the page before the frame landed there; a frame the page stopped is not, so one let go and still named is
written again, and so is one named by a want arriving later. The test
`a_frame_delivered_is_not_served_again_by_a_want_that_crossed_it` fails on both mutants: the delivery not kept, and
deliveries forgotten at once at a want. Not mutated by a test: the link's reading of `stopped()` (an acknowledgement
against a stop). **Measured, on the way:** a first fix that forgot deliveries at every want still wrote one frame twice
on r150 BURST (frame 16, written again 76 ms after it landed: a want that crossed its acknowledgement, the one fast case
of the last trial too, r150 round 2, 70 ms); one that read the open frames when the want came wrote none on either link
but would pass over a frame the page stopped (rows [`rows/walk-crossing.jsonl`](../../../lab/want-message/rows/walk-crossing.jsonl),
one visit each). At the fix: 0 frames written twice and no step failed in 8 visits, BURST and RETURN on r40 and r150, 2 rounds, arm I only (rows [`rows/walk-fixed.jsonl`](../../../lab/want-message/rows/walk-fixed.jsonl)).
**Left, theory:** a page that drops a landed frame it no longer names and names it again more than a round trip later is
served again (right); within one, it is owed a frame the server passes over: §6's re-send rule of `protocol-metrics.md`
is its rescue, not built; the trial counts it as a frame owed and never landed.

## 3 · The three designs and the bound

Constants (derived): 20 Mbit/s = 2.5 MB/s; a 2.15 MB frame is Tf = 0.86 s on the link, a 50 kB frame 20 ms; a round
trip's bytes (BDP) 100 kB at r40, 375 kB at r150.

| design | page | server | what it may have begun ahead of a jump's frame |
| --- | --- | --- | --- |
| **A** as shipped | asks (`askDepth` 4) and runs | serves each ask on arrival, runs between; quinn's 10 MB window | 3 owed asks, or a run's frames buffered (re-rankable by priority) |
| **A + 839** | as A, `askDepth` = ⌈0.95 (1 + RTT/Tf)⌉ in [4, 16], timed from a run's last 4 gaps and an idle ask | as A | 2.15 MB: 4 (the floor), so as A; 50 kB: 8–9 at r150, 4 at r40 (measured: 8; derived: 3, so 4) |
| **L**, the list bounded | one `want` of ranges each change (C+'s rule), less frames arriving | the walk, open frames passed over (§2's fix), **the bound** | ≤ one round trip's bytes unsent plus the one frame begun |

**The bound (theory, built by the trial).** The server begins the next frame only while the bytes it has handed to
quinn and the connection has not yet sent are under the congestion window: `U < cwnd`, `U` the connection's
`unsent_stream_bytes()` (every send stream's bytes written less those sent once: each send buffer's offset less its
unsent mark, an accessor the repository's quinn-proto and quinn patches add, `patches/*-unsent-stream-bytes.patch`), `cwnd`
from `stats().path`. A begun frame is written whole (the owner's rule). The loop waits on the next want or a timer of `(U − cwnd) ÷ (cwnd ÷
rtt)`, at least 1 ms. So at any moment the bytes begun and not acknowledged are at most cwnd in flight, under cwnd
unsent, and the one frame begun: about a round trip's bytes plus one frame, as the owner put it, within a factor of
cwnd ÷ BDP (about 1–2 under BBR, theory). Why not the send window (`--send-window-bytes`, C+'s hold): quinn's window
counts in flight, acknowledged-not-released and unsent together, and a hold near the BDP left r150's sender short of
data (the derived 437 500 B took 4.2 × A's scroll, n = 1, `../protocol-metrics.md` §3.2). This bound holds unsent bytes
only; the in-flight bytes stay the controller's. `U` holds no header, no acknowledgement and no retransmission: a lost
range queued again is the controller's to resend and is not counted, so `U` cannot drift over a session. No number is
tuned to a link.

*Corrected 2026-12-25 (LIST-BOUNDED-THEORY-REVIEW's B2):* this read `U = W − T`, `W` the envelope bytes written and `T`
the connection's `udp_tx.bytes`, and said `U` "reads low by a few per cent". **Read:** quinn-proto 0.11.19 adds each
datagram's whole length to `udp_tx`, headers, AEAD tags, ACK-only packets and every retransmission, cumulative over the
session; under `bbr-bound` 5–6 % of datagrams were lost and counted again (`rows/bound.jsonl`). **Derived:** `T` runs
ahead of the frame bytes sent by about 5–8 % of all written, so that `U` fell under cwnd for good after about 5 MB at
r150 and 1.4 MB at r40, and every later begin would have passed: the trial would have raced the unbounded list again.

**The reading checked** (**measured**, one debug visit a link, not counted: r40 and r150 BURST, the list unheld on a
server skipping open frames under `bbr-bound` with no bound, the rig at `7d2639a14`, `QUEUED=1`; rows
[`rows/unsent-check.jsonl`](../../../lab/want-message/rows/unsent-check.jsonl), `begins`: each frame begun with `U`, cwnd
and the relay's server→client bytes queued). At the visit's first begins, 0–7 ms apart, `U` grows by each frame
written less about 18–20 kB, what the relay holds then (frame 0, 2 113 277 B and its head, begun; at frame 1's begin `U` 2 093 730, the
relay 19 890 B). After the fill drains `U` reads **0** at the next begin, on both links, after about 40 MB written and 1 635 (r40) and
2 640 (r150) datagrams lost: no drift. With no bound, `U` at every later begin is **7.0–9.6 MB**, quinn's 10 MB window
nearly full, against cwnd 232–758 kB: what §1 point 2 said the list waited behind, now read. cwnd less the relay's queue
sits near the BDP (r40: 280 kB − 180 kB; r150: 520 kB − 135 kB against 375 kB; read off the rows, derived): in flight
is the controller's and the queue its excess. Under the bound, every one of those later begins would have waited.
Scope: one visit a link, one 4-core container; a check of the reading, not of the bound.

*Corrected 2026-12-25, after the first counted rows (`lab/want-message/rows/bounded-steps.jsonl`) and before any
counted after the release merge:* the loop's timer `(U − cwnd) ÷ (cwnd ÷ rtt)`, read once at the wait's start, overslept
when cwnd grew back after a loss: in two of ten r40 SCROLL visits of L (rounds 0 and 7) frame 41 was begun 3.4 s after
frame 40 with `U` 0 at its begin, the page heard nothing for 3 s and re-dialled (**measured**, the rows' `begins` and the
server log: the first session closed by the peer after 42 frames, cwnd 42–65 kB at the begins before it, 8 % of its
datagrams lost). The bound is now read again every 1 ms while it holds (`lab_levers::begin_after`); nothing else moved.

**What the server can read and the bound does not use:** `stopped()` (it marks open and delivered frames, §2), `rtt`
beside `cwnd` (only in the timer). The WebSocket has no cwnd: there the bound is the socket's own send buffer, not
derived here.

## 4 · Theory, each cell, before any run

Waits for a jump: RTT (the want up, the first byte down) + what is ahead of the jumped frame on the server and the link
+ its own Tf. Derived from §3; a range is the jump landing early or late in what is begun.

| cell | A | A + 839 | L | L's side |
| --- | --- | --- | --- | --- |
| JUMP 2.15 MB, r150 | 0.15 + ≤ 3 Tf + 0.86 ≈ **3.5 s** (measured 3.54) | as A | 0.15 + U ÷ rate (≤ 0.15–0.3) + ≤ Tf + 0.86: **1.2–2.2 s**, about 1.6 | **wins**, L/A ≈ 0.45 |
| JUMP 2.15 MB, r40 | drop-free 0.90 and 1.04 s (measured): RTT + Tf, nothing begun ahead | as A | 0.04 + ≤ 0.08 + ≤ Tf + 0.86: **0.9–1.8 s** | **ties at best** (≈ 1.0); loses, up to ≈ 2 ×, when one begun frame is ahead |
| BURST 2.15 MB, slowest step | behind ≤ 3 owed asks for frames the burst passed: measured 4.0–4.6 s | as A | the burst's last frame first in the newest want, behind ≤ U + one begun: **≤ 2.2 s** | **wins**, ≈ 0.5 |
| RETURN, SCROLL 2.15 MB | the link's pace: a step a Tf; slowest near Tf + RTT under `bbr-bound` | as A | the same: the next frame is begun as the last drains | **ties** (0.9–1.1), sum and slowest |
| small 50 kB, r150, the series still arriving: the window's refill after a jump | 4 asks a round trip: 0.47 of the link (§4 of `protocol-metrics.md`); measured 679 ms | 0.94 once timed; measured 509 ms (0.75 × A) | the walk, cwnd-bound from the first want: 0.15 + 15 × 0.02 ≈ **0.45 s** | ties A + 839 (≈ 0.9); wins A before 839 is timed |
| small 50 kB: a jump's first frame | a run's buffered frames are re-ranked under the ask; only cwnd in flight ahead: 0.15 + ≤ 0.25 + 0.02 ≈ 0.3–0.4 s | as A | 0.15 + ≤ cwnd unsent + 0.02 ≈ 0.3–0.45 s | **ties** |
| small 50 kB: the fill's idle time | none while a run serves the series; idle round trips while asks serve a window | idle less | none: cwnd-bound | ties A + 839 |
| groups of 8 | a run per group; leaving a group mid-way, its buffered frames still go | as A | a range per group; leaving it, ≤ the one begun frame goes | ties on waits; L fewer bytes taken |
| x (÷ distinct frames written) | 1.000 | 1.000 | 1.000 with §2's fix | ties |
| bytes written ÷ bytes taken (the owner's form's nearest) | a jump during a fill 1.13–1.17 (measured, ask-depth-by-link) | as A | ≤ one begun frame a change of the want | L lower on JUMP, BURST |
| first picture | rides the address | as A | must ride it as `?want=`; built so in the trial, else +1 RTT | ties |

*Corrected 2026-12-25 (B1):* r40's JUMP row read "A measured 1.73 s (1–3 owed at the jump)" and "wins, ≈ 0.8; may not
settle": the 1.73 s was the relay's drops (§1 point 1); A had nothing begun ahead of the jump, so L can only tie or lose.

**Where L should win, and why:** on large frames wherever the reader moves faster than the link (r150's JUMP, BURST on
both links), because the bound is in bytes at the server, where the unsent bytes are known, while a depth is a count of frames estimated in
the page, which on 2.15 MB frames cannot go below 4 without the link idling (A\*'s SCROLL loss). **Tie:** wherever the
reader moves at the link's pace (RETURN, SCROLL) and on small frames once 839 is timed. **Lose:** r40's JUMP when the
jump finds a frame begun (A, drop-free, had none); nowhere else on these deciding metrics by theory; the risks are the bound's (it starves the link if `U` reads high, refuted by a fill's idle
time) and §2's left path (a frame owed and never landed). **What the list says that 839 does not:** only through its
bound. A bound on begun bytes could also be put under today's messages (A + 839 + the bound): by this theory that arm
ties L on every cell, so if L wins, it wins by the bound, and the message's case is its lines (§6) and the cases of
`protocol-metrics.md` §3. The trial runs that arm too (§5) so the two are not changed at once again.
*Corrected 2026-12-25 (`../../transport/evidence/write-ahead.md` §2):* B does **not** tie L at a jump. Under B the
page still holds four asks owed and withholds the new one, and the server serves `in_hand` in arrival order, so the
three owed frames still go first: the bound moves them from quinn to the planner and changes nothing at the jump
(theory: B's JUMP and BURST as A + 839's). If L wins there, it wins by the list's replacement of what is not begun,
with the bound, not by the bound alone.

**The advocates** (two sessions given the code and pages, none of this text; read only). *For A + 839:* it beats L on
r40's steps at large frames (depth 4 against one begun; the depth-1 arm measured 1.45–1.51 s against 0.85–0.99), and
on metrics 5 and 6 (no path loses a frame; no new server state); L's bound may starve the sender (RFC 9002 §7.8, the
437 kB hold), read late acknowledgements, and inflate with a queued RTT; concedes if L is ≤ 0.9 × on the slowest step in
half the cells and over 1.1 × in none, x ≤ 1.05, no loss, and the small series' link use at least 839's. *For L:* the
bound must count the frame about to begin, or two are begun at once; on 2.15 MB frames 839 is A; L wins JUMP and BURST
about 2 × on r150 and fills a small series from the first round trip; concedes if r150's big JUMP or BURST is ≥ 0.9 ×
A + 839's, any sum over 1.1 ×, no gain on a small jump before 839 is timed, a frame lost, or x over 1.05. *Taken in:*
§3's bound counts the frame begun and holds unsent bytes only, under cwnd, not a send window, against both advocates'
starving point; r40's step cost of one begun frame is a prediction to refute (RETURN, SCROLL tie, above); both
concession rules are in §5's. *Not kept (2026-12-25, the review's m3):* the advocates' own texts were never committed
and the sessions that wrote them are gone; this summary is the record of what each said, and nothing else of theirs is
cited.

## 5 · The fair trial (pre-registered by this push, before any counted run)

**Rig.** `lab/want-message/run.mjs` at the trial's first counted commit (cited in its result), one 4-core cloud
container, headless Chromium, `?view=worker`, `series-server` with `lab-levers`, one userspace relay a visit at 20
Mbit/s each way, a 170-packet queue, no loss. A stand-in for a phone's link; no time here is a phone's.

**Arms**, the server the same binary and flags in each but the bound: **A** (today's page, `askDepth` 4 set as a lab
key), **A + 839** (no `askDepth` key: the depth by the link), **L** (`wantOnWire: "lessArriving"`, `--want-skips-open`,
§2's fix, §3's bound as a lab flag, the opening want riding the dial), and on JUMP, BURST and the small series only
**B** (A + 839 with the bound under its asks and runs), to keep the bound apart from the message. Every arm under
`--congestion bbr-bound`; one **leg** under the default `bbr`, arms A + 839 and L, r150 JUMP and SCROLL, 4 rounds, to
show the overrun's part. `fill_ended` (PR 667) is in no arm, named.

**Cells.** On `dbts_b1`'s 50 sizes as padded HTJ2K: JUMP, RETURN, SCROLL, BURST as in the last trial, r40 and r150. On
**600 frames of 50 000 B**, r40 and r150: **SMALL**, gestures from 1 s after the first picture while the series still
arrives (a jump to frame 599, then 15 steps back 100 ms apart), measuring the jump, the window's refill and the whole
fill's time. **G8**, groups of 8, r150, RETURN's path, on a coded-group series the trial builds in the rig; if it cannot
be built in the row, G8 is named not run and the verdict's scope says so.

**Order and rounds.** Inside each link and cell the arms in `lab/order.mjs`'s seeded order for the round; **10 rounds**;
a cell whose deciding ratio's 95 % interval straddles its bar after 10 gets 6 more, once, as `interval.py`
(ask-depth-by-link's rerun) computes it: 20 000 resampled medians, seed 1, ratio of the two arms' medians.

**Measures, per visit**, as the last trial, plus each step's wait, the fill's time (`allViewableMs`), the bound's
`U` and cwnd at each begin (the server's `frame begun` debug line, the row's `begins`; built at `bb7b85175`), frames passed over as open and as delivered, frames owed and
never landed, `drops`.

**Deciding metrics** (§1 of `protocol-metrics.md`, D only): 1 the first picture; 2 a jump's wait, a cell's slowest step
(its sum beside it); 3 the fill's time on SMALL; 4 x and written ÷ taken; 5 frames owed and never landed, stalls,
carrier changes; 6 the server's list ≤ 8 KiB. Messages up are reported and decide nothing.

**Predictions:** §4's table. **L is refuted** by any of: in a cell, its slowest step's (JUMP: the jump's; SMALL: the
refill's and the fill's) ratio to the better of A and A + 839 with a 95 % interval wholly over 1.10; x over 1.05; a
frame owed and never landed, a stall or a carrier change; the first picture more than one RTT later; and, as the
advocate for A + 839 asks, unless its ratio of medians is ≤ 0.90 on **both** r150's JUMP and r150's BURST (either one
over 0.90 refutes it, as L's own advocate conceded; *corrected 2026-12-25, the review's m2:* this read "on r150's JUMP
or BURST", which read both ways). **A + 839 is refuted** where L is not refuted and
beats it with an interval wholly under 0.90 on JUMP or BURST at r150. **The bound, not the list**, is credited where B
ties L (interval within 0.90–1.10) and beats A + 839.

**Outcomes and what each leads to.** (1) L refuted: today's messages stay, and B's result says whether the bound alone
is worth a product row. (2) L not refuted and beats A + 839, B ties L: the bound is what wins; the list's case is its
lines and §3 of `protocol-metrics.md`; the owner chooses between a bound under today's messages and the list. (3) L
beats A + 839 and B does not: the list is built in the product, after a design. (4) Everything ties: today's messages
stay; the list's lines decide only if the owner wants them to.

### Amended 2026-12-25, before the first counted row (`../../transport/evidence/write-ahead.md` §7 item 7)

The arms keep the message, the bound and the rank apart. Each added arm under `--congestion bbr-bound`, the same binary;
JUMP, BURST and SMALL at r40 and r150, in the seeded order with the others.

| arm | message | bound | rank | predicted, r150 JUMP 2.15 MB (theory, `write-ahead.md` §4) | why |
| --- | --- | --- | --- | --- | --- |
| A + 839 | asks | none (quinn's window) | asks earliest first | 3.6–4.5 s | three owed frames ahead, the page's wait hidden behind them |
| B | asks | `U < cwnd` | as A | **as A + 839** (was: ties L) | the owed asks wait in `in_hand`, still first |
| **R** | asks, the page's new head sent at once (asks of a past want not counted against the depth) | none | newest want first, derived from the head (`write-ahead.md` item 9); a begun frame paused, and raised when wanted again (the requeue patch) | first jump ≈ 1.3 s; BURST loses its order once paused frames fill the window | the rank alone, undone by memory (item 10) |
| L | the list | `U < cwnd` | the walk; a begun frame finishes | 1.4–2.3 s | the begun frame's rest, and a next if begun |
| **LR** | the list | the newest want's `U_new < cwnd` | as R; a frame with no byte sent reset at a new want; the oldest paused reset when a write would wait for the window | ≈ 1.0 s; BURST ≤ RTT + Tf a step | (c): only in-flight bytes ahead |

**Predictions with their reasons** (theory): B ≈ A + 839 on JUMP and BURST (the order is unchanged), B lower on server
memory; R < L on the first jump, R > LR on BURST past three quick jumps; LR ≤ L in every cell, ≤ 0.8 × on r150's JUMP
and BURST; on r40's JUMP with nothing owed every arm ties (≈ 0.9 s, RTT + Tf). **Refutations added:** LR not under
0.9 × L on r150's JUMP (the pause buys nothing); B under 0.9 × A + 839 on JUMP (the bound alone moves the jump, and §2
of `write-ahead.md` is wrong); x over 1.05 or a frame owed and never landed in R or LR (the reset path's rescue
fails). The advocate against any change (`write-ahead.md` §8) adds a bar for the product: ≥ 20 % on the jump's median
in a cell at an idle RTT ≤ 100 ms with the fill within its spread; the trial reports it, it decides nothing here.
**Build needed** (by the trial; corrected 2026-12-25): the rank by want, by `set_priority` at a stream's open and
raised where a frame the new want still wants was begun under an older rank; the reset of streams with no byte sent;
the page's reset as *not landed*. The rank reaches quinn's queue only with quinn-proto's `requeue-on-priority` patch
(`4e83253ee1`, in `claude/release-v0` since PR 854; `write-ahead.md` §1): wtransport writes a stream's header first,
which queues it at 0. So the trial merges `claude/release-v0`'s tip (at least `f238db911`, as
`claude/server-write-ahead` did at `340bc9945`) into `claude/list-bounded` before it builds R and LR, and every set
of counted rows names the commit it ran on: rows counted before that merge are compared only among themselves. That
tip also reverts PR 839's depth by the link (`9ac4bb5df`), so *A + 839* runs as A with the lab's `askDepth` fixed at
the ADR's D_min for the link (the A* arm of `lab/want-message/run.mjs`), named so in its rows.
If LR's resets cannot be built in the row, LR runs without them and its BURST is reported as R's limit, named.

## 6 · Lines, each design (read, non-blank, product code)

| | client | server | native |
| --- | --- | --- | --- |
| A + 839 | +25 / −10 in `downloader.js` (PR 839, built) | 0 | no native network part in this base |
| L | the list: +50, removes 142 (asks, runs, ended runs, `runEnd`, `fillHandlers`, `issueFill`; C+'s count, `../protocol-metrics.md` §5); §6's re-send rule not built, about 15 (theory) | +41, removes 117 (C+'s count); the walk past open and delivered frames, about +20 here (lab: +60 in `planner.rs`); the bound, about +15 (theory) | the same message rules move to it; L's page side is the smaller |
| B | as A + 839 | the bound, about +15 (theory) | as A |

## 7 · For the owner, in plain words

The list lost its first trial for reasons that were mostly not the list's. It was judged against today's messages
tuned by hand, which we do not ship; against the ones we ship it tied everywhere but the quick bursts on the slow link
(*corrected 2026-12-25:* this said "tied or won"; its one win, the jump on the short link, was the test link dropping
packets in two of today's four runs and one of the list's; on clean runs both take 0.9 s). Where it lost,
the server had raced ahead, starting up to ten megabytes of images the reader no longer wanted, and a begun image
always finishes, so the image the reader jumped to waited behind them. Today's messages at depth 4 do the same, a little
less. The extra messages it sent cost a few hundred bytes and our own rules say they decide nothing. The images sent
twice were our test server's mistake, fixed now. And the slow link was being overrun by the server's sending, since
fixed by the other controller.

One jump on the slow link (150 ms, 2.15 MB images, 0.86 s each; one mark ≈ 0.1 s; derived):

```
today's, as shipped       up|=== begun 1 ===|=== begun 2 ===|=== begun 3 ===|=== jumped ===|   ≈ 3.5 s
the list, nothing bounded up|=== begun: up to 10 MB, about 3 images =============|=== jumped ===|   ≈ 3.6 s
the list, bounded         up|== rest of 1 begun ==|=== jumped ===|                               ≈ 1.2–2.2 s
```

The bounded list lets the server begin a new image only when what it has handed to the network and not yet sent is
less than one round trip's worth; the image already begun finishes, as you asked, and nothing else stands in front.
Theory says it should halve the jump on the slow link and the bursts on large images, at best tie the jump on the
short link (where today's had nothing begun ahead, and the list can lose when an image is), and tie everywhere else.
But the same bound could be put under today's messages, so the trial also races that, to tell whether the list or the
bound wins.

*Corrected 2026-12-25.* How the server knows what it has handed over and not yet sent: the first version read a counter
that also counts packet headers and every resent packet since the visit began, so after a few megabytes it would have
believed nothing was waiting and stopped holding back. It now asks the network library directly for the bytes it holds
unsent, which counts neither. One test run a link showed the reading exact: zero when nothing waits, and, with nothing
holding the server back, 7 to 9.6 MB waiting at each new image, the thing the bound is there to stop.

## 8 · Results, first set: RETURN and SCROLL, and the `bbr` leg (before the release merge)

**Measured**, 2026-12-25, by LIST-BOUNDED-TRIAL; rig at `01b129268` (the bound `--begin-under-cwnd` at `7a84210ac`
with its timer, the opening want on the dial `?want=` at `3319dbc90`, the closed-session fix at its next commit); one
4-core cloud container, headless Chromium, one userspace relay at 20 Mbit/s each way, 170-packet queue, no loss; `dbts_b1`'s
50 sizes as padded HTJ2K. A stand-in for a phone's link: no time here is a phone's. Arms A4 (`askDepth` 4), A839 (the
depth by the link, PR 839 in this tree), L; all under `bbr-bound`; 10 rounds in `lab/order.mjs`'s order; rows
[`rows/bounded-steps.jsonl`](../../../lab/want-message/rows/bounded-steps.jsonl) (120 visits),
`bounded.py`'s table; intervals as `interval.py`'s (20 000 resampled medians, seed 1). These rows predate the
requeue patch and compare only among themselves (§5, *Build needed*).

| link, cell | slowest step, ms: A4 / A839 / L | L ÷ the better, slowest (95 %) | sum, L ÷ A839 (95 %) | first picture, ms: A4 / A839 / L |
| --- | --- | --- | --- | --- |
| r40 RETURN | 980 / 978 / 958 | 0.981 (0.933–1.144) | 1.008 (0.998–1.025) | 1 952 / 1 680 / 1 950 |
| r40 SCROLL | 976 / 860 / 1 016 (n 8) | **1.182 (1.059–1.221)** | 0.998 (0.993–1.010) | 1 932 / 1 686 / 1 940 |
| r150 RETURN | 1 106 / 1 162 / 1 200 | 1.085 ÷ A4 (0.969–1.157) | 1.000 (0.989–1.019) | 5 322 / 4 452 / 4 810 |
| r150 SCROLL | 1 180 / 1 248 / 1 220 | 1.034 ÷ A4 (0.964–1.071) | 1.001 (0.993–1.003) | 5 363 / 4 376 / 4 818 |

**Against §4's predictions.** RETURN and SCROLL tie on the sum in every cell, as predicted (0.98–1.01). The slowest
step ties at r150 SCROLL; r40 RETURN and r150 RETURN straddle 1.10, so each is owed 6 more rounds (§5). **Miss, r40
SCROLL:** L's slowest step is 1.18 × A839's. Explained from the logs: two L visits (rounds 0 and 7) re-dialled after 3 s
of silence; the bound's timer, read once, overslept when cwnd grew back after a loss (§3's correction). The two visits are
left out by the tally rule (the server's tally is the first session's) and named here: they are **stalls**, which §5
counts against L, caused by its build. Re-checked once for losing to its build: the bound is now read every 1 ms; that
recheck runs in the second set. x is 1.000 in every arm; no frame owed and never landed in a counted visit; written ÷
taken 1.094 for A4 and A839 on RETURN, 1.000 for L. **The first picture:** A839's is 270 ms (r40) and 360–440 ms (r150)
earlier than both A4's and L's, more than one RTT, the same for A4 as for L, so the page's start, not the list's
message; not explained, named. *Corrected 2026-12-26, the same day:* it is the rig's. A839 was the one arm with no page
key, and the rig gave `&opts=` only to an arm with one, so only A839 was spared the lab levers' load (`/lab/viewer/levers.js`,
3 module levels, fetched through the relay before the metadata: about 6 RTTs, *theory*); by §5's rule L's first picture
here is 264 ms (more than one RTT) later than A839's for that reason, not the list's. Every arm now loads them (§9's
check).

**The `bbr` leg** (r150 JUMP and SCROLL, A839 and L under the default `bbr`, 4 rounds; rows
[`rows/bounded-bbr.jsonl`](../../../lab/want-message/rows/bounded-bbr.jsonl)): JUMP A839 3 466, L 3 841 ms; SCROLL
slowest 2 446 and 2 638 ms; the relay dropped 49–132 thousand datagrams a visit. Under `bbr-bound` the same JUMP took
about 1.0 s in every arm (`rows/bounded-check.jsonl`, n = 1 an arm, not counted): §4's 3.5 s for A was the overrun,
not what was begun ahead. The JUMP cell as written jumps half a second after the window's fill, when nothing is begun.

**Not run yet:** JUMP, BURST and SMALL with all six arms (A4, A\*-bound for A + 839 on the merged tree, L, B, R, LR), on
the merged tree (`6b1fa3d31`); R and LR are not built; G8 is not built (no coded-group series in the rig). No verdict. *Corrected 2026-12-26:* all of it but G8 has run since, §9.

## 9 · Results, second set: JUMP, BURST and SMALL, six arms (the merged tree), and the verdict

**Measured**, 2026-12-26, by LIST-BOUNDED-TRIAL; rig at `063cf763a`: the merged tree of §8 (requeue patch; A + 839 runs
as A\*-bound, `askDepth` the ADR's D_min, 2 on r150 and 1 on r40 for 2.15 MB frames), the bound re-read every 1 ms, and
R and LR built as §5's amendment asks (lab levers `--rank-by-want`, `--reset-unwanted`; page keys `uncountPastAsks` and
the not-landed rescue, `5ce31edb8`, `9825299b5`; quinn's unsent bytes per priority and per stream as a patch). Fixture
and host as §8: one 4-core cloud container, headless Chromium, one userspace relay at 20 Mbit/s each way, 170-packet
queue, no loss; `dbts_b1`'s 50 sizes as padded HTJ2K, and for SMALL 600 frames of 50 000 B. A stand-in for a phone's
link: no time here is a phone's. Every arm under `bbr-bound`, the six arms in `lab/order.mjs`'s order a round. Rows:
[`rows/bounded-second.jsonl`](../../../lab/want-message/rows/bounded-second.jsonl) (JUMP 16 rounds, its intervals having
straddled their bars at 10; BURST 10), [`rows/bounded-small.jsonl`](../../../lab/want-message/rows/bounded-small.jsonl)
(10 rounds); `bounded.py`'s table and intervals (20 000 resampled medians, seed 1).

**One build fix before any counted row**, LR's: under `lessArriving` a frame paused by a burst's next want was never
named again, so never raised, and waited 9.5 s behind the walk (r150 BURST, one visit before and one after the fix in
[`rows/bounded-check2.jsonl`](../../../lab/want-message/rows/bounded-check2.jsonl)). LR's want now names the frames
arriving (the server skips them as open) and a step raises the paused frames it names (`063cf763a`, tested, mutated).
Eight minutes of an earlier start of this set ran on the unfixed LR; its one row is not kept.

**Where the host saturates.** On SMALL the relay's own rule voided 23 of 120 visits (its packets' lateness p99 over
1 ms): 600 frames at 20 Mbit/s are at this relay's edge, and the SMALL cells hold 3 to 10 counted visits an arm
(A\*-bound at r150: 3). Nothing on SMALL is claimed past those counts. Left out by the tally rule (the server's tally is the first
session's, so written < taken): 10 of 312 JUMP and BURST visits, 8 of 120 SMALL, 5 of 138 in the recheck below, every
one of them L's, LR's or R's at r40. *Corrected 2026-12-26, the same day:* this read "8 ... none of them stalled or
re-dialled"; each is a **second dial**, below.

Medians, ms (slowest step; JUMP's is its jump; SMALL's deciding ones are the refill, the slowest of the 15 steps back,
and the fill, every frame viewable):

| link, cell | A4 | A\*-bound (A + 839) | B | L | R | LR |
| --- | --- | --- | --- | --- | --- | --- |
| r40 JUMP (16) | 898 | 897 | 899 | 898 | 899 | 899 |
| r150 JUMP (16) | 1 034 | 1 064 | 1 018 | 1 011 | 1 060 | 1 010 |
| r40 BURST | 4 294 | 5 224 | 4 312 | 1 622 | 3 471 (n 7) | 1 616 |
| r150 BURST | 4 236 | 2 668 | 4 236 | 1 810 | 2 023 | 1 882 |
| r40 SMALL jump / refill / fill | 1 144 / 32 / 13 484 | 1 170 / 54 / 13 647 | 146 / 26 / 12 622 | 251 / 4 / 12 524 | 1 156 / 38 / 13 674 | 248 / 5 / 12 504 |
| r150 SMALL jump / refill / fill | 794 / 124 / 25 645 | 786 / 128 / 14 408 (n 3) | 938 / 116 / 25 680 | 1 182 / 5 / 13 534 | 827 / 128 / 14 312 | 1 185 / 5 / 13 500 |

The deciding ratios (95 %): **r150 JUMP L ÷ A + 839 0.950 (0.708–1.409)**; r150 BURST 0.678 (0.636–0.725); r40 BURST
L ÷ A4 (the better) 0.378 (0.368–0.386); r40 JUMP 1.002 (0.999–1.090); SMALL refill L ÷ the better 0.04 (r150) and 0.14
(r40), fill 0.53 ÷ A4 at r150 (0.94 ÷ A\*-bound's 3 visits) and 0.93 at r40. LR ÷ L: r150 JUMP 1.000 (0.707–1.099),
BURST 1.040 (0.983–1.228) and 0.996, SMALL 1.00. B ÷ A + 839 on JUMP: 0.956 (r150), 1.002 (r40); B ÷ A4, its own
message: 1.00 on BURST at both links. R ÷ L on the jump 1.049 (r150); R ÷ LR on BURST 2.148 (r40), 1.075 (0.929–1.162,
r150). x: 1.000 for A4, B, L and LR in every cell but SMALL, where A4 is 1.079 (r40) and 1.066 (r150) and B 1.010 and 1.033
(*corrected 2026-12-26*: this read "every cell"); **1.070 for A\*-bound and R** on r40 BURST, 1.06–1.08 on SMALL.
First picture within one RTT of A4's for every arm but B, which is earlier: 200–270 ms at r40, 900 ms at r150.
*Corrected 2026-12-26, the same day:* the split is the rig's, not the bound's. B was the one arm of this set with no page
key, and the rig gave `&opts=` only to an arm with one, so B alone was spared the lab levers' load before its first ask
(§8's A839 the same); in all three sets the first picture splits exactly by the key (no key: r40 1 664–1 686, r150
4 419–4 436 ms; keyed: 1 906–1 950 and 4 817–5 400). **The check** (measured, uncounted, rig at `b730c4b7c`: every arm's
page loads the levers; B and A4, r40 and r150 JUMP, 4 rounds interleaved, same fixture and host; 9 of 16 visits VOID by the
relay's lateness rule, kept as the check is uncounted; rows
[`rows/bounded-opts-check.jsonl`](../../../lab/want-message/rows/bounded-opts-check.jsonl), `bounded.py --all`): the first
picture, B against A4, r40 2 012 against 2 026 ms (within one RTT), r150 5 280 against 5 448 ms (168 ms, 18 ms over one
RTT, the visits overlapping: B 5 083–5 303, A4 5 200–5 494). So the key's load is all of the 200–270 ms at r40 and about
730 of the 900 ms at r150; what is left at r150 is within four visits' spread and **not explained** (*theory*, untested: B begins
the opening's frames one under cwnd at a time, A4 its four at once). The BURST cells' frames the bursts passed over (6–9 of 30, the frames the viewer moved past within
30 ms) never landed in A\*-bound, R, L and LR, and all landed in A4 and B, whose four asks were already out; no want at
the visit's end named them, so they are read here as passed over, not owed.

**Against the predictions.** *Held:* B ≈ its asks on JUMP and BURST (the order is unchanged; §2 of `write-ahead.md`
stands: B is not under 0.9 × A + 839 on JUMP). *Corrected 2026-12-26, the same day:* the rig's B is A4 with the bound
(`[{}, "bound-cwnd"]`: no `askDepth` on a tree without PR 839, so depth 4), not §5's "A + 839 with the bound", for which
the amendment's A\*-bound stands; so "B ≈ A + 839" was not tested as written. B ÷ A4, the bound alone under its own
asks, is the reading that holds (BURST 1.004 at r40, 1.000 at r150); against A\*-bound, the pre-registered comparator, B
on BURST is 0.826 (0.822–0.830) at r40 and 1.588 (1.545–1.689) at r150, from the same rows (95 %, seed 1); R > LR on BURST past quick jumps (r40 2.1 ×; r150 straddles); on r40's
JUMP every arm ties at RTT + Tf (0.90 s); L and LR win BURST on both links, 0.38–0.68 × the better of today's; L fills
SMALL with no idle refill (5 ms against 32–128). *Missed:* §4's JUMP at r150 predicted A ≈ 3.5 s and L ≈ 1.6 s; every
arm took 1.0 s (bimodal: 1.0 or about 1.43 s in every arm, 29 of 96 visits slow, with somewhat more relay drops, a
median 2.5 against 1.9 thousand datagrams a visit; the cause not shown): the cell as written
jumps half a second after the window's fill, so nothing is begun ahead of the jump in any arm (§8), and the 3.5 s was the
overrun under `bbr`. R did not beat L on the first jump (1.05): with nothing begun, there is nothing to overtake. LR did
not beat L by 0.8 × anywhere: with the bound, almost nothing it could reset was begun (the resets did nothing measurable
in these cells, not counted). The SMALL r150 jump: L and LR 1.18 s against A4's 0.79 s, where §4 predicted a tie at
0.3–0.45 s: under `bbr-bound` at r150 cwnd read about 1.3 MB (3.5 × the path's BDP), so the bound lets about 0.5 s of
the link's bytes wait unsent ahead of the jumped frame; why LR's rank does not lift it is **not explained** (its logs
were not kept), named. *Corrected 2026-12-26, [`list-small-jump.md`](list-small-jump.md):* explained, stamped: LR's
new want raised the begun frames it named in the order raised, so the head, begun after, ranked under every one of them
(26 frames sent ahead of it, none overtaken) and waited 0.87 s in quinn; and in every arm about 0.55 s of the jump is
loss recovery, the frame's packets meeting the relay's tail-drop bursts under `bbr-bound`. Ranked at its place in the
want, the head is sent at once (that page's §3).

**The recheck of RETURN and SCROLL on the merged tree** (A4, A\*-bound, L; 10 rounds, r40 RETURN 16 as it straddled;
[`rows/bounded-recheck.jsonl`](../../../lab/want-message/rows/bounded-recheck.jsonl)): the slowest step, L ÷ the better,
r40 RETURN 1.075 (1.001–1.152), r40 SCROLL 0.983 (0.850–1.018), r150 RETURN 0.925 (0.869–1.038), r150 SCROLL 1.015
(0.955–1.083); the sums 1.000–1.013. Ties, as §4 predicted, and §8's r40 SCROLL miss is gone with the bound's 1 ms
re-read; r40 RETURN still straddles 1.10 after its 6 more rounds, so it is not refuted there (§5 asks the interval wholly
over).

**The second dial** (measured; the instrumented visit in
[`rows/bounded-dial-debug.jsonl`](../../../lab/want-message/rows/bounded-dial-debug.jsonl), round 85, its page's own
trace in `sent.debug*`, the instrumentation not committed). In 11 of 62 L visits at r40, 4 of 36 LR and 8 of 36 R, and
in none of A4's, A\*-bound's or B's (0 of 160) nor at r150 in any arm, the first dial's `ready` did not settle within the
page's 5 s dial deadline while the server was already pushing the opening want's frames behind the accept (on the large
series 8 frames, 17.0 MB, in each case); the page closed it and dialled again 1 s later (`firstDial`). The reader sees it: the first
picture at 8.3–8.6 s instead of 1.9 s (7.4–7.6 s on SMALL), the window's fill at 19.8–20.1 s instead of 13.4 s. By §5 that is a **stall and a
first picture more than one RTT later**, for L, LR and R, which the tally rule hid by leaving the visits out. Why `ready`
is late in exactly these arms is **not shown**: their opening (`?want=` for L and LR, the trial's build) or their ranks
(R's and LR's are above 0, the session's own streams' priority) are the candidates, theory only. Re-checked for losing to
the build: it is the build's (the dial deadline is the product's, the opening that trips it the trial's), so it is named
and not counted toward the verdict below, which stands without it.

**Verdict, as §5 and its amendment wrote it.** **L is refuted**, by the advocate's bar alone: its ratio to A + 839 on
r150's JUMP is 0.950, over 0.90 (on r150's BURST it is 0.678). No other refutation holds in the counted rows: no cell's slowest step
is over 1.10 × with its interval, x is 1.000, no frame was owed and never landed, the first picture within one RTT; the
second dial above would add a stall and a late first picture at r40, caused by the trial's build, named. **LR is refuted** by its own added rule (not under 0.9 × L on r150's JUMP), and **R** by x over
1.05 on r40 BURST and SMALL. **A + 839 is not refuted** (the rule needs L not refuted). **The bound alone** (B) ties its
message on JUMP and BURST, so outcome **(1)**: today's messages stay, and B's result does not by itself make the bound a
product row; its r40 SMALL jump (146 ms against 1 144) is what it shows, not among the deciding refutations. *Corrected
2026-12-26:* this also named B's earlier first picture; that was the rig's (above), withdrawn. The verdict is unchanged.

**Each loser re-checked once for losing to its build.** L's refuting cell is one where every arm ties within 5 % and
the intervals run 0.71–1.41 for all of them: it lost to the cell, which begins nothing ahead of its jump, not to its
build. R's x is its base's: A\*-bound, the same page at the same depth without the rank, writes the same 4.36 MB twice
on r40 BURST (a head an ended run had in flight crosses twice, `downloader.js`), so R lost to A\*'s page, not to the rank.
LR lost where L did and ties L everywhere; its rescue path (resets, not landed) did not fail (x 1.000, nothing owed).
**The product bar** of `write-ahead.md` §8 (≥ 20 % on a jump's median at an idle RTT ≤ 100 ms, the fill within its
spread): met by L, LR and B on r40's SMALL jump (−78 %, −78 %, −87 %), the fill 7 % shorter; reported, it decides nothing.

**Scope.** The verdict is the pre-registered rule's on this rig: one container, a userspace relay at 20 Mbit/s, no loss,
two links, `bbr-bound`, padded frames; G8 not run (no coded-group series built in the rig), so groups are not in it. It
says the list's case is not a jump made after the window has filled; it does not say the list loses a jump with frames
begun ahead (BURST is that case, and there the list and LR win), nor that the bound alone wins.

**For the owner, in plain words.** We raced six ways of asking for images, on two test links, with three kinds of
gesture. When the reader flicks through several images quickly, the list (the page names what it wants and the server
keeps a short leash on what it has started) shows the last image in 1.6–1.9 s where today's asks take 2.7–5.2 s: the
newest image comes first, as you asked. On a series of small images it refills the view at once (5 ms against
30–130 ms) and finishes the series as fast or faster. Adding the pause-and-let-go rules (the server raising what is
wanted again and dropping what is not) changed nothing we could measure, because the leash already leaves almost
nothing to drop. A single jump made after everything on screen has arrived takes the same 0.9 s (short link) or 1.0 s
(slow link) whichever way the page asks, because nothing is ahead of it. One visit in six on the short link, the list's first
connection was given up after 5 s and made again, so the first picture came at 8.5 s instead of 1.9 s: a fault in how
this test started the list, not yet explained, which would have to be fixed before the list could ship. The rule we wrote
before running said the list must also be 10 % faster on that single jump on the slow link; it was 5 % faster, so by our own rule the list is
refuted and today's messages stay. The leash alone, put under today's asks, did not speed the quick flicks (the old asks
still go first). *Corrected 2026-12-26:* this said the leash also made the first picture appear sooner; it did not: the
test page loaded its test settings for every way but that one, and the time was theirs. Loaded for all, the first
pictures match. What the race does show:
the list's gain is in the gestures where the reader outruns the link, and the single-jump cell, as built, cannot show
it. Whether to take the list into the product on the strength of the flicks and the small images, against the rule as
written, is yours to decide.
