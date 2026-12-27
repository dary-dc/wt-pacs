# Sitting C, restated: what only this phone can say about its links

Written 2026-12-26 by PHONE-SITTING-C-RESTATED, from CONTROLLER-DECISION §7 (`docs/queue/CONTROLLER-DECISION/page.md`, ledger
`f3b0c56d9`) and its review. It **replaces** §Sitting C of `docs/queue/PHONE-SHORT-SITTING/page.md` (pre-registered at
`7e71ee8c4`, rule `3d48a6e8f`), whose decision between `bbr`, `cubic-restart` and `bbr-bound` no longer decides anything:
the release is to start with `cubic-restart` on the evidence on file, before any phone (the decision's first line, the
change the owner's). **Nothing here was run.** No time, port or device is named: the coordinating session asks the owner.
Labels: *source* (S, quoted or pinned at its page), *measured* (M, a row named), *derived* (D), *theory*.
This page is the pre-registration: pushed before any row, its commit cited by them.
*Corrected in place 2026-12-26 by PHONE-SITTING-C-RESTATED-FIX* (`docs/queue/PHONE-SITTING-C-RESTATED-REVIEW/findings.md`:
B1, the candidate's rule whole and fact 1 as two counts; B2, fact 3's quiet sample; m1–m5). The arms and the reversal of
§7 hold. The rows cite this correction's commit, not `ce199fb37`.

## Restated 2026-12-27 by CONTROLLERS-SAME-START: `bbr-bound` against `bbr`

*This section is the sitting now; the sections below it are kept as written for their three facts, read only if a `cubic-restart` arm
returns.* CONTROLLERS-SAME-START (`docs/queue/CONTROLLERS-SAME-START/page.md`, measured on one cloud container, not a phone) sends two arms
here: **`--congestion bbr-bound --initial-window-bytes 240000`** (8 reads lost of 64 in the lab) and **`--congestion bbr --initial-window-bytes
240000`** (11). Nothing here was run; no time, port or device is named.

*Decision.* Which of the two the demo runs on a phone's own links. Outcomes: one loses a read on either link by the rule below, the other is the demo's;
neither loses, `bbr-bound` stays (it lost fewer in the lab); each loses one, the owner weighs them, the page names where each lost.

*Arms and opens.* Two servers on the host, one per arm, the same build (`claude/release-next` `edf816bd5`'s, or the release's if it holds the same
transport), each proved by its banner. The product's viewer on `dbts_a1`'s exact series, the tool's cell C as §Opens says (a **jump** open: first
picture, slice 40 asked at once, then the fill; a **read** open: on-demand, a step every 937 ms), both origins in each pair, the order from the seed.
*Mobile first* (Wi-Fi off by hand, seed 20261227), *then Wi-Fi* (`--wifi`, seed 20261228). **6 pairs a half**, the fewest the rule can judge; one
warm-up of each origin a half, not counted.

*Reads and rule* (the lab protocol's, unchanged): first picture, jump wait, fill, steps on time and the wait at the read's stop. An arm loses a read
when its median paired difference is past the lab's bar (first picture 5 % and 27 ms; jump and stop 8.3 % and 61 ms; fill 3.3 % and 138 ms; steps 1)
and it is worse in at least 5 of 6 pairs. *Predicted (from the lab, theory for a phone):* a tie on Wi-Fi; on mobile data `bbr-bound` ahead on the jump
only if the carrier's path loses more than 2 % in a round (lab `l05`), else a tie.

*Time, derived:* a jump open 30–40 s, a read open about 65 s; a half 2 × 6 × (40 + 65) + 2 × 105 ≈ 1 470 s ≈ 25 min; **about 60 min with the
hold, two servers, checks and the Wi-Fi switch, at most 75.** *Mobile data, derived, upper:* 2 × 7 × (89 + 69) MB ≈ **2.2 GB**, bound by
`--most-mb 2250`; Wi-Fi spends none.

*Commands:* as §Commands below with two origins in place of one:
`O="--origin bbr-bound=https://$LAB:$PORT_BB --origin bbr=https://$LAB:$PORT_B"`, `--cells C --pairs 6`, the seeds above, `--most-mb 2250` on the
mobile half; no `WTPACS_CC_TRACE`. Read with `controllers.py` for F, J, R. *Limits:* one phone, one carrier, one home Wi-Fi, stationary; one series.

## The decision

Not which controller ships (decided without a phone), but **what the controller of the product after must withstand on a
phone's own links**: the three facts `docs/transport/links-and-needs.md` §Only a measurement (on `claude/links-and-needs`,
PR 950) names, each read at the server under `cubic-restart`:

