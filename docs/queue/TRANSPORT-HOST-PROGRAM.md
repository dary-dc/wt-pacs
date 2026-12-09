# TRANSPORT-HOST-PROGRAM

state: done
started: 2026-12-09 04:25 UTC
heartbeat: 2026-12-09 04:30 UTC
by: PPuPKFme
outputs: this file (§Program, the ranking and each question's protocol); eleven rows appended to docs/queue-2026-12-09.md after HOST-LINK-PROFILE-REVIEW (HOST-ARMS, HOST-ARMS-REVIEW, HOST-TOOLS-GATHER, HOST-IW-REAL, HOST-ASK-QUEUE, HOST-CC-POLICER, HOST-OUTAGE, each measuring row with its review), claude/work-ledger 2503e8ae4. No product branch, no PR, nothing merged.
## Resume
2026-12-09 04:25 UTC: claimed.
2026-12-09 04:28 UTC: inputs read (docs/lines/transport.md §Open on claude/release-v0; V0-INVENTORY T1-T11 and §Gaps; HOST-CEILING
and its review's B1; HOST-SERVER-STATS; HOST-FIRST-RUN, -FIX, HOST-T7-PUBLISH, HOST-EXACT-4434, TRANSPORT-HOST-RESULTS; the held
and local transport rows; claude/cell-profiles:docs/transport/link-profiles.md §4; transport-conclusions.md's §The answer and
§The deciding fact). Program written below. Next: append the rows to docs/queue-2026-12-09.md, then the result.
2026-12-09 04:29 UTC: eleven rows appended to docs/queue-2026-12-09.md after HOST-LINK-PROFILE-REVIEW (HOST-ARMS, its review, HOST-TOOLS-GATHER, ranks 1-4 each with its review). Next: the result, done.

2026-12-09 04:30 UTC: done. No line doc written: the transport line doc lives on the product branches; the rows' evidence lands there. Next: TRANSPORT-HOST-PROGRAM-REVIEW (blind: does each row decide something, is its prediction stated before its rows, does it fit the host's time), and HOST-ARMS.

## What the host and the runners can and cannot answer (the frame every row below reads)

* **Ceiling** (*measured*, HOST-CEILING, its review): about 53 Mbit/s each way over UDP, 45-47 for one cubic TCP flow, the cap
  **outside both kernels in both directions** (HOST-CEILING-REVIEW B1: not the host's own egress, a policer or shaper on the path,
  not told apart); RTT at rest 114-161 ms (runners in four US regions), no loss at rest (800 of 800 echoed). The host's own queue
  adds burst drops from 25 Mbit/s offered (*measured*, `docs/queue/HOST-CEILING-REVIEW/down-loss-vs-sndbuf.txt`).
* **So a profile put on the host's egress** (HOST-LINK-PROFILE) is the path's bottleneck only below the cap: **40 Mbit/s or less**
  (*derived*: 53 less a margin for the spread 52.5-53.2 and the host's burst drops); its delay adds to 114-197 ms of real path.
* **The client**: a GitHub-hosted runner, 4 vCPU, headless Chromium on SwiftShader, software decode, `rmem_max` 1 MiB; the region
  is the provisioner's draw (HOST-T7-PUBLISH's flaw). **The bandwidth-delay product at the cap is about 1 MB** (*derived*:
  53 Mbit/s x 160 ms / 8 = 1.06 MB), the size of the runner's largest receive buffer: every row records the runner's
  `RcvbufErrors` before and after (`where.sh` already reads the buffers) and calls a test client-bound when it rises.
* **The server's view**: HOST-SERVER-STATS' path rows (RTT, min RTT, cwnd, congestion events, lost and sent packets and bytes, a
  closing row a session), once the `-stats` image exists, which needs `claude/host-server-stats` in `claude/release-v0` (the image
  workflow builds only there).
