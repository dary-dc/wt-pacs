state: done
started: 2026-12-09 09:16 UTC
heartbeat: 2026-12-09 11:57 UTC
by: vLLDV2og
outputs: claude/host-iw-real bab825f57 (docs/transport/evidence/host-iw-real.md, design.md's line, docs/lines/transport.md T2; 60f9a79d3 the jump.mjs fix), from claude/release-v0 5ae01d87e; claude/net-check 48d832423 (release-v0 merged), fd982e6fe (jump.mjs fix), asks up to 989fd2bf4; lab-host/jobs 20261209-0923-iw-real-u, -1004-iw-real-d (withheld, over 1 MiB), -1041-iw-real-d2, -1118-iw-real-u2; net-check runs 48269472138, 48269778827 (probes), 48270172919, 48277269273, 48283729500, 48290097111; rows in docs/queue/HOST-IW-REAL/. No PR (none named), nothing merged.
## Resume
2026-12-09 09:16 UTC: claimed. Next: read the brief, the procedure, `docs/queue/TRANSPORT-HOST-PROGRAM.md` §Program rank 1 and HOST-TOOLS-GATHER's host notes; write the protocol and rule here before any row; take HOST-LOCK before the first job.
2026-12-09 09:18 UTC: protocol written (below), before any row. Next: merge claude/release-v0 5ae01d87e into claude/net-check (arms-aware rounds, stamp lines, assign.py); a one-check probe of dbts_b1-q8-g8's decoder route; then run U (usb_cine) and run D (dbts_b1-q8-g8), each an arms.sh job plus one net-check run, HOST-LOCK held.

2026-12-09 09:24 UTC: claude/net-check merged with release-v0 (48d832423), two probes run (see the amendment), HOST-LOCK held. Run U launched: job 20261209-0923-iw-real-u + net-check run (usb_cine, cell F, 38 min). Next: when both end (~10:02), read.sh RUN_ID > docs/queue/HOST-IW-REAL/u-rows.txt, copy results/20261209-0923-iw-real-u from origin/lab-host/results, assign.py switch.jsonl u-rows.txt; then run D the same way with series dbts_b1-q8-g8 (job ...-iw-real-d); then the analysis. If the session ends mid-run: wait for both, then continue from read.sh.
2026-12-09 10:04 UTC: run U done and read (4 complete blocks, see Runs); run D launched 10:04. Next: when D ends (~10:40), read.sh + results + assign + analyze as for U (prefix d-); then a rerun U2 of usb_cine with the fixed tool for the blocks U lost (host time allows: the program's room for a rerun); then the analysis and evidence on claude/host-iw-real.
2026-12-09 10:41 UTC: run D's results withheld (over 1 MiB); D2 launched without stats at 10:41. Next: when D2 ends (~11:18), d2- rows as for U; then decide U2 (a usb_cine rerun without stats) by host time; then evidence on claude/host-iw-real.
2026-12-09 11:19 UTC: D2 read (12 blocks). U2 launched 11:18. Next: when U2 ends (~11:55), u2- rows as for D2, free HOST-LOCK, then the verdict and docs/transport/evidence/host-iw-real.md on claude/host-iw-real.
2026-12-09 11:57 UTC: done. HOST-LOCK freed at 11:57, the host left as found (621caeaa5, host mode, stats). Nothing left to resume. Next: HOST-IW-REAL-REVIEW (a session other than vLLDV2og).
## Protocol (written 2026-12-09 09:18 UTC, before any row, by this session)

Source: `docs/queue/TRANSPORT-HOST-PROGRAM.md` §Program rank 1 and its M1 correction; tightened here, never loosened.

* **Arms** (server flags, `lab/host/arms.sh` on the host's `host`+`stats` deploy of `claude/release-v0` 621caeaa5, the `-stats` image
  built with `telemetry lab-levers`): **A** the incumbent (no flag: 12 000 B), **AA** the incumbent again (no flag), **B**
  `initial-window-bytes=38400`. Three arms in one job: `lab/order.mjs`'s Williams square and its mirrors, so every block holds A, AA
  and B once each, each at every position equally often over 6 blocks. The A/A comparison is thereby interleaved through the whole
  run at the same slot length as B's (M1 asks one A/A block first; interleaving it is the stricter form: same runner, region, minutes).
* **Runs**: run U, series `usb_cine` (`--decoder htj2k`), and run D, series `dbts_b1-q8-g8` (decoder as the probe shows its route);
  one GitHub-hosted runner each (one region, one RTT), `"arms": ["ts"]` (the product's WebTransport client), the viewer's check
  (`client/viewer/check.mjs --url`), which opens the host's page as a user does, so the opening ask is the product's. Each run:
  `arms.sh slot_s=45 blocks=12 stats A AA:... B:initial-window-bytes=38400` (36 slots, about 33 min of host, *derived* from 45 s
  plus about 10 s a recreate) and a net-check run with `minutes` covering it. Host time for both about 66 min (the program's 60).
* **Readings**, per check: `fill` and `first exact on screen` (ms, the check's own line), complete-and-exact or not, the runner's
  `RcvbufErrors` delta; the check placed in an arm by `assign.py` (1 000 ms margin), else dropped with why. Per slot, the server's
  path rows (`slot-<n>-<arm>/`): the first session's RTT, cwnd and bytes. The runner's region and `where.sh`'s TCP RTT a run.
* **Statistic**: per block, the median of each reading over the block's checks for each arm; the paired difference B-A and AA-A
  per block, as a fraction of A; its median over the 12 blocks and a 95 % bootstrap interval (10 000 resamples of blocks, seed 1).
* **Rule** (program rank 1 with M1): **adopt B** only if, in both series, (1) B-A's median on first exact picture is at most -2 %,
  (2) its 95 % interval excludes 0, and (3) its magnitude exceeds the A/A spread (|AA-A|'s 95 % interval's upper end) on the
  same reading; and in neither series is B-A's median fill above +2 % with an interval excluding 0. Anything else is a **tie,
  and a tie keeps A** (12 000 B). A check that fails (not complete and exact) in B and in no A or AA slot is reported first and,
  if B fails more often than A in either run, B is refused whatever the times.
* **Prediction** (the program's, *theory*/*derived*, before rows): first exact picture 0 to -5 %, never better than one RTT
  (about 114-197 ms); fill within +-3 %; or a cost on larger asks if the path's policer acts as a shallow queue.
* **Bounds named in the result**: the host's ceiling (about 53 Mbit/s each way, outside both kernels, HOST-CEILING), the
  runner's (4 vCPU, SwiftShader, software decode, `rmem_max` 1 MiB, about the path's BDP: a run whose B checks show
  `RcvbufErrors` rising is called client-bound), one region a run. Never claims: a cellular loaded RTT, a phone's handshake.

### Protocol amended (2026-12-09 09:22 UTC, before any measured row; probes only)

* Probe 1 (net-check run 48269472138, us-east-1, TCP RTT 113 ms): the viewer's check on `dbts_b1-q8-g8` fails by its own
  terms (16 of 50 frames, 0 exact, `av1-webcodecs`): the host's `host` deploy runs no exact server (HOST-TOOLS-GATHER's
  path-stats: "exact not running"), so the view series has no exact frame here, and the check's 50-frame window ends early.
* Probe 2 (run 48269778827, a westus-class runner, TCP RTT 195 ms): `lab/net-client/jump.mjs --cell F` on it: 2 of 2 OK,
  firstShownMs 4 303 and 4 205, fillMs 4 014 and 3 966, about 6-7 s a check.
* **So both runs use `jump.mjs`'s cell F** (one instrument for both series): readings `firstShownMs` (frame 0 shown, page
  clock from navigation) and `fillMs`. For `usb_cine` (lossless HTJ2K) frame 0 shown is the first exact picture; for
  `dbts_b1-q8-g8` it is the view's first picture, **not exact** (no pair deployed): the rule's "first exact picture" reads as
  "first picture" for run D, a narrowing said here before its rows. Cell F checks no pixels; usb_cine's exactness on this host
  stands on HOST-T7-PUBLISH's 54 of 54. On probe 2, frame 0 shows after the fill's end (the runner's software AV1 decode), so
  run D's first picture may be client-bound; the result says so if B and A tie there for that reason.

## Runs

* Run U: lab-host job `20261209-0923-iw-real-u` (arms.sh at release-v0 5ae01d87e) and net-check run at claude/net-check (usb_cine, F, 38 min), pushed 09:23 UTC. Host job 09:24:04-09:54:38Z exit 0 (36 slots); net-check run 48270172919 (us-west-2, TCP RTT 197 ms), 281 checks, 141 placed (A 49, AA 47, B 45). Rows: `HOST-IW-REAL/u-rows.txt` (read.sh), `u-host/` (the job's results: switch log, 36 slots' server path rows), `u-placed.jsonl` (assign.py), `analyze.py`, `paths.py`. **Flaw found**: 5 checks that began during a recreate waited 180 s on a refused handshake (jump.mjs ignored the page error), emptying 3-4 slots each: 4 of 12 blocks complete. Fixed for later runs: claude/net-check fd982e6fe (a page error ends the visit; tested on a local page throwing that error: 2 s against a hang).
* Run D: lab-host job `20261209-1004-iw-real-d` and net-check at claude/net-check 0fe01b916 (dbts_b1-q8-g8, F, 36 min, the fixed jump.mjs), pushed 10:04 UTC. Host job 10:04:35-10:35:28Z exit 0 but **its results withheld**: `"scrubbed": false, "why": "$RESULTS holds more than 1 MiB"` (HOST-ARMS-REVIEW M1's risk: the dbts fills' path rows), so the switch log is lost and no check can be placed. The runner's rows are kept as `d-rows-unplaceable.txt` (net-check run 48277269273, westus3, TCP RTT 159 ms): 403 checks, 2 errors, each ended at once by the fixed jump.mjs (U: 5 hangs of 180 s in 281).
* Run D2: the same without `stats` (switch log only; U carries the path rows): job `20261209-1041-iw-real-d2`, net-check run 48283729500 pushed 10:41 UTC. Host job 10:42:08-11:12:30Z exit 0, run centralus, TCP RTT 143 ms: 492 checks, 321 placed (A 106, AA 107, B 108), 0 failed in a slot, 12 of 12 blocks. Rows `d2-rows.txt`, `d2-host/`, `d2-placed.jsonl`, `d2-analysis.txt`.
* Run U2: usb_cine again, no stats, the fixed check: job `20261209-1118-iw-real-u2`, net-check pushed 11:18 UTC. Evidence branch claude/host-iw-real 60f9a79d3 (release-v0 + the jump.mjs fix).

## Result

1. **Adopt 38 400 B** by the rule written before the rows (*measured*): B−A on the first picture −9.5 % [−9.6, −8.9] (U,
   `usb_cine`, 4 blocks), −8.4 % [−9.6, −6.5] (D2, `dbts_b1-q8-g8`, 12 blocks), −9.9 % [−10.2, −9.3] (U2, `usb_cine`, 11
   blocks); A/A at most ±1.1 %; fill −11.4, −6.6, −11.0 %, never higher. No check failed in a slot (0 of 742 placed).
   *Corrected 2026-12-09 (HOST-IW-REAL-REVIEW B1, m1; HOST-IW-REAL-FIX): B wins by the rule **within its cells**, and the
   default does not move on it (item 6); the A/A at most ±1.1 % is the first picture's: D2's fill A/A is +1.7 % [+1.0, +2.6].*
2. In time (*derived*): 223 ms sooner at 143 ms RTT, 290-309 ms at 197 ms: 1.5-1.6 RTT, near slow start's 1.7 (*theory*, RFC
   9002 §7.3.1); the program's prediction (0 to −5 %, never past one RTT, from the relay) was wrong in size.
3. Server path rows (run U only): loss 0.01-0.03 % in every arm, B lowest; the larger first window raised no loss here.
4. **Bounds**: the host's path, about 53 Mbit/s each way capped outside both machines (HOST-CEILING); GitHub-hosted runners in
   us-west-2 (197 ms) and centralus (143 ms), 4 vCPU, SwiftShader, `RcvbufErrors` never rose (not client-bound); one viewer at
   a time; `dbts_b1-q8-g8`'s first picture is the view's, not exact (no exact server on the `host` deploy). Not tested: an ask
   behind a queue (the relay's +12 to +25 % for 38 400 B), a cellular loaded RTT, a phone.
5. **Tooling found and fixed**: `jump.mjs` waited 180 s after a refused handshake during a recreate (U lost 8 blocks): a page
   error now ends the visit (on claude/net-check and claude/host-iw-real; *not reviewed*). An arms job with `stats` on
   `dbts_b1-q8-g8` passes the 1 MiB results cap and loses its switch log (run D): HOST-ASK-QUEUE and the rest should run
   `stats` only with short jobs or small series.
6. **Owed**: the build that moves the server's default to 38 400 B (adopt-if-no-regression: no owner word needed), after
   HOST-IW-REAL-REVIEW; HOST-ASK-QUEUE could run B beside its arms to settle the queued-ask case. Gate not run (docs and one
   lab script changed); `check_links.py`, `check_personal_paths.sh`, `comment_budget.sh` OK.
   *Corrected 2026-12-09 (HOST-IW-REAL-REVIEW B1; HOST-IW-REAL-FIX): no build is owed. 12 000 B is the owner's call of
   2026-10-13 (`docs/transport/link-conditions.md` item 3), and its one measured cost, a 250 KB ask behind a 10-packet queue
   (+11.8 %, relay), is outside these cells; RFC 9002 §7.2 says "Endpoints SHOULD use an initial congestion window of ten
   times the maximum datagram size". The default moves on the owner's word, or after the queued case runs on the host with a
   38 400 B arm (HOST-ASK-QUEUE). "Adopt-if-no-regression" does not apply: a measured trade-off exists elsewhere.*

**For the owner, in plain words**: the server starts each connection sending a small burst and doubles it every round trip.
I tested starting with a burst about three times bigger (38 400 bytes instead of 12 000) on the lab host's real internet
path, switching the setting back and forth every 45 seconds while a test machine opened the viewer over and over, so both
settings saw the same network. The first picture appeared about 0.2-0.3 seconds sooner (8-10 %), and the whole series
finished loading 7-11 % sooner, on both an ultrasound cine and a breast tomosynthesis series, with no extra packet loss.
Swapping the setting with itself moved nothing by more than about 1 %, so the gain is real. By the rule we set beforehand,
the bigger start becomes the default; the code change is a small follow-up. What this does not show: a jump made while a
download is running on a congested link (an earlier lab test saw a cost there), or a phone's mobile network. Nothing to
decide now.

*Corrected 2026-12-09 (HOST-IW-REAL-FIX)*: the paragraph above says the bigger start "becomes the default" and "Nothing to
decide now". It does not: in October you kept 12 000 bytes as the default because a lab test found the bigger start about
12 % slower when a request squeezes through a small network buffer, and the internet standard recommends the smaller start.
Today's test had no such buffer, so the win is recorded and the default stays yours to move, or waits for the queued test on
the host.
