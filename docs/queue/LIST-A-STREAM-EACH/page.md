# A stream for each list, on an uplink that loses packets

2026-12-31, LIST-A-STREAM-EACH. Protocol and predictions written before any counted run (this section, pushed first);
results below it as they land. Build and rows: `claude/list-a-stream-each` from `claude/ordered-list` at `2b7c5af0da`.
Labels: **read**, **theory**, **derived**, **measured**, **not known**.

*Question, one:* on a real QUIC connection with loss on the uplink, how much later is the stop's frame with one ordered
stream than with a stream for each list, against today's asks? *Decides:* whether the carrier changes.

## 0 · The decision and its outcomes

| outcome | what it leads to |
| --- | --- |
| **S** (a stream each) leaves fewer gestures' last lists late than **L** (one stream), beyond the binomial interval, *and* the reader's stop tail shows it on the link with short frames | the stream per list is proposed to the owner as the carrier, with its cost (§2's build: lines, a second carrier beside the WebSocket) |
| S and L the same within the interval | the one ordered stream stays; `LIST-ON-A-LOSSY-UPLINK`'s model is refuted where it predicted a gap |
| L late less often than S | the model is wrong in sign; the stream per list is dropped and the cause read |

## 1 · Predictions (theory, from `LIST-ON-A-LOSSY-UPLINK/page.md` §1–§2, before any run)

*The rule (theory):* with independent loss p on the way up, the gesture's last list is held when a list sent in the last
srtt + ACK wait before it is lost: P(held, L) ≈ 1 − (1 − p)^k, k the lists in that window; on a stream each only its own
loss counts, P(held, S) ≈ p. A hold lasts about one srtt (busy) plus the ACK wait (14.5 ms at 20 Mbit/s, 2.8 ms at 103).
That page's k and srtt come from Cubic's visits; the arms here run `bbr-bound`, so srtt and k may be smaller, and the
predicted shares for L are upper ends (**theory**). Predicted, per cell:

| cell | L, held | S, held | today's asks (A), held | the hold | where the reader sees it |
| --- | --- | --- | --- | --- | --- |
| FLICK c725, 3 % | ≤ 46 % | ≈ 3 % | ≈ 12 % (many asks close together) | ≈ 0.5 s (srtt under load) | in the stop itself (F = 0.16 s < hold): L's stop p75–p90 later than S's by about the hold |
| FLICK r150, 3 % | ≤ 34 % | ≈ 3 % | ≈ 3 % | ≈ 0.25 s | a whole frame (0.84 s) after about held × hold ÷ F ≈ 5 % of L's flicks, 0.8 % of S's: not separable in under ~100 visits an arm (**theory**); the server-side lateness is the measure there |
| FLICK c725, 1 % | ≤ 18 % | ≈ 1 % | ≈ 4 % | ≈ 0.55 s | as at 3 %, a third as often |
| BURST c725, 3 % | ≤ 26 % | ≈ 3 % | ≈ 12 % | ≈ 0.45 s | in the stop of the last step |
| FLICK, 3 % in bursts of ~3 packets | between the iid L and S | ≈ 3 % | – | longer by the burst | – |
| any, 0 % | 0 | 0 | 0 | – | L and S within the spread of each other |
| TWO (two lists 20 ms apart, the first's packet dropped by hand), r40 | the second list late by ≈ 1 srtt + 14.5 ms | the second list on time | – | – | the stop later by that in L only |

*Refuted if:* S's held share is not below L's at 3 % on FLICK c725 (both 95 % Wilson intervals overlapping with L's
point above S's interval counts as confirmed); or TWO shows the second list late in S, or not late in L.

## 2 · Arms, rig, measures

* **A** today's asks, **L** the list on the one control stream (`?list=1`), **S** a stream for each list
  (`?list=streams`): one `series-server` tree and binary, built `--release`, flags `--congestion bbr-bound
  --initial-window-bytes 240000 --shallow-send-buffer` for all three, so only the page's carrier differs.
* **The carrier S (built here, off by default):** the page opens a unidirectional stream for each list, one open at a
  time so stream IDs follow the lists; lists sent while an open is pending are overtaken by the newest; an open Chromium
  rejects (no stream free) is retried after 10 ms with the newest list. The server accepts unidirectional streams beside
  the control stream, reads one message on each in a task of its own and keeps a list only if its stream ID is above the
  newest seen. WebTransport only: the raw QUIC path and the WebSocket keep the one stream.
* **Rig:** the trial's (`lab/want-message/against-today.mjs`, `claude/ordered-list-trial` at `a92015196f`), one relay a
  visit, arms interleaved by `lab/order.mjs`'s Williams rows seeded by round. The relay's loss on the way up alone:
  `--loss-only up` (new), its drops logged per packet (`--drop-log-up`, new); a one-packet drop by hand: `drop-up <bytes>`
  on the control port (new). **Links:** r40, r150 (20 Mbit/s, one way 20 / 75 ms, 170 packets of queue), c725 (103
  Mbit/s, one way 13 ms, 725 ms of queue). **Fixtures:** `dbts_b1`'s 50 sizes padded (2.08–2.20 MB), and 600 frames of
  50 000 B. One 4-core cloud container: node, Chromium and the server on cores 0–2, the relay on core 3.
* **Measures per visit:** the stop's wait (input to the frame shown); the gesture's last list's lateness up, the server's
  read of the last list (`list read`, its log) less the page's write of its last `want` (both epoch ms on one clock),
  **late** when over that arm and link's median at 0 % by more than 30 ms; the up drops (time, bytes).
* **Order and cut (pre-registered):** checks first (loss up alone; TWO, r40, L and S, 3 rounds, `drop-up`); then
  block 1: FLICK c725 3 %, FLICK r150 3 %, 12 rounds each, and FLICK c725 and r150 at 0 %, 3 rounds; block 2: FLICK c725 1 %, BURST c725 3 %, FLICK
  r150 3 % on the 50 kB fixture, FLICK c725 3 % in bursts (GE p 1.03 %, r 33 %: 3 %, ~3 packets), 8–12 rounds; block 3:
  TURN-CLOCK and JUMPS c725 3 %, FLICK r40 3 %. The clock ends the run (the row's latest, 12-31 23:59, less the write-up);
  what did not run is named. The brief's full grid (four losses × four gestures × two fixtures × three links) does not fit
  one session: named as owed.
* **Limits stated in advance:** a relay in a container, no phone, no real radio; Chromium headless, its QUIC stack as
  shipped in the container's build; one fixture's frame sizes; times only between arms interleaved on this machine.

*Amended 2026-12-31 20:16, after block 1 (90 visits) and block 2's first visits, before the rest:* the relay seeds its
loss from `--seed`, 1 unless set, so block 1 put the same drop sequence, by packet index, on every visit; the gestures
fell on different parts of it only as each visit's packet count before them moved (up drops 131–191 a visit). From
block 2's second round each round, cell and link has its own seed, the same for the three arms (rows carry `seed`).
Block 3 opens with FLICK c725 3 % again under it, 8 rounds, so block 1's main cell is checked against the change.
