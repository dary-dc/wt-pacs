# What does a cut cost the frame in flight, and would resuming it by offset save it?

A cut in a download loses the frame in flight: the client re-dials and asks it again, and `request_frame` names a
frame, not an offset ([`../../WIRE.md`](../../WIRE.md) §FoD messages), so its whole bytes are sent again, the part
already received included.

## The decision

*Decides:* whether to design the continuation of a half-received frame — a re-ask that names the bytes already held,
so the server sends only the rest.

*Rule, fixed by the queue's brief before this page (2026-12-22):* resuming by offset is worth a design only if it
would save a **median of more than 100 ms** on a frame size the product really serves; otherwise the candidate is
closed.

* **Saves > 100 ms (median) in a cell on a served size:** the candidate goes to *Open* in [`../design.md`](../design.md)
  with that cell's link and size as its scope, for a design (wire change, server, client).
* **Saves ≤ 100 ms in every cell on every served size:** the candidate is closed, with this page as its evidence.

**Frame sizes the product serves** (*sources*, the repository's own): `pt15_cptac` 31 kB a frame
([`../../client/evidence/spanning-small-gaps-in-the-misses.md`](../../client/evidence/spanning-small-gaps-in-the-misses.md)),
`us_liver` 257 kB, `dbt12_ea1141` 499 kB (same page), `dbts_b1` 2.15 MB ([`stacks.md`](stacks.md)). The three sizes
here — 30 000, 262 144 and 1 000 000 B — sit inside that range.

## Protocol (pre-registered 2026-12-22, by the session that runs it)

**What runs.** The client and server as they are on `claude/release-v0` (`aa8e4958e`), no product change:
headless Chromium, the product's downloader in its worker (`decode: false`), `series-server` release build.
The lab tool [`lab/fill-cut/`](../../../lab/fill-cut/README.md) adds only an observer in the worker that
timestamps every read of a media stream and the session it belongs to.

**The link.** `lab/scripts/link_impair.py`'s UDP relay, each direction: rate 10 or 50 Mbit/s, one-way delay
half of a round trip of 40 or 80 ms, a tail-drop queue of one round trip at the rate (`--queue-ms` = RTT),
`--self-timing`. Four cells: 10M-40, 10M-80, 50M-40, 50M-80. *Not namespaces:* the brief asked for network
namespaces, and this container's kernel has no `netem` (`tc qdisc add … netem` answers "Specified qdisc kind is
unknown"), so no delay can be set there; the relay is the repository's own link and its `cut` is the cut the
session-survival work already uses.

**One try.** A fresh browser context dials through a fresh relay, asks frame 0 (1 000 000 B, so the session is past
its first flight), then asks the measured frame. When the measured frame's reads pass a seeded fraction `u` of its
wire bytes (its bytes + the 8-byte envelope head), the page tells the relay to `cut`: the client's port is
blackholed for good and a session from a new port is not — nothing tells the client. The client as it is notices by
its stall (3 s), re-dials and asks the frame again.

**Arms and order.** Arms = 4 cells × 3 sizes. **15 rounds**; each round runs every arm once in an order shuffled by
`random.Random(20261222)`; `u` is drawn uniform on [0.1, 0.9] from the same generator (`lab/fill-cut/plan.py`). There
is one variant (the client as it is): the resumed transfer is a counterfactual derived from the same try, below.

**Measured per try** (unix ms on the page's and the worker's shared clock):

* `receivedBeforeCut` (`r`): bytes read on the cut session for the measured frame — the bytes **received twice**.
* `redialToFrameMs`: from the re-dial (the `WebTransport` constructor's call) to the frame whole in the page.
* `redialToWholeReadMs`: from the re-dial to the read that completes the frame's wire bytes on the new session.

**Derived per try.** `redialToRestReadMs`: from the re-dial to the read at which the new session's cumulative bytes
first reach `wire − r`. A resume by offset would send exactly those bytes on the same fresh session from the same
moment, so it would be whole then; **`savedMs` = `redialToWholeReadMs − redialToRestReadMs`**. This assumes the
server's pacing and the link's losses depend on the byte position in a fresh session, not on which bytes they are,
and ignores the few bytes an offset would add to the ask.

**Voids.** A try is void when the relay's self-timing says `VOID` (p99 lateness over 1 ms: the host, not the link),
when the frame was whole before the cut landed (`r` ≥ wire bytes), or when no re-dial or no frame follows (90 s).
Voids are counted and reported per arm, not rerun.

**Reported per arm:** median and [min … max] of `savedMs`, `r`, `redialToFrameMs`; the void count.

**Verdict:** the rule above on the per-arm medians of `savedMs`.

### Predictions (*theory*, before any counted run)

`network-change.md` §4 (on `claude/network-change-theory`) puts the saving at `X(F) − X(f)`: the time to deliver the
whole frame from a fresh window against the rest. With a 12 000 B initial window doubling each round trip and each
round capped at the link's rate × RTT, at the median cut (`r` = F/2):

| cell | 30 000 B | 262 144 B | 1 000 000 B |
| --- | --- | --- | --- |
| 10M-40 | ~0 ms | ~105 ms | ~400 ms |
| 10M-80 | ~0 ms | ~65 ms | ~400 ms |
| 50M-40 | ~0 ms | ~40 ms | ~80 ms |
| 50M-80 | ~0 ms | ~80 ms | ~40 ms |

Where the rate binds the saving is `r` / rate (500 kB at 10 Mbit/s = 400 ms); where slow start binds it is at most a
round trip or two, since the first half of a fresh transfer is the cheap half (§4: "Slow start makes the second half
cost almost as much as the whole"). Predicted verdict: **over 100 ms only on ~1 MB frames at 10 Mbit/s**, the 262 kB
frame at 10M-40 on the line. *Refuted* if a 30 kB arm's median exceeds 100 ms, or if the 1 MB arms at 10 Mbit/s fall
below 100 ms.

**Where the host saturates.** The relay is single-threaded Python on a 4-core container; `--self-timing` voids a
try where it fell behind. Nothing is claimed above 50 Mbit/s.

**A run stopped and voided, 2026-12-22, before any result was read.** The first counted run (started 00:39 UTC) was
stopped after 53 of 180 tries: in 2 of them the frame was whole in the page but the new session's reads summed to less
than its wire bytes, because the page stopped collecting the worker's reads when the frame arrived and the last reads
can reach it later. The page now collects for 300 ms after the frame, and a frame whole before the cut is voided as
that and not as "no frame". The run starts again from its first try, same seed, nothing else changed; the stopped
run's rows are kept, void, beside the counted ones.

## Results, 2026-12-22 (*measured*; `savedMs` *derived*)

Run as registered from `aaf86b43e` (page first pushed at `90cc3f746`), 180 tries, 00:44–00:58 UTC; rows
`claude/work-ledger:docs/queue/FILL-CUT-COST/rows-2026-12-22.jsonl.gz`, the log beside them, the table by
`python3 lab/fill-cut/summary.py`. Median [min … max] over the kept tries of each arm:

| cell | bytes | n | voids | received twice, B | re-dial → frame, ms | saved by an offset, ms |
| --- | --- | --- | --- | --- | --- | --- |
| 10M-40 | 30000 | 15 | 0 | 14299 [7149 … 28583] | 155.1 [153.6 … 197.8] | 10.7 [5.4 … 21.9] |
| 10M-40 | 262144 | 13 | 2 whole before the cut | 100534 [52859 … 234182] | 449.1 [370.2 … 482.3] | **106.3** [47.2 … 292.8] |
| 10M-40 | 1000000 | 15 | 0 | 422613 [171377 … 882568] | 1061.8 [994 … 1123.4] | **248.6** [7.8 … 743] |
| 10M-80 | 30000 | 15 | 0 | 11439 [7143 … 27155] | 276 [273.9 … 358.8] | 8.6 [5.2 … 21.1] |
| 10M-80 | 262144 | 15 | 0 | 162808 [30011 … 234173] | 553.1 [543.4 … 566.3] | **215.9** [24.3 … 283.1] |
| 10M-80 | 1000000 | 15 | 0 | 647939 [152813 … 954600] | 1213.1 [1137.3 … 1290.9] | **551.1** [0 … 910] |
| 50M-40 | 30000 | 13 | 2 whole before the cut | 21437 [14299 … 28583] | 132 [131.2 … 174.1] | 3.5 [2.4 … 4.2] |
| 50M-40 | 262144 | 15 | 0 | 112835 [44291 … 228468] | 197.2 [182.8 … 238.8] | 33.9 [7.2 … 61.1] |
| 50M-40 | 1000000 | 15 | 0 | 278414 [112829 … 695091] | 363.3 [324.7 … 454.2] | 59.8 [24.1 … 197.3] |
| 50M-80 | 30000 | 9 | 3 relay, 3 whole before the cut | 18587 [15729 … 27155] | 335.4 [252.9 … 336.4] | 5 [3.6 … 6.4] |
| 50M-80 | 262144 | 15 | 0 | 179951 [57143 … 237030] | 382.9 [368.2 … 459.9] | **100.5** [52.5 … 124.2] |
| 50M-80 | 1000000 | 15 | 0 | 626601 [165671 … 897713] | 634.1 [529.6 … 752.2] | **129.1** [53.1 … 417.2] |

Every kept try re-dialled once (by the 3 s stall) and got its frame whole; the stall itself is not in these
columns. "Received twice" runs above `u` × the frame because the cut lands a read or more after the threshold.

**Against the theory.** Not refuted by its own tests (no 30 kB arm over 100 ms; the 1 MB arms at 10 Mbit/s well
over), but §4's slow-start arithmetic under-predicted every 80 ms cell: 262 kB at 10M-80 saved 216 ms against
~65, 1 MB at 50M-80 129 against ~40. The rows show why in shape (*derived*, from the reads of the first 10M-80
262 kB try): the new session runs at the link's rate within about a round trip of its handshake, then stalls about a
round trip on a loss before the frame's tail, and a shorter transfer finishes before that stall. *Theory, not
tested:* the server's default controller is BBR (`server/src/main.rs`'s default), whose startup ramps faster than
the doubling from 12 000 B the arithmetic assumed, and overshoots a one-round-trip queue.

**Fixture checks.** Stream goodput from the new session's handshake to the frame's last byte, 1 MB arms, median
[min … max] Mbit/s: 10M-40 8.2 [8.1 … 8.8], 10M-80 7.8 [7.6 … 8.3], 50M-40 30.4 [24.5 … 36.3], 50M-80 17.8
[14.7 … 22.8] (*derived*): at 50 Mbit/s the transfer is still ramping when a 1 MB frame ends, so those cells test
the start of a session, not its rate. Three tries were void on the relay's own timing (p99 1.02–1.48 ms), all
30 kB at 50M-80.

### Verdict, by the registered rule

**Over 100 ms**, so the candidate goes to *Open* for a design, in **four of the twelve arms clearly** — 1 MB at
10M-40, 10M-80 and 50M-80, 262 kB at 10M-80 — and **two at the line** (262 kB at 10M-40, 106 ms; at 50M-80,
100.5 ms). Never on 30 kB frames (≤ 11 ms median in every cell), and not at 50M-40 for any size (≤ 60 ms).

*Scope:* one 4-core cloud container, headless Chromium, loopback through the single-threaded userspace relay (no
radio, no netem, no random loss: every loss is the relay's tail drop), random-byte frames of three sizes, one frame
asked at a time (not a fill), the cut at a byte fraction uniform on [0.1, 0.9], 9–15 kept tries an arm. The saving
is a counterfactual on the same try, not a built resume: a real offset re-ask would add its own bytes and code and
might meet different losses. Nothing here is a phone's time.

## For the owner, in plain words

When the network drops in the middle of a frame, the client today throws away the part of that frame it already
had and downloads the whole frame again. We measured how much time that wastes after the reconnect. For small
frames (about 30 kB, a CT slice) it is about 10 ms: not worth anything. For frames of a quarter to one megabyte it
is 0.1 to 0.55 s on slow (10 Mbit/s) or far (80 ms) links, and under 0.1 s on a fast, near one. That clears the
bar this question set (100 ms), so "continue a frame from where it stopped" stays on the list for a design. Two
things keep it small in practice: the client first needs about 3 seconds to notice the drop, which dwarfs this
saving, and it only matters for large frames on slow or distant links. If the 3-second notice gets shorter, this
saving becomes a larger share of the wait.
