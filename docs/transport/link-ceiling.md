# What each link allows: the floors beside what was measured (2026-12-11)

The question (the owner, 12-11): what each link makes possible, so that a measured gap says whether an improvement is worth
chasing and how big it is. For each relay form and each host profile, this page gives the **floor** of every metric the rows
time. The floor is the least time that metric can take on that link. Beside each floor it puts the medians already on the
ledger, as measured ÷ floor. A floor is **theory** (a model and its sources); each ratio is **derived**, from a measured
median and a floor. Nothing was run for this page. The numbers come from
[`../../lab/link-ceiling/floor.py`](../../lab/link-ceiling/floor.py) (`floor.py` gives the cells, `floor.py --grid` the grid),
and its output is committed beside it as `cells-1211.tsv` and `grid-1211.tsv`.

## 1 · The floor, at two levels

**The link's floor** (theory). The ideal sender keeps the queue empty, so the queue adds nothing. That leaves:

* one round trip, the ask's way up and the first byte's way down;
* the bytes over the rate the loss leaves, (1 − *p*) × rate. A lost packet's bytes cross again, so the bytes that arrive
  cross at that rate;
* the serialization of the first and last frame. This is part of the bytes term, so it is not counted twice.

Headers are left out: a 1 200 B datagram counts as 1 200 B of payload. That only lowers the floor.

**A real sender's floor** adds what any sender must pay to learn the link. Each term is sourced below and quoted verbatim:

* **A new window grows from the initial window.** "QUIC begins every connection in slow start with the congestion window
  set to an initial value. Endpoints SHOULD use an initial congestion window of ten times the maximum datagram size
  (max_datagram_size), while limiting the window to the larger of 14,720 bytes or twice the maximum datagram size." (RFC 9002
  §7.2). "While a sender is in slow start, the congestion window increases by the number of bytes acknowledged when each
  acknowledgment is processed. This results in exponential growth of the congestion window." (§7.3.1).
  * The initial window is the sender's own. The release before ranked streams runs quinn's Cubic (`cubic-restart`) at
    12 000 B; the release since RANKED-ADOPT runs quinn's BBR (`bbr`) at 240 000 B: "The default, BBR, starts at quinn's
    240 000 bytes, Cubic at its 12 000" (`server/src/transport/tuning.rs`, the test
    `the_initial_window_is_each_controller_s_unless_the_flag_sets_it`, `assert_eq!(start(TransportTuning::default()),
    240_000);`). quinn-proto 0.11.19: "`initial_window: K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE,`", the first
    200, the second 1 200 (`src/congestion/bbr/mod.rs`, `src/congestion.rs`, as LINK-CEILING-REVIEW quotes them). Each
    measured column takes its own sender's window (`floor.py`'s `SENDER`); a TCP cell takes Linux's below.
    *Corrected 2026-12-11 (LINK-CEILING-FIX, its review's B1)*: this line said "quinn's initial window is 12 000 B
    ([`link-profiles.md`](link-profiles.md) §2)" and the floors applied it to both columns, so every new-window floor
    after ranked streams was Cubic's and a measured X (DEEP103, 417 ms) sat under its floor (430).
  * BBR's start is paced, at 2.885 × window ÷ round trip (quinn's `K_DEFAULT_HIGH_GAIN`), about 47 Mbit/s at 117 ms, near
    the path's 53 (**theory**, LINK-CEILING-REVIEW). The model sends at the link's rate, which only lowers the floor.
  * The model doubles the window each round trip until it holds the bandwidth-delay product, then sends at the rate.
  * For TCP, "min (10*MSS, max (2*MSS, 14600))" (RFC 6928, (1)). The model takes Linux's 10 × 1 448 B = 14 480 B for the
    WebSocket and HTTP/2 cells' restarted figure (`if_restarted_ms`). *Corrected 2026-12-11 (LINK-CEILING-FIX, its review's m2)*: it said "though no cell here opens a
    TCP window", and those cells' restarted figure used QUIC's 12 000 B.
