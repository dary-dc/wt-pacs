# LIST-LIMIT-AND-CONTROLLER-REVIEW: findings

Blind review, 2026-12-31, by a session that wrote none of LIST-LIMIT-AND-CONTROLLER (its `by:` GzrAP3ba, this one
cQyezcmk), of `docs/queue/LIST-LIMIT-AND-CONTROLLER/page.md` and its model at ledger `d3e525f598`, against its brief
(`docs/queue-list-2026-12-30.md` §Briefs) and §Reviews of `docs/queue-measure-2026-12-22.md`.

**Verdict: fix rows.** One blocker (B1): the page's one "undo", quinn's BBR held in Startup by W, is not what its own
model does. B1 also removes the premise of the appended BBR-HELD-STARTUP-FIX. The rest holds: the sources, the
regions, the derived numbers, and the model's rows, which reproduce byte for byte.

## What was checked, and holds

* **Sources, read again at the cited lines** (quinn-proto 0.11.19 from crates.io): `connection/mod.rs:947`
  (`self.app_limited = buf.is_empty() && !congestion_blocked;`), `:635` (pacing sets `congestion_blocked`), `:1534` and
  `:1622` (the flag passed to `on_end_acks` and `on_ack`); `congestion/cubic.rs:102` (an application-limited
  acknowledgement returns at once), `:122` (`let t = now - ca_start_time;`), the one-MTU step at `:160`;
  `congestion/bbr/mod.rs:213` (`is_min_rtt_expired` false when application-limited), `:309` (Startup's
  `self.cwnd += bytes_acked` under a guard that compares the gain 2.885 with a window in bytes), `:373`
  (`check_if_full_bw_reached` returns when application-limited, before its recovery test), `:485` (`window()` drops
  the recovery window in Startup); `connection/pacing.rs:92` (`window as f64 * 1.25 * elapsed_rtts`);
  `streams/state.rs:845` (`send_window.saturating_sub(self.buffered_data)`: W bounds written and unacknowledged
  data, the QUIC send buffer included, so in flight ≤ W − U). Each reads as the page quotes it.
* **Theory:** in flight = min(C, W − U), so W never lengthens a queue the controller keeps short. The three regions,
  the ceiling (W − 2P) ÷ (m + a), the queue bound (W − R m) ÷ R (an upper bound: it drops U and R ā), the two-session
  bound (2W − R m) ÷ R and the neighbour ceiling were rederived by hand and agree.
