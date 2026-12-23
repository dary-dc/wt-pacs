# Why a QUIC visit sometimes starts ~300 ms late

*Theory and a pre-registered run, 2026-12-23, by the session that builds and runs it. §1–§3 are fixed before any counted
row; §4 is the run as built; §6 run 1's results; §7 a second stage fixed after run 1 and before its own rows. Every number is
labelled measured, source or theory.*

## 1 · The decision

At 1000 Mbit/s and 40 ms, half of WebTransport's visits reach frame 0 ~300 ms later than the other half; the TCP arms
never do ([`fast-link.md`](fast-link.md) §7, the review's split, below). **Can the product's start be made the fast one
every time, and by what change?**

| outcome | leads to |
| --- | --- |
| one theory of §3 shown (its signature in ≥ 90 % of slow visits and ≤ 10 % of fast ones) | a one-line product change proposed for the owner, not built; its row and review queued |
| none shown, the step that carries the ~300 ms found | no change; the next reading named, at that step |
| the modes do not appear (fewer than 3 visits in a mode) | the slow start is not this rig's at this build; say so, no change |

## 2 · What is known

**Measured** (FAST-LINK-RUN's rows at `402b3c87f`, `lab/fast-link/rows/`, split by its review): F0, the time from the dial
to frame 0's last byte, is bimodal in every QUIC arm at 40 ms and in no TCP arm.

| cell | arm | fast: n, F0 median | slow: n, F0 median |
| --- | --- | --- | --- |
| 1000 · 40 | WT | 5, 182 ms | 5, 514 ms |
| 1000 · 40 | WT′ | 5, 211 | 5, 509 |
| 1000 · 40 | H3 | 5, 207 | 5, 515 |
| 300 · 40 | WT, WT′, H3 | 2 of 30 fast | 28 slow, 487–534 |

H2 and WS: F0 438–468 ms in every visit. After frame 0 the modes differ by ~50 ms at 1000 · 40 (F − F0 280 against 332
ms). The modes are not grouped by round or by the arm before. **Measured, same rows:** at 1000 · 40 no QUIC visit of
either mode had a drop at the shaper in either direction, nor a UDP receive or send error on either side.

Both QUIC arms share the server's quinn endpoint, its `bbr` controller (initial window 240 000 B, B2 of the review) and
Chrome's QUIC stack; WT adds the WebTransport session, H3 does not. So the cause is in QUIC's start, on one side or the
other, not in WebTransport.

## 3 · Theories, their predictions and the reading

Each is a sentence of what would happen, what this run sees if it is the cause, and the visit-level **signature**
`lab/wt-start-mode/split.py` counts.

**(a) The first pacing rate set from a slow first round-trip sample.** quinn paces every send at 1.25 windows a smoothed
round trip (source, quinn-proto 0.11.19 `src/connection/pacing.rs`: "`let new_tokens = window as f64 * 1.25 * elapsed_rtts;`",
`elapsed_rtts` being the time since the last send over `smoothed_rtt`). Before its first sample the estimate is the
initial 333 ms ("`initial_rtt: Duration::from_millis(333)`", `src/config/transport.rs`), and the first sample replaces it
whole ("`self.smoothed = Some(self.latest);`", `src/connection/paths.rs`), later ones moving it by 1/8. *Theory:* a first
window of 240 000 B paced on 333 ms takes 0.8 × 333 = 266 ms against 32 ms on 40 ms, so a start paced on the initial
estimate, or on a first sample near it, is ~230–270 ms late, close to the ~300 ms seen. *Predicts:* in slow visits only,
a server round-trip sample ≥ 150 ms before frame 0, or the server's smoothed estimate still ≥ 150 ms as media starts; the
client receives media from the same moment in both modes but at a lower rate (no silence, a slope). *Signature:* the
largest round-trip sample the controller trace records before frame 0 is ≥ 150 ms.

**(b) A handshake timer.** Chrome repeats an unanswered handshake packet at its PTO, 300 ms on its 100 ms initial
estimate (source, [`../transport-conclusions.md`](../transport-conclusions.md) §3, *A 100 ms initial RTT*: "Chromium's
WebTransport client and neqo already assume 100 ms (a 300 ms PTO)"); quinn's own first PTO is 999 ms. *Theory:* a
client packet the server drops or ignores during the handshake (none is dropped at the shaper, §2) costs exactly one
Chrome PTO, ~300 ms. *Predicts:* in slow visits only, Chrome's net log shows a packet resent by a timer before the
session is ready, or the server's connection begins ≥ 100 ms after Chrome's first Initial; the session is ready ~300 ms
later and everything after it is shifted whole. *Signature:* a packet resent before `ready`, or the server's connection
start ≥ 100 ms after the first Initial.

**(c) Chrome's flow control or stream start.** Chrome sends 6 MiB a stream and 15 MiB a session as its initial windows
(source, [`fast-link.md`](fast-link.md) §2, `net/quic/quic_context.cc` at `158.0.8127.88`); a frame on a stream the
client has not yet allowed, or a window it raises late, waits for a MAX_STREAMS or MAX_DATA frame. *Predicts:* ready
and the ask at the same time in both modes; in slow visits a wait between the ask and the first media byte, with a
BLOCKED or STREAMS_BLOCKED frame from the server or a window update just before the media starts. *Signature:* a
`*BLOCKED*` frame received before frame 0's last byte, or the first media byte ≥ 150 ms after `ready`. *(Fixed after the
smoke, before any counted row: the smoke's fast visits each received the server's session-level BLOCKED frame at
269 ms and later, past frame 0, Chrome's 15 MiB session window reached mid-fill; as first written, "any BLOCKED frame"
would have marked every fast visit. The ask is no step of its own: the product's opening ask rides in the URL, so media
leaves with the session's accept.)*

**(d) The GSO batch at the shaper.** The qdiscs see quinn's GSO batches, up to 24 segments (review B3, Linux v6.8
source); a batch dropped whole is a burst loss. *Predicts:* in slow visits only, drops at the shaper or packets the
server declares lost before frame 0. *Already contradicted at 1000 · 40* by §2's zero drops in either mode (measured);
kept so the run can refute it on its own rows. *Signature:* a shaper drop server → client, or lost bytes in the
controller trace by frame 0.

**The reading.** A visit is **slow** when F0 ≥ 350 ms (between the modes of §2, fixed before any row). Per mode, the
median time of each step from the WebTransport client's creation: first packet in, the server's connection start (its
controller trace's CLOCK_MONOTONIC, the clock Chrome's net log counts in on Linux), ready, the ask sent, the first media
byte in (the first frame received on a server stream other than HTTP/3's control stream), F0. **The step where the slow median first exceeds the fast one by ≥ 200 ms is where the cause sits.** A
theory is **shown** when its signature is in ≥ 90 % of slow visits and ≤ 10 % of fast ones; **refuted** when it is in
fewer than half the slow visits. Its prediction about the step must hold too: a shown signature at the wrong step is
reported, not taken as the cause. If no theory is shown, the step that carries the time and the per-visit rows are the
result, and the next reading is named there.

## 4 · The run as built

* **Rig:** `lab/fast-link/run.mjs` as FAST-LINK-RUN ran it ([`fast-link.md`](fast-link.md) §4: a veth pair between two
  network namespaces, netem 20 ms each way under a tbf at 1000 Mbit/s with a 100 ms tail-drop queue, a fresh server and
  browser a visit, check 1's blasts first), cell `1000-40` only, arms **WT** and **WT′** only (`--arms "WT,WT'"`), both
  kinds (plain fill, jump to frame 40), **ten rounds**, the order drawn from the seed `wt-start-mode-2026-12-23`.
  40 visits.
* **Traces** (`--trace`, `lab/wt-start-mode/README.md`): the server built with `lab-get,telemetry`; `WTPACS_CC_TRACE`
  (a row per batch of acknowledgements: window, in flight, delivered, lost, smoothed and latest round trip, BBR's mode,
  the connection's start on CLOCK_MONOTONIC) and path samples every 50 ms; Chrome's net log at `Default` capture.
  `reduce.py` folds them into each row's `start`; the controller and path traces are committed gzipped beside the rows,
  the net logs (~0.6 MB gzipped a visit) stay in the run's artifact.
* **The smoke** (run 51219355388 at `61e7afcdf`, one round, 4 visits, not counted): every step read; all four fast (F0
  200–250 ms); the server's connection began 21–25 ms after the client's creation and its first round-trip sample was
  40.7–42.6 ms; no packet resent; Chrome's ACK frames list missing packet numbers in every visit, which is quinn
  skipping numbers on purpose, so no signature uses them. A first counted start (run 51221473115 at `8ca375216`) cited
  a commit without this section and was cancelled before its setup ran; it has no row.
* **Seed** `wt-start-mode-2026-12-23`, fixed with this section; the counted run cites this commit in `plan.json`.
* **Unchanged from FAST-LINK-RUN:** the series (`dbts_b1` frames 0–15, 34.4 MB, and frame 40), the client page, the
  server's default `bbr`, quinn-proto 0.11.19 with its two patches, Chrome 158 headless on the runner.
* **Observer costs (theory):** the controller trace writes a JSON line per acknowledgement batch on the server's
  connection task, and the net log an event per packet and frame on Chrome's IO thread; both are on in every visit of
  both modes, so they cannot make the split, but F here is not comparable with FAST-LINK-RUN's.

## 5 · Fixtures and limits

GitHub's `ubuntu-24.04` runners (4 cores), the runner's Chrome 158 headless, a kernel shaper on a veth pair, clean (no
random loss), one cell. Times from a runner are compared only between visits of this run. A cause shown here is shown
for Chrome on Linux against this server on this shaper; a phone's stack or a real path may add or remove it.

*§6 is run 1; §7 the second stage, fixed before its rows; §8 its results and §9, for the owner, follow it.*

## 6 · Run 1, 2026-12-23 (measured)

Run 51221572506 at `110b26336` (page `17abb6bce`), GitHub `ubuntu-24.04`, Chrome 158 headless, 40 visits, none failed;
rows `lab/wt-start-mode/rows/1000-40-run-1.jsonl`, the server's traces `rows/trace/`, the net logs in the run's artifact;
the reading `rows/split-run-1.md` (`split.py` on `1000-40-run-1.rereduced.jsonl`, the rows with `start` recomputed from
the kept traces by this commit's `reduce.py`: identical but for the window time of (e) below).

**By §1's rule: the modes did not appear.** F0 was ≥ 350 ms in 1 visit of 40 (WT, round 1, jump: 463 ms); the other 39
were 182–262 ms. So §3's split cannot be made, and no theory is shown or refuted on these rows.

**But the run is not the rig of §2, and it measured why** (measured, these rows against FAST-LINK-RUN's at 1000 · 40):

| | FAST-LINK-RUN, WT and WT′ | this run, WT and WT′ |
| --- | --- | --- |
| Chrome's IO thread, ms a MB received (median) | 4.6 | 16.1 |
| datagrams Chrome's socket dropped (`RcvbufErrors`), a visit | 0 in all 60 QUIC visits | 3 843–11 763 in all 40 |
| plain fill F | 445–903 ms, two modes | 698–897 ms, one |
| F0 ≥ 350 ms | 10 of 20 | 1 of 40 |

The shaper dropped nothing in either run; the server's lost packets match Chrome's socket drops visit by visit. So the
net log at `Default` capture, an event per packet and frame on Chrome's IO thread, tripled the IO thread's cost a MB and
overflowed Chrome's socket buffer: the observer changed Chrome's receive path and, with it, the bimodal start. §4's
claim that the observers "cannot make the split" was wrong: they removed it.

**The one slow visit, read from the server's controller trace** (measured, one visit; the source below): its handshake
and first media were the fast visits' (ready 82 ms, first media 85 ms, against medians 84 and 85); the ~250 ms was spent
after the media started. At its first acknowledgement batch quinn's `bbr` entered ProbeRtt in this visit and in every
fast one (mode `ProbeRtt`, window 5 304 B at ~82 ms). In fast visits the window rose to 2–4 MB within ~20 ms; in the slow
one it stayed at 156 574 B from 103 to 285 ms, then BBR left ProbeRtt and the window grew. Time at a window under 1 MB
between the data's start and frame 0: 321 ms in the slow visit, 0–103 ms in the 39 fast ones.

Source, quinn-proto 0.11.19 `src/congestion/bbr/mod.rs`: the min-RTT filter counts as expired before ProbeRtt has ever
run, "`.probe_rtt_last_started_at.map(|last| now.saturating_duration_since(last) > Duration::from_secs(10)).unwrap_or(true)`",
so the first batch not application-limited enters ProbeRtt; there the window is "`self.get_target_cwnd(K_MODERATE_PROBE_RTT_MULTIPLIER)`"
(0.75 of the bandwidth estimate × min RTT, `PROBE_RTT_BASED_ON_BDP: bool = true`), and it leaves only "`K_PROBE_RTT_TIME:
Duration = Duration::from_millis(200)`" after in flight first fell under that window, at a round's start. *Theory, from
the source and this one visit:* the start's ProbeRtt window is 0.75 × the first bandwidth samples × 40 ms; when those
samples are high (acknowledgements arriving bunched) the window is megabytes and the ProbeRtt costs nothing; when they
are low it holds ~150 KB a round trip for 200 ms, about the ~300 ms of §2. A busier Chrome IO thread bunches its
acknowledgements, which would make the fast case the usual one, as here. This is a fifth theory, **(e)**, not one of
§3's; it is tested in §7, not taken from this run.

## 7 · Stage 2: the run without Chrome's net log (pre-registered before its rows)

* **Rig:** run 1's, cell `1000-40`, ten rounds, seed `wt-start-mode-2026-12-23`, run `2`; **no net log**. Arms
  **WT** (the `telemetry` build, the server's controller and path traces on) and **WTu** (the `lab-get` build FAST-LINK-RUN
  ran, no trace), both kinds, interleaved in the seeded order: 40 visits. Without a net log, the server's times are read
  from the driver's CLOCK_MONOTONIC as it asks the page for the visit (`visitMonoMs`), not from the client's creation.
* **(e) The start's ProbeRtt at a small window.** *Predicts:* in WT's slow visits only, ≥ 150 ms at a window under
  1 000 000 B between the data's start (20 000 B delivered) and frame 0; handshake and first acknowledgement as in fast
  visits. *Signature:* that time ≥ 150 ms (the fast visits of run 1 reached at most 103 ms; ProbeRtt's floor is 200 ms).
* **The other signatures, server side only:** (a) as §3; (b) the server's connection ≥ 100 ms after the visit's start,
  or its first acknowledgement ≥ 150 ms after its connection began (a client's timer resend delays it); (d) as §3.
  (c) needs the net log and is not read.
* **Predictions (theory, from §6):** both arms bimodal again, about half their visits slow (§2's 10 of 20); WT's and
  WTu's slow counts within what two draws of 20 at one rate allow; (e) shown, (a), (b), (d) refuted.
* **Reading and rule:** §3's, on WT's traced visits (shown: ≥ 90 % of slow, ≤ 10 % of fast; at least 3 visits a mode),
  with each arm's slow count beside it. *If WTu is bimodal and WT is not,* the server's trace changes the start too and
  its rows cannot split it: say so. *If neither is bimodal,* the mode is not reproduced on this harness without the
  other arms of FAST-LINK-RUN between visits: say so; next, FAST-LINK-RUN's five arms again with the server traced.
* **If (e) is shown:** the product change proposed is one line in the carried quinn-proto patch: start the min-RTT
  filter as fresh, `probe_rtt_last_started_at: Some(now)` at the controller's construction, so the first ProbeRtt comes
  10 s in, not at the first acknowledgement. Not built here; its row and review are appended for the owner's word.
