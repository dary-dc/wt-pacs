# How an ask waits behind a fill, on the lab host's real path (2026-12-09; form L 2026-12-11)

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
* **Form L** (written 2026-12-10 20:41 UTC before any row, `claude/work-ledger:docs/queue/HOST-ASK-QUEUE-L.md` §Protocol for form L):
  the same arms, cells, statistic and rule, under `profile=lte-40` for the whole of both jobs (`delay 19ms rate 40mbit limit 2640
  loss 0.1%`, server to client, [`../../design/lab-host.md`](../../design/lab-host.md) §10); the A/A tightened to 4 blocks; the
  -stats image (`claude/release-v0` `621caeaa5`), jobs at `b73116006` (`arms.sh` with `profile=`); PR 473's fill ×1.06–1.10
  "reproduced" if R's J1 fill is ≥ 1.04 × P's in at least 7 of 9 blocks; if more than a third of any arm's J1 or J3 checks land
  after the fill, the row stops.
* *Corrected 2026-12-11 (review n1)*: "a Williams square and its mirror (every arm at every position equally often)" holds for 6
  blocks; both forms ran 9 (rows 0–5, then 0–2 again), so P sits first, second, last 3, 2, 4 times and R 3, 4, 2. No position
  effect shows in the per-block rows; the sentence above is kept as written.

## Fixtures and limits

The lab host (2 vCPU; the path's ceiling about 53 Mbit/s each way, the cap outside both kernels, [`host-ceiling.md`](host-ceiling.md)),
deployed with the host networking mode. One series, `dbts_b1-q8-g8` (50 frames, the AV1 view of one DBT volume), chosen by the
pilot's rule: its J1 jump landed before its fill's end in both pilot checks. One runner, westus2 (Azure, 4 vCPU, software GL and
decode, `rmem_max` 1 MiB), TCP connect 180 ms; the A/A and counted jobs 12:02–12:37 UTC. **Form N only**: form L needs the egress
helper ([`../../design/lab-host.md`](../../design/lab-host.md) §10), not installed. No path rows (the jobs ran without `stats`,
whose results passed the 1 MiB cap on this series). No phone, no radio, no other region or series.
*Form L (2026-12-11)*: the same host, deploy and series; `lte-40` on the server's egress only (one way, IPv4, the product's
ports), its 40 Mbit/s the bound, under the path's ~53 (*derived*); one runner, us-west-2 (AWS, 4 vCPU, software GL and decode,
`rmem_max` 4 MiB, kernel 7.0), TCP connect 206–218 ms: another region and cloud than N's, so N and L differ in the runner as
well as the profile. Not a real LTE queue, a radio or a phone.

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

*Superseded 2026-12-11 by §Verdict, form L and both forms (form L ran); kept as written:*

* **By the rule: a tie, which keeps P; provisional.** The rule asks both forms and L was not run. On N, R passes every condition on
  J3 and fails one on J1: its −34.9 % does not exceed the A/A's J1 spread, 46.1 %. That spread comes from two blocks, one of which
  holds a single PP check at 1 585 ms against 636–804 ms for the rest (*measured*); the A/A was too short to bound J1.
* **Reading**: on this path the ranked streams cut a jump's wait by about a third to two fifths in every block, at no fill cost
  above +3 %; the send window that follows cwnd cuts J3 by 29 % and J1 by 8 %, and its fills read 5–6 % faster in J1 and J3.
* **PR 473's fill cost**: on N, R's J1 fill was ×1.04 or more in 0 of 9 blocks and J3's in 3 of 9 (median +2.7 %). The protocol
  decides "reproduced" on L only; on N the ×1.06–1.10 did not appear.
* **What would decide it**: form L once the egress helper is installed, and an A/A of at least 6 blocks in each form. A wire
  change is the owner's.

*Added 2026-12-11 (review m1–m3)*: (m1) A/A block 1's J1 PP median is the median of two checks (692, 1 585 ms); at a 0 ms margin
the third (635 ms) is kept, the A/A J1 interval is [−16.2, −11.2] % and R's −34.9 % passes on N; at 3 000 ms R reads −40.4 %. So
"R fails J1 on N" is the A/A's thinness, not R's. (m2) W's J1 −7.8 % is the 1 000 ms margin's reading: −6.5 % [−22.6, +0.0] at
0 ms, −20.6 % [−23.6, −3.1] at 3 000 ms. (m3) R's J3 fill +2.7 % [+0.9, +4.5] excludes 0 and is above +4 % in 3 of 9 blocks: a
small fill cost, about +3 %, is measured for R after a near jump; it passes the rule (the median is not above +3 %). The A/A's
J1 fill spread (+5.8 % [+1.7, +9.9]) is wider than +3 %, so at 2 A/A blocks the fill clause cannot see a +3 % cost, and W's
"fills 5–6 % faster" is a reading inside that spread, not a gain.

## Results (**measured**, form L, 2026-12-11)

