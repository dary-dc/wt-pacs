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

*§6 is run 1; §7 the second stage, fixed before its rows; §8 its results; §9 for the owner; §10–§12 the clock-at-start patch; §13–§14 why its window stayed small; §15–§17 the patch with its first sample.*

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

## 8 · Stage 2, 2026-12-23 (measured)

Run 51225691930 at `7fef49c07` (page `70f7bb7b5`), 40 visits, none failed; rows `rows/1000-40-run-2.jsonl`, WT's traces
`rows/trace/1000-40-2-*`, the reading `rows/split-run-2.md`. No socket drop at Chrome in any visit; Chrome's IO thread
4.6–5.7 ms a MB, FAST-LINK-RUN's again.

| arm | visits | slow (F0 ≥ 350 ms) | F0 median fast · slow | plain F, fast · slow |
| --- | --- | --- | --- | --- |
| WT (traced) | 20 | 16 | 197 · 500 ms | 467–472 · 822–896 ms (one slow visit 1 237) |
| WTu (untraced, FAST-LINK-RUN's build) | 20 | 11 | 196 · 515 ms | 446–503 · 808–871 ms |

**The slow start is back without the net log, traced and untraced alike** (16 of 20 against 11 of 20, Fisher's exact
p = 0.18, derived: one rate is not ruled out). Slow minus fast at frame 0: 303 ms on WT; a slow plain fill takes
~1.75 times a fast one.

| theory, WT's 20 traced visits | fast with its mark | slow with its mark | verdict (§3, §7) |
| --- | --- | --- | --- |
| (a) a slow first round-trip sample | 0 of 4 | 0 of 16 | refuted |
| (b) a handshake timer | 0 of 4 | 1 of 16 | refuted |
| (c) flow control or stream start | — | — | not read (no net log) |
| (d) the GSO batch at the shaper | 0 of 4 | 0 of 16 | refuted |
| **(e) the start's ProbeRtt at a small window** | **0 of 4** | **15 of 16** | **shown** |

Time at a window under 1 MB between the data's start and frame 0: 3–4 ms in each fast visit, 334–423 ms in the 15 slow
ones. The trace shows the same path in every visit: the first acknowledgement at ~41 ms, then BBR in ProbeRtt at ~81 ms
with a 5 304 B window; in a fast visit the next batch's bandwidth sample sets the ProbeRtt window to ~2 MB (88 ms) and
then ~11 MB, so ProbeRtt holds nothing back; in a slow one it sets ~117 KB, which holds the rate near 117 KB a round
trip until ProbeRtt ends (~290–330 ms) and BBR's window grows. The 16th slow visit (round 0, plain, the run's first
visit) is (b)'s: its server connection began 572 ms after the visit's start and its first sample was 138 ms, a cold
first visit on the runner, not the 300 ms mode.

**Verdict, scoped:** on Chrome 158 against quinn-proto 0.11.19's `bbr` (the server's default controller), at 1 Gbit/s
and 40 ms on a kernel shaper on GitHub's runners, a visit starts late when quinn's BBR, which enters ProbeRtt at its
first acknowledgement batch (§6's source lines), takes its ProbeRtt window from a low first bandwidth sample: about 300
ms at frame 0 and ~350–400 ms a fill. What makes the first sample low or high is not split here (theory: how bunched
the first acknowledgements arrive, §6); the proposed change removes the dependence instead of reading it. Not measured:
other round trips and rates, a phone, `cubic-restart`, another browser.

**The change proposed for the owner, not built:** in the carried quinn-proto 0.11.19 patch set, `BbrConfig::build` sets
the new controller's `probe_rtt_last_started_at` to `Some(now)` (the `now` it is already passed), so BBR's first
ProbeRtt comes 10 s into a connection, as every later one does, and never at the start. *Predicts (theory):* every
visit at this cell is fast (F0 ~200 ms, F ~450–500 ms), nothing else changes in the first 10 s, and a fill longer than
10 s meets its first ProbeRtt where it meets every later one today (*refuted in part by its run, §11: no visit late,
but F0 ~280 ms and a small window after Startup in 7 of 20*). Queued as WT-START-PROBE-RTT-FIX, held for the
owner's word, with its review: §7's rig, today's `bbr` against the patch, interleaved.

## 9 · For the owner, in plain words

Half our WebTransport visits on a fast, 40 ms link were starting about a third of a second late, and we now know why.
Our server's congestion controller (quinn's BBR, the default in the code) has a "measure the bare round trip" phase
that it is meant to run every 10 seconds. Because of how quinn starts it, it runs it at the very first acknowledgement
instead. During that phase it sends only as much as its first, very rough speed sample allows. When that sample comes
out high, nothing is lost; when it comes out low, which happened in 15 of the 16 slow visits we traced and none of the
fast ones, the server crawls for about 200 ms before speeding up. Our first try at watching this from inside Chrome
made Chrome so busy that it changed the timing and hid the problem, so the second run watched from the server only,
and an untraced server showed the same split. The fix is a few lines in the quinn patch we already carry: start that
10-second clock at the connection's start. It is not built; it is queued, held for your word, with a run to prove it.
Separately: `docs/transport/design.md` §Decided says `cubic-restart` is the default controller, while the code's
default is `bbr`; one of the two is out of date.

