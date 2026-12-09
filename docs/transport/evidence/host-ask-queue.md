# How an ask waits behind a fill, on the lab host's real path (2026-12-09)

The question (T3 in [`../../lines/transport.md`](../../lines/transport.md)): during a fill, does a jump's ask reach the screen
sooner with ranked streams (a stream a frame, asks ranked above the fill, PR 473) or with a send window that follows cwnd, than
with today's one stream, on a real internet path; and does PR 473's fill cost (×1.06–1.10 on the relay) appear off the relay.

## Protocol

Written 2026-12-09 09:54 UTC before any row, amended 09:55 and 11:19 UTC before any row, and the series and slot fixed by a
pilot before any counted row (12:00 UTC): `claude/work-ledger:docs/queue/HOST-ASK-QUEUE.md` §Protocol, from
`docs/queue/TRANSPORT-HOST-PROGRAM.md` §Program rank 2 with its B1 and M1 corrections.

* **Arms**, switched on the host's clock by `lab/host/arms.sh` (`claude/release-v0` `5ae01d87e`, the `-stats` image built with
  `telemetry lab-levers`), every server recreated a slot: **P** today's one stream; **R** `--stream-mode per-frame-asks-first`;
  **W** `--send-window-follows-cwnd`. One job of 9 blocks of 60 s slots, a Williams square and its mirror (every arm at every
  position equally often). **A/A**: a job before it, `P PP`, 2 blocks of the same slots.
* **Client**: one GitHub-hosted runner beside both jobs, `lab/net-client/jump.mjs` cells in turn: **J1** (a jump to the last
  frame 300 ms after frame 0 is shown), **J3** (to frame 20, the same), **F** (the fill alone); a check is placed in the arm whose
  slot holds it with 1 000 ms clear of each end (`lab/net-client/assign.py`), else dropped.
* **Statistic**: per block, the median of each reading per arm and cell; the paired (X−P)/P a block; its median over blocks and a
  95 % bootstrap interval (10 000 resamples of blocks, seed 1).
* **Rule**: X is better than P only if, in both forms (N, the path as it is; L, the LTE profile at 40 Mbit/s) and for J1 and J3,
  its jump's paired median is below 0, its interval excludes 0, and its magnitude exceeds the A/A spread (the upper end of
  |PP−P|'s interval, the same cell); and no fill's paired median is above +3 % with an interval excluding 0. Else a tie, which
  keeps P.
* **Prediction** (*theory*, before rows): the jump ×0.2–0.6 for R and W on L, smaller gains on N; F ties.

## Fixtures and limits

The lab host (2 vCPU; the path's ceiling about 53 Mbit/s each way, the cap outside both kernels, [`host-ceiling.md`](host-ceiling.md)),
deployed with the host networking mode. One series, `dbts_b1-q8-g8` (50 frames, the AV1 view of one DBT volume), chosen by the
pilot's rule: its J1 jump landed before its fill's end in both pilot checks. One runner, westus2 (Azure, 4 vCPU, software GL and
decode, `rmem_max` 1 MiB), TCP connect 180 ms; the A/A and counted jobs 12:02–12:37 UTC. **Form N only**: form L needs the egress
helper ([`../../design/lab-host.md`](../../design/lab-host.md) §10), not installed. No path rows (the jobs ran without `stats`,
whose results passed the 1 MiB cap on this series). No phone, no radio, no other region or series.

## Results (**measured**, form N)

243 checks placed in the counted job (P 79, R 80, W 84), 33 in the A/A job; none failed; the runner's `RcvbufErrors` never rose.

| reading | R − P | W − P | A/A, PP − P (2 blocks) |
| --- | --- | --- | --- |
| J1 jump | **−34.9 %** [−43.8, −28.6], 9 of 9 blocks lower | −7.8 % [−22.6, −3.1] | +15.0 % [−16.2, +46.1] |
| J3 jump | **−43.7 %** [−45.7, −41.3], 9 of 9 | **−29.0 %** [−32.5, −26.2], 9 of 9 | +2.1 % [−2.7, +6.8] |
| J1 fill | −1.1 % [−3.4, +2.9] | −5.6 % [−8.8, −1.0] | +5.8 % [+1.7, +9.9] |
| J3 fill | +2.7 % [+0.9, +4.5] | −6.2 % [−7.9, −4.7] | +2.1 % [−1.0, +5.3] |
| F fill | +0.7 % [−1.7, +6.7] | −0.5 % [−2.1, +3.1] | +1.6 % [+1.0, +2.2] |

Medians over all checks, ms: J1 jump P 677, R 439, W 625; J3 jump P 1 090, R 619, W 758; F fill P 3 683, R 3 780, W 3 724.

## Verdict, with its scope

* **By the rule: a tie, which keeps P; provisional.** The rule asks both forms and L was not run. On N, R passes every condition on
  J3 and fails one on J1: its −34.9 % does not exceed the A/A's J1 spread, 46.1 %. That spread comes from two blocks, one of which
  holds a single PP check at 1 585 ms against 636–804 ms for the rest (*measured*); the A/A was too short to bound J1.
* **Reading**: on this path the ranked streams cut a jump's wait by about a third to two fifths in every block, at no fill cost
  above +3 %; the send window that follows cwnd cuts J3 by 29 % and J1 by 8 %, and its fills read 5–6 % faster in J1 and J3.
* **PR 473's fill cost**: on N, R's J1 fill was ×1.04 or more in 0 of 9 blocks and J3's in 3 of 9 (median +2.7 %). The protocol
  decides "reproduced" on L only; on N the ×1.06–1.10 did not appear.
* **What would decide it**: form L once the egress helper is installed, and an A/A of at least 6 blocks in each form. A wire
  change is the owner's.

Raw rows: `claude/work-ledger:docs/queue/HOST-ASK-QUEUE/` (`n-rows.txt`, the runner's lines; `aa-host/`, `n-host/`, the jobs'
switch logs; `aa-placed.jsonl`, `n-placed.jsonl`; `analyze.py` and its outputs; `pilot-q8.txt`, `pilot-b1.txt`).
