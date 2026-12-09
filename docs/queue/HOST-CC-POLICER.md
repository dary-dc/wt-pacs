state: done
started: 2026-12-09 10:18 UTC
heartbeat: 2026-12-09 14:23 UTC
by: 9LwxRZFd
outputs: claude/host-cc-policer 6d527b85c (from claude/release-v0 5ae01d87e: docs/transport/evidence/controller-real-path.md, docs/lines/transport.md T1, docs/transport/design.md §Open), not merged, no PR; lab-host/jobs 20261209-1252-ccp-n1, 20261209-1331-ccp-n2; claude/net-check b4dbd441d (N1), c47033881 (N2), 20261209-1410-ccp-p; net-check 92be56e29 (P); rows in docs/queue/HOST-CC-POLICER/
## Resume
2026-12-09 10:18 UTC: claimed (docs/queue-2026-12-09.md, first due row with its needs met: HOST-TOOLS-GATHER done; HOST-IW-REAL and HOST-ASK-QUEUE running). HOST-LOCK is held by HOST-IW-REAL. Next: read `docs/queue/TRANSPORT-HOST-PROGRAM.md` §Program rank 3 and its corrections, write the protocol here before any row, build what the job needs on `claude/host-cc-policer` from `claude/release-v0`, then wait for HOST-LOCK.
2026-12-09 10:22 UTC: protocol written (below), before any row. Nothing to build for form N: `bbr` is in the default build (`server/src/transport/tuning.rs` on `claude/release-v0`) and `arms.sh` takes `B:congestion=bbr` as it stands at 5ae01d87e. HOST-LOCK is held by HOST-IW-REAL (run D to about 10:40, a rerun U2 after); HOST-ASK-QUEUE (earlier in the table) is waiting for it too. Next: take HOST-LOCK when it is free and HOST-ASK-QUEUE has not taken it (or has freed it); then run N1 and N2 exactly as HOST-IW-REAL's runs (a lab-host/jobs file plus `lab/net-client/ask.json` on `claude/net-check`), read with HOST-IW-REAL's `read.sh`, `assign.py`, `analyze.py`.
2026-12-09 10:28 UTC: heartbeat; the two earlier stamps corrected to the date command's clock (10:30 read 10:22). Waiting for HOST-LOCK (held by HOST-IW-REAL, heartbeat 10:24). Next as above.
2026-12-09 11:09 UTC: protocol amended before any row (below): HOST-IW-REAL's run D on this series with `stats` lost its results (over 1 MiB). Still waiting for HOST-LOCK (HOST-IW-REAL's D2 to about 11:18, then maybe U2).
2026-12-09 11:35 UTC: HOST-IW-REAL holds HOST-LOCK to about 11:55 (U2); HOST-ASK-QUEUE (earlier in the table, resumed by hUTtmrWs) takes it next for its pilot and form N. This row waits behind both, heartbeat every 20 min. Next: when the lock is free of both, take it and run N1 (`arms.sh slot_s=45 blocks=12 A AA B:congestion=bbr` at 5ae01d87e plus `lab/net-client/ask.json` `{"series": "dbts_b1-q8-g8", "cell": "F", "arms": ["ts"], "minutes": 36}` on claude/net-check), then N2, then P (blocks=3, stats).
2026-12-09 12:52 UTC: HOST-LOCK taken 12:52 (freed by HOST-ASK-QUEUE). Run N1 launched: lab-host job 20261209-1252-ccp-n1 (`slot_s=45 blocks=12 A AA B:congestion=bbr`, no stats) and net-check b4dbd441d (dbts_b1-q8-g8, F, 37 min). Next: when both end (~13:28), `lab/net-client/read.sh RUN_ID > docs/queue/HOST-CC-POLICER/n1-rows.txt`; copy `results/20261209-1252-ccp-n1` from origin/lab-host/results to n1-host/; `lab/net-client/assign.py n1-host/files/switch.jsonl n1-rows.txt > n1-placed.jsonl`; `analyze.py n1-placed.jsonl`; then N2 the same way, then P (blocks=3, stats); free HOST-LOCK.
2026-12-09 13:31 UTC: N1 read (job 12:53:17-13:23:27Z exit 0; net-check 48306211190, westcentralus, TCP RTT 156 ms, 425 checks, 4 failed outside any slot, 268 placed: A 85, AA 90, B 93; no RcvbufErrors): fill B-A -6.9 % [-8.3, -5.5], AA-A -0.3 % [-2.1, +0.7] (`n1-analyze.txt`). N2 launched: job 20261209-1331-ccp-n2, net-check c47033881. Next: when both end (~14:10), the same reading with prefix n2-; then P (`slot_s=45 blocks=3 stats A AA B:congestion=bbr`, net-check 10 min); free HOST-LOCK; verdict.
2026-12-09 14:10 UTC: N2 read (fill B-A -7.5 % [-8.5, -6.5], AA-A +0.0 % [-0.4, +1.2]). P launched: job 20261209-1410-ccp-p (blocks=3, stats), net-check 92be56e29 (10 min). Next: when both end (~14:22), copy results to p-host/, `policer.py p-host/files`, `paths.py p-host/files`; free HOST-LOCK; verdict; evidence on claude/host-cc-policer.
2026-12-09 14:22 UTC: P read (job 14:11:25-14:19:10Z exit 0, 840 429 B of results; net-check 48320711679, westus2, TCP RTT 181 ms, 105 checks, 0 failed, 56 placed): 73 fills, 1 lost packet in all; fill B-A -10.5 % [-12.1, -8.5]. `growth.py`: B sends 1.29 MB in its first second against 0.50 for A and AA; every fill is 7.52 MB, done within about 2 s server side, peak RTT/min RTT 1.00-1.01. HOST-LOCK freed. Form L not run (the egress helper not installed; `profile=` not in 5ae01d87e). Next: verdict, evidence `docs/transport/evidence/controller-real-path.md` on claude/host-cc-policer, `docs/lines/transport.md` T1, the Result.
2026-12-09 14:23 UTC: done. Evidence on claude/host-cc-policer 6d527b85c (check_links.py 0 unresolved; `scripts/gate.sh --quick --no-browser` stops at its prerequisites here: no WASM build in this container; the change is docs only). Next: HOST-CC-POLICER-REVIEW (blind: rows re-read from the job logs and switch logs, the verdict re-derived by the rule).

