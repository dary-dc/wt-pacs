state: started
started: 2026-12-09 09:16 UTC
heartbeat: 2026-12-09 11:19 UTC
by: vLLDV2og
outputs: claude/net-check 48d832423 (release-v0 merged), fd982e6fe (jump.mjs fix); lab-host/jobs 20261209-0923-iw-real-u, -1004-iw-real-d, -1041-iw-real-d2, -1118-iw-real-u2; rows in docs/queue/HOST-IW-REAL/
## Resume
2026-12-09 09:16 UTC: claimed. Next: read the brief, the procedure, `docs/queue/TRANSPORT-HOST-PROGRAM.md` §Program rank 1 and HOST-TOOLS-GATHER's host notes; write the protocol and rule here before any row; take HOST-LOCK before the first job.
2026-12-09 09:18 UTC: protocol written (below), before any row. Next: merge claude/release-v0 5ae01d87e into claude/net-check (arms-aware rounds, stamp lines, assign.py); a one-check probe of dbts_b1-q8-g8's decoder route; then run U (usb_cine) and run D (dbts_b1-q8-g8), each an arms.sh job plus one net-check run, HOST-LOCK held.

2026-12-09 09:24 UTC: claude/net-check merged with release-v0 (48d832423), two probes run (see the amendment), HOST-LOCK held. Run U launched: job 20261209-0923-iw-real-u + net-check run (usb_cine, cell F, 38 min). Next: when both end (~10:02), read.sh RUN_ID > docs/queue/HOST-IW-REAL/u-rows.txt, copy results/20261209-0923-iw-real-u from origin/lab-host/results, assign.py switch.jsonl u-rows.txt; then run D the same way with series dbts_b1-q8-g8 (job ...-iw-real-d); then the analysis. If the session ends mid-run: wait for both, then continue from read.sh.
2026-12-09 10:04 UTC: run U done and read (4 complete blocks, see Runs); run D launched 10:04. Next: when D ends (~10:40), read.sh + results + assign + analyze as for U (prefix d-); then a rerun U2 of usb_cine with the fixed tool for the blocks U lost (host time allows: the program's room for a rerun); then the analysis and evidence on claude/host-iw-real.
2026-12-09 10:41 UTC: run D's results withheld (over 1 MiB); D2 launched without stats at 10:41. Next: when D2 ends (~11:18), d2- rows as for U; then decide U2 (a usb_cine rerun without stats) by host time; then evidence on claude/host-iw-real.
2026-12-09 11:19 UTC: D2 read (12 blocks). U2 launched 11:18. Next: when U2 ends (~11:55), u2- rows as for D2, free HOST-LOCK, then the verdict and docs/transport/evidence/host-iw-real.md on claude/host-iw-real.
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
