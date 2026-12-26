# Sitting C, restated: what only this phone can say about its links

Written 2026-12-26 by PHONE-SITTING-C-RESTATED, from CONTROLLER-DECISION §7 (`docs/queue/CONTROLLER-DECISION/page.md`, ledger
`f3b0c56d9`) and its review. It **replaces** §Sitting C of `docs/queue/PHONE-SHORT-SITTING/page.md` (pre-registered at
`7e71ee8c4`, rule `3d48a6e8f`), whose decision between `bbr`, `cubic-restart` and `bbr-bound` no longer decides anything:
the release is to start with `cubic-restart` on the evidence on file, before any phone (the decision's first line, the
change the owner's). **Nothing here was run.** No time, port or device is named: the coordinating session asks the owner.
Labels: *source* (S, quoted or pinned at its page), *measured* (M, a row named), *derived* (D), *theory*.
This page is the pre-registration: pushed before any row, its commit cited by them.

## The decision

Not which controller ships (decided without a phone), but **what the controller of the product after must withstand on a
phone's own links**: the three facts `docs/transport/links-and-needs.md` §Only a measurement (on `claude/links-and-needs`,
PR 950) names, each read at the server under `cubic-restart`:

1. **The loss mix:** congestion events that met a queue against those that met none, and the loss per round trip.
2. **The rate's falls:** how often, how far and how long the delivery rate falls during a fill, and how deep the buffer is.
3. **The delay's noise when the page asks little:** round-trip samples while the sender is application-limited.