## 10 · The fix on the same rig: BBR's ProbeRtt clock at the connection's start (pre-registered before its rows)

*Fixed 2026-12-23 by the session that builds and runs it, before any counted row; the owner's word for a lab-only run
12-23.*

| outcome on WTs, the patched arm | leads to |
| --- | --- |
| every visit fast but a cold first visit with (b)'s mark, no ProbeRtt before frame 0, the fast visits' F0 and plain F as today's fast ones | the patch proposed for the default build, the owner's word; the cell `300-40` run as a second check |
| any WTs visit slow without (b)'s mark, or a ProbeRtt before its frame 0 | not shown; no change; the slow visit's trace read at the step that carries it |
| WT, today's `bbr`, has fewer than 3 slow visits of 20 | the run cannot tell the arms apart: say so, no change |

* **The change, lab only.** `patches/quinn-proto-0.11.19-probe-rtt-clock-at-start.patch`: `BbrConfig::build` sets the
  new controller's `probe_rtt_last_started_at` to `Some(now)` (the `now` quinn hands it as the connection is made), so
  `is_min_rtt_expired` (§6's source lines) first holds 10 s into the connection, as it holds for every later ProbeRtt.
  Applied by `scripts/patch_crate.sh` only under the server's feature `lab-probe-rtt-clock-at-start`; the default build
  is unchanged, and the server's banner says `probe_rtt_clock_at_start` when it is on. Test:
  `server/src/transport/tuning.rs` `bbr_s_first_probe_rtt_is_at_the_first_batch_unless_its_clock_starts_with_the_connection`,
  run by the gate with and without the feature; four mutants fail it (the clock left at `None`, the clock an hour
  ahead, `build.rs` ignoring the feature, the default build patched).
* **Rig:** §7's, no net log, cell `1000-40`, run `3`, ten rounds, both kinds, seed `wt-start-probe-rtt-2026-12-23`.
  Arms **WT** (the `lab-get,telemetry` build, today's `bbr`) and **WTs** (the same build with
  `lab-probe-rtt-clock-at-start`), both traced, interleaved in the seeded order: 40 visits. Workflow
  `.github/workflows/wt-start-probe-rtt.yml`, plan `lab/wt-start-mode/plan-clock-at-start.json`. If the first cell holds,
  run `4` at `300-40` the same way.
* **Reading:** `split.py` as in §8 (the slow count by F0 ≥ 350 ms, each theory's mark), and per arm (WT-START-MODE's
  review asked for it) how many traced visits met ProbeRtt and reached ProbeBw before frame 0, and BBR's mode at frame 0
  (`reduce.py`'s `modesToFrame0`, `atFrame0.mode`).
* **Predictions (theory, from §8):** WT as in §8: 10 or more of 20 slow, ProbeRtt before frame 0 in every visit, and
  the slow ones in ProbeBw at frame 0. WTs: no ProbeRtt before frame 0 in any visit; every visit fast (F0 < 350 ms)
  but at most one cold first visit with (b)'s mark; F0 median ~200 ms, plain F ~450–500 ms, within 10 % of WT's fast
  visits' medians; at frame 0 not in ProbeRtt; lost bytes at frame 0 no more than WT's fast visits'. **Refuted by**
  any WTs visit slow without (b)'s mark, any ProbeRtt before a WTs frame 0, or WTs's fast medians more than 10 % above
  WT's fast ones.
* **Not read here:** what happens 10 s in (no fill here lasts that long; theory: the first ProbeRtt then is today's
  every later one), other round trips and rates but `300-40`, a phone, another browser, `cubic-restart`.
* **Fixtures and limits:** §5's.

## 11 · The fix's run, 2026-12-23 (measured)

Run 51339877305 at `a8468b2c4` (page `45f48aaa1`; smoke 51338054957, not counted), GitHub `ubuntu-24.04`, Chrome 158
headless, cell `1000-40`, 40 visits, none failed, every frame exact; rows `lab/wt-start-mode/rows/1000-40-run-3.jsonl`,
both arms' traces `rows/trace/1000-40-3-*`, the reading `rows/split-run-3.md`. No drop at the shaper or at Chrome's
socket in any visit.

| arm | slow (F0 ≥ 350 ms) | F0 median: all · fast · slow | ProbeRtt before F0 | mode at F0 | plain F, the ten fills |
| --- | --- | --- | --- | --- | --- |
| WT, today's `bbr` | 13 of 20 | 473 · 217 · 494 ms | 20 of 20 | ProbeBw 12, ProbeRtt 7, Startup 1 | 482, 484 (fast); 690–970 (slow) |
| WTs, the clock at the start | 0 of 20 | 278 · 278 · — ms | 0 of 20 | Startup 20 | 580–586 (six); **3 493–4 464 (four)** |

**What the patch did (measured):** the late start is gone (0 of 20 against 13 of 20; Fisher's exact p ≈ 1 × 10⁻⁵,
derived), no WTs visit met ProbeRtt before frame 0, and every WTs F0 fell in 272–294 ms. (e) holds again on WT: its
mark in 13 of 13 slow visits, 0 of 27 fast ones across both arms.

**What it cost (measured), against §10's predictions:**

* **F0 is not today's fast start.** WTs's median, 278 ms, is 28 % above WT's fast visits' 217 ms (predicted within
  10 %: **refuted**), and 216 ms below WT's slow ones'. The trace says why: without the ProbeRtt, BBR's Startup grows
  the window from 240 KB by what is acknowledged, ~95–105 ms under 1 MB in every WTs visit; today's fast visits jumped
  to megabytes at the start's ProbeRtt (§8) and spent 4–10 ms there.
* **Four of the ten WTs plain fills took 3.5–4.5 s**, 4–5 times WT's slowest (970 ms); two WTs jumps took 321 and 398
  ms against WT's ≤ 109 ms. In 7 of 20 WTs visits (these six and one jump of 107 ms) BBR left Startup (Drain, then
  ProbeBw) with its window at 0.25–0.36 MB and held it there to the end (one trace, round 3's fill: 295 111 B from 327
  ms, 260 328 B at 3 700 ms, no loss), while its reported pacing rate was 2.4–3.0 Gbit/s. The other 13 stayed in Startup
  to the end, their window 35–39 MB.
* **Loss:** quinn counted lost bytes in 8 of 20 WTs visits and 5 of 20 WT visits, with no drop at the shaper or at
  Chrome's socket.

**Verdict, scoped (§5's fixtures):** not shown. The patch removes the late start but is not free: F0 lands ~60 ms
after today's fast start, and in 7 of 20 visits BBR leaves Startup into a 0.25–0.36 MB window it does not grow, which
made four fills 4–5 times slower and two jumps 3–4 times. So it is not proposed for the default build, and the second cell (`300-40`) is not run. Why
the window stays small while the pacing rate is high is not read here: *theory*, two candidates from the source,
`calculate_cwnd` growing the window only by `bytes_acked_this_window()` once full bandwidth is declared, or the
bandwidth filter's estimate at Startup's exit; the next reading traces BBR's own fields (its bandwidth estimate,
`cwnd`, `is_at_full_bandwidth`, the gains) a batch, on WTs at this cell. Today's `bbr` still carries the late start
(§8); `cubic-restart` as the default stays the owner's separate decision (§9).

## 12 · For the owner, in plain words (the fix's run)

We tried the fix on the same test link: starting BBR's 10-second clock when the connection opens. It did what it was
meant to do: no visit started late (none of 20, against 13 of 20 on today's server). But it is not safe to ship. Every
start now took about 280 ms, a little slower than today's lucky fast starts (~220 ms), and in 7 of 20 visits the
controller then settled on a sending window about a hundredth of what the link can carry and stayed there; in four
of them a whole-series download took 3.5–4.5 seconds instead of under one. It looks like a second defect in quinn's
BBR, which today's early ProbeRtt was hiding. Nothing in the product changed; the patch stays a lab-only build option. Next: a
run that records BBR's own numbers to find why its window stops growing.

## 13 · Why the window stays small: read and replayed, 2026-12-23

*Read by the session that wrote §13, from quinn-proto 0.11.19 as `scripts/patch_crate.sh quinn-proto` unpacks it
(checksum in that script) and quiche at `google/quiche` `main` `18c2e9042` (fetched 2026-12-23); quinn's `main` fetched
the same day carries the two quinn lines below unchanged.*

**The source, verbatim.** quinn-proto `src/congestion/bbr/mod.rs`:

* `Bbr::new` (line 89): `min_rtt: Default::default(),` — zero.
* `on_ack` (lines 411–413), the only place `min_rtt` is set:
  `if self.is_min_rtt_expired(now, app_limited) || self.min_rtt > rtt.min() { self.min_rtt = rtt.min(); }`
* `is_min_rtt_expired` (lines 213–219): `.map(|last| now.saturating_duration_since(last) > Duration::from_secs(10))
  .unwrap_or(true)` on `probe_rtt_last_started_at`.
* `get_target_cwnd` (lines 264–274): `let bdp = self.min_rtt.as_micros() as u64 * bw;` … `// BDP estimate will be zero if
  no bandwidth samples are available yet.` `if cwnd == 0 { return self.init_cwnd; }`
* `calculate_cwnd` (lines 313–326): `let mut target_window = self.get_target_cwnd(self.cwnd_gain); if
  self.is_at_full_bandwidth { … target_window += self.ack_aggregation.max_ack_height.get(); }` … `if
  self.is_at_full_bandwidth { self.cwnd = target_window.min(self.cwnd + bytes_acked); }`
* `metrics` (line 498): `pacing_rate: Some(self.pacing_rate * 8),` while `connection/pacing.rs`'s `delay(smoothed_rtt,
  bytes_to_send, mtu, window, now)` paces from the window and the smoothed RTT: the reported pacing rate does not
  limit sending.

quiche's `BbrSender::MaybeUpdateMinRtt`, which quinn's BBR ports:
`// Do not expire min_rtt if none was ever available.` `bool min_rtt_expired = !min_rtt_.IsZero() && (now >
(min_rtt_timestamp_ + kMinRttExpiry));` `if (min_rtt_expired || sample_min_rtt < min_rtt_ || min_rtt_.IsZero()) {`

**The defect (derived from those lines).** quinn dropped quiche's two `IsZero` clauses; its unset ProbeRtt clock
(`unwrap_or(true)`) is what fills a zero `min_rtt` at the first acknowledgement, and also what starts today's early
ProbeRtt (§8). §10's patch sets that clock at the start, so for 10 s `is_min_rtt_expired` is false and `0 >
rtt.min()` never holds: `min_rtt` stays zero, every BDP target is zero and `get_target_cwnd` returns `init_cwnd`
(240 000 B). In Startup the window grows anyway (below); once `is_at_full_bandwidth`, `calculate_cwnd` sets it to
`min(240 000 + max_ack_height, cwnd + bytes_acked)` and holds it there until the 10 s expiry. The pacing rate is
`bandwidth × gain` and never reads `min_rtt`, so it stays at 2.4–3.0 Gbit/s while the window is pinned.

**The traces agree (derived from §11's rows).** The 7 WTs visits that left Startup entered Drain at 240 000 B plus
48 024–116 160 B (`max_ack_height`'s range, theory), e.g. round 3's fill: 7 470 047 B at 326.4 ms, 295 111 B at
327.4 ms in Drain. The trace's `min_rtt_us` (40 050 µs there) is quinn's `RttEstimator`, not BBR's own, which is why
§11 could not see it. The 13 that stayed in Startup never declared full bandwidth.

**Replayed offline (measured, a unit test).** `server/tests/bbr_window.rs`
`bbr_s_window_after_startup_is_its_initial_one_when_the_probe_rtt_clock_starts_with_the_connection`: an
`RttEstimator` captured from a loopback quinn handshake with `initial_rtt` 40 ms (quinn calls `on_ack` before its first
sample, so `min()` reads 40 ms), then `BbrConfig::default()` driven 2 s on a modelled link: one 1 200 B packet each
9.6 µs (1 Gbit/s), each acknowledged alone 40 ms after it left, the sender never idle, no loss.

| build | BBR's `min_rtt` at 2 s | full bandwidth | window at 2 s |
| --- | --- | --- | --- |
| default (`bbr` today) | 40 ms | yes | 10 001 300 B (2 × 125 MB/s × 40 ms + ack height) |
| `lab-probe-rtt-clock-at-start` | 0 ns | yes | 241 300 B (240 000 + 1 300) |

Mutants, each run and each failing the test: the default build without the expiry clause in `on_ack`'s update (its
window falls to 241 300 B, `min_rtt` 0 ns: the mechanism alone reproduces the freeze); the patched build with the fix
below (its window 10 001 300 B, `min_rtt` 40 ms). The gate's `lab-probe-rtt-clock-at-start` step runs both `bbr_s_`
tests. *Fixtures and limits:* a modelled link, not §10's rig: no queue, no Chrome, no ack batching, one ack per
packet, so its ack height (1 300 B) is not the traces'; it shows the mechanism and the window's floor, not a visit's
time. Step (3) of the plan, a traced rig run, was not needed and was not run.

**Today's `bbr` (theory from the source, the traces agree).** It cannot do the same: its first acknowledgement
finds the clock unset, so `min_rtt` takes `rtt.min()` (the 333 ms initial RTT, as quinn calls `on_ack` before its
first sample; §11's traces' first line reads `min_rtt_us` 333 000) and the next batch lowers it to the measured ~40 ms;
it is never zero again. Every WT visit of §11 that reached ProbeBw ended with its window at 13.9–28.7 MB (r4's plain
fill stayed in Startup, 33.9 MB).

**A second line, not this defect (theory, reported).** `calculate_cwnd` line 327 reads `else if (self.cwnd_gain <
target_window as f32) || (self.acked_bytes < self.init_cwnd)` where quiche's reads `else if (congestion_window_ <
target_window ||`: `cwnd_gain` (2.885) is always below a target of at least 4 × the MTU, so Startup's window grows by
every acknowledged byte with no target. §11's Startup windows, 35.1–39.5 MB at a 5 MB bandwidth × delay, agree.
Nothing measured here says it costs a visit (no drop at the shaper in §11).

**Fix proposed, not built in the product:** in the lab patch, take the first sample as quiche does: `if
self.min_rtt.is_zero() || self.is_min_rtt_expired(now, app_limited) || self.min_rtt > rtt.min()`. Offline it keeps
the clock at the start (`bbr_s_first_probe_rtt_…` passes, Startup at 5 ms) and restores the window (10 001 300 B).
Whether it also removes the late start and §11's ~60 ms F0 cost on the rig is unmeasured: §10's run again, with the fix.

## 14 · For the owner, in plain words (why the window stayed small)

The small window was a bug in our own lab patch's interaction with quinn, not a second hidden quinn behaviour. quinn's
BBR keeps its "shortest round trip seen" at zero until its 10-second clock says it is time to measure it; today that
clock is unset at the start, so the first acknowledgement fills it in (and also triggers the early slow phase that
makes visits late). Our patch started the clock, so for the first 10 seconds the round trip stayed zero, and BBR, once
it decided the link was full, sized its window from a zero round trip: just its starting 240 KB. Google's original
code, which quinn copied, has an explicit "if it is still zero, take the sample" rule that quinn left out. A one-line
addition puts it back; a test reproduces the frozen window without a browser and shows the line removes it. Nothing in
the product changed. If you want, the next step is §10's run again with the fix, to see whether it gives the fast
start without the cost. Separately, quinn's Startup window has no ceiling (a typo against Google's code); nothing here
shows it hurting, and the default controller remains your call (§9).

## 15 · The patch with its first sample, on the same rig (pre-registered before its rows)

*Fixed 2026-12-23 by the session that builds and runs it, before any counted row; the owner's word for a lab-only run
12-23. The default build does not change.*

**The decision:** is the clock-at-start patch, with §13's line, worth proposing? Whether it then enters the product or
goes to quinn is the owner's.

| outcome on WTf, the patch with the line | leads to |
| --- | --- |
| all three pass (below) | proposed to the owner: into the product's build or to quinn; the cell `300-40` as a second check |
| any one fails | set aside; this page names the failing reading and what would bring it back |
| WT has fewer than 3 slow visits of 20 and WTs none | the late start cannot be compared: say so; the other two tests still read |

* **The change, lab only.** `patches/quinn-proto-0.11.19-probe-rtt-clock-at-start.patch` gains §13's line in `on_ack`:
  `if self.min_rtt.is_zero() || self.is_min_rtt_expired(now, app_limited) || self.min_rtt > rtt.min()`, under the same
  feature `lab-probe-rtt-clock-at-start`. Test: `server/tests/bbr_window.rs` (renamed
  `bbr_s_window_after_startup_follows_the_link_when_the_probe_rtt_clock_starts_with_the_connection`): with the feature,
  BBR's `min_rtt` at 2 s is 40 ms and its window over 4 MB; the patch at `1cf3b2aa2` (no line) fails it (`0ns` against
  `40ms`, measured); the default build passes it; `bbr_s_first_probe_rtt_…` still passes with the feature (the clock is
  kept).
* **Arms**, all traced, all the `lab-get,telemetry` build: **WT** (today's `bbr`), **WTs** (the feature, its patch as at
  `1cf3b2aa2`: §11's arm), **WTf** (the feature with the line). The workflow builds WTs from that commit's patch file;
  both patched servers print `probe_rtt_clock_at_start`, the arm names them.
* **Rig:** §10's: §7's rig, no net log, cell `1000-40`, run `5`, ten rounds, both kinds, seed
  `wt-start-first-sample-2026-12-23`, interleaved in the seeded order: 60 visits, 20 an arm. Workflow
  `.github/workflows/wt-start-first-sample.yml` on a push to `claude/wt-start-window-read`, plan
  `lab/wt-start-mode/plan-first-sample.json`; a smoke (one round, 6 visits) first, not counted.
* **Reading** (`split.py`, as §11's plus three columns): late starts (F0 ≥ 350 ms); **held**: BBR past Startup at the
  visit's end with its window under 1 MB (on §11's rows it marks the 7 WTs visits §11 named and no WT visit, checked
  before this run); **lost bytes**: quinn's count at the visit's end (bytes it declared lost and sent again), visits with
  any and their median; F0 median against WT's with a 95 % bootstrap interval (seeded, 10 000 resamples); the plain
  fills; BBR's modes to frame 0.
* **The three tests (pass):** (1) WTf's late starts no more than WTs's; (2) no WTf visit held; (3) WTf's F0 not slower
  than WT's: the interval of the median difference does not lie wholly above 0. **Reported, not judged:** lost bytes,
  the plain fills, F0 against WT's fast visits.
* **Predictions (theory, §13):** WTf as WTs to frame 0: no ProbeRtt before it, every visit fast, F0 median ~280 ms (the
  line changes `min_rtt`, and in Startup the window grows by what is acknowledged whatever the target: §13's second
  line), so test (3) passes with WT's late starts in its median; no visit held, its window past Startup 13–29 MB as WT's
  ProbeBw ones; plain fills as WTs's unheld ones (~580 ms). WT as §11 (10 or more of 20 late). WTs as §11 (7 held of
  20, within chance). **Refuted by** any WTf visit late, any held, or test (3) failing.
* **Not read here:** 10 s in (the first ProbeRtt, as today's every later one), other cells, a phone, another browser,
  `cubic-restart`, the second line of §13.
* **The second check, run `6`** (fixed with run 5's rows in hand, before its own): the same arms, seed, tests and
  predictions at `300-40`, where §2's WT was late in 28 of 30; plan `lab/wt-start-mode/plan-first-sample.json` with that cell.
* **Fixtures and limits:** §5's.

## 16 · The patch with its first sample: runs 5 and 6, 2026-12-23 (measured)

Run 5: 51383286279 at `b183b60c4`, cell `1000-40`, page `f8443d20a` (smoke 51381347319, 6 visits, not counted: every
step present, both patched servers' banners as built). Run 6: 51387485467 at `4816a362b`, cell `300-40`, page
`514dc6f79`. GitHub `ubuntu-24.04`, Chrome 158 headless, check 1 passed in both, 60 visits each, none failed, every
frame exact. Rows `lab/wt-start-mode/rows/{1000-40-run-5,300-40-run-6}.jsonl`, traces `rows/trace/{1000-40-5,300-40-6}-*`,
readings `rows/split-run-{5,6}.md`. Two pushes of rows re-ran run 5's plan (51387441880, 51387475909); both were
cancelled and none of their rows is used.

| cell | arm | late (F0 ≥ 350 ms) | F0 median (range) | held | window past Startup | plain F, ms | jump J median |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1000-40 | WT, today's `bbr` | 19 of 20 | 486 (218–543) | 0 | 18.8–38.5 MB (19) | 789–890 | 107 |
| 1000-40 | WTs, the clock only | 0 | 269 (261–316) | **6** | 0.26–0.43 MB (6) | 572–624; **2 128, 4 039** | 107; **372, 388** |
| 1000-40 | WTf, with the line | **0** | 269 (265–273) | **0** | 31.7–39.5 MB (3) | 571–580 | 107 |
| 300-40 | WT | 13 of 20 | 485 (211–541) | 0 | 11.2–23.6 MB (19) | 1 117–1 488 | 344 |
| 300-40 | WTs | 1 | 279 (273–497) | **5** | 0.26 MB (5) | 1 171–1 398; **3 985, 4 148** | 376 |
| 300-40 | WTf | **0** | 278 (273–293) | **0** | 22.7 MB (1) | 1 171–1 205 | 385 |

"Window past Startup": the visit's end, among those whose BBR left Startup (their count); the others stayed in Startup.

**The three tests (§15), WTf:**

| test | 1000-40 | 300-40 |
| --- | --- | --- |
| (1) late starts no more than WTs's | 0 against 0: pass | 0 against 1: pass |
| (2) no visit held | 0 of 20: pass | 0 of 20: pass |
| (3) F0 median − WT's, 95 % interval not wholly above 0 | −218 ms (−232 to −189): pass | −207 ms (−229 to +10): pass |

**Reported, not judged:**

* **F0 against today's fast start.** WTf's 269 and 278 ms are ~50 ms above WT's few fast visits (218 at 1000-40, one
  visit; 236 at 300-40, seven): the line does not change Startup's growth from 240 KB (§11, §13), so WTf's first image
  is WTs's, not today's lucky one. It is 210–220 ms ahead of today's median, because today is late in 13–19 of 20.
* **Jumps at 300-40:** WTf's median 385 ms against WT's 344 (ranges 309–514 and 134–469); equal at 1000-40 (107).
* **Bytes sent twice (quinn's lost count).** At 1000-40 one or two visits an arm, ≤ 32 KB. At 300-40 every visit of
  every arm: medians 10.3 MB (WT), 10.8 (WTs), 11.5 (WTf) a visit of ~35 MB, while the shaper dropped a median 359–389.5
  sends a visit (*corrected 2026-12-23*: first given as 718–779 packets, netem's and `tbf`'s counts added, which count
  the same drop twice, and read as packets; §18). quinn counted ~7 100–8 000 packets lost a visit, and in one visit read
  (WTs, round 0) it sent 33 123 packets while 24 210 crossed the shaper, the client's received datagrams. Across the 59
  visits with a drop, the packets quinn had sent by the counters' read that never crossed number 17.8–22.9 for each drop
  the shaper counted, median 20.6 (*measured*, §18; *corrected 2026-12-23*: first given as 18–25 from quinn's totals
  at the connection's close, which add the packets sent after the counters were read, 17.8–30.4). The shaper drops a
  whole GSO send (up to 24 packets, the server's batch) and counts it as one, read in the kernel's source (§18), so its
  drop count reads sends, not packets, and this rig's "no drop at the shaper" holds only as "none". The same in all
  three arms, so not this patch's.
* **Against §15's predictions:** all held (no ProbeRtt before frame 0 in WTf, every visit fast, F0 ~270–280 ms, none
  held, fills as WTs's unheld ones) but one: 17 and 19 of 20 WTf visits never left Startup, and the 4 that did ended at
  22.7–39.5 MB, above the predicted 13–29.

**Verdict, scoped (§5's fixtures, two cells at 40 ms, the first ~1.5 s of a connection):** the patch with its first
sample passes all three tests in both cells. It removes the late start (0 of 40 against today's 32 of 40) and the held
window (0 of 40 against the clock-only patch's 11 of 40); its first image is ~50 ms behind today's fast visits and ~210
ms ahead of today's median. **Proposed to the owner** for the product's build or for quinn. Not read: 10 s in, other
round trips, loss, a phone, another browser; the shaper's drop count at 300-40 is read in §18.

## 17 · For the owner, in plain words (the patch with its first sample)

We put back the one line from Google's original that quinn's copy lost, and ran today's server, the earlier patch and
the patch with that line side by side on the test link at two speeds. With the line, no visit started late (today: 32
of 40 did) and no visit got stuck with a tiny sending window (the earlier patch: 11 of 40 did). The first image arrives
in about 270–280 ms every time: about 50 ms slower than today's lucky visits, but about 210 ms faster than today's
typical one, which is late. Nothing else got worse that we judged; jumps at the slower speed were ~40 ms slower in the
middle, not judged. So it is worth proposing. Whether it goes into our build (a patch we carry) or to quinn's
maintainers (it fixes their copy of Google's code) is your call. Separately, at 300 Mbit/s every server, today's
included, resends about a third of the bytes, and the test link's drop counter counts each lost batch of up to 24
packets as one (§18 read it; *corrected 2026-12-23* from "seems to"); it is not caused by this patch.

## 18 · What the shaper's drop count counts: read, 2026-12-23

*Question:* §16 found 17.8–30.4 packets quinn sent that never crossed the shaper for each drop the shaper counted, at
300 · 40 in every arm. Does `tc -s`'s `dropped` count packets or the server's GSO sends? Every page that quotes a drop
count from `lab/fast-link/run.mjs`'s counters reads on the answer. *Protocol:* the kernel's source first, then run 6's
rows already on file; a rig run only if the source left it open. It did not; nothing was run.

**Sources** (Linux v6.8, fetched 2026-12-23; the lines quoted are the same on `master` that day; the runners' kernel
is not recorded in the rows, `ubuntu-24.04`'s 6.x):

* The qdisc sees a GSO send whole: segmenting happens after the dequeue. `net/sched/sch_generic.c`, `sch_direct_xmit`:
  "`/* Note that we validate skb (GSO, checksum, ...) outside of locks */ if (validate) skb =
  validate_xmit_skb_list(skb, dev, &again);`". `net/ipv4/udp.c`, `udp_send_skb`, builds one skb a send:
  "`skb_shinfo(skb)->gso_segs = DIV_ROUND_UP(datalen, cork->gso_size);`". TCP's sockets always build GSO skbs,
  whatever the device's `gso off`: `net/core/sock.c`, `sk_setup_caps`: "`if (sk_is_tcp(sk)) sk->sk_route_caps |=
  NETIF_F_GSO;`".
* `tbf` splits a send only above its `max_size`, which is the `burst` given: `net/sched/sch_tbf.c`, `tbf_change`:
  "`if (tb[TCA_TBF_BURST]) { max_size = nla_get_u32(tb[TCA_TBF_BURST]);`"; `tbf_enqueue`: "`if (qdisc_pkt_len(skb) >
  q->max_size) { if (skb_is_gso(skb) && skb_gso_validate_mac_len(skb, q->max_size)) return tbf_segment(skb, sch,
  to_free);`" and otherwise "`ret = qdisc_enqueue(skb, q->qdisc, to_free); if (ret != NET_XMIT_SUCCESS) { if
  (net_xmit_drop_count(ret)) qdisc_qstats_drop(sch);`". The rig's `burst` is 65 536 B at 300 and 1 000 Mbit/s
  (`lab/fast-link/checks.mjs`); quinn's send is at most 24 packets (`patches/quinn-0.11.11-mtu-gso.patch`:
  "`const MAX_TRANSMIT_SEGMENTS: usize = 24;`"), ~35.9 KB at its 1 452-byte packets: never split.
* `tbf`'s queue is a byte FIFO that drops the whole skb: `net/sched/sch_fifo.c`, `bfifo_enqueue`: "`if
  (likely(sch->qstats.backlog + qdisc_pkt_len(skb) <= sch->limit)) return qdisc_enqueue_tail(skb, sch); return
  qdisc_drop(skb, sch, to_free);`"; one drop is one increment: `include/net/sch_generic.h`: "`qstats->drops++;`".
* netem, the root, counts its child's drop again: `net/sched/sch_netem.c`: "`err = qdisc_enqueue(skb, q->qdisc,
  &to_free); ... if (err != NET_XMIT_SUCCESS && net_xmit_drop_count(err)) { qdisc_qstats_drop(sch);`".
* `Sent … pkt` counts packets: `include/net/sch_generic.h`, `bstats_update`: "`skb_is_gso(skb) ?
  skb_shinfo(skb)->gso_segs : 1`".

**Theory, from those lines:** on this rig `dropped` counts GSO sends (or TCP GSO skbs), each up to 24 QUIC packets,
and netem's equals `tbf`'s; `Sent … pkt` and the client's received datagrams count packets. So a drop count is not
comparable with a packet count, and adding the two qdiscs' counts doubles it. *Predicts:* per visit, the packets quinn
had sent by the counters' read that never crossed are at most 24 for each counted drop; quinn's own lost count equals
those packets.

**Measured** (run 6, `300-40`, 60 visits, GitHub `ubuntu-24.04`, §5's fixtures; quinn's sent packets at its last
50 ms sample before the counters' read, the page's end; `lab/wt-start-mode/shaper_drops.py`, output
`rows/shaper-drops-run-6.md`):

| arm | visits with a drop | sends dropped, median | packets never crossed, median (range) | of those sent | packets a dropped send: median (range) | over 24 | quinn's lost − never crossed, median |
| --- | --- | --- | --- | --- | --- | --- | --- |
| WT | 20 | 367 | 7 104.5 (4 309–9 631) | 22.3 % | 20.0 (17.8–22.9) | 0 | 1 |
| WTf | 20 | 389.5 | 7 937 (6 972–9 754) | 23.6 % | 20.7 (19.3–21.4) | 0 | 0 |
| WTs | 19 | 360 | 7 419 (1 801–9 782) | 23.4 % | 20.7 (18.4–21.3) | 0 | 1 |

Both predictions hold: no visit above 24 a drop, and quinn's lost count matches the packets that never crossed to a
median of 0–1 (the 50 ms sampling leaves up to ±551 in one visit). §16's ratios above 24 came from quinn's totals at
the connection's close: the server sent up to 3 716 more packets after the page had its frames and the counters were
read. Packets dropped are ~20 times the counted drops.

**Verdict, scoped (this rig's shaper, `burst` 65 536 B, quinn's 24-packet send; read in source, checked on one cell's
60 visits):** `dropped` counts sends, not packets. The pages are corrected in place: §16 here;
[`fast-link.md`](fast-link.md) §7; [`../design.md`](../design.md)'s overflow line; `docs/rig-limits.md` §3. A count
of zero stays zero, so §2, §11 and the other "no drop at the shaper" lines stand. The rig keeps the count and names
its unit at its line (`lab/fast-link/run.mjs`); the packets come from quinn's own lost count in the traces. No kernel
counter on this shaper gives dropped packets without changing how it queues (a `tbf` that splits every send, or a
shaper past the server's own interface, where packets arrive one by one).

**Sent per byte needed** (quinn's sent bytes ÷ the frame bytes delivered, run 6, *measured*): WT 1.36 (1.24–1.61),
WTs 1.40 (1.12–1.47), WTf 1.41 (1.32–1.47), against the 1.047–1.049 that crossed the shaper for each byte needed in
`fast-link.md` §7 (headers alone).
**A cost on a real link or only this rig's** (*theory*): the excess is the sender's overshoot into a 100 ms queue. A
shaper that drops whole sends changes how losses cluster, not how many bytes overflow: a byte queue of 3.75 MB admits
the same bytes whether they come as packets or as 36 KB sends, within one send. A real bottleneck of that depth would
drop about the same bytes one packet at a time. The same sender's excess was measured at 20 Mbit/s · 150 ms through a
relay and through a kernel qdisc in a router's namespace, whose `tbf` meets packets one by one (its `burst`, 3 028 B,
is below any send, so it splits whatever arrives whole; *theory*)
([`sent-bytes.md`](https://github.com/dary-dc/wt-pacs/blob/claude/sent-bytes/docs/transport/evidence/sent-bytes.md),
2.11 and 2.05 against the kernel's `bbr` 1.07), and its fix is in flight there. *Would refute it:* the same arms
through a shaper that queues packets showing a ratio near 1.05; not run. Whether quinn's `bbr` reacts differently to
24 packets lost at once than to the same packets lost one by one is not read.

## 19 · For the owner, in plain words (the drop count)

The test link's counter said a visit lost about 360 packets; quinn said it lost about 7 400. Both were right about
different things. The server hands the kernel up to 24 packets at a time as one bundle, and the test link drops a
bundle whole and counts it once, so its count was of bundles. We read this in the kernel's code and checked it on the
60 visits already run: every dropped bundle held 18 to 23 packets, and quinn's loss count matches the packets that
never arrived. The pages that read the count as packets are corrected: at 300 Mbit/s about a quarter of the packets
sent never arrive, not about 1.5 %. That loss is real: the server sends 1.36 to 1.41 bytes for every byte the viewer
needs, and a real link with the same queue would lose about the same, so it is a cost to readers, not just a quirk of
the test link. The fix for that over-sending is already being worked on separately; nothing new is needed for it here.