* **Arms are server flags** (`--congestion`, `--initial-window-bytes`, `--send-window-follows-cwnd`, `--stream-mode`; *read*,
  `server/src/main.rs`'s parse tests on `claude/release-v0`; two are per-series flags refused under `--root`), and `deploy.sh`
  takes none today. *Corrected 2026-12-09 05:45 UTC (TRANSPORT-HOST-PROGRAM-FIX, B1)*: `--stream-mode per-frame-asks-first` and `--send-window-follows-cwnd` are compiled only under the `lab-levers` feature (*read*, `server/src/transport/stream_mode.rs` and `lab_levers.rs` on `claude/release-v0`), and no image carries it (`deploy/Containerfile` builds with `SERVER_FEATURES` only; `claude/host-server-stats`'s `-stats` tag is `SERVER_FEATURES=telemetry`): the lab-only `-stats` tag is built with `telemetry lab-levers`, the product's tag unchanged, by HOST-ARMS (its output in `docs/queue-2026-12-09.md`). **Interleaving needs both arms inside one runner run** (one region, one RTT): the switch is the host's, on a
  clock, and rows are assigned to arms by the host's switch log, not by run.
* **Never answerable here**: a phone's radio, its loss mix, its decode or paint; UDP blocked by a network; rootless publish (the host
  runs rootful Docker only); anything above about 50 Mbit/s (a rented host's question); Safari; a field failure rate.

## Program: each open question, ranked by return per host hour

Return is judged as: does a host result move a decision (a default, a wire choice, a deploy setting) or only add a reading; how
likely the host can decide it inside the limits above; how many host minutes it takes. Host minutes are jobs that hold the host
(its §The host is one at a time), builds excluded.

| rank | question | decision it feeds | theory and prediction (labelled) | protocol (rule before rows) | host min | needs first | never claims |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **T2** the initial window, 12 000 or 38 400 B, at a real RTT, with the opening ask | the server's default (adopt-if-no-regression: no owner word needed) | *theory*: slow start grows cwnd by one segment an acknowledged segment (RFC 5681 §3.1: "During slow start, a TCP increments cwnd by at most SMSS bytes for each ACK received that cumulatively acknowledges new data."); *Corrected 2026-12-09 05:45 UTC (TRANSPORT-HOST-PROGRAM-FIX, m2)*: the server speaks QUIC, whose source is RFC 9002 §7.3.1: "While a sender is in slow start, the congestion window increases by the number of bytes acknowledged when each acknowledgment is processed." The derivation holds either way; so a 3.2x larger first window saves about log2(3.2) = 1.7 round trips on a cold transfer larger than both windows. *derived*: at 114-197 ms that is 190-330 ms on a cold first ask without the opening ask; *measured on the relay* (IW-REAL-RTT): -25 to -34 % without the opening ask, 0 to -5 % with it, +22 % in one `lte-trace` cell. *Corrected 2026-12-09 05:45 UTC (TRANSPORT-HOST-PROGRAM-FIX, m1)*: the +22 % was withdrawn (IW-REAL-RTT-REVIEW B1: the `lte-trace` push cost is the trace's phase, not the window; corrected by IW-REAL-RTT-FIX); the cost that stands is +12 to +25 % on a 250 KB ask behind a 10-packet queue (*measured*, relay; `docs/lines/transport.md` T2), the shallow-queue case rank 3's theory predicts for this path. **Prediction**: with the opening ask (the product), first exact picture 0 to -5 %, never better than one RTT; fill within ±3 %; *Corrected 2026-12-09 05:45 UTC (TRANSPORT-HOST-PROGRAM-FIX, m1)*: or, if the path's policer acts as a shallow queue, a cost on asks of the 250 KB kind, which the rule's no-regression clause refuses | ABBA blocks of 38 400 (B) and 12 000 (A) on the host's clock inside each runner run, `usb_cine` and `dbts_b1-q8-g8`'s first picture, 2 runs x 12 blocks; read the server's first-session rows for the first ask's bytes and time. Rule: adopt B if the first exact picture's median is lower by at least 2 % in both series and no fill median is higher by more than 2 %; else keep A | 60 | HOST-ARMS, the stats image | a cellular loaded RTT (the profile's queue is not a radio's), a phone's handshake |
| 2 | **T3** an ask behind a fill: ranked streams (PR 473's `per-frame-asks-first`) and the send window that follows cwnd, against today's one stream, on a real RTT behind a deep queue | the ask path (a wire change is the owner's: the row brings the evidence, not the change) | *measured, relay* (ASK-BOUND): jumps x0.15-0.58 on LTE and LOSS forms; after a jump on deep queues the fill x1.06-1.10, ~7.8 % more packets, not frames sent twice; the relay's userspace hop is a floor in every arm. *theory*: an ask waits behind up to the stream credit in flight, 6 MiB, which at 40 Mbit/s is 1.26 s (*derived*), so a ranked stream's gain grows with queue depth and RTT. **Prediction**: jump latency x0.2-0.6 for ranked and send-cap arms against today at 40 Mbit/s + the LTE profile's queue; the fill's x1.06-1.10 reproduces if it is the transport's, vanishes if it was the relay's | three arms (P today, R ranked, W send cap), ABBA-rotated on the host's clock, the check's scroll-jump timing over `dbts_b1-q8-g8` at the LTE profile capped to 40 Mbit/s and with no profile; 9 blocks an arm. Rule: an arm is better if its jump median is lower in both forms and its fill median not higher by more than 3 %; the x1.06-1.10 is "reproduced" if R's fill is 1.04 or more in 7 of 9 blocks on the profile | 120 | HOST-ARMS, HOST-LINK-PROFILE (reviewed), the stats image; *Corrected 2026-12-09 05:45 UTC (TRANSPORT-HOST-PROGRAM-FIX, B1)*: the stats image built with `telemetry lab-levers`, without which R and W do not exist on the host (W still needs HOST-ARMS's `--root` answer); the check's jump timing (exists in `check.mjs`? the build row checks, else adds it) | a phone's queue, a radio's loss |
| 3 | **T1, the part a path can give**: `cubic-restart` against `bbr` on a policed real path | whether `bbr` stays opt-in (its "+2-13 % on clean cells" measured only on the relay) | *measured*: the cap is outside both kernels, a policer or shaper (HOST-CEILING-REVIEW). *theory*: a token-bucket policer drops without a standing queue, the case where a loss-based controller backs off and a model-based one does not, so BBR may hold the rate Cubic loses; on a shaper both tie. **Prediction**: one session's fill of `dbts_b1-q8-g8` with no profile: BBR 0.85-1.0x Cubic's time; with the LTE profile's 0.1 % random loss at 40 Mbit/s: BBR 0.3-0.8x (relay: 0.11-0.12 at 1 %) | two arms ABBA on the host's clock, 12 blocks each, no profile and the LTE profile; server rows give loss and cwnd. Rule: BBR "costs on a clean real path" if its no-profile fill median is higher by 2 % or more in 2 runs; *Corrected 2026-12-09 05:45 UTC (TRANSPORT-HOST-PROGRAM-FIX, m3)*: the LTE-profile form is **a reading, not a decision**: its 0.3-0.8x prediction is checked and reported, and no default moves on it this week (T1 needs the phone); the policer is read from the rows (loss without RTT rise) | 90 | HOST-ARMS, HOST-LINK-PROFILE, the stats image | the target's loss mix (a phone's radio: CC-REAL-LINK, local); it informs T1, never withdraws `bbr` alone |
| 4 | **T8, the part a path can give**: an outage on the host's egress (3 s, 5 s, 60 s, 300 s) during a fill | the client's `stallMs` 3 s and `dialMs` 5 s and the re-dial deadline (PR 494's fix) at a real RTT | *measured, loopback*: back 7 s after a 300 s outage without the fix, not within 200 s after a 60 s one; *theory*: at 114-197 ms a re-dial costs 1-2 RTT of handshake, so the fix's numbers hold within about 0.4 s. **Prediction**: with the fix, the fill resumes within dial deadline + 0.4 s of the link's return for every length | the profile's `loss 100%` for each length, 3 runs each, the release's client; *Corrected 2026-12-09 05:45 UTC (TRANSPORT-HOST-PROGRAM-FIX, m4)*: a total loss on the whole egress also cuts the host's own control path (the runner's git fetch and push over SSH, any coordinator SSH): the outage matches the product's ports only if HOST-LINK-PROFILE's job can match them, else it takes the whole egress and the job pushes nothing during it, its results only after HOST-LINK-PROFILE's removal, which is what recovers the control path; rows: the link's return (host clock), the session's first byte after it (server rows), the check's completion. Rule: the fix holds if every resume is within its deadline + 2 RTT | 60 | HOST-LINK-PROFILE, the stats image; the fix in `claude/release-v0` (the build row checks) | a handover, a screen lock, an idle radio (all a phone's: SURVIVAL-DEVICE-RUN, local) |
| 5 | **T5** the exact frame on its own session (A, the pair on 4434) or first in the view's (C) | the exact path | *derived*: C's floor x0.15-0.49 of A's during a download; *measured, relay*: not decided, the relay a floor in every arm, A bimodal. **Prediction**: at 114-197 ms, A pays a dial (about 1-2 RTT) only when not pre-dialled, C pays the fill's queue | A is deployed (HOST-EXACT-4434); C is lab-only and needs building into a deploy | 90 | C deployable (a build of a day, not this week) | a phone |
| 6 | **T6's nginx hop**: the WebSocket through nginx on TCP 443 against the server's own TCP 4433 | the deploy's WebSocket path (WS-NGINX-443, UDP-PORT-REACH) | *measured, a hint*: the published arm's WebSocket fill 2 505-3 378 against 2 371-2 493 ms in one matched pair (HOST-T7-PUBLISH, 3 checks) | two deploy modes ABBA on the clock, ws only | 45 | WS-NGINX-443 in the release | a UDP-blocked network (the WebSocket's reason to exist) |
| 7 | **T10** the open path at a real RTT (PRs 491, 492) | the owner's (a data cost) | *derived*: 0.97 RTT = 110-190 ms at these RTTs | a reading only | 30 | both in the release | the data cost, which decides it |
| 8 | **several sessions on one link** (two viewers, two series) | admission and fairness defaults | *theory*: two Cubic flows share a policer about evenly | — | 60 | HOST-ARMS | above 50 Mbit/s |
| — | pacing and GSO (the cap of 24) on a policer | the build's GSO cap | *theory*: a 24-segment burst is about 35 KB, more than a small bucket holds | needs a second server image (the cap is a build option): later | 60 | a build | — |
| — | T4, T11, T9, T7 rootless, ECN, a mobile NAT | — | a phone, Safari, rootless podman, or a path with ECN marking: none here | — | — | — | — |

*Corrected 2026-12-09 05:45 UTC (TRANSPORT-HOST-PROGRAM-FIX, M1)*: **every rule above has a noise floor**, on a path whose RTT at rest spans 113.65-160.9 ms medians, p95 up to 203 ms (*measured*, `docs/transport/evidence/host-ceiling.md`). A threshold (rank 1's 2 %, rank 2's "lower" and 3 %, rank 3's 2 %) counts only when, in the same rows, (a) the paired difference's 95 % bootstrap interval (pairs within an ABBA block, as IW-REAL-RTT did) excludes 0, and (b) the difference is larger than an A/A block's: each measuring row runs one A/A block (the incumbent in both slots, same length as an arm's) first and reports its spread beside each threshold. A difference inside the A/A spread or with an interval spanning 0 is a tie, and a tie keeps the incumbent. Rank 4's rule is an absolute deadline, not a difference, and needs neither. The measuring rows may tighten this, never loosen it; each verdict states which it met (Amendment 23's quality of evidence).

**Host time to 12-11 18:00** (*derived*): the tools land through one gather (HOST-TOOLS-GATHER, not before the reviews of
HOST-SERVER-STATS, HOST-LINK-PROFILE and HOST-ARMS, about 12-09 18:00 at the queue's pace), leaving about 48 h of wall clock with
one measuring row at a time; ranks 1 to 4 take about 330 host minutes plus their builds and reviews, which fits with room for a
rerun each. Ranks 5 to 8 and the two last lines are named for later: 5 needs C built into a deploy (more than this week holds), 6
waits for WS-NGINX-443, 7 decides nothing here, 8 after 1 to 4.

**Order** (appended to the table): HOST-ARMS (build) and its review; HOST-TOOLS-GATHER; HOST-IW-REAL (rank 1), HOST-ASK-QUEUE
(rank 2), HOST-CC-POLICER (rank 3), HOST-OUTAGE (rank 4), each with its review after it. A review never holds the host.

## Result

* **The program** (§Program above): ten open transport questions read against what the lab host and GitHub-hosted runners can
  answer (about 53 Mbit/s each way, the cap outside both machines; 114-197 ms of real path; a 4-vCPU runner with 1 MiB of receive
  buffer, about the path's bandwidth-delay product, *derived*). Ranked by return per host hour: **1. T2** the initial window at a
  real RTT (a default, 60 min); **2. T3** an ask behind a fill, ranked streams and the send cap, off the relay (120 min); **3. T1's
  path part**, `cubic-restart` against `bbr` on a policed real path (90 min); **4. T8's path part**, outages of 3 s to 300 s against
  the release's re-dial deadline (60 min). Each has its decision, its labelled theory and prediction, its rule written before any row.
* **Named for later**, with why: T5 (the lab's C not deployable this week), the WebSocket's nginx hop (waits for WS-NGINX-443), T10
  (decides nothing here), several sessions on one link (after 1-4), pacing and GSO (a second image). **Never here**: T4, T9, T11,
  rootless publish, ECN, a mobile NAT, anything a phone's radio, decode or paint decides, anything above about 50 Mbit/s.
* **The one tool the program needs first** is HOST-ARMS: today a server arm can only change between runner runs, and each run lands
  in a region of its own (HOST-T7-PUBLISH's flaw), so arms are switched on the host's clock inside one run, ABBA, by a switch log.
* **Host time** (*derived*): tools gathered about 12-09 18:00 at the queue's pace, then about 330 host minutes for ranks 1-4 within
  12-11 18:00, room for one rerun each. Nothing was run against the host by this row.
* **Fixtures and limits**: a reading of the ledger and the branches named in the Resume at 12-09 04:25-04:30 UTC; every prediction is
  *theory* or *derived* from relay measurements, none measured on the host; the ranking is a judgment, for its review to test.

**For the owner, in plain words**: the lab host can now answer real transport questions, but only some, and only below about
50 megabits a second. I listed every open transport question and asked of each: would a result from this host change a setting or
a choice, and how many hours of the host would it take? Four come first: how big the server's first burst should be (it may
shave a round trip off the first picture), whether a jump should overtake the background download on its own stream, how the two
congestion controllers behave on the host's real, rate-limited path, and whether the viewer reconnects on time after the link drops
for seconds to minutes. Each has a written guess and a rule for deciding before any number is taken. One small tool comes first,
so both settings can be compared inside the same test run instead of on different days and routes. What only your phone can tell
(radio losses, its decoder, mobile networks blocking UDP) stays with the phone sittings. Nothing to decide now.
