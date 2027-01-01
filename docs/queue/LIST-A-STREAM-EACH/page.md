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

---

*Results, 2026-12-31 22:45, the same as `docs/transport/evidence/list-a-stream-each.md` on `claude/list-a-stream-each`
(the build, the rig and the rows there; §-numbers in the text below are the evidence page's).*

## 3 · Checks

* **Loss up alone** (**measured**, the relay's counts over every visit): over every visit, 0 of 105 616 up datagrams lost at 0 %, 1.08 % at 1 %, 3.22 % at
  3 %, 2.97 % in bursts; 0 lost on the way down in every visit. At a nominal 3 % the relay took 3.33 % under the one seed (its sequence, not the rate) and
  3.0–3.1 % under the others; `link_impair_check.sh`'s new count, 5 % one way over 4 000 echoes, read 3 780 delivered (3 760–3 840 wanted).
* **A lost list holds the next on one stream, not on a stream each** (**measured**, `TWO`, r40, 3 rounds, the first list's
  packet dropped by hand with `drop-up 60`; rows `stream-each-two.jsonl`): the datagram dropped left with the first list,
  1–4 ms after its write, 64 bytes (the second list's, in the earlier probe, was 120). **L:** the second list read 108, 131 and 136 ms after its own write
  (one way is 20), together with the first's resend, so held 88–116 ms (*corrected 2027-01-01*: the 131, 154 and 158 ms
  and the 111–138 ms first given here were counted from the first list's write); **S:** the second read 20 ms after its write
  each time, the first's resend dropped as older. The stop: L 999 / 1023 / 1063 ms, S 912 / 1031 / 913 ms.

## 4 · Results

**Measured**, rows [`stream-each.jsonl`](https://github.com/dary-dc/wt-pacs/blob/claude/list-a-stream-each/lab/want-message/rows/stream-each.jsonl), 300 visits, none failed, no
step unshown. *Held:* the stop's list late up by more than 30 ms, of the visits (Wilson 95 %); *hold* its lateness less
one way, ms; *stop:* the stop's wait, p50 / p90 / max, ms. A has no list, so only its stop.

| cell, link, loss | L held (holds) | S held | stop L | stop S | stop A |
| --- | --- | --- | --- | --- | --- |
| FLICK c725 0 % (3 rounds) | 0/3 | 0/3 | 422 / 425 / 425 | 419 / 426 / 426 | 765 / 766 / 766 |
| FLICK c725 1 % (12) | 3/12, 9–53 % (37, 76, 159) | 0/12, 0–24 % | 419 / 427 / 593 | 419 / 422 / 428 | 764 / 772 / 772 |
| FLICK c725 3 % (20: 12 under the one seed, 8 not) | 6/20, 15–52 % (46–141; 6/12 and 0/8) | 0/20, 0–16 % | 419 / 589 / 594 | 418 / 422 / 436 | 765 / 768 / 770 |
| FLICK c725 3 %, bursts (8) | 4/8, 22–78 % (42–92) | 0/8, 0–32 % | 419 / 588 / 588 | 420 / 434 / 434 | 766 / 773 / 773 |
| BURST c725 3 % (8) | 0/8, 0–32 % | 1/8, 2–47 % (112, its own list lost) | 296 / 468 / 468 | 297 / 471 / 471 | 643 / 645 / 645 |
| TURN-CLOCK c725 3 % (8) | 2/8 (125, 136) | 0/8 | 5 / 5 / 5 (from memory) | 4 / 5 / 5 | 4 / 4 / 4 |
| JUMPS c725 3 % (8) | 0/8 | 0/8 | 416 / 419 / 419 (the third jump) | 417 / 418 / 418 | 762 / 766 / 766 |
| FLICK r150 0 % (3) | 0/3 | 0/3 | 1630 / 1880 / 1880 | 1629 / 2217 / 2217 | 4291 / 4707 / 4707 |
| FLICK r150 3 % (12, the one seed) | 3/12, 9–53 % (80, 109, 239) | 0/12, 0–24 % | 1631 / 1888 / 2239 | 1641 / 1830 / 1861 | 4291 / 4373 / 4827 |
| FLICK r150 3 %, 50 kB frames (8) | – (no list in the window: the flick ran from memory) | – | 9 / 13 / 13 | 9 / 13 / 13 | 9 / 13 / 13 |
| FLICK r40 0 % (4, exploratory, after the rest; *corrected 2027-01-01*: L was given as 3, p50 1521) | 0/4 | 0/4 | 1518 / 1718 / 1718 | 1516 / 1621 / 1621 | – |
| FLICK r40 3 % (9: rounds 0–7 and 11) | 3/9, 12–65 % (83, 128, 149) | 1/9, 2–44 % (131, its own) | 1515 / 1518 / 1518 | 1626 / 1760 / 1760 | 4265 / 4486 / 4486 |

*Where the reader saw it, c725 (frames of 0.16 s):* of the 40 lossy flicks on L, 13 held the stop's list, and the 5 whose
hold was 82 ms or more showed the stop a frame later (588–594 ms against 417–423); the 8 shorter holds cost nothing. On
S none of 40 was held and none was a frame late (the slowest 436 ms). *On r150 and r40* (frames of 0.84 s) the stop
follows the frame in hand and spreads by a frame at 0 % too; the holds do not separate there in 9–12 visits, as §1 of the
protocol predicted. **Today's asks are slower than both lists in every cell that waited**, lossy or not (c725 FLICK
765 against 419 ms; r150 4.3 against 1.6 s; BURST 643 against 296): the list's own gain, measured by the trial
(`list-against-today.md`), not by this question; A's stop did not move with loss in these cells.

**Seen, not asked, owed a cause:** S's stop was later than L's with S's own list on time in two cells: FLICK r40 3 %
(p50 1626 against 1515 ms, 8 of 9 visits above L's slowest, one of them held) and BURST c725 3 % (3 of 8 a frame
late with no hold, L 1 of 8). At 0 % on r40 the two were the same (S 1516, L 1518, exploratory). Nothing read here
explains it; the row appended for it: §5.

## 5 · Against the theory

* **Agrees, in sign and in kind.** A lost list held the next on one stream and not on a stream each, by hand (TWO)
  and under loss (13 of 40 lossy c725 flicks on L, 0 of 40 on S; r150 3/12 against 0/12; r40 3/9 against 1/9). Each hold
  was about one round trip as the connection measures it, 37–159 ms on c725 (the server's srtt 60–165 ms here), 80–239
  on r150, 83–149 on r40, as §1 of `LIST-ON-A-LOSSY-UPLINK` gives (1 srtt plus the ACK wait, less the time from the lost
  list to the last).
* **Smaller than its numbers, as it said it might be.** Its holds on c725 were about 0.55 s, from Cubic's srtt of 519 ms;
  under `bbr-bound` the queue stayed short and the holds were a tenth of that, so on c725 a hold reached the reader only
  past ~80 ms, as one frame (§3's w ≥ F, rounded up to a frame), in 5 of 40 flicks. Its shares (≤ 46 % at 3 %, ≤ 18 %
  at 1 %) were upper ends: measured 30 % (15–52) at 3 %, 25 % (9–53) at 1 %. The 1 % figure is above the rule's
  1 − 0.99^k for any k the round trip allows (k ≈ 7, 7 %), its interval reaching down to 9 %: not refuted, not explained.
* **Disagrees: BURST.** Predicted ≤ 26 % held on L; measured 0/8, and S held once by its own loss. Eight visits; the
  bursts' last lists come after a 100 ms pause, so fewer lists share the last round trip than the model's rows gave (theory).
* **The one seed:** under the relay's one seed FLICK c725 3 % held 6 of 12 on L, under the others 0 of 8 (Fisher's exact
  test, one-sided, p ≈ 0.02, **derived**); at 1 % and in bursts, all but one round under their own seeds, 3/12 and 4/8.
  So the seed moved that cell's share, not its sign.

## 6 · Verdict

**Restated 2027-01-01, every figure's run named** (the first outcome given on 12-31 is withdrawn; as first given, below).
The first outcome needs both: S's fewer held lists beyond the interval, *and* the stop's tail on the short-frame link.
*Held:* over every own-seed round (the first run's 27 and the fresh run's 48, §The tail on fresh seeds) L 11 of 75 and
S 3 of 75 (p 0.023): the first condition holds there, though not on the fresh run alone (5 of 48 against 3). *Tail:* the
fresh run, pre-registered, refuted it: a frame late on 1 of 48 with one stream, 0 of 48 with a stream each (p 0.50);
pooled, 3 of 75 against 0 (p 0.12). So **the stream per list is not proposed as the carrier**: on these fixtures a lost
list does hold the next on one stream (TWO; the held shares pooled), and a reader does not see it beyond chance, on the
short-frame link nor on the 2 MB links. The one ordered stream stays, as the design keeps it.

*As first given, 12-31 (withdrawn):* **By the pre-registered rule, the first outcome:** on FLICK c725 S left fewer stop lists late than L, beyond the
interval at 3 % (0/20, 0–16 %, against 6/20 with its point at 30 %) and over every lossy c725 flick (0/40 against 13/40),
and the stop's tail on c725 showed it (5 of 40 a frame later on L, 0 on S; p90 589 against 422 ms at 3 %).
*Corrected 2027-01-01* (the review, its §4): that tail rests on the one seed. Three of the five frame-late flicks are
rounds under the relay's one drop sequence, which are not independent draws; on own seeds it is 2 of 27 against 0 of 27
(one-sided Fisher p 0.25). The held share passes on own seeds alone (6/27 against 0/27, p 0.011); the tail condition is
**not shown** beyond chance, and is rerun on fresh seeds (§The tail on fresh seeds). So the
**stream per list is proposed to the owner as the carrier, provisionally**: S was also seen slower than L with its list
on time on r40 and in c725's bursts (§3), and until that is read the proposal does not say S never loses. Its cost, as
built (**read**, this branch): the page 37 lines (32 in `session.ts`), the server about 35 (`server.rs` `beside_lists`,
`read_lists`, a `debug!`), its tests besides, a second carrier beside the WebSocket's one stream, and Chromium's rejected open handled
by a 10 ms retry. What the reader gains, in these runs: on the short-frame link, one frame (~0.17 s) on about one lossy
flick in eight; on the 2 MB frames, nothing measurable in 9–12 visits.

**Appended for the problem found** (the standing rule): `LIST-STREAM-EACH-SLOWER-CAUSE`, its cause read on one visit
of each cell named in §3 with the server's frame begins logged, and `LIST-STREAM-EACH-SLOWER-CAUSE-REVIEW`.

*Proposed for the spec's §3, if the owner takes the carrier* (withdrawn 2027-01-01 with the first outcome; was proposed, not edited): "Each list leaves on a stream of its
own, the newest told by its stream's ID; every other message stays on the control stream. A lost list then holds back
only itself (LIST-A-STREAM-EACH)."

## 7 · Limits

A relay in a container, no phone, no radio: loss on the way up is the relay's, independent per packet or in short
bursts by packet count (Gilbert–Elliott, p 1.03 %, r 33 %), not a radio's. Headless Chromium as Playwright ships it;
its QUIC stack's loss recovery is read only in `LIST-ON-A-LOSSY-UPLINK` §1 (quiche `main`). One fixture's frame sizes,
and one of 50 kB frames whose flick ran from memory (no list in its window). The server under `bbr-bound` only. 8 to 12
visits a cell: shares carry wide intervals (Wilson 95 %, given). Times only between arms interleaved on this machine;
the 4-core host held the browser, server and relay together, and the pre-existing relay checks that fail here fail on
the base as well (six of `link_impair_check.sh`'s timing checks). Not run, of the brief's grid: 0.1 %, bursts on r40 and
r150, NORMAL, RUN, the 50 kB fixture on c725 and r40, today's asks' lateness up.

## The tail on fresh seeds (2027-01-01)

**Pre-registered** 2027-01-01, by the row that reruns it, pushed before its first visit. *Question:* on FLICK c725,
with losses drawn fresh for every round, is the stop a frame late more often with one stream (L) than with a stream
each (S)? It decides whether the verdict's second condition, the reader's tail, holds.

* **Arms:** L (`?list=1`) and S (`?list=streams`), as §2, one tree, binary and flags. S as of `5d31e190bb`: an open
  takes the newest list when it resolves, so only the newest is sent (`docs/WIRE.md`), where the runs above sent the
  list waiting at the open and then the newest.
* **Cells:** FLICK c725, loss up alone, independent per packet, 1 % and 3 %; 24 rounds each (rounds 300–323), every
  round its own relay seed (`seedOf` in `against-today.mjs`: 1 + 1000 × round + the link and cell's hash, so none
  repeats a seed above), the same for both arms. Within a round the two losses alternate which runs first; the arms'
  order is `lab/order.mjs`'s by round. 96 visits. A visit that fails is reported and not replaced.
* **Measure:** *a frame late*: the stop's wait over **502 ms** (0 % L's median, 422, plus half a 0.16 s frame);
  *held*: as §2. Read by `lab/want-message/fresh_tail.py` (on `claude/list-a-stream-each`) (one-sided Fisher exact) and
  `stream_each.py`.
* **Predicted** (theory, from §5's holds: about one in three lossy flicks held on L, a frame lost when the hold passes
  ~80 ms): L a frame late on 10–15 % of flicks, S on about 0.
* **Refuted** if L's frame-late count over its 48 visits is not above S's by one-sided Fisher p < 0.05. *Power*
  (**derived**, simulated): 53 % at 10 % against 0, 86 % at 15 %; at 0 against 48, L needs 5 to pass.
* **Rig:** `BLOCK=4 FX=target/fx lab/want-message/stream-each.sh`, rows `lab/want-message/rows/stream-each-fresh.jsonl`.

**Results** (**measured**, 2027-01-01, rows `stream-each-fresh.jsonl` at `6ca2dab503`, 96 visits, none failed; the
relay took 1.01 % and 3.12 % of the up datagrams, none down). *Hold:* lateness up less one way (13 ms), ms.

| loss | a frame late, L | S | p | held, L (holds) | S (holds) | p | stop L, p50 / p90 / max | stop S |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 % (24) | 0 | 0 | 1 | 1 (110) | 1 (111) | 0.76 | 422 / 427 / 432 | 422 / 424 / 430 |
| 3 % (24) | 1 (590 ms) | 0 | 0.50 | 4 (59, 65, 94, 123) | 2 (73, 102) | 0.33 | 423 / 431 / 590 | 421 / 435 / 440 |
| both (48) | 1, 0.4–11 % | 0, 0–7 % | 0.50 | 5, 4–22 % | 3, 2–17 % | 0.36 | | |

Recounted by the review's `recount.py` (ledger, `docs/queue/LIST-A-STREAM-EACH-FIX/recount.txt`): the same counts.

* **Refuted, as pre-registered:** L was a frame late on 1 of 48 flicks (predicted 10–15 %), not above S's 0 of 48
  (p 0.50). The held share did not separate in this run either.
* **S held three times by its own loss, as far as read:** in each, an up datagram was dropped within 2 ms of the stop's
  list's write (not matched by packet number); a stream each cannot spare a list its own loss.
* **Against the theory:** fewer lists held on L than §5's one in three (5 of 48), and of its three holds of 94 ms or
  more one cost a frame, where in §4 every hold over ~80 ms did. Not explained here: whether a hold costs a frame turns
  on how far the server is into the frame in hand when the list lands (§5), which these rows do not read.
* **Pooled, every round under its own seed** (**derived**: §4's 27 lossy c725 flicks, 1 % rounds 1–11, bursts and 3 %
  rounds 100–107, with these 48): held L 11 of 75 against S 3 of 75 (p 0.023); a frame late 3 of 75 against 0 (p 0.12).
  Scope: one fixture, c725 only, FLICK only; the seed is by round, link and cell, so a round's 1 % and 3 % visits share
  one random sequence at two rates.

## For the owner, in plain words

You asked whether giving each list its own lane changes anything when packets going up are lost. It does, in the way
the theory said, and less than its numbers.

On one lane, a lost list made the next one wait until the phone resent it, about one round trip: about a tenth of a
second here. That happened at the end of about one flick in three at 3 in 100 packets lost, and one in four at 1 in 100,
on the fast cellular test link. With a lane for each list it never happened in 40 flicks: the server read the newest
list on time every time. You see the wait only if it is long enough to make the server start one more old frame first;
with this link's short frames that cost one frame, about a sixth of a second, on 5 of 40 flicks with one lane and on none
with a lane each, but three of those five were runs that repeated one pattern of lost packets; on fresh patterns it was
2 of 27 against none, which chance gives easily (*corrected 2027-01-01*), so that difference is rerun. On the 20 Mbit/s links with the large frames, where each frame takes most of a second, the stop
depends mostly on where the server was in its current frame, and a dozen flicks could not show a difference.

Two things to weigh. First, the lane for each list was itself slower than one lane in two cells, with its own list on
time: by about a tenth of a second at the median on the 40 ms link, and in bursts of steps on the cellular link. I do
not know why yet; a row is added to find out, so my proposal is provisional. Second, both lists, either way, were much
faster than today's asks in every gesture that waited, lossy or not.

So: the lane for each list does what it promises and costs about 70 lines on the page and the server; I propose it,
once the slower cases are explained. Whether a reader's real uplink loses this much is still not known: this was a test
relay in a container, not a phone.

*Corrected 2027-01-01, after a rerun with fresh losses:* I no longer propose it. Run again 48 times each way, with a new
pattern of lost packets every time, the flick's last picture came a frame late once with one lane and never with a lane
each: chance gives that easily, and far fewer than the one in eight I expected. A lost list does still make the next
wait on one lane, but on these links a reader does not see it. So the one lane stays, and the 70 lines are not worth
adding for what these runs can show.
