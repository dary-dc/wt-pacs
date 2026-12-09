state: started
started: 2026-12-09 09:16 UTC
heartbeat: 2026-12-09 09:18 UTC
by: vLLDV2og
outputs: (none yet)
## Resume
2026-12-09 09:16 UTC: claimed. Next: read the brief, the procedure, `docs/queue/TRANSPORT-HOST-PROGRAM.md` §Program rank 1 and HOST-TOOLS-GATHER's host notes; write the protocol and rule here before any row; take HOST-LOCK before the first job.
2026-12-09 09:18 UTC: protocol written (below), before any row. Next: merge claude/release-v0 5ae01d87e into claude/net-check (arms-aware rounds, stamp lines, assign.py); a one-check probe of dbts_b1-q8-g8's decoder route; then run U (usb_cine) and run D (dbts_b1-q8-g8), each an arms.sh job plus one net-check run, HOST-LOCK held.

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
