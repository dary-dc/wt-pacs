state: done
started: 2026-12-09 09:47 UTC
heartbeat: 2026-12-09 12:52 UTC
by: hUTtmrWs
outputs: claude/host-ask-queue 995014744 (b73116006 the tools; 995014744 docs/transport/evidence/host-ask-queue.md, docs/transport/design.md and docs/lines/transport.md T3, one line each); merged into claude/net-check at a3c28b4c5; lab-host/jobs 20261209-1201-askq-aa, -1201-askq-n; net-check runs 48296697203, 48296742868 (pilot), 48297322899; rows in docs/queue/HOST-ASK-QUEUE/; no PR (the brief names none), not merged
## Resume
2026-12-09 09:47 UTC: claimed (docs/queue-2026-12-09.md, first due row: needs HOST-TOOLS-GATHER done, TRANSPORT-HOST-PROGRAM-FIX-REVIEW done). HOST-LOCK is held by HOST-IW-REAL (run U to about 10:00, then run D). Next: read the brief, `docs/queue/TRANSPORT-HOST-PROGRAM.md` §Program rank 2 and its corrections, HOST-IW-REAL's protocol and probes; write this row's protocol and rule here before any row; check R and W are reachable on the `-stats` image and `HOST-LINK-PROFILE`'s LTE profile at 40 Mbit/s; take HOST-LOCK only when HOST-IW-REAL frees it.
2026-12-09 09:54 UTC: built and pushed `claude/host-ask-queue` b73116006 (arms.py `profile=<name>`: the link profile on before the first slot and off after the deploy is put back, also on a failure and SIGTERM; 3 new tests in arms_test.py, 5 mutants each failing one: no profile_off, terminate instead of killpg, no wait for `applied`, any profile name, a fixed hold; rounds.mjs takes `cell` as a list, a check each in turn, checked with a stub jump.mjs; lab-host.md §10 one sentence). Protocol written below, before any row. Next: wait for HOST-LOCK (HOST-IW-REAL holds it, run U then run D); then take it, merge claude/host-ask-queue into claude/net-check, run the pilot, then the counted jobs as below.
2026-12-09 11:17 UTC: resumed as a stalled row (heartbeat 09:55, by 4rXuqpsv) by hUTtmrWs. HOST-LOCK held by HOST-IW-REAL (run D2, then maybe U2). Next: check the L install and R/W on the `-stats` image; take HOST-LOCK when HOST-IW-REAL frees it (this row precedes HOST-CC-POLICER in the table); then as above.
2026-12-09 11:18 UTC: claude/host-ask-queue merged into claude/net-check (a3c28b4c5; arms_test.py 9 passed; no ask.json change, so no run). Protocol amended (below) before any row. Next: take HOST-LOCK when HOST-IW-REAL frees it; then the pilot (two net-check runs, J1 x2 on each series), then the A/A job and the counted job, form N.
2026-12-09 11:57 UTC: HOST-LOCK taken (HOST-IW-REAL freed it 11:56). Next: the pilot, two net-check runs of `"cell": "J1", "rounds": 2` on dbts_b1-q8-g8, then dbts_b1 (P deployed, no arms job); rows read with read.sh into docs/queue/HOST-ASK-QUEUE/pilot-*.txt.
2026-12-09 12:01 UTC: pilot read (series dbts_b1-q8-g8, slot 60 s, 9 blocks; below). Launched lab-host/jobs 20261209-1201-askq-aa and -1201-askq-n (5ae01d87e, no stats) and one net-check run (48 min). Next: when all end (~12:52), read.sh RUN_ID > HOST-ASK-QUEUE/n-rows.txt; copy results/20261209-1201-askq-{aa,n} from origin/lab-host/results; lab/net-client/assign.py <switch log> n-rows.txt per job > aa-placed.jsonl, n-placed.jsonl; analyze.py n-placed.jsonl P R W and aa-placed.jsonl P PP; free HOST-LOCK; verdict by the rule; evidence docs/transport/evidence/host-ask-queue.md on claude/host-ask-queue. If the session ends mid-run: wait for both, then continue from read.sh.
2026-12-09 12:51 UTC: form N read (net-check run 48297322899, westus2; 243 checks placed in the counted job, 33 in the A/A job; rows, host results, placed checks and analyze.py output in HOST-ASK-QUEUE/). HOST-LOCK freed. Next: the verdict by the rule, evidence docs/transport/evidence/host-ask-queue.md on claude/host-ask-queue, docs/lines/transport.md, the Result.
2026-12-09 12:52 UTC: done. Evidence on claude/host-ask-queue 995014744; the Result below. HOST-LOCK free since 12:53. Next: HOST-ASK-QUEUE-REVIEW (blind, a session other than hUTtmrWs and 4rXuqpsv).