## Protocol (written 2026-12-09 10:22 UTC, before any row, by this session)

Source: `docs/queue/TRANSPORT-HOST-PROGRAM.md` §Program rank 3, its m3 and M1 corrections; HOST-IW-REAL's protocol as the template. Tightened here, never loosened.

* **Arms** (`lab/host/arms.sh` at `claude/release-v0` 5ae01d87e, on the host's `host`+`stats` deploy, the `-stats` image): **A** the
  incumbent `cubic-restart` (no flag; `the_default_controller_is_cubic_restart` in `server/src/main.rs`), **AA** the incumbent again,
  **B** `congestion=bbr`. Three arms a job, a Williams square and its mirrors (each arm at every position equally often over 6 blocks);
  the A/A comparison is interleaved through the whole run at the same slot length (the stricter form of M1's one A/A block).
* **Form N** (no profile, the path as it is: about 53 Mbit/s each way, the cap outside both kernels, RTT at rest 114-161 ms
  medians): **two runs**, N1 and N2, each one GitHub-hosted runner (one region, one RTT), `arms.sh slot_s=45 blocks=12 stats A AA
  B:congestion=bbr` (36 slots, about 33 host minutes, *derived* as HOST-IW-REAL's) and a net-check run with `minutes` covering it.
* **Form L** (`profile=lte-40`, 40 Mbit/s, 19 ms, 0.1 % loss, server to client): *needs* the egress helper on the host (the
  coordinator's `docs/design/lab-host.md` §10 install, **not done** at 10:22 UTC by `docs/lines/coordination.md`) and `arms.py`'s
  `profile=` (on `claude/host-ask-queue` b73116006, not reviewed, not in the release). If both are in place when this row holds the
  host, one L run of the same shape follows N2; else L is **not run, blocked on the install**, said in the result. L is a reading,
  never a decision (m3).
* **Client**: `lab/net-client/jump.mjs` cell **F** (the fill alone) on `dbts_b1-q8-g8` (the brief's series), `"arms": ["ts"]` (the
  product's WebTransport client), at `claude/net-check` with HOST-IW-REAL's fix fd982e6fe (a page error ends the visit).
* **Readings**, per check: `fillMs` (the decision's), `firstShownMs` (reported, not decided on: on a runner frame 0 of this series
  shows after the fill, software AV1, HOST-IW-REAL probe 2), complete or not, the runner's `RcvbufErrors` delta; each check placed
  in an arm by `assign.py` (1 000 ms margin) or dropped with why. Per slot, the server's path rows: lost and sent packets, congestion
  events, cwnd, RTT and min RTT. Per run: the runner's region and TCP RTT (`where.sh`).
* **The policer reading** (from the server rows, per arm, *before rows*): a policer shows loss with the smoothed RTT within 20 %
  of min RTT at the loss; a shaper or queue shows the RTT rising above min RTT by more than 20 % before the loss. Reported as the
  share of lossy sessions of each kind; it names the path's kind, it decides nothing alone.
* **Statistic**: per block, the median of `fillMs` over the block's checks for each arm; B-A and AA-A per block as a fraction of A;
  the median over complete blocks and a 95 % bootstrap interval (10 000 resamples of blocks, seed 1): HOST-IW-REAL's `analyze.py`.
* **Rule** (rank 3 with M1): **BBR costs on a clean real path** only if, in **both** N runs, (1) B-A's fill median is at least +2 %,
  (2) its 95 % interval excludes 0, and (3) it exceeds the A/A spread (the upper end of |AA-A|'s 95 % interval). **BBR gains** is the
  mirror (at most -2 %, the same two conditions) in both runs. Anything else is a **tie**. A check that fails in B more often than in
  A in either run is reported first. Whatever the verdict, `bbr` stays opt-in and the default is not moved by this row: it informs T1
  and never withdraws `bbr` alone (the program); a "costs" verdict is the evidence that withdraws the claim of "+2-13 % on clean cells"
  off the relay.
* **Prediction** (the program's, *theory*, before rows): with no profile, BBR's fill 0.85-1.0x Cubic's (a token-bucket policer drops
  without a standing queue, where a loss-based controller backs off and a model-based one does not; on a shaper both tie). With L
  (if run): BBR 0.3-0.8x.
* **Bounds named in the result**: the host's ceiling (about 53 Mbit/s each way, outside both kernels, HOST-CEILING and its review);
  the runner's (4 vCPU, SwiftShader, software decode, `rmem_max` as `where.sh` reads it; a run whose checks show `RcvbufErrors`
  rising is called client-bound); one region a run; one series. Never claims: a phone's radio and its loss mix (CC-REAL-LINK, local),
  anything above about 50 Mbit/s.

### Protocol amended (written 2026-12-09 11:09 UTC, before any row)

* HOST-IW-REAL's run D (`dbts_b1-q8-g8`, 36 slots, `stats`) ended with `"why": "$RESULTS holds more than 1 MiB"`: the switch log was
  lost with the path rows (HOST-ARMS-REVIEW M1); `usb_cine`'s 36 slots already held 1 010 943 B of path rows. So:
* **N1 and N2 run without `stats`** (`arms.sh slot_s=45 blocks=12 A AA B:congestion=bbr`), as HOST-IW-REAL's D2: the fill rule is
  decided on them alone.
* **The policer reading** comes from one short job **P** after N2, with `stats`: `blocks=3` (9 slots, one Williams square and its
  mirror and a square), the same arms and series, its own net-check run; its fills are reported beside N's, never pooled into the rule.
  If P's results are withheld too, the policer reading is reported as not obtained, with why.
* `stats` only sets the path sampler's two variables (`lab/host/compose.stats.yml`); the image and the servers' commands are the
  same. N1 and N2 without it leave the host without the sampler (as HOST-IW-REAL's D2 does); P with it puts the host back as
  HOST-TOOLS-GATHER left it (`stats` on), HOST-ARMS-REVIEW M2's state.

## Runs

* N1: lab-host job `20261209-1252-ccp-n1` (12:53:17-13:23:27Z, exit 0, 36 slots), net-check run 48306211190 (westcentralus, Azure, TCP RTT 156 ms, `rmem_max` 1 MiB), 425 checks, 4 failed (none in a slot), 268 placed (A 85, AA 90, B 93), RcvbufErrors 0 in every placed check. Fill medians A 3 434, AA 3 432, B 3 208 ms; **B-A -6.9 % [-8.3, -5.5], AA-A -0.3 % [-2.1, +0.7]**; first shown B-A -8.5 % [-9.2, -5.9]. Rows: `n1-rows.txt`, `n1-host/`, `n1-placed.jsonl`, `n1-analyze.txt`.
* N2: lab-host job `20261209-1331-ccp-n2` (13:32:17-14:02:34Z, exit 0, 36 slots), net-check run 48313326718 (us-west-2, AWS, TCP RTT 198 ms, `rmem_max` 4 MiB), 377 checks, 10 failed (none in a slot), 235 placed (A 74, AA 82, B 79), RcvbufErrors 0 in every placed check; 11 complete blocks. Fill medians A 4 056, AA 4 058, B 3 745 ms; **B-A -7.5 % [-8.5, -6.5], AA-A +0.0 % [-0.4, +1.2]**; first shown B-A -8.6 % [-8.9, -8.3]. Rows: `n2-rows.txt`, `n2-host/`, `n2-placed.jsonl`, `n2-analyze.txt`.
* P: lab-host job `20261209-1410-ccp-p` (14:11:25-14:19:10Z, exit 0, 9 slots, `stats`, 840 429 B of results), net-check run 48320711679 (westus2, Azure, TCP RTT 181 ms, `rmem_max` 1 MiB), 105 checks, 0 failed, 56 placed (A 17, AA 18, B 21). Path rows: A 20 fills 103 834 packets 1 lost; AA 26 fills 129 660 packets 0 lost; B 27 fills 140 697 packets 0 lost; min RTT median 180 ms; no congestion event but one. Fill B-A -10.5 % [-12.1, -8.5], AA-A -2.4 % [-4.1, +1.5] (3 blocks, not pooled into the rule). Rows: `p-rows.txt`, `p-host/`, `p-placed.jsonl`, `p-analyze.txt`, `p-policer.txt`, `p-paths.txt`, `p-growth.txt`.

## Result

* **BBR gains, by the rule, in both runs**: one session's fill of `dbts_b1-q8-g8` under `bbr` -6.9 % [-8.3, -5.5] (N1,
  westcentralus, 156 ms) and -7.5 % [-8.5, -6.5] (N2, us-west-2, 198 ms) against `cubic-restart`; the interleaved A/A -0.3 % and
  +0.0 %, its intervals inside about ±2 %. P (westus2, 181 ms, 3 blocks, not in the rule): -10.5 %. *Measured.*
* **Not what was predicted** (0.85-1.0x at a policer), and the cap was met (corrected 2026-12-09 by HOST-CC-POLICER-FIX, the
  review's B1; it read: "the fills never met the cap. 7.52 MB a fill at about 15-17 Mbit/s (*derived*), 1 lost packet of
  374 191, RTT flat (*measured*, P's path rows)"): on the server each fill sends nearly all its 7.52 MB between its first and
  second 1 s rows, at a median 56.0 Mbit/s for A and AA and 49.7 for B (*derived*, a lower bound), about the 53 Mbit/s cap; the
  15-17 Mbit/s average holds the page, handshake and decode. 1 lost packet of 374 191; peak RTT over min RTT 1.00-1.02 as the
  per-arm median, maxima 1.24 A, 1.17 B, 1.11 AA (*measured*, P's path rows: 71 whole fills and two AA sessions cut at their
  slot's end). The gain is the cold opening: `bbr` had sent 1.29 MB at 1 s against 0.50 MB for Cubic (*measured*), then both run
  at about the cap; why the opening differs is not read (1 s rows).
* **The policer reading: not obtained**: the 1 s rows cannot resolve the second at the cap (corrected 2026-12-09; it read
  "(no loss to classify)"). **Form L: not run** (the host's egress helper not installed;
  `arms.py profile=` only on the unreviewed `claude/host-ask-queue`).
* **Nothing moves**: `bbr` stays opt-in, `cubic-restart` the default (the brief: it informs T1, never withdraws `bbr` alone).
* **Fixtures and limits**: the lab host at `621caeaa5` (cap about 53 Mbit/s each way, outside both kernels); three GitHub-hosted
  runners (4 vCPU, software decode), one a run; one series, one session at a time, no profile, no loss; host held 12:52-14:22 UTC
  (about 87 min). Never claims a phone, a radio's loss, what either controller does at the cap, a fill that stays at it for seconds, anything
  above the cap (corrected 2026-12-09; it read "a fill that meets the cap, anything above about 50 Mbit/s").
* **For a later row** (not appended: a judgment for the review and the coordinator): finer path rows, or a fill that stays
  at the cap for seconds (a lossless series, or two sessions), is what would test the program's policer theory (corrected
  2026-12-09; it read "a fill long enough to meet the cap").

**For the owner, in plain words**: the server can use one of two ways to decide how fast to send, the default (Cubic) or BBR.
I switched the lab host between them every 45 seconds while a test machine in the cloud kept loading the same DBT volume, and
also compared the default against itself to see how much the numbers wobble on their own. In two runs from two US regions,
BBR loaded the volume about 7 % faster (about 3.2 instead of 3.4 seconds, and 3.7 instead of 4.1), well beyond the
wobble (under 2 %). But the reason is not the one we expected. Once the connection is open, the server sends almost the whole volume in about
one second at roughly the link's speed limit, with either method; BBR is quicker in the first second, before that, and that is
the whole gain. What happens during the second at the limit is too quick for the server's once-a-second records to show, so
this says nothing yet about how each method behaves when the link is full or loses packets, which is what the phone on a mobile
network will show. (Corrected 2026-12-09: this paragraph first said the transfer never got near the path's speed limit; that
average counted the page start and the decoding too.) So nothing changes: Cubic stays the default and BBR stays an option. Nothing to decide.