1. **The loss mix:** congestion events that met a queue against those that met none, and the loss rate per path row.
2. **The rate's falls:** how often, how far and how long the delivery rate falls during a fill, and how deep the buffer is.
3. **The delay's noise when the page asks little:** round-trip samples of packets sent with little in flight (the quiet
   sample, §What each fact is read from).

Each settles a weight in the decision's least set of five properties (`links-and-needs.md` §The least set): fact 1
property 2 (loss response no larger than the loss) and whether the loss-based family stays; fact 2 property 4 (a fall
found without loss in bounded time) and property 1 (queue bounded by the sender's own estimate); fact 3 whether a delay
signal (Copa's, BBR's minimum-RTT filter, the candidate's own classifier) holds when the page is quiet. No other source
gives them for this phone today: the one phone run on file (2026-11-11, `docs/phone-rows/README.md`) read fact 1 on Wi-Fi
to a laptop on the LAN only; LINKS-FROM-RECORDINGS' recordings are others' phones, saturated downlinks, rate without buffer.
So C is **kept, not withdrawn**.

## Arms: `cubic-restart` alone

* **`cubic-restart`**, the release's start, at the product's flags (B13's or B14's `--congestion cubic-restart`).
* **The candidate (`cubic-classify-bound`) is not an arm, at any state of K3.** *Source, its rule whole*
  (`server/src/transport/bounded_classify.rs` on `claude/controller-candidate` at `d003f2b47`): it skips `cubic-restart`'s
  cut only where `if !persistent && lost_bytes > 0 && self.met_no_queue() && !self.round_over_bound() { return; }`, after
  `self.round_lost += lost_bytes;` (the event's own bytes counted), with
  * `met_no_queue`: "`!self.min_rtt.is_zero() && self.rtt_latest < self.min_rtt + queue_threshold(self.min_rtt)`",
    `rtt_latest` "`now − sent` of the last packet acknowledged";
  * `queue_threshold`, q*: "`(min_rtt / 8).clamp(Duration::from_millis(4), Duration::from_millis(16))`" (RFC 9406 §4.2's
    `RttThresh`): 4 ms under a 32 ms min RTT, 16 ms over 128 ms;
  * `round_over_bound`: "`self.round_lost as f64 > self.round_in_flight as f64 * LOSS_THRESH`", `LOSS_THRESH` 0.02; "A
    round ends with the first acknowledgement of a packet sent after it began", and `note_end_acks` then takes the batch's
    `in_flight` as the new round's and sets its lost bytes to 0.

  So persistent congestion and an ECN mark (quinn's event with no bytes lost) always cut, and a no-queue loss cuts too once
  its round has lost more than 2 % of the round's starting in-flight. The loss trace records per event the same round trip
  (`rtt_latest_us`, "`now − sent` of the last packet acknowledged before the event, ack delay included",
  `server/telemetry/src/cc_trace.rs` at `9c7399ff8`), `min_rtt_us`, `persistent` and `lost_bytes`, but not the round. So
  fact 1 is **two counts** (§What each fact is read from): the **upper bound**, events not persistent, with `lost_bytes` > 0
  `min_rtt_us` > 0 (the candidate's `!self.min_rtt.is_zero()`: before the first acknowledgement both are zero; *added
  2026-12-26*, M3, as `link_facts.py` reads it) and `rtt_latest_us < min_rtt_us + q*`; and the **estimate**, those of them whose round's lost bytes stayed within 2 %
  (*derived, approximate*: the round rebuilt from the CC rows). *Theory, their limit:* both count `cubic-restart`'s events;
  after a cut the candidate would have skipped, its window, in-flight and later events differ, so only the first such event
  of a fill is the candidate's own, and that up to the round's approximation. A paired arm would spend half the sitting to
  see a difference fact 1 already sizes; where the estimate is large, a paired sitting is written then (§What each result
  leads to). This reverses the decision's §7 "`cubic-restart` and the candidate, once K3 holds", for that reason; the
  review held it, subject to B1.
* `bbr` and `bbr-bound`: withdrawn (the decision §7: their outcome decides nothing).

## Opens, order, budget

The product's viewer on `dbts_a1`'s exact series (56 frames, ≈ 69 MB, 1.23 MB a frame), one server alone on the host, one
page origin. Two kinds of open, interleaved in pairs, each pair's order drawn from the seed:

* **fill**: cell C's arm as written (`delivery=exact`, slice 40 asked the moment the first picture shows, then the fill):
  the sender window-limited for most of the fill, so facts 1 and 2. Measures as cell C's (F, J, R), quoted for
  `cubic-restart` alone, against nothing.
* **read**: preset *on-demand*, one step every 937 ms through the series (cell S's `f937`, no switch): each step's frame
  then a quiet, so each step starts with little in flight: fact 3, and fact 1 at low load.

**Mobile first** (Wi-Fi off by hand, seed 20261226), **then Wi-Fi** (`--wifi`, seed 20261227): the unknown link first, so a
sitting cut short keeps it. 8 pairs a half; one warm-up of each kind a half, not counted.

*Time, derived:* a fill open 30–40 s (the page, 69 MB at 20–50 Mbit/s, the tab, the 5 s gap: the old §Sitting C's
figure); a read open about 65 s (56 × 0.937 s, the page, the gap). A half: 8 × 40 + 8 × 65 + 105 = 945 s ≈ 16 min; two
halves 32 min. With the hold, one server, its checks, the clocks, Wi-Fi off and on, and the end, about 25–30 min
(*assumption:* the old section's 90 min held 40–52 min of opens for three servers). **About 60 min, at most 75.**

*Mobile data, derived, upper:* fill opens 9 × (69 MB + the jump's 29 % written twice, sent-bytes §9) ≈ 9 × 89 = 0.80 GB;
read opens 9 × 69 = 0.62 GB; **about 1.4 GB**, bound by `--most-mb 1450`, which starts no open past it (the counter
misses the pages and failed opens: README §The data budget). Wi-Fi spends none. The seven sittings' total moves from 13.9
to about 11.8 GB of the 25 (D: 13.9 − 3.5 + 1.4).

## What each fact is read from, and the image each needs

| fact | read from (per open, its sessions by `controllers.py`'s clock rule) | field exists in |
| --- | --- | --- |
| 1, mix | `WTPACS_LOSS_TRACE`: per event `rtt_latest_us − min_rtt_us` against q* (clamped 4–16 ms): the upper bound; of those, the events within the round's 2 % (the round from `WTPACS_CC_TRACE` rows, below): the estimate. Path rows' `lost_packets` ÷ `sent_packets`: a loss rate per 250 ms row, *derived*; a row is not a round trip (a round on mobile is 17–1 879 ms, S). The fraction `lost_packets ÷ sent_packets` is per packet and needs no scaling; a per-round figure is the count, `lost_packets × rtt_us ÷ 250 ms` (lost packets a round trip), labelled derived, as `link_facts.py` reads it (*corrected 2026-12-26*, M2: this scaled the rate) | **B13** (the estimate's round: B13's `in_flight`, `lost`, `srtt_us`; B14's `rtt_latest_us` closer) |
| 2, buffer | `WTPACS_LOSS_TRACE`: the largest `rtt_latest_us − min_rtt_us` at an event met by a queue, in ms and × the rate in bytes | **B13** |
| 2, falls | `WTPACS_CC_TRACE` rows, one per batch of acknowledgements: `delivered` over one `srtt_us` while the queue `srtt_us − min_rtt_us` of the same row is ≥ q* | **B13** has `delivered`, `srtt_us`, `min_rtt_us`; it needs the CC trace set, not B14's fields |
| 3, noise | `WTPACS_CC_TRACE` rows of the read opens that are **quiet samples** (below): `rtt_latest_us − min_rtt_us`; each 10 s window's own minimum against the session's; wakes apart | per batch, the last acknowledged packet's `rtt_latest_us` and its `in_flight_at_send`: **missing** (B14) |

*m1, corrected:* the review said the falls need B14; their definition reads no field B13 lacks, so B13 gives facts 1 and 2
once `WTPACS_CC_TRACE` is set, and only fact 3 needs B14.

*The round, derived and approximate (fact 1's estimate).* quinn writes a batch's row at `on_end_acks` before it declares
that batch's losses (`detect_lost_packets` follows `on_end_acks` in `on_ack_received`, quinn-proto 0.11.19
`src/connection/mod.rs`, S), and the row's `t_us` and the event's `now_ns` are on different clocks; so an event joins its
connection's rows by bytes: it follows the last row whose cumulative `lost` is under the running sum of the events'
`lost_bytes` through it. The first round starts at the connection's first row; a round started at row s ends at the first
later row whose last acknowledged packet was sent at or after s, `t_us − rtt_latest_us ≥ t_us(s)` (B14), or on B13 the
first row at least `srtt_us(s)` after s. A round's in-flight is its start row's `in_flight` (the value `note_end_acks`
takes from the same `on_end_acks`); an event is within the bound when its round's `lost_bytes` through it are at most 2 %
of that. Limits: the candidate's round ends on any acknowledgement of a batch, the row shows the batch's last; on B13 srtt
stands for the round trip; an open whose last row's `lost` differs from its events' sum gives the upper bound only.

*The quiet sample (fact 3).* A read step sends a 1.23 MB frame, then nothing, so the samples taken while application-limited
are the frame's last packets', which crossed the queue the frame's own burst built (*theory*, the review's B2). A sample
counts as quiet only when its packet was sent with **at most one initial window in flight**: `in_flight_at_send` ≤
12 000 B, quinn's Cubic default ("`14720.clamp(2 * BASE_DATAGRAM_SIZE, 10 * BASE_DATAGRAM_SIZE)`", `BASE_DATAGRAM_SIZE`
1200, quinn-proto 0.11.19, S; the product sets none unless `initial_window` is given). The row's own `in_flight` (after
the batch) cannot stand in: a step's first round sends its whole window before any row is written, and the row before is
the last step's, with nothing in flight (*theory*). So **B14 must add one more field**, `in_flight_at_send` of the batch's
last acknowledged packet, defined as the bytes in flight once that packet's send call was made, itself included (*defined
2026-12-26*, M4, as `lab/phone/README.md` §The CC trace's B14 fields has it; the wrapper keeps it: quinn's own `in_flight`
at each batch's `on_end_acks`, plus each send since, less each loss since, held per send time until `on_ack`'s `sent`
names it; *corrected 2026-12-26*: this subtracted `on_ack`'s bytes, which the batch's resync already holds); without it,
fact 3 is owed. A **wake**, the first row of a connection after more than 100 ms with none (LTE's DRX after "100 ms of
quiet", S, `links-and-needs.md` §LTE and 5G, one US LTE network), is reported apart, as the radio's, not the link's noise.
Its limit: a quiet sample still holds up to one window of the frame's own queue, at most 12 000 B ÷ the link's rate
(D: 4.8 ms at 20 Mbit/s, 1.9 ms at 50), which only adds delay; and the wake's delay may reach the packets sent with the
woken one, past its first row (*theory*, not separable here). *On mobile, with the wake (2026-12-26, M1 of the restated
fix's review):* a read step comes every 937 ms and its 1.23 MB frame takes 0.2–0.5 s at 20–50 Mbit/s (D), so each step
starts after 0.44 s or more with nothing in flight, past the 100 ms bound: each step's first row is a wake, and its quiet
samples are the packets sent with the woken one. So on the mobile half fact 3 is the delay a sender sees when the page is
quiet, the radio's wake included, not the link's noise alone, and P3 cannot tell a scheduler from DRX there. The
refutation (p90 ≤ q*) and each outcome's action hold either way: the wake is apart only on Wi-Fi.
`app_limited` is read by no fact and is not added.

* **B13** (`docs/queue/PHONE-SHORT-SITTING/page.md` §Builds: `ghcr.io/dary-dc/wt-pacs-server:9c7399ff8…-dev`, telemetry and
  lab features, checked 2026-12-25) exists and, with `WTPACS_CC_TRACE` set, serves facts 1 and 2 and F, J, R. Its CC trace
  row, one per batch of acknowledgements (`conn, t_us, window, pacing, in_flight, delivered, lost, srtt_us, min_rtt_us,
  mode`), carries no round trip of the batch's last acknowledged packet and no in-flight at its send, though the wrapper
  receives the first (`on_ack`'s `sent`). `srtt` is a ⅛ moving average: a sample cannot be recovered from it without one
  update per row, which quinn does not promise (theory).
* **B14** — B13's build with the CC row's two fields added (`rtt_latest_us`, `in_flight_at_send`, per batch), the read arm
  in `viewer_cells.py` cell C and a reader of the three facts — **does not exist**. SITTING-C-TOOLS (appended) builds it;
  its reader takes q* clamped 4–16 ms and the upper bound's exclusions above, and `lab/phone/losses.py`'s q* (line 63 on
  `claude/release-v0`, "`max(4000, e["min_rtt_us"] / 8)`", no 16 ms ceiling, persistent and no-byte events counted) is
  fixed to the same rule.
  *Built 2026-12-26 by SITTING-C-TOOLS, rebuilt the same day by SITTING-C-TOOLS-FIX* (draft PR 965 into `claude/release-v0`, its
  fix not yet reviewed; `9ffb88d6b`'s ids replaced here): **B14** is the dev server
  image (`SERVER_FEATURES="telemetry lab-levers lab-classify lab-frame-cache"`, `image.yml`'s dev set) of
  `claude/sitting-c-tools` `7fe193cac679250ca4f0dd66fdc920f9af729ad2`, built by that branch's own workflow
  `sitting-c-server.yml`, run 51911433721, and kept as an artifact, not in the registry: tag
  `wt-pacs-server:7fe193cac679250ca4f0dd66fdc920f9af729ad2-dev`; image id amd64
  `sha256:905bdc1368abf5320e22838b101e2936bc48f3ed8a000badd3b1b78b06a89c69` (artifact `server-dev-image-amd64`, tarball
  sha256 `c83a5ec3f1f5cecea32d9e6634094fcc81d21b397cadae5c6c66d77ac5b092c2`), arm64
  `sha256:0de815028113b62d43adf631397ecc3fe2007b7461a65d58c8c2065058fc0900` (`server-dev-image-arm64`, tarball
  `d15d0d1638c5c01298f167eefa26c2e4a19c12d14e21cef02a794d1ea8369cbf`); artifacts kept to 2027-03-26. *Measured* from a cloud
  container: both tarballs pass their `SHA256SUMS`, and each one's `manifest.json` names that id as its config. On the host:
  `gunzip -c wt-pacs-server-dev-$ARCH.tar.gz | docker load`, then `docker image inspect -f '{{.Id}}'` equals the id for
  the host's arch, else stop. A change in review rebuilds it; the review row records the id it holds.
  Its CC rows carry a third field the page did not name, **`unix_ms`**, the host's wall clock: neither trace had one
  (the CC row's `t_us` counts from its connection's start, the loss row's `now_ns` is CLOCK_MONOTONIC), so no CC or loss
  row could be placed in an open by `controllers.py`'s clock rule. *Corrected in place, the same row:* the second fallback
  below (the tools on B13) therefore cannot read any fact per open or per kind, nor apply §What voids an open to the
  traces; `lab/phone/link_facts.py` refuses B13's CC rows by name. `in_flight_at_send`'s own limits (quinn hands the
  controller the send call's buffer length, not the packet's) are in `lab/phone/README.md` §Sitting C's facts on the
  branch, *theory*.
* **Fallbacks** (*derived*, the time and bytes as §Opens):
  * *B14 built:* everything above; about 60 min, at most 75; about 1.4 GB.
  * *The tools reviewed, the image not built:* both kinds of open on B13 with `WTPACS_CC_TRACE` set; fact 1 at both loads
    (the estimate's round by srtt), fact 2, F, J, R; fact 3 owed. The opens are the same: about 60 min, about 1.4 GB.
  * *No tools* (`viewer_cells.py` as on `claude/release-v0`, cell C's one arm): fill opens alone, 8 a half and a warm-up;
    fact 1 at fill load, fact 2, F, J, R, read when the reader exists; read opens and fact 3 not run. A half 9 × 40 s =
    6 min, the two 12 min, with the same 25–30 min around them: **about 40 min, at most 50**; mobile 9 × 89 MB ≈
    **0.80 GB**, `--most-mb 850` on the mobile half.
* `WTPACS_CC_TRACE` was left unset by the 11-11 run because its writes grow with the traffic (`docs/devices.md`). Here one
  arm runs, so it cannot favour an arm; it moves every absolute time alike, so F and J are the telemetry build's.
  *Derived:* ≈ 74 000 packets a fill open (89 MB ÷ 1.2 kB), at most one row per two at ≈ 200 B → ≤ 8 MB a fill open,
  ≈ 0.2 GB of rows on the host a sitting.

## Predictions (theory, written before any row) and what refutes each

* **P1, mobile mix.** At least 80 % of events met a queue: residual radio loss mostly ≤ 0.1 % behind link-layer
  retransmission, overflow at a deep per-user buffer (S, `links-and-needs.md` §LTE and 5G). *Refuted by* more than 20 % met
  no queue, over at least 20 events.
* **P1, Wi-Fi mix.** As 2026-11-11: 89 of 89 events met a queue (M, one AP, LAN server). *Refuted by* more than 10 % met no
  queue over at least 20 events. The path to the lab host has a longer min RTT, so q* is larger (theory: fewer flat-RTT
  losses misread as queued than on the LAN, where Wi-Fi's jitter exceeds 4 ms; `docs/devices.md` §Each loss).
* **P2, the buffer.** Mobile: the largest queue at an event ≥ 300 ms on most fill opens (S: loaded round trip 405 · 825 ·
  1 879 ms against idle 17 · 26 · 52). Wi-Fi: ≥ 50 ms (S: 116 · 251 · 526 against 5 · 10 · 26). *Refuted by* under 100 ms
  (mobile) or under 20 ms (Wi-Fi) on every fill open with an event.
* **P2, falls.** *Not derived* for a stationary phone: no source here says how fast either link's rate moves when nothing
  moves (`links-and-needs.md` §Home Wi-Fi "How fast: not known"). Reported as found. A fall is the rate over one srtt
  under 50 % of the previous 2 s median with a queue standing; its depth and its time back to 80 %.
* **P3, noise.** On both links the 90th percentile of the quiet samples' `rtt_latest − min_rtt`, wakes apart (on mobile with the wake, §The quiet sample), exceeds
  q* + W, W the initial window's own queue (12 000 B ÷ the link's median delivery rate in the same half's fill opens, D):
  Wi-Fi's aggregation returns ACKs in bursts (S, draft-07 §5.5.9, quoted in `links-and-needs.md`), and a cell's scheduler
  moves delay "even with no queue" (S, ibid.). *Refuted by* the 90th percentile ≤ q* on a link: the sample's own queue only
  adds delay, so a p90 under q* is the link's. Between q* and q* + W: not decided (the frame's first window could explain
  it).

## What voids an open

A failed open (rerun by rerunning the command, as cell C's); an open none of whose sessions falls in the clock rule's
window; an open whose path rows report `dropped_since_last` > 0 or whose session has no CC rows while its path rows show
sent bytes, or fewer loss-trace rows than its path rows' `congestion_events` (the recorder lost rows; reworded
2026-12-26 by SITTING-C-TOOLS-FIX to the reader's rule: an open without a loss has no loss-trace rows and is counted); a mobile-half open whose phone had Wi-Fi up at any `phone_net`
reading during it, or a Wi-Fi-half open whose session's `client_family` or address label changed; an open whose tab was
hidden at its end (`document.visibilityState`, recorded by B14's tools; without them, not detectable, and said so). Void
opens are reported per half. Fewer than 6 counted opens of a kind on a link: that link's facts from it are counts, not
shares.

## What each result leads to

* **Fact 1**, read on the estimate, the upper bound quoted beside it. Under 10 % of events on both links: on this phone the
  candidate is `cubic-restart`; its case rests on the
  lab's random-loss cells (K3) and on other networks; no paired phone sitting. **30 % or more on a link, ≥ 20 events:**
  the candidate's gain is real here; a paired sitting (`cubic-restart` against the candidate) is written then, once K3
  holds and an image carries the candidate (none does: `claude/controller-candidate` is unmerged), and property 2 weighs
  first. Between: the share is carried into CONTROLLER-TESTS' cellular links; nothing decided.
* **Fact 2.** A fall of half or more at least once a minute of window-limited sending, lasting ≥ 2 s, on a link: property
  4 is a cost a reader sees there; BBRv3's 2–6 s to find a fall weighs against it, a delay-aware design is surveyed. None
  in all the window-limited minutes: the falls are bounded above by the rule of three (3 ÷ minutes), and property 4 rests on
  LINKS-FROM-RECORDINGS' moving recordings. A mobile buffer ≥ 500 ms: Cubic's own queue puts a jump ≥ 0.5 s behind (N1),
  property 1 weighs first; under 100 ms: `cubic-restart`'s queue cost on N1 is small there.
* **Fact 3**, on the quiet samples, wakes apart (on mobile, the wake included: §The quiet sample). Noise p90 ≤ q*: a delay signal holds when the page is quiet; delay-based
  designs stay in the survey. p90 above 2 q* + W, or more than a quarter of 10 s windows' minima above min + q* + W ("more than", 2026-12-26, SITTING-C-TOOLS-FIX): they do not hold
  on that link when the page asks little; the
  candidate's classifier then errs toward cutting (Cubic's behaviour, safe), and Copa-like signals are out for it.

None of these changes a default. Each lands in `docs/transport/links-and-needs.md` §Only a measurement and the line of
`docs/transport/design.md` T1 it moves.

## Commands (placeholders as the short-sitting page's; `$PORT` the coordinator's)

On the host (the deploy down; B14, loaded from its artifact as §What each fact is read from says; `$img` its tag): `upc $PORT cubic-restart` as the old section's,
with `-e WTPACS_CC_TRACE=/run/wt-pacs/cc.jsonl` added (either build); the page server for `$PORT`; the same checks and clocks.
From the tools' branch at its reviewed commit:

```bash
O="--origin cubic-restart=https://$LAB:$PORT"
python3 lab/phone/viewer_cells.py $O --out $OUT/c-mobile.jsonl --cells C --pairs 8 --series dbts_a1 --seed 20261226 --most-mb 1450 --adb "$ADB"
# Wi-Fi on by hand
python3 lab/phone/viewer_cells.py $O --out $OUT/c-wifi.jsonl --cells C --pairs 8 --series dbts_a1 --seed 20261227 --wifi --adb "$ADB"
```

The server stopped, `path.jsonl`, `loss.jsonl` and `cc.jsonl` copied out; the deploy back; the host freed. Read per half
with SITTING-C-TOOLS' reader and `controllers.py` for F, J, R. `client_address` replaced by a label before any row is
committed.

*Limits:* one phone, one home Wi-Fi, one carrier, one hour, stationary (no handover, no walk); one series; the server on
the lab host's uplink alone; facts read at the server, not on the radio; counts, not a population's shares.

## For the owner, in plain words

The phone test that was to pick between the server's three sending rules no longer needs to: the evidence already says
start with Cubic. What the phone can still tell us is what your own networks do, which no lab can: when a packet is lost,
was a queue full or did the radio drop it; how often your speed suddenly drops and how much data your network buffers;
and how jumpy the delay is when the viewer is barely asking. Those three decide what the better rule after Cubic has to
cope with. The test is about an hour, cellular first, and about 1.4 GB of mobile data. It runs Cubic alone, because the
records of Cubic's own losses show how often the newer rule would have acted differently: at most a first count, and
a closer estimate that applies the newer rule's 2 % limit per round trip (*corrected 2026-12-26*: the first version read
the upper count as exact). Two small additions to the server's records are built first, so that the quiet-time delay is
read only from packets that did not wait behind the viewer's own burst; without them the first two questions are still
answered from today's records, and the third is owed.