## Result
Form N only (the path as it is, about 53 Mbit/s, one westus2 runner, `dbts_b1-q8-g8`, 9 blocks of 60 s, 243 checks placed, 0 failed),
*measured*, paired against P per block, median [95 % interval]:
* R (ranked streams, PR 473): J1 jump -34.9 % [-43.8, -28.6], J3 -43.7 % [-45.7, -41.3], lower in 9 of 9 blocks each; fills
  -1.1 %, +2.7 % [+0.9, +4.5], +0.7 % (none above +3 %).
* W (send window follows cwnd): J1 -7.8 % [-22.6, -3.1], J3 -29.0 % [-32.5, -26.2]; fills -5.6 %, -6.2 %, -0.5 %.
* **Verdict by the rule: tie, P kept, provisional.** Form L was not run (the egress helper of lab-host.md §10 is not installed),
  and R's J1 gain (34.9 %) does not exceed the two-block A/A's J1 spread (46.1 %, from one 1 585 ms check).
* PR 473's fill cost (x1.06-1.10 on the relay) did not appear on N: R's J1 fill x1.04 or more in 0 of 9 blocks, J3 in 3 of 9.
* Bounds: the host's ceiling, one runner (software decode, rmem_max 1 MiB, RcvbufErrors never rose), one series, no phone, no radio.

In plain words, for the owner: when a viewer jumps to another frame while the series is still downloading, today's server sends
that frame behind whatever of the download is already queued. On the real internet path to the lab host, the two alternatives
both got the jumped-to frame on screen sooner: giving each frame its own stream with asks ranked first was about 35-44 % faster in
every one of nine rounds, and letting the server's send window follow the congestion window was 8-29 % faster, and neither made
the full download slower by more than 3 %. The fill slowdown seen on the relay for ranked streams did not show here. This is not a
decision yet: the rule written beforehand also needs the LTE-like profile (blocked until the coordinator installs the egress helper
on the host) and a longer A/A control, and changing the wire remains your call.

## Protocol (written 2026-12-09 09:54 UTC, before any row, by this session)

Source: `docs/queue/TRANSPORT-HOST-PROGRAM.md` §Program rank 2, its B1 and M1 corrections; tightened here, never loosened.

* **Arms** (`lab/host/arms.sh` at `claude/host-ask-queue`, on the host's `host`+`stats` deploy of `claude/release-v0` 621caeaa5, the
  `-stats` image built with `telemetry lab-levers`): **P** today's one stream (no flag), **R** `stream-mode=per-frame-asks-first`
  (ranked streams, PR 473), **W** `send-window-follows-cwnd`. One job of three arms: a Williams square and its mirror (every arm at
  every position equally often over 6 blocks). **A/A**: one job `P PP` (P in both, 2 blocks ABBA, the same slot length) run first in
  each form, M1's literal form.