Jobs `20261210-2333-askql-aa` (23:34–23:43 UTC) and `-askql-l` (23:43–00:13 UTC), both exit 0, the profile `applied` before the
first slot and `cleared` after the last, netem drops 210 and 1 090 (both valid by the protocol); net-check run 48673559374 beside
both (296 checks, 4 failed). Placed: 103 in the counted job (P 28, R 40, W 35), 23 in the A/A (P 11, PP 12); 8 complete blocks
for the jumps (block 7's P slot placed no check: every one ran into its margin or across a switch), 7 for F, 3 in the A/A (J1) and 2 (F). No check landed after its fill.

| reading | R − P | W − P | A/A, PP − P (3 blocks; F 2) |
| --- | --- | --- | --- |
| J1 jump | −70.4 % [−94.9, −42.6], 7 of 8 blocks lower | −60.6 % [−85.1, −27.5], 7 of 8 | +173.5 % [−43.3, +344.3] |
| J3 jump | −58.4 % [−79.7, −42.8], 8 of 8 | +0.8 % [−83.8, +89.0] | +5.4 % [−64.9, +27.8] |
| J1 fill | −17.7 % [−76.2, +38.5] | −10.8 % [−60.1, +4.0] | +97.5 % [−29.7, +200.9] |
| J3 fill | −34.7 % [−60.5, −20.4] | +22.8 % [−55.4, +59.8] | −8.2 % [−68.4, +3.9] |
| F fill | +32.5 % [−30.5, +73.6] | +0.4 % [−38.7, +41.3] | +96.7 % [+13.0, +180.4] |

Medians over all checks, ms: J1 jump P 2 360, R 746, W 1 164; J3 jump P 3 345, R 1 847, W 2 400; F fill P 5 305, R 6 382, W 5 768;
first picture P 4 683, R 4 737, W 4 756 (N: 3 866, 3 937, 3 918).

* **Failed checks: R 2, P 0, W 0** (placed). Both are R's, blocks 7 and 8, the same error: "frame: frame 3 of its group did not
  decode" (J3) and "frame: frame 2 of its group did not decode" (J1). No check failed so on N. The other two failures (an opening
  handshake failed, rounds 72 and 125) fell across a switch and are not placed. Cause not looked for.
* **The spread.** One arm's checks vary by up to ×10 within a cell (P's J1 jump 1 348 to 14 721 ms by block; P's F fill 4 766 to
  16 666 ms), against ×1.3 and ×1.1 on N (P's J1 634–809 ms, F 3 609–3 916 ms by block). Why is not shown; a candidate (*theory*, untested): with 0.1 % random loss and a standing queue of
  up to 2 640 packets (~0.79 s at 40 Mbit/s, *derived*), each loss is recovered a loaded round trip of up to ~1 s later.

## Verdict, form L and both forms (2026-12-11)

* **By the rule: a tie, which keeps P; no longer provisional for want of L.** R is **refused first**: it failed more checks than P
  on L (2 against 0), both decode failures. On magnitude alone it would also fail: L's A/A spread is 344.3 % for J1 and 64.9 % for
  J3 (the upper end of |PP − P|'s interval), above R's −70.4 % and −58.4 % and W's −60.6 %; W's J3 ties. On fills no arm's
  paired median is above +3 % with an interval excluding 0, but L's A/A fill spread (F +96.7 % [+13.0, +180.4]) means the fill
  clause cannot see a cost below about +180 % on L (m3's caveat, far larger here).
* **PR 473's fill ×1.06–1.10: not reproduced on L**: R's J1 fill was ≥ 1.04 × P's in 2 of 8 blocks (the rule asks 7 of 9).
* **Reading**: R's jumps were lower than P's in 15 of 16 L blocks, as on N in 18 of 18; the direction holds on both forms, the size
  on L cannot be told from the A/A's noise. R's two decode failures are the one new fact against it, and the first to resolve before
  any wire change.
* **What would decide it**: why R's frames failed to decode on L (a cause, then a run that shows none); on L, an A/A that bounds
  the noise, which 60 s slots with checks of 5–30 s cannot (more and longer slots, or a quieter profile). A wire change is the owner's.

Raw rows, form L: `claude/work-ledger:docs/queue/HOST-ASK-QUEUE-L/` (`l-rows.txt`, the runner's lines; `aa-host/`, `l-host/`,
the jobs' switch logs, `profile.csv`, `qdisc.txt`; `aa-placed.jsonl`, `l-placed.jsonl`; `aa-analysis.txt`, `l-analysis.txt`, by
`docs/queue/HOST-ASK-QUEUE/analyze.py`).

Raw rows: `claude/work-ledger:docs/queue/HOST-ASK-QUEUE/` (`n-rows.txt`, the runner's lines; `aa-host/`, `n-host/`, the jobs'
switch logs; `aa-placed.jsonl`, `n-placed.jsonl`; `analyze.py` and its outputs; `pilot-q8.txt`, `pilot-b1.txt`).