Each settles a weight in the decision's least set of five properties (`links-and-needs.md` §The least set): fact 1
property 2 (loss response no larger than the loss) and whether the loss-based family stays; fact 2 property 4 (a fall
found without loss in bounded time) and property 1 (queue bounded by the sender's own estimate); fact 3 whether a delay
signal (Copa's, BBR's minimum-RTT filter, the candidate's own classifier) holds when the page is quiet. No other source
gives them for this phone today: the one phone run on file (2026-11-11, `docs/phone-rows/README.md`) read fact 1 on Wi-Fi
to a laptop on the LAN only; LINKS-FROM-RECORDINGS' recordings are others' phones, saturated downlinks, rate without buffer.
So C is **kept, not withdrawn**.

## Arms: `cubic-restart` alone

* **`cubic-restart`**, the release's start, at the product's flags (B13's or B14's `--congestion cubic-restart`).
* **The candidate (`cubic-classify-bound`) is not an arm, at any state of K3.** *Derived:* it differs from `cubic-restart`
  only on a congestion event whose last acknowledged packet's round trip was under min RTT + q*, q* = max(4 ms, min RTT / 8)
  (`server/src/transport/bounded_classify.rs` on `claude/controller-candidate`, RFC 9406's q*), and the loss trace records
  exactly that round trip per event (`rtt_latest_us`, `server/telemetry/src/cc_trace.rs`; the rule `lab/phone/losses.py`
  applies). So fact 1's count is the share of cuts the candidate would have skipped on these links. *Theory, its limit:* the
  count is exact for each fill's first event; after a skipped cut the candidate's later trajectory differs, so later events
  are an estimate. A paired arm would spend half the sitting to see a difference fact 1 already sizes; where that size is
  large, a paired sitting is written then (§What each result leads to). This reverses the decision's §7 "`cubic-restart`
  and the candidate, once K3 holds", for that reason; the review may hold it.
* `bbr` and `bbr-bound`: withdrawn (the decision §7: their outcome decides nothing).

## Opens, order, budget

The product's viewer on `dbts_a1`'s exact series (56 frames, ≈ 69 MB, 1.23 MB a frame), one server alone on the host, one
page origin. Two kinds of open, interleaved in pairs, each pair's order drawn from the seed:

* **fill**: cell C's arm as written (`delivery=exact`, slice 40 asked the moment the first picture shows, then the fill):
  the sender window-limited for most of the fill, so facts 1 and 2. Measures as cell C's (F, J, R), quoted for
  `cubic-restart` alone, against nothing.
* **read**: preset *on-demand*, one step every 937 ms through the series (cell S's `f937`, no switch): each step's frame
  then a quiet, so the sender is application-limited between steps: fact 3, and fact 1 at low load.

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
| 1, mix | `WTPACS_LOSS_TRACE`: per event `rtt_latest_us − min_rtt_us` against q*; path rows' `lost_packets` ÷ `sent_packets` per round trip (D, 250 ms rows over `rtt_us`) | **B13** |
| 2, falls | `WTPACS_CC_TRACE` rows: `delivered` over one `srtt_us` while queue `srtt_us − min_rtt_us` ≥ q*; buffer = the largest `rtt_latest_us − min_rtt_us` at an event met by a queue, in ms and × the rate in bytes | B13 has `delivered`, `srtt_us`; per-ack `rtt_latest_us` **missing** |
| 3, noise | `WTPACS_CC_TRACE` rows with `app_limited`: `rtt_latest_us − min_rtt_us`; each 10 s window's own minimum against the session's | `rtt_latest_us` and `app_limited` **missing** from the row |

* **B13** (`docs/queue/PHONE-SHORT-SITTING/page.md` §Builds: `ghcr.io/dary-dc/wt-pacs-server:9c7399ff8…-dev`, telemetry and
  lab features, checked 2026-12-25) exists and serves fact 1 and F, J, R. Its CC trace row (`conn, t_us, window, pacing,
  in_flight, delivered, lost, srtt_us, min_rtt_us, mode`) carries no per-ack round trip and no `app_limited`, though the
  wrapper receives both (`on_ack`'s `sent`, `on_end_acks`' `app_limited`). `srtt` is a ⅛ moving average: a sample cannot be
  recovered from it without one update per row, which quinn does not promise (theory).
* **B14** — B13's build with the CC row's two fields added, the read arm in `viewer_cells.py` cell C and a reader of the
  three facts — **does not exist**. SITTING-C-TOOLS (appended) builds it. Without B14 the sitting runs on B13 for fact 1
  and F, J, R only, and says facts 2 and 3 are owed.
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
* **P3, noise.** On both links the 90th percentile of `rtt_latest − min_rtt` while app-limited exceeds q*: Wi-Fi's
  aggregation returns ACKs in bursts (S, draft-07 §5.5.9, quoted in `links-and-needs.md`), and a cell's scheduler moves
  delay "even with no queue" (S, ibid.). *Refuted by* the 90th percentile ≤ q* on a link.

## What voids an open

A failed open (rerun by rerunning the command, as cell C's); an open none of whose sessions falls in the clock rule's
window; an open whose path rows report `dropped_since_last` > 0 or whose session has no loss-trace or CC rows while its
path rows show sent bytes (the recorder lost rows); a mobile-half open whose phone had Wi-Fi up at any `phone_net`
reading during it, or a Wi-Fi-half open whose session's `client_family` or address label changed; an open whose tab was
hidden at its end (`document.visibilityState`, recorded by B14's tools; without them, not detectable, and said so). Void
opens are reported per half. Fewer than 6 counted opens of a kind on a link: that link's facts from it are counts, not
shares.

## What each result leads to

* **Fact 1.** Under 10 % met no queue on both links: on this phone the candidate is `cubic-restart`; its case rests on the
  lab's random-loss cells (K3) and on other networks; no paired phone sitting. **30 % or more on a link, ≥ 20 events:**
  the candidate's gain is real here; a paired sitting (`cubic-restart` against the candidate) is written then, once K3
  holds and an image carries the candidate (none does: `claude/controller-candidate` is unmerged), and property 2 weighs
  first. Between: the share is carried into CONTROLLER-TESTS' cellular links; nothing decided.
* **Fact 2.** A fall of half or more at least once a minute of window-limited sending, lasting ≥ 2 s, on a link: property
  4 is a cost a reader sees there; BBRv3's 2–6 s to find a fall weighs against it, a delay-aware design is surveyed. None
  in all the window-limited minutes: the falls are bounded above by the rule of three (3 ÷ minutes), and property 4 rests on
  LINKS-FROM-RECORDINGS' moving recordings. A mobile buffer ≥ 500 ms: Cubic's own queue puts a jump ≥ 0.5 s behind (N1),
  property 1 weighs first; under 100 ms: `cubic-restart`'s queue cost on N1 is small there.
* **Fact 3.** Noise p90 ≤ q*: a delay signal holds when the page is quiet; delay-based designs stay in the survey. p90 above
  2 q*, or a quarter of 10 s windows' minima above min + q*: they do not hold on that link while app-limited; the
  candidate's classifier then errs toward cutting (Cubic's behaviour, safe), and Copa-like signals are out for it.

None of these changes a default. Each lands in `docs/transport/links-and-needs.md` §Only a measurement and the line of
`docs/transport/design.md` T1 it moves.

## Commands (placeholders as the short-sitting page's; `$PORT` the coordinator's)

On the host (the deploy down; B14 if built, else B13; `$img` its tag): `upc $PORT cubic-restart` as the old section's,
with `-e WTPACS_CC_TRACE=/run/wt-pacs/cc.jsonl` added (B14 only); the page server for `$PORT`; the same checks and clocks.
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
records of Cubic's own losses already show how often the newer rule would have acted differently. Two small additions
to the server's records are built first; without them only the first question is answered.