* **A handshake, when the dial is inside the clock.**
  * TLS gives QUIC "A full 1-RTT handshake, in which the client is able to send application data after one round trip"
    (RFC 9001 §2.1; *Corrected 2026-12-11 (LINK-CEILING-FIX, its review's n1)*: cited as §1).
  * The WebTransport session costs no further round trip: "The client MAY optimistically open unidirectional and
    bidirectional streams, as well as send datagrams, on a session for which it has sent the CONNECT request, even if it
    has not yet received the server's response to the request." (draft-ietf-webtrans-http3-14 §4).
  * So a cold ask costs 1 round trip more over QUIC. Over TCP with TLS 1.3 it costs 2: the "three-way handshake" (RFC 9293
    §3.5), then TLS's round trip.
* **One round trip for each repair.** "The RECOMMENDED initial value for the packet reordering threshold
  (kPacketThreshold) is 3" (RFC 9002 §6.1.1). A loss is only known once later packets are acknowledged, so its repair
  arrives at least one round trip after the packet it replaces.
  * Repairs inside a transfer overlap with new data. Only the last flight's repairs add time.
  * The model adds one round trip × P(a loss in the last flight). It applies the same to the repairs' own losses.
* **Not counted as the floor: a restart after a silence.** RFC 5681 §4.1: "When TCP has not received a segment for more than
  one retransmission timeout, cwnd is reduced to the value of the restart window (RW) before transmission begins. For the
  purposes of this standard, we define RW = min(IW,cwnd)." RFC 9002 §7.8 only allows it ("A sender MAY implement alternative
  mechanisms to update its congestion window after periods of underutilization").
  * A sender that keeps its window after a silence pays nothing, so the floor of an ask after a silence is the open
    window's.
  * The restarted window's time is printed beside it (`if_restarted_ms`).
  * Two measured asks come in below the restarted figure: W's frame 40 after 1 s on the host's path, 540 ms against
    1 026 ms. That is a **derived** sign that W does not restart from the initial window there.

Not in either floor:

* a reordering or pacing cost;
* the browser's own scheduling;
* decode and paint. These are the client's (§4).

## 2 · The links

| form | rate | round trip at rest | loss | queue | where |
| --- | --- | --- | --- | --- | --- |
| CLEAN | 90 Mbit/s | 2 ms | 0 | 300 packets | relay, `lab/ranked-deep-cause/run.mjs` |
| LTE | 50 | 38 | 0.1 % random | 3 300 packets (~0.79 s) | relay |
| LOSS | 20 | 40 | Gilbert-Elliott, mean 1 %, bursts of ~3.5 | 200 packets | relay |
| DEEP103 | 103 | 46 | 0 | 360 ms | relay |
| DEEP18 | 18 | 46 | 0 | 800 ms | relay |
| LONG | 50 | 300 | 0.1 % | 300 ms | relay (FRAME-SIZE-SCALE) |
| path | ~53 (UDP; one TCP flow ~47) | 114-161 by region | 0 at rest | the provider's | the lab host, [`evidence/host-ceiling.md`](evidence/host-ceiling.md) |
| `clean-40`, `loss1-40`, `loss3-40` | 40 | the path's | 0, 1 %, 3 % | 200 ms | profile on the host's egress, [`../design/lab-host.md`](../design/lab-host.md) §10 |
| `far-40` | 40 | the path's + 100 | 0 | 200 ms beyond the delay | profile |
| `lte-40` | 40 | the path's + 19 | 0.1 % | 0.77 s | profile |
| `deep-18` | 18 | the path's + 23 | 0 | 0.8 s | profile |

* The relay's delay is "ONE WAY and applies to each direction, so a round trip reads twice it"
  (`lab/scripts/link_impair.py`).
* A host profile's delay is on the server's egress alone, so it adds itself once to the round trip.
* The relay is one queue shared by the view's and the exact server's sessions and the page's TCP
  (READ-AHEAD-O1-REVIEW). That matters in §3, item 1.

**The grid** (theory) is `grid-1211.tsv`: every form and profile, at both ends of the path's round trip, against five
transfers of `dbts_b1`:

* a view frame, 464 166 B;
* a jump's coded group, two frames, 928 332 B;
* the window, frames 0-15, 7 378 024 B;
* an exact frame, 2 148 203 B;
* the whole view, 23 208 339 B.

For each it gives six floors: the link's; a warm sender's; a new window's and a cold one's (dial included), each under
`cubic-restart` (12 000 B) and under `bbr` (240 000 B). A sample, in ms, link / new window under Cubic / under BBR:

| transfer | `clean-40`@114 | `loss3-40`@114 | `far-40`@161 | LTE (relay) | DEEP18 (relay) |
| --- | --- | --- | --- | --- | --- |
| jump group | 300 / 832 / 384 | 305 / 994 / 545 | 447 / 1 861 / 825 | 187 / 324 / 194 | 459 / 563 / 459 |
| exact frame | 544 / 1 076 / 628 | 557 / 1 245 / 797 | 691 / 2 213 / 1 138 | 382 / 519 / 389 | 1 001 / 1 105 / 1 001 |
| window | 1 590 / 2 122 / 1 674 | 1 635 / 2 324 / 1 875 | 1 737 / 3 259 / 2 184 | 1 220 / 1 357 / 1 227 | 3 325 / 3 429 / 3 325 |

*Corrected 2026-12-11 (LINK-CEILING-FIX, its review's B1)*: the grid had one new-window and one cold column, Cubic's, while H2-ARM-RUN runs W under both
`bbr` and `cubic-restart`; the old sample's second figure is the Cubic one above. *Corrected 2026-12-11 (LINK-CEILING-FIX, its review's m3)*: `burst1-40` and
`policer-10` (`claude/h2-arm-build:docs/design/lab-host.md` §10) were left out unsaid; they are in the grid now, each by
the one parameter the model takes (`burst1-40` its mean loss, 1 %, so its floors sit near `loss1-40`'s; `policer-10` its
10 Mbit/s rate, not its 32 kB bucket's drops), so their real sender's floors are lower bounds.

No measured row has run under a host profile yet. H2-ARM-RUN, running now, is the first, and the grid is there to read it
against.

## 3 · Measured ÷ floor, and where the opportunity is

The full table is `cells-1211.tsv`: 54 cells, every median with its source line, each column against its own sender's
floor (before `cubic-restart`, after `bbr`; the TCP cells Linux's). *Corrected 2026-12-11 (LINK-CEILING-FIX, its review's M2)*: it said 49 cells, and
left out READ-AHEAD-O1's read-ahead arm and its window arm's X on CLEAN and LTE without saying; they are the six added. "Before" is the release with one shared
stream and `cubic-restart`. "After" is the release with ranked streams and `bbr`, today's (RANKED-ADOPT). What each clock
spans is from the harness code:

* **relay jumps**: from the slider's `input` to the target frame painted;
* **X**: from the `l` key to the exact frame painted;
* **host-path cells**: from the ask on a dialled session to the last byte in hand, with no decode. C0 alone has the dial
  inside its clock.

Each jump's bytes are its target's coded group from the key frame (groups of 8). They are counted at the mean view frame,
464 166 B (**derived**), because the group's own bytes were not read.

| cell | link floor | real sender's floor | before | after | before ÷ floor | after ÷ floor |
| --- | --- | --- | --- | --- | --- | --- |
| J1 jump, LOSS | 415 | 438 | 9 779 | 772 | 22.3 | 1.8 |
| J1 jump, LTE | 187 | 194 | 1 133 | 541 | 5.9 | 2.8 |
| J1 jump, DEEP18 | 459 | 459 | 3 179 | 729 | 6.9 | 1.6 |
| J1 jump, CLEAN | 85 | 85 | 603 | 589 | 7.1 | 7.0 |
| J3 jump, LOSS | 978 | 1 001 | 12 890 | 1 732 | 12.9 | 1.7 |
| J3 jump, DEEP18 | 1 077 | 1 077 | 3 406 | 1 389 | 3.2 | 1.3 |
| X exact after the fill, LOSS / DEEP18 / DEEP103 / LTE (new window) | 908 / 1 001 / 213 / 382 | Cubic 1 019 / 1 105 / 430 / 519; BBR 931 / 1 001 / 249 / 389 | 1 153 / 1 318 / 595 / 693 | 1 091 / 1 199 / 417 / 574 | 1.1 / 1.2 / 1.4 / 1.3 | 1.2 / 1.2 / **1.7** / 1.5 |
| X exact **during** the window's fill, LOSS / DEEP18 (READ-AHEAD-O1, window) | 908 / 1 001 | BBR 931 / 1 001 | | 2 624 / 2 318 | | **2.8 / 2.3** |
| the same, CLEAN / LTE | 193 / 382 | BBR 193 / 389 | | 363 / 638 | | 1.9 / 1.6 |
| the same under read-ahead, CLEAN / LTE / LOSS / DEEP18 (READ-AHEAD-O1, read-ahead) | 193 / 382 / 908 / 1 001 | BBR 193 / 389 / 931 / 1 001 | | 935 / 1 284 / 2 674 / 2 177 | | **4.8 / 3.3 / 2.9 / 2.2** |
| the same, on demand (no fill running), LOSS / DEEP18 | | BBR 931 / 1 001 | | 1 175 / 1 451 | | 1.3 / 1.45 |
| J1 jump `dbts_b_max` (619 KB frames), LOSS / LONG (FRAME-SIZE-SCALE) | 540 / 498 | 563 / 692 | 14 308 / 12 640 | 2 513 / 2 303 | 25.4 / 18.3 | **4.5 / 3.3** |
| C1x, W: exact ultrasound frame (77 593 B) on a never-used session, host path (run 1) | 129 | 357 (new window, Cubic) | 451 | | 1.3 (3.5 against the warm floor) | |
| C1x, nginx HTTP/3: the same frame on the page's warm connection (run 1) | 129 | 129 | 125 | | 1.0 | |
| C0 cold first frame (2.1 MB), W / nginx HTTP/3 (run 1) | 434 | 1 140 (dial and new window, Cubic) | 1 385 / 1 136 | | 1.2 / 1.0 | |
| C2a5 frame 40 after 5 s, W / WebSocket / HTTP/2 (TCP-WAYS-RUN run 2) | 467 | 467 | 506 / 969 / 1 106 | | 1.1 / **2.1 / 2.4** | |
| C2r DBT fill, frames 0-15 (34.3 MB), W (new window) / nginx (run 1) | 5 291 | 5 880 (Cubic) / 5 291 | 6 757 / 6 525 | | 1.15 / 1.2 | |

* **X after the fill is ×1.2-1.7 of the release's floor**, not ×1.1: DEEP103 ×1.7, LTE ×1.5, LOSS and DEEP18 ×1.2.
  *Corrected 2026-12-11 (LINK-CEILING-FIX, its review's B1)*: §3 said "X exact after the fill ×1.1"; that was against Cubic's floor, which DEEP103's 417 ms sat
  under (430, printed ×1.0).
* **C2r's W fill is timed on a new window** ("W, or WW: sessions dialled and ready first; then a fill",
  `claude/h3-host-build:lab/net-client/h3.mjs`), so its floor is 5 880 ms under Cubic and it is ×1.15. *Corrected 2026-12-11 (LINK-CEILING-FIX, its review's M1)*: it
  was labelled idle and set against 5 291 ms, ×1.3.
* **The host-path cells are H3-HOST-RUN's run 1** (`h3-fetch.md`; the TCP cells are TCP-WAYS-RUN's run 2). Run 2's nginx C0,
  1 087 ms, is under the 1 140 ms Cubic floor at 117 ms: run 2's own round trip was not read, and nginx's own initial window
  is taken as quinn Cubic's 12 000 B, not read (a floor a measurement beats, said so). *Corrected 2026-12-11 (LINK-CEILING-FIX, its review's m4)*: run 1 was unsaid.

**Where the opportunity is**, after ranked streams, largest first (sizes **derived**, measured − the release's floor, `bbr`):

1. **An exact frame asked while the view's bytes flow: 1.3-1.7 s, ×2.3-2.8 under the window, up to ×4.8 under
   read-ahead.** On LOSS and DEEP18 the exact ask waits 2.3-2.6 s when the window's fill is under way; under read-ahead it
   waits 0.9-2.7 s on every form, ×2.2-4.8 of its floor, the largest ratios on the ledger after ranked streams (CLEAN's
   part is partly decode, §4's ~200 ms). The same ask with no fill running waits 1.2-1.5 s, ×1.3-1.45 of its floor.
   *Corrected 2026-12-11 (LINK-CEILING-FIX, its review's B1, M2)*: this said "1.2-1.6 s, ×2.1-2.6" and "on demand ×1.2-1.3", against Cubic's floor, and left
   read-ahead out.
   * The floor keeps the queue empty. Here the view's bytes stand in the one bottleneck queue ahead of the exact session's
     ask and its answer (the relay's queue is shared, §2).
   * Ranking streams inside the view's session cannot reach this, because the exact frame comes from another session.
   * **A lever**, not tested: hold the view's fill, or slow it to below the rate, while an exact ask is in flight.
   * Its size on a radio is unmeasured. The relay's shared queue is the model of a phone's single radio queue (theory).
2. **Large frames on a lossy or long link: up to 1.6-2.0 s, ×3.3-4.5** (`dbts_b_max`'s J1 on LOSS and LONG, ranked streams
   with `bbr`).
   * The part that is the client's is unknown: no CLEAN cell of `dbts_b_max` gives its decode time. So this is an upper
     bound on the link's opportunity.
   * `dbts_b1` on LONG is at ×1.3.
**Measured on the release before ranked streams** (items 3-6: H3-HOST-RUN and TCP-WAYS-RUN, 12-10, W under
`cubic-restart`; not measured on today's release). *Corrected 2026-12-11 (LINK-CEILING-FIX, its review's B1)*: they were listed as left "after ranked
streams".

3. **A fresh session for a small ask: ~320 ms a frame, ×3.5 of the warm floor** (C1x, W against nginx).
   * Under Cubic the floor says a new window accounts for 228 ms of it (357 − 129, theory), since 77 593 B take three
     rounds from 12 000 B. Under the release's `bbr` the frame fits in the first 240 000 B window, so that term is 0
     (**theory**, not measured on the release).
   * H3-HOST-RUN-REVIEW: "C1x's gap is W's never-used session, by construction".
   * **The lever**: ask on a session whose window is open.
   * The C1f fill's smaller lead for nginx is not this. Its cause is untested (the review's B1 withdrew the initial window
     as the explanation).
4. **The TCP ways after a silence: 0.5-0.64 s, ×2.1-2.4** (C2a5), where W is at ×1.1. The theory is the kernel's restart
   after idle. TCP-IDLE-CHECK checks it by intervention.
5. **W's dial: ~250 ms** (C0, W ×1.2 against nginx ×1.0). W's dial was measured at 354-372 ms, timed to `ready`
   ("W's dial (`new WebTransport` to `ready`) 372 / 354 ms", `h3-fetch.md`). `ready` waits for the server's SETTINGS
   ("Clients MUST NOT attempt to establish WebTransport sessions until they have received the setting indicating
   WebTransport support from the server.", draft-ietf-webtrans-http3-14 §3.1) and resolves on the CONNECT's response: two
   round trips at least (**theory**). C0's gap against nginx stands: its ask rides the session URL. Its cause is not read
   here. *Corrected 2026-12-11 (LINK-CEILING-FIX, its review's m1)*: it said "about three round trips against the one that QUIC with an optimistic CONNECT
   needs".
6. **The 34 MB fill: ~0.9 s for W against its new-window floor (×1.15), ~1.2 s for nginx (×1.2).** Both servers fill
   at ~41-42 Mbit/s against the ~53 the path carries over UDP, and one TCP flow carries ~47. The path's own ceiling was
   read with a Python loop, so this gap is smaller than its uncertainty allows a claim on. *Corrected 2026-12-11 (LINK-CEILING-FIX, its review's M1)*: it said
   "~1.2-1.5 s, ×1.2-1.3", W against the open window's floor.

**What ranked streams with `bbr` already took.** The jump on LOSS went from ×22 to ×1.8, LTE from ×5.9 to ×2.8, and DEEP18
from ×6.9 to ×1.6. The largest gaps on the ledger are the release before ranked streams.

## 4 · Where the bound is the client, not counted

* **Every `dbts_b1` jump after ranked streams.**
  * On CLEAN the link's floor for J1 is 85 ms and the jump takes 589. The 504 ms beyond it is the container's decode of
    the group and its paint: a 4-vCPU container, software decode, headless Chromium (**derived**). J3's is 817 ms.
  * Add that to the link's floor on the other forms and every jump after ranked streams is at or under the sum: LTE J1 541
    against 698, LOSS 772 against 942, DEEP18 729 against 963, J3 within 0.7-1.0 of it. Decode overlaps the transfer, so
    the sum is an upper estimate.
  * The ×1.3-2.8 in §3's table is the client's, not a gap on the link. The phone's decode is not this container's
    ([`link-profiles.md`](link-profiles.md) §4).
* **X on CLEAN (×2.1)**: the decode of a 2.1 MB HTJ2K frame.
* **The relay rigs' fills** (`fillMs`):
  * their clock starts before the handshake and stops at decode and store;
  * on CLEAN and DEEP103 the container's decode binds them (~30 Mbit/s, RANKED-LEVERS);
  * the same CLEAN cell differs by ~1.4 s between two runs.
  * Not set against a floor.

## 5 · Not compared, and why

* **K, the refill after a jump at the fill's end.** The bytes it needs are not logged. The 8.25 MB the server wrote after
  the ask gives ratios under 1 (DEEP18 ×0.6), which shows that more was written than was needed.
* **The phone's cellular sitting.** Its rate and round trip per open were not extracted, so it has no floor. Its first
  picture and fill are timed from navigation, so page load is inside them.
* **The host profiles.** No row has run under one yet (§2's grid waits for H2-ARM-RUN).

## 6 · The wire floor: bytes sent against bytes that had to cross

The floor is every byte once, ×1.0 (**measured**, RANKED-ADOPT's rows, and FRAME-SIZE-SCALE's for `dbts_b_max`; ratios
**derived**):

* **`bbr` on LOSS, ranked streams.**
  * J3: 28.79 MB sent for 14.95 MB written, ×1.9, of which 13.55 MB were lost.
  * K: 25.21 MB sent for 19.41 MB written, ×1.3.
  * `dbts_b_max` J1: 30.60 MB sent, 14.71 MB lost.
  * The time is near the floor; the data is not. On a metered cellular plan this is the cost to weigh (RANKED-LEVERS-REVIEW
    M2: 4.2-17.4 MB lost in 14 of 30 `bbr` visits on LOSS).
* **The release before ranked streams on DEEP18.** J1 sent 13.68 MB for 11.00 MB written, ×1.24, the queue's overflow. Ranked
  streams with `bbr` lost nothing there.
* **Frames written ahead and thrown away after a jump** cross for nothing. That is 0.93 MB, two stale frames, in
  RANKED-DEEP-CAUSE.
* **No counter for the host path's runs.** H3-HOST-RUN and TCP-WAYS-RUN recorded no bytes on the wire.

## 7 · The whole-series fill's gap, split (FILL-GAP-SPLIT, 2026-12-11)

The question (the owner, 12-11): C2r, the 34.3 MB fill of `dbts_b1` frames 0-15 on the lab host's path, sits at ×1.15-1.3
of its floor. Is that worth chasing? Here the gap is split into parts, each sized in milliseconds from a source or a model.
Nothing was run. The model is [`../../lab/link-ceiling/fill_gap.py`](../../lab/link-ceiling/fill_gap.py), with
its output in `fill-gap-1211.txt` and its test in `fill_gap_test.py` (4 claims, 5 mutants killed). It is a fluid model that
goes one round at a time: a Cubic sender with quinn's and nginx's constants, against a cap that drops what overflows a queue.

**The measured gaps** (**derived**: the median − the link's floor, which is the round trip plus the bytes at 53 Mbit/s; the
round trip is the run's lowest TCP connect, 128 and 117 ms for H3-HOST-RUN, 188 and 146 for TCP-WAYS-RUN):

| fill | run 1 | run 2 |
| --- | --- | --- |
| W, quinn, `cubic-restart` (H3-HOST-RUN) | 6 757 − 5 302 = 1 455 ms (×1.27) | 6 668 − 5 291 = 1 377 ms (×1.26) |
| S, nginx HTTP/3 (H3-HOST-RUN) | 6 525 − 5 302 = 1 223 ms (×1.23) | 6 603 − 5 291 = 1 312 ms (×1.25) |
| H2, nginx over TCP (TCP-WAYS-RUN) | 6 587 − 5 362 = 1 225 ms (×1.23) | 6 051 − 5 320 = 731 ms (×1.14) |
| WS, the WebSocket through nginx's 443 (TCP-WAYS-RUN) | 6 764 − 5 362 = 1 402 ms (×1.26) | 6 384 − 5 320 = 1 064 ms (×1.20) |
| W, quinn, `cubic-restart` (TCP-WAYS-RUN) | 6 979 − 5 362 = 1 617 ms (×1.30) | 6 717 − 5 320 = 1 397 ms (×1.26) |

*Corrected 2026-12-11 (FILL-GAP-SPLIT-FIX, M1)*: the last row was left out; its medians are `h3-fetch.md` line 191's.

**What both QUIC senders are** (sourced, read in each stack's source):

* **Both run Cubic, cut to 0.7 on a loss, and neither has HyStart.** quinn-proto 0.11.19, `src/congestion/cubic.rs`:
  "`const BETA_CUBIC: f64 = 0.7;`", "`ssthresh: u64::MAX,`", and in slow start "`self.window += bytes;`". So slow start
  ends only on a loss. nginx 1.29.8, `src/event/quic/ngx_event_quic_ack.c`: "`#define NGX_QUIC_CUBIC_BETA 7`", and
  "`if (cg->window < cg->ssthresh) { cg->window += f->plen;`". *Corrected 2026-12-11 (FILL-GAP-SPLIT-FIX, m1)*: nginx cuts the bytes in flight, not the
  window: "`cg->ssthresh = cg->in_flight * NGX_QUIC_CUBIC_BETA / 10;`" (line 909). The factor is the same; its base is not.
* **Both start at 12 000 B.** nginx's `ngx_event_quic.c`: "`qc->congestion.window = ngx_min(10 * NGX_QUIC_MIN_INITIAL_SIZE,
  ngx_max(2 * NGX_QUIC_MIN_INITIAL_SIZE, 14720));`", with `NGX_QUIC_MIN_INITIAL_SIZE` 1200. For W, see §1.
* **quinn paces; nginx does not.** quinn's `src/connection/pacing.rs`: "A simple token-bucket pacer ... The bucket refills at a
  rate slightly faster than one congestion window per RTT". nginx's QUIC source has no pacer.
* **nginx keeps its window through a silence; W's `cubic-restart` restarts only after an outage.** nginx's
  `ngx_quic_congestion_idle`: "`/* RFC 9438, 5.8. Behavior for Application-Limited Flows */`" moves Cubic's epoch and leaves
  the window alone. For `cubic-restart`, see `server/src/transport/restart.rs`.
* **Linux TCP differs** (H2, WS). Its Cubic has HyStart and its own initial window of 14 480 B (§1), and the host's `fq`
  qdisc paces it. That HyStart is on in the host's kernel is **not read** (TCP-WAYS-RUN printed `cubic` only).

**The parts**, W first, both runs, in ms:

| part | size | label | a lever, and what it would gain |
| --- | --- | --- | --- |
| 1. QUIC and UDP headers | 93-183 | theory | Datagrams of 1 452 B rather than 1 200 B save ~70-90. quinn already searches up to 1 452: "Defaults to 1452" (`config/transport.rs`, `MtuDiscoveryConfig::upper_bound`). Whether it reached that size on this path is **not read**. |
| 2. Slow start from 12 000 B | 585 (run 2), 658-662 (run 1) | theory, `floor.py` | BBR's 240 000 B leaves ~125-150 (`floor.py`'s `bbr` new window, 5 416 and 5 449 ms). The release already runs `bbr` (RANKED-ADOPT). It has **not been measured** on this path. |
| 3. The residual: the measured gap − the round trip − parts 1 and 2 | 592-665 (H3-HOST-RUN), 338-481 (TCP-WAYS-RUN); the model's exit repair and time below the cap, 98-592 | derived; the model is theory | Covered below the table. Either an exit that does not overshoot (HyStart++, RFC 9406, which neither quinn nor nginx has), or a controller that does not cut on a loss (`bbr`). |
| 4. ACKs | ~0, at most ~0.1 | theory | Not modelled. Chromium acknowledges every second packet for the first 100, then every tenth or after min(25 ms, ¼ of the least round trip). See quiche's `quic_received_packet_manager.cc` `GetMaxAckDelay` and `quic_constants.h`: "`kMinReceivedBeforeAckDecimation = 100`", "`kMaxRetransmittablePacketsBeforeAck = 10`", "`kDefaultPeerDelayedAckTimeMs = 25`". That is quiche's main branch, not Chromium 141's copy. Slow start counts bytes, not ACKs, so a decimated ACK delays growth by at most one ACK delay a round. |
| 5. Pacing | ~0 on the fill | theory | quinn's pacer refills faster than a window per round trip, so it does not slow a long transfer. It can only move where losses fall. On this fill, unpaced S is not slower than W. |
| 6. The floor's own uncertainty | ±~50 | derived | HOST-CEILING's spread is 52.47-53.16 Mbit/s. Its tool is a Python loop of 1 200 B UDP datagrams at constant rates. It read four runs on 12-09 from westus3, southcentralus and us-east-1. H3-HOST-RUN's runners were eastus3 and eastus2, a day later, and the cap was not read in the same run. |
| 7. Left unexplained | not separable from part 3 by these rows | — | none |

*Corrected 2026-12-11 (FILL-GAP-SPLIT-FIX, B1, M1, m2)*: part 3 read "The exit and what follows, at ~0.9 of the cap | ~600-700, or the model's 100-620",
and part 7 "~0 within the band above". Part 3 is what the subtraction leaves, so part 7 is zero by construction, not a
finding. The model's 0.25-1 BDP rows give 98-592 ms, not 100-620.

**Part 3, how it is sized.** It is a residual (**derived**); the one independent reading, the model, does not match it.
*Corrected 2026-12-11 (FILL-GAP-SPLIT-FIX, B1)*: this said "Two readings agree."

* **The rate after slow start.** Take away the round trip, parts 1 and 2, and the bytes left came in at **46.7-47.4 Mbit/s for
  W in both runs** (**derived**). That is one Linux TCP flow's steady rate on this path, 46.85 Mbit/s, the median of 8 tests
  (HOST-CEILING, **measured**). It is ~0.9 of the ~52 a flow carries under the cap after its headers. H2 in run 2 did the same
  over the whole fill: 46.4 Mbit/s from the ask. It came in under its own new-window floor (6 051 against 6 064 ms), so its
  window was already open (**derived**). So once a loss-based flow is past its start, it runs ~10 % under the cap on this path,
  W's and Linux's alike. Over 5.2 s of bytes that is ~0.5-0.6 s.
  *Corrected 2026-12-11 (FILL-GAP-SPLIT-FIX, M1, m3, m4)*: over all four W runs the residual is 338-665 ms, 5-10 % of the fill: TCP-WAYS-RUN's W
  (6 979 / 6 717 ms) leaves 338-407 and 412-481 ms, at 0.94 and 0.93 of the goodput cap. The 46.7-47.4 Mbit/s had W's
  headers taken out and TCP's 46.85 has them in; on TCP's footing W's is 45.9-46.0, still ~0.9. "W's and Linux's alike"
  rests on HOST-CEILING's one flow alone: after a start of 12 000 B or more, the H2 and WS fills ran at 0.98-1.05 of the cap
  (`docs/queue/FILL-GAP-SPLIT-REVIEW/recompute-out.txt`), so either their windows were open or they ran nearer the cap than W.
  These rows do not tell which.
* **The model** (theory). A sender with no HyStart doubles its window until the queue overflows, and loses that round's
  excess. Repairing it costs ~50-590 ms. The cut to 0.7 then leaves the window under the path's bandwidth-delay product for a
  while, about 0-230 ms here, or ~1 s if the queue holds nothing.
  * The provider's queue is **not known**, so the model sweeps 0-1 bandwidth-delay product.
  * With a queue of 0.25-1 it gives 6 068-6 735 ms against the measured 6 668-6 757. With no queue it gives 7 099-7 485, slower
    than any run, so the path holds some queue (**theory**).
  * **It misses.** At 0.25-1 BDP it leaves 22-531 ms of W's run 1 and 123-600 ms of run 2 unexplained. At those depths it puts
    part 3 in the exit's repair, with 0-226 ms below the cap. The ~1 s below the cap is its no-queue case, which it rules out.
    So the model does not say that the time goes to running under the cap (**theory**, `fill-gap-1211.txt`).

**S, nginx**: its parts are W's, by its source, but for the base of its cut (m1 above). Its window at C2r's start is **not read**: its connection had carried the page
and the earlier cells, and nginx keeps a window through a silence. So part 2 is 0-660 ms for S, and S's lead of 1.7-4.0 %
(H3-HOST-RUN, not held by the rule) fits inside that range. Nothing here tells S's start from W's.

**Before and after ranked streams with `bbr`.** Every row above is the release before, W under `cubic-restart`. After
(**theory**, provisional):

* Part 2 falls to ~125-150 ms (BBR's 240 000 B).
* Part 3 changes kind. BBR does not cut on a loss, so there is no sawtooth under the cap. Instead it pays for its startup: at
  2.885 × the estimate, the queue fills and spills at a cap. Then comes the drain, and a ProbeRTT of at least 200 ms once 10 s
  have passed without one ("`Duration::from_secs(10)`", "`K_PROBE_RTT_TIME: Duration = Duration::from_millis(200)`", quinn's
  `src/congestion/bbr/mod.rs`). A 6.6 s fill on a session older than 10 s can take one.
* On the relay's LOSS form, `bbr` sent ×1.3-1.9 the bytes (§6).
* **No row has measured C2r under `bbr` on this path.** H2-ARM-RUN, the first, has its group A lost, withheld or cut so far
  (its status file), and its group B runs under the 1 % and 3 % loss profiles at 40 Mbit/s, not the bare path. The "after"
  column waits for it, or for H2-ARM-EXT.

**Is it worth chasing?**

* With the release's `bbr` start, the gap left is parts 1 and 3 and BBR's ~125-150 ms start: ~0.56-1.0 s over a link
  floor of 5.3 s, ×1.11-1.19 (**derived** from theory). Part 3 is 0.34-0.67 s of it, its cause not pinned.
  *Corrected 2026-12-11 (FILL-GAP-SPLIT-FIX, M1)*: this said "~0.8-1.0 s", "×1.15-1.19" and "~0.6-0.7 s", from H3-HOST-RUN's W alone.
* Part 1 does not go away. A larger datagram is at most ~0.1 s.
* Part 3 is the one lever: 5-10 % of a whole-series download (*Corrected 2026-12-11 (FILL-GAP-SPLIT-FIX, M1)*: "about 10 %") on a link where a loss-based controller sits under a cap.
  The release's `bbr` may already take it, or may give it back through its startup and ProbeRTT. Only a run tells which.
* **What would decide it**: C2r with W under `bbr` against `cubic-restart`, with the server's `stats` on. HOST-SERVER-STATS
  records each session's RTT, window and losses, which would measure part 3 rather than infer it. Read the cap in the same
  run (part 6).

**Fixtures and limits.** `dbts_b1` frames 0-15, 34 277 351 B, one range. The rows: H3-HOST-RUN's two runs (Azure eastus3 and
eastus2, 16 rounds each) and TCP-WAYS-RUN's two (AWS us-west-2, Azure eastus). GitHub-hosted 4-vCPU runners, headless
Chromium 141, the lab host's 2 vCPU. The path carries ~53 Mbit/s, and nothing here claims past it. Bound: the link (no
`RcvbufErrors` rose in those runs).

The model's limits:

* one flow, fluid, one round at a time;
* the cap as a hard drop past a queue, its depth swept;
* no pacing, no ACK timing;
* Cubic's growth taken whole each round;
* the cut applied once per round.

Not read: the server's window, losses or datagram size in any of these runs; HyStart on the host; S's and H2's windows at the
fill's start; the cap in the runs' regions on the runs' evenings.


## Fixtures and limits

**Fixtures.**

* `dbts_b1`: 50 frames; the view at Q 8 G 8 is 23 208 339 B, the exact 107 410 134 B.
* `dbts_b_max-q8-g8`: 53 frames, 32.8 MB.
* `usb_cine`: exact frame 37, 77 593 B; its view is 466 786 B.
* The exact totals of `usb_cine` and `dbts_b_max` were not found.

**Clients.**

* The relay rows: one 4-vCPU cloud container, headless Chromium, software decode, 4-8 rounds an arm.
* The host-path rows: GitHub-hosted 4-vCPU runners, two runs each, one evening.
* The path carries ~53 Mbit/s, and no claim is made past it.
* No phone, no radio.

**The model.**

* Mean frame bytes stand for a group's bytes.
* The round trip of a host-path cell is the lowest TCP connect its run reports: 117 ms for H3-HOST-RUN, 146 for TCP-WAYS
  run 2. *Corrected 2026-12-11 (FILL-GAP-SPLIT)*: 117 ms is H3-HOST-RUN's run 2; its run 1, whose medians §3 uses, reports
  128 ms (§7).
* X's pressed frame is taken as frame 0 by reading `run.mjs`, which does not name it.
* The initial window is the controller's from the release's test and quinn's source, not read from a run; BBR's paced start
  is modelled at the link's rate. nginx's own HTTP/3 window is not read: its cells take quinn Cubic's 12 000 B.
* Whether the view's window counts as warm or idle for the page's nginx connection is not known. C1f nginx lies between its
  two floors, 188 and 717 ms.

**What was not read.** The phone's rows per open; any row under a host profile.

## For the owner, in plain words

A link has a speed limit, a distance and a loss rate. These set the least time any server could take to deliver a picture,
however clever it is.

**What an ideal server pays:**

* **The round trip.** Your ask has to reach the server and the first byte has to come back.
* **The bytes.** They pass at the link's rate, a little slower when packets are lost and sent again.
* **No queue.** The ideal server never lets bytes pile up in the network's queue, so the queue costs it nothing.

**What a real server pays on top:**

* **Learning the link.** It cannot know the speed in advance. It starts with a first window and doubles it every round
  trip, which costs a few round trips on a far or fast link. How big the first window is depends on the controller: the
  old one (Cubic) started at 12 kB, today's (BBR) starts at 240 kB, so today a small frame needs no doubling at all.
* **A handshake.** It shakes hands once when the connection opens.
* **Repairs.** A lost packet costs one more round trip to repair when it is among the last ones.

**Why the queue matters after a jump.** A real server that sends faster than the link drains fills the queue. Everything
asked afterwards waits behind those bytes. A jump or an exact frame is an ask made while the queue is full, so it pays for
the whole queue. That is the difference between ×1.3 and ×2.8 for an exact frame asked with or without the window's fill
running.

**What this shows today:**

* Ranked streams with BBR brought the jumps from up to 22 times the floor down to within the container's own decoding time.
  On those cells the link has little left to give.
* **What is left, largest first:**
  1. an exact frame asked while the view's bytes still flow, which waits 1.3-1.7 s behind them, and up to about five
     times its floor under read-ahead;
  2. very large frames on a lossy or far link, up to ~2 s, part of it perhaps decoding.
* **Measured on the old release only** (Cubic, before ranked streams), so not yet known for today's:
  1. a fresh connection for a small ultrasound frame, ~0.3 s; BBR's larger first window may already remove most of it
     (theory);
  2. the WebSocket and HTTP/2 fallbacks after a silence, ~0.5 s;
  3. our dial, ~0.25 s.
* *Corrected 2026-12-11 (LINK-CEILING-FIX, its review's B1 and M2)*: this list said the exact frame waits "1.2-1.6 s", left read-ahead out, and listed the fresh connection,
  the fallbacks and the dial among what is left today; they were measured on the release before it.
* BBR also sends up to twice the bytes on the lossy relay form. The time is good; the data is not.

**The whole-series download (§7, FILL-GAP-SPLIT).** On the lab host's link, downloading a 34 MB series takes about 1.4-1.6 s
more than the link's floor of 5.3 s in our server, and 1.2-1.3 s in stock nginx. It splits into three parts:

* **Packet labels**, ~0.1-0.2 s. Every packet carries a few dozen bytes of addressing and encryption. That cost stays.
* **The start**, ~0.6 s. The old controller began at 12 kB and doubled each round trip. Today's controller, BBR, begins at
  240 kB, which should cut this to ~0.15 s.
* **What is left**, ~0.34-0.67 s over four runs of ours. It is what remains once the first two are subtracted, so it is not
  measured, and its cause is not pinned. The old controller learns the limit by overflowing it. The page's simulation puts
  most of this time in repairing the packets lost at that overflow, not in running slow afterwards, and it explains 0.0-0.6 s
  less than was measured.

So what is worth chasing is the last part, 5-10 % of the download. BBR may already
remove it, or may spend it on its own start-up and its periodic pause. Only a run of today's release on this link, with the
server's counters on, will tell.

*Corrected 2026-12-11 (FILL-GAP-SPLIT-FIX, its review's B1 and M1)*: the third item read "**Running below the link's limit**, ~0.6 s. The old
controller learns the limit by overflowing it, then backs off by 30 % and climbs back slowly. So it averages about 90 % of
the link. A single TCP flow on the same link does exactly the same." and the next paragraph began "Nothing is left
unexplained." and said "about a tenth"; the first lines said "about 1.3-1.5 s" and "Three things make up almost all of it". The third part was a remainder, so "nothing left" was automatic; the simulation
does not support the 90 % mechanism; and two runs of ours were left out.