* **Derived:** `limit.py` rerun; its output matches `limit.txt` and §2's table.
* **Model:** `run.sh`'s steps rerun against a fresh quinn-proto 0.11.19 (rustc 1.100.1, this container).
  `late_acks.tsv` and `two_sessions.tsv` are identical to the rerun. All 280 rows of `regions.tsv` and all 30 of
  `near_short.tsv` appear verbatim in the rerun's 320 (the 10 not committed are near-short at 10 MB). The figures the
  page quotes from them (c725 Cubic 131/284/551/551 ms; BBR 129/278 ms; app-limited shares 0.96/0.92/0.11/0.00;
  BBR's window 63 MB) are in those rows.
* **Brief coverage:** items (1) to (6), one proposal and the plain-prose explanation are all there. Cubic's two
  departures (t counts held time, against RFC 9438 §4.2; the regrowth runs at slow start's pace) are read correctly,
  and the page gives its reason for leaving them unfixed.

## B1 (blocker): quinn's BBR is not held in Startup in the model; its window grows in ProbeBw, through the ack-height term

*The claim* (§1.2, §4, §6's table row, the Verdict, the owner's prose, and the brief of BBR-HELD-STARTUP-FIX): "if W
holds the sender before Startup has seen three rounds without growth … BBR never leaves Startup". The model is said
to show it: "still held at 10 s … at c725 (2 MiB, 4 MiB, 10 MB), far …, fast … and near-short". The model never
read BBR's mode. The claim was inferred from the window's growth.

*Found* (model, the page's own `wsim.rs`, with a trace added to a scratch copy of `congestion/bbr/mod.rs`:
`bbr-trace.patch`; rows `modes.tsv`, `probebw-target.txt`; `WSIM_BBR=1` or `WSIM_BBR2=1` with `WSIM_TRACE=<link>,bbr,<W>`):
* On every link and W the page names, BBR goes **ProbeRtt** at its first acknowledgement, because
  `probe_rtt_last_started_at` is `None` and so counts as expired (`:213`–`:216`). `is_at_full_bandwidth` is set
  during that ProbeRtt (three rounds with no growth at a 4-packet window), and BBR then sits in **ProbeBw** with
  `full = true` (`modes.tsv`). The far link alone passes through Startup, for less than a second, and leaves it
  through Drain. **No run is in Startup when W first binds, or at 10 s.** `transport-conclusions.md` §1 already
  records this departure: "ProbeRtt entered at the first acknowledgement not application-limited" (*Corrected
  2026-10-10*).
* In ProbeBw the window is `target_window.min(cwnd + bytes_acked)` (`:326`), with `target_window` = gain × BDP +
  `max_ack_height` (`:316`). At c725, 2 MiB, gain × BDP is 336 kB, but `max_ack_height` is 45 MB at round 56 and
  71 MB at round 104 (`probebw-target.txt`). Near-short and no-W runs show the same. The bandwidth estimate stays at
  6.44 MB/s (51.5 Mbit/s, half the link's 103, the halving §0 describes). Acknowledgements outrun that estimate, so the
  aggregation epoch never resets (`update_ack_aggregation_bytes`: it resets only when "the ack arrival rate is less
  than or equal to the max bandwidth") and the excess grows without bound.
* So the window's growth under W is the **same mechanism §0 distrusts without W** ("the ack-height term then
  inflates the window"). The page cannot quote one and distrust the other. The window does shrink: c725 2 MiB,
  63.2 MB at 15.5 s, then 56.6 MB at 16.5 s (`WSIM_TRACE` row, `wsim_trace`), as the windowed maximum of ack heights
  expires. That contradicts "losses do not shrink it" and "without end".
* BBR-HELD-STARTUP-FIX would change nothing in this model: BBR is in ProbeBw when W binds, and the patch touches only
  Startup. Its check, "held Startup gone at c725 2 MiB", cannot fail, because the model has no held Startup to remove.

*What survives:* the reading. Held Startup is possible in theory, wherever W binds while BBR is still in Startup.
After the initial ProbeRtt that needs a Startup entered because the ProbeRtt rounds were application-limited.
**Not shown** on any of the model's links. What also survives: under quinn's BBR, in this model, **W is the only
working limit**, but **not because W holds BBR**: BBR's window is unbounded in the model with or without W. That
reverses the Verdict's "W undoes one thing". *Theory:* the ack-height inflation follows from quinn calling `on_ack`
once per packet, so with acknowledgements every two packets the first packet's ack rate is halved and the second's
is 0. Real quinn does the same, so this may not be an artefact of the model, which turns §0's "distrusted" into a
question to settle.

*Fix rows:* LIST-LIMIT-AND-CONTROLLER-FIX corrects the page: §1.2's BBR row and paragraph, §4's rate-fall item,
§6's "held in Startup" row, §6's better way, the Proposal's fix bullet, the Verdict and the owner's prose. With a
mode trace per run, it either shows a held Startup on a link or withdraws the claim, and says what then bounds quinn's
BBR. It replaces BBR-HELD-STARTUP-FIX's premise, or withdraws that row, with the mechanism the trace shows. Its
review is LIST-LIMIT-AND-CONTROLLER-FIX-REVIEW. BBR-HELD-STARTUP-FIX was already running at this review's push. A note
under its brief points it here.

## Minors (none blocks)

* **m1.** §Sources: "its two patches touch neither congestion nor pacing". `claude/release-v0` carries four
  quinn-proto patches (`patches/quinn-proto-0.11.19-*`). `held-ack-no-rtt` changes which acknowledgements give an RTT
  sample, an input to both controllers. No patch touches `congestion/` or `pacing.rs`. The model runs the unpatched
  crate, which should be named as a limit.
* **m2.** §0 and the Verdict say "the model's seven" links; `wsim.rs` `links()` has eight.
* **m3.** §3: the burst of acknowledgements "sends it at once". The pacer's bucket is
  `window × 2 ms ÷ srtt`, clamped to 10 to 256 packets (`pacing.rs` `optimal_capacity`, `MAX_BURST_SIZE`), and then
  refills at 1.25 × window ÷ srtt. With a window far above what is under way, that is close to unpaced, but a burst is
  capped at 256 packets. Say so.
* **m4.** §1.2: "its window grows by W's worth every round". At c725 the window is 63 032 kB at 10 s for 2 MiB,
  4 MiB and 10 MB alike (`regions.tsv`), so it is set by what was delivered, not by W (and per B1, by the ack height).
* **m5.** The model's MTU is 1 200 bytes. The product's path MTU after discovery is larger. Name it among §0's lacks,
  since the packet counts in the loss thresholds and the burst cap follow from it.

## For the owner, in plain words

The page's main reasoning holds: W can only shorten the network's queue, never lengthen it, and on slow links it
allows seconds of queue. Its one alarming finding does not hold. That finding was that W traps our default
controller, quinn's BBR, in its start-up phase. Reading the controller's state inside the page's own simulation shows
something else: BBR leaves start-up within the first fraction of a second. What makes its limit grow without bound is
a different part of quinn's BBR, an allowance for bunched acknowledgements, fed by a bandwidth estimate that reads
half the real rate. That happens with W or without it. So the fix row already started would change nothing there.
The page should be corrected, and the fix aimed at what the trace shows, before the trial relies on either.
