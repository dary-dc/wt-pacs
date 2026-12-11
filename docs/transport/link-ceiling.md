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
  run 2.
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