* **Forms**: **N** no profile (the path as it is: about 53 Mbit/s, cap outside both kernels, 114-197 ms); **L** `profile=lte-40`
  (`delay 19ms rate 40mbit limit 2640 loss 0.1%`, server to client only, product ports only; HOST-LINK-PROFILE). L needs the egress
  helper on the host (the coordinator's §10 install, *not done* at 2026-12-09 09:54 UTC by `docs/lines/coordination.md`): if the L job's profile does not
  go on, the job serves no arm (arms.py refuses first), L is reported **not run, blocked on the install**, and the verdict is N's only,
  marked provisional (the rule asks both forms).
* **Client**: one GitHub-hosted runner a job (net-check workflow at `claude/net-check`, `"arms": ["ts"]`, `"minutes"` covering the job),
  `lab/net-client/jump.mjs` cells **J1** (to the last frame, 300 ms after frame 0 is shown), **J3** (to frame 20, the same), **F** (the
  fill alone), taken in turn a check each.
* **The series, decided by a pilot before any counted row** (not counted; P deployed, no arms job, no profile): two checks of J1 on
  `dbts_b1-q8-g8` (the brief's) and two on `dbts_b1` (its lossless HTJ2K form, 50 frames). HOST-IW-REAL's probe 2 saw `dbts_b1-q8-g8`'s
  fill end before frame 0 was shown on a runner (software AV1), so J1 there may time a held frame, not an ask behind a fill. **Rule:** the
  counted runs use `dbts_b1-q8-g8` if both its pilot J1 checks have no `afterFill` and a `jumpMs`; else `dbts_b1` if both of its do; else
  the row stops, reports the pilot and asks for a fixture (no counted row on a series whose jump lands after its fill).
* **Slot and blocks**, set from the pilot's own durations before any counted row: `slot_s` = 2.5 x the longest pilot check (t1-t0) of
  the chosen series, rounded up to 10 s, at least 60 s; `blocks` = 9 (the program's) if 3 x 9 slots x (slot_s + 15 s) fit in 55 min
  (the net-check job's 60-minute bound less its setup), else 6 (a whole Williams cycle); fewer than 6 fits: the row stops and says so.
  `stats` on every job (HOST-ARMS-REVIEW M2). If HOST-IW-REAL's jobs show a result near 1 MiB at its slot count (HOST-ARMS-REVIEW M1),
  the slot count is cut to stay under 0.8 MiB by that size per slot, said here before the run.
* **Readings**, per check: `jumpMs` (J1, J3), `fillMs` (every cell), `afterFill`, `error`, the runner's `RcvbufErrors` delta; placed by
  `assign.py` (1 000 ms margin) or dropped with why. Per slot: the server's path rows (lost and sent packets, cwnd, RTT). The runner's
  region and TCP RTT a run (`where.sh`).
* **Statistic**: per block, the median of each reading per arm and cell; paired difference (X-P)/P a block for X in R, W, and (PP-P)/P
  from the A/A job; the median over blocks and a 95 % bootstrap interval (10 000 resamples of blocks, seed 1). A check with `afterFill`
  or an `error` is out of its cell's jump statistic, counted and reported per arm.
* **Rule** (program rank 2 with M1): an arm X is **better than P** only if, in both forms and for both J1 and J3, (1) its jump's paired
  median is below 0, (2) the interval excludes 0, (3) its magnitude exceeds the A/A spread (the upper end of |PP-P|'s interval, the same
  cell and form); and in no form and no cell is its fill's paired median above +3 % with an interval excluding 0. Else a **tie, and a tie
  keeps P**. An arm with more failed checks than P in either form is reported first and refused whatever the times. R against W is read
  the same way, as a reading. **PR 473's fill x1.06-1.10 "reproduced"** if R's J1 fill is 1.04 x P's or more in at least 7 of 9 blocks
  (5 of 6 if 6) on L; on N it is a reading. A wire change is the owner's: the row brings the evidence only.
* **Prediction** (the program's, *theory*/*derived*/*measured on the relay*, before rows): jump latency x0.2-0.6 for R and W against P
  on L; on N smaller gains (6 MiB at 53 Mbit/s is about 0.95 s of wait, *derived*); F ties; the fill's x1.06-1.10 reproduces if it is the
  transport's, vanishes if it was the relay's.
* **Bounds named in the result**: the host's ceiling (about 53 Mbit/s each way, outside both kernels), the runner (4 vCPU, SwiftShader,
  software decode, `rmem_max` 1 MiB, about the path's BDP: `RcvbufErrors` rising in an arm calls it client-bound), one region a job, L
  one-way (server to client) and IPv4 only. Never claims: a phone's queue, a radio's loss.

### Protocol amended (2026-12-09 09:55 UTC, before any row; read from HOST-IW-REAL's results, nothing run)

* HOST-IW-REAL's run U (job `20261209-0923-iw-real-u`, 36 slots of 45 s, `stats`) answered 1 018 047 B in 39 files, 2.9 % under the
  runner's 1 MiB cap (HOST-ARMS-REVIEW M1); the path rows are about 280 B a session-second, about 630 B a slot-second there (*measured*,
  that job). So **each counted form runs as several arms jobs of whole blocks, at most 1 200 slot-seconds each** (about 0.75 MiB at that
  rate), queued back to back beside one net-check run; a check between two jobs falls outside every slot and `assign.py` drops it, said.
  The Williams order continues across the jobs by starting each job's arms list rotated so that the blocks taken together are rows 0, 1,
  2, ... of the square (`arms.py` starts every job at row 0: block b of the form is row b mod 6, reached by passing the arms in that
  row's order with blocks=1 per job if needed).

### Protocol amended (2026-12-09 11:19 UTC, before any row, by hUTtmrWs; nothing run)

* **Form L is not run, blocked on the install**: the egress helper (`docs/design/lab-host.md` §10) is still not on the host
  (`docs/lines/coordination.md` §Decisions this week: "not installed on the host (the coordinator's §10)"; HOST-OUTAGE blocked on it
  at 10:55 UTC). So the verdict is form N's only and **provisional** (the rule asks both forms), and PR 473's "reproduced" (an L
  reading) is not decided here; N's R/P fill ratio is reported as a reading.
* **No `stats` on the counted jobs**: HOST-IW-REAL's run D, this series with `stats`, lost its whole result to the 1 MiB cap (its
  switch log with it), so the counted jobs run without `stats`, as HOST-IW-REAL's D2 and HOST-CC-POLICER do. The per-slot path rows
  (lost and sent packets, cwnd, RTT) are therefore **not obtained**; they were a reading, never part of the rule. Without `stats` a
  job's result is the switch log and the job's own lines, so the 1 200 slot-second split above is dropped: one counted job of
  whole blocks.
* **Jobs**: `arms.sh` at `claude/release-v0` 5ae01d87e (no profile needed): the A/A job `slot_s=<S> blocks=2 P PP` (4 slots),
  then the counted job `slot_s=<S> blocks=<B> P R:stream-mode=per-frame-asks-first W:send-window-follows-cwnd`; each beside one
  net-check run (`"cell": ["J1", "J3", "F"]`, `minutes` covering the job, a `block` tag). S and B from the pilot as written above.

### The pilot and the counted runs' shape (2026-12-09 12:01 UTC, before any counted row)

* Pilot (not counted; P deployed, no arms job): net-check run 48296697203 (westus, Azure) on `dbts_b1-q8-g8`, J1: jumpMs 674 and
  710, fillMs 4 069 and 4 401, no `afterFill`, checks 6.07 and 6.15 s; run 48296742868 (us-west-2, AWS) on `dbts_b1`, J1: jumpMs
  1 495 and 1 324, fillMs 9 212 and 9 301, no `afterFill`, checks 11.9 and 10.9 s (*measured*; rows `HOST-ASK-QUEUE/pilot-q8.txt`,
  `pilot-b1.txt`). **By the rule the counted runs use `dbts_b1-q8-g8`** (both its J1 checks have a jumpMs and no afterFill).
* **slot_s = 60** (2.5 x 6.15 s = 15.4 s, rounded up to 20, at least 60). **blocks = 9**: 3 x 9 x (60 + 15) s = 33.8 min fits 55.
* Launched together: host job `askq-aa` (`slot_s=60 blocks=2 P PP`), then host job `askq-n` (`slot_s=60 blocks=9 P
  R:stream-mode=per-frame-asks-first W:send-window-follows-cwnd`), both at 5ae01d87e, no stats; one net-check run beside both
  (`"cell": ["J1", "J3", "F"]`, 48 minutes); each job's switch log places the checks separately; a check between the jobs is dropped.
