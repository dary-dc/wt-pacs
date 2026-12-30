# The list in the product, under the release's controller

*Decides:* two of the proposal's steps (`docs/queue/LIST-PROPOSAL/page.md` §6 on `claude/work-ledger`), each by the
stopping test that page writes, not rewritten here: **step 1**, the bound alone under today's asks; **step 3**, the page's
whole list. And from those, one verdict on the list's switch: **default** (every test below passed), **by link only** (no
test shows a reader with the switch off any difference, but one with it on fails a test: which), **not in** (the switch off
is not today's product). Every earlier number of the list ran under `bbr-bound` on the lab's server; the release starts with
`cubic-restart`, and the bound reads that controller's window. Written 2026-12-26 on `claude/list-under-cubic` (from
`claude/list-in-the-product` `9efbea46d`), before any counted row. Labels: **read**, **measured**, **derived**, **theory**.

## 1 · Arms, rig, fixtures

**One build**, `series-server` with `lab-levers` at this branch's commit (the product's code; the one lever added here,
`--bound-asks`, is read only by arm B). Every arm's page is the product's viewer as served (`?view=worker`, no lab
options), the TS client.

| arm | server | page | the proposal's |
| --- | --- | --- | --- |
| **T** | `--congestion cubic-restart` | as served (no `?list=`): today's asks | today, the switch off |
| **B** | `--congestion cubic-restart --bound-asks` | as served | step 1, the bound alone |
| **L** | `--congestion cubic-restart` | `?list=1`: the whole list | step 3, the list, its bound |
| **T-bbr**, **B-bbr** | T's and B's under `--congestion bbr` | as served | the opening at r40 only, so that a second dial is not blamed on the list |

L's server is the proposed one: a begun frame finishes at its rank, never raised or reset (`docs/WIRE.md` §The list).

**Rig.** `lab/want-message/run.mjs`, the relay `lab/scripts/link_impair.py` (one a visit, its lateness rule), arms
interleaved by `lab/order.mjs` seeded by round, one 4-core cloud container, node and Chromium on cores 0–2
(`taskset -c 0-2`), the relay on core 3. **Links:** r40 and r150 (20 Mbit/s each way, one way 20 and 75 ms, a 170-packet
queue, no loss), and **c725**, the cellular median with its buffer (`--delay-ms 13 --rate-kbit 103000 --queue-ms 725`:
`docs/transport/controllers.md` §The specifications). **Fixtures:** `dbts_b1`'s 50 frames padded to 2.08–2.20 MB, and for
SMALL 600 frames of 50 000 B (`series.mjs`). In the pilot (uncounted, 9 visits) c725's sessions read a round trip of
0.52–0.62 s: Cubic fills the buffer; and every frame of `dbts_b1` had landed before RUN's stop, so on c725 the gesture
cells measure held frames (**theory** for the rest of them: the series fills in about 8 s at 103 Mbit/s, and a gesture
starts about 3 s after the opening's fill).

**Measures** (per visit; medians by arm, link, cell): `dials`, the server log's sessions begun (`wtransport::driver::worker:
Started`), one when nothing re-dialled; the first picture (ms from the page's start); a step's wait from its input to its
frame shown; SMALL's jump, its first step's wait (to frame 599; *corrected during set 1, after its first row was read:* the page at `cc1a4388d` left SMALL to the stop, which there is a held frame, 4 ms; the jump is the first step as in `list-small-jump.md`); **the stop**, the last step's wait (JUMPS: the mean of its three; *changed in the same commit, `a5ae289b1`, from each step; set 4 not run, so no row is affected*); BURST, the mean of its six bursts' waits; handed twice,
a frame handed to the page more than once (`landed`; the client drops a second copy, so this is not test 4's measure);
**written twice**, test 4's measure, the client's bytes arrived (`telemetry.arrivals.bytes`) for each byte of the series
needed, over 1.000 when any frame's bytes came twice: the product keeps no tally of the server's writes, and the rig's
`written` reads one only the lab's server keeps (*named in the fix, 2026-12-27, from set 1's rows, before the rerun*).
Arrivals count what reached the page, not what the queue dropped and QUIC re-sent, so they are a floor on what was sent. The page's messages up by op (`up`), so a visit shows whether it
listed. A VOID visit (the relay late, p99 over 1 ms) is kept and reported, not counted; a step not shown in `STEP_MS` is a
miss at that cap.

## 2 · Sets, in order; the causes' cells first

1. **SMALL r150**: `ARMS=T,B,L CELLS=SMALL LINKS=r150 RUNS=12`, fixture SMALL → `rows/under-cubic-small.jsonl`.
2. **The opening**, cell JUMP: r40 rounds 0–19 `ARMS=T,B,L,T-bbr,B-bbr`, rounds 20–59 `ARMS=T,B,L`; r150 and c725
   `ARMS=T,B,L RUNS=60` → `rows/under-cubic-opening.jsonl`.
   **If set 1 or 2 fails its test (§3, tests 1 and 2), the trial stops there and says so.**
3. **SMALL r40 and c725**: as set 1 → `rows/under-cubic-small.jsonl`.
4. **The gestures**: `ARMS=T,B,L CELLS=NORMAL,RUN,FLICK,JUMPS,TURN-CLOCK,BURST LINKS=r40,r150,c725 RUNS=6 STEP_MS=15000`
   → `rows/under-cubic-gestures.jsonl`.

## 3 · The tests, the predictions, what refutes them

The stopping tests are §6's, applied per link (a ratio is of medians; "today" is T):

1. **The opening (step 2's and step 3's test):** no second dial in 60 visits a link, in T, B or L. *Prediction:* none in
   any arm (the response-first patch is in the build; the cause it repaired is the 200's rank, not the controller:
   **theory**). *Refuted* by one visit with `dials` over 1; T-bbr and B-bbr then say whether `cubic-restart` alone
   brings it.
2. **The small-frame jump at r150 (step 1's):** B's and L's jump not over T's. *Prediction:* L ÷ T 0.3–0.8 and B ÷ T
   under 1 (under `bbr-bound` the list's was 0.33 of its own unrepaired begin and today's held a fill frame's stream
   open up to 0.8 s: `list-jump-begin.md` §3, **measured** there; that the wait in the stream's open does not depend on
   the controller is **theory**). *Refuted* by a ratio over 1.00.
3. **Step 1, the bound alone:** B over 1.10 × T in any cell of sets 3–4 fails step 1. *Prediction:* B within 1.10 × T
   everywhere (under `bbr-bound` B and today's tied: the proposal §3), and under it on SMALL r40.
4. **Step 3, the list:** fails on any of: the first picture over one RTT later than T's; a stop of RUN, FLICK or JUMPS not
   under 0.90 × T's; NORMAL or TURN-CLOCK over 1.05 × T's and over it by 17 ms; a frame written twice (§1's measure).
   *Prediction:* passes at r40 and r150 (RUN, FLICK and JUMPS 0.3–0.5 × under `bbr-bound`); at c725, where every arm's
   frames are held before the stop, RUN, FLICK and JUMPS tie (ratio 0.9–1.1) and so **fail the 0.90 bar there**: a tie
   on held frames, which the verdict names as such (**theory**, from the pilot).
5. **The switch off is today's (the verdict's "not in"):** T is the product with its switch off; it is "not today's" if a
   T visit re-dials (test 1), hands a frame twice, or misses a step, none of which today's asks did in the earlier trials'
   rows (0 of 160 second dials: the proposal §1). *Prediction:* none.

**Where the host saturates.** c725 is the relay's fastest link here (103 Mbit/s): the pilot voided 1 of 6 visits there;
a cell with half its visits VOID is reported as the host's limit, and nothing is claimed from it. Chromium's receive path
caps a fill near 100 MB/s (`docs/rig-limits.md` §1), above every link here.

**Not run, named.** A phone; any loss on the link; the WebSocket (the page never lists there); a 4 Tf round trip (loss 3,
a model). No time here is a reader's on a phone, and none is a phone's.

## 4 · Results (2026-12-27), the stop, the verdict, its scope

*Run on `claude/list-in-the-product` `9efbea46d`, before the walk's fixed rank: §5 is the rerun.* Set 1 ran as §2 pre-registered (`cc1a4388d`), 2026-12-26 23:38 to 12-27 00:10 UTC, on the build at `91b6cae4b`: 36 visits,
none VOID, none failed, every L visit listed (`want` up, 2 messages each) and no T or B visit did. Rows:
[`under-cubic-small.jsonl`](../../../lab/want-message/rows/under-cubic-small.jsonl). **Measured.**

| r150, SMALL, 12 visits an arm | the jump to frame 599, median (range), ms | ÷ T | first picture, ms | every frame viewable, ms, median | bytes arrived per byte needed, median (range) |
| --- | --- | --- | --- | --- | --- |
| **T**, today | 576 (562–595) | – | 2 898 | 26 533 | 1.075 (1.072–1.082) |
| **B**, the bound alone | 488 (463–500) | **0.847** | 2 892 | 27 187 | 1.068 (1.067–1.070) |
| **L**, the list | 581 (541–599) | **1.010** | 2 898 | 13 916 | 1.000 (1.000–1.000) |

Paired by round: B's jump under T's in 12 of 12 rounds, L's in 6 of 12. No visit re-dialled and none handed a frame twice.
By §1's written-twice measure (**derived** from the rows, `under_cubic.py`), today's asks and the bound alone brought
about 7 % of the series' bytes to the page a second time on this cell, and the list none; the relay's server-to-client
packets, median, 23 154 (T), 23 046 (B) and 21 057 (L), of which its queue dropped 761, 822 and 758. Test 4 is not run (set 1 is not its cells), so this fails no test; it is
the measure the rerun reads.

**Test 2 fails for L**: its jump is over today's (1.010, refuted as pre-registered by a ratio over 1.00), a tie by its
range and a loss by the rule. The prediction (L ÷ T 0.3–0.8) is refuted; B's (under 1) holds. **So the trial stopped
there** (§2), set 2 killed before its first visit finished, and sets 2–4 were not run: tests 1, 3, 4 and 5 have no rows.
Under `bbr-bound` the list's jump was a third of its own unrepaired begin (`list-jump-begin.md` §3); under
`cubic-restart` it is not faster than today's at all, while the bound alone under today's asks is 15 % faster. Why is
**not shown** here. The likeliest cause is **read**, not measured: the build's review found that its walk ranks every
frame of a later list below every frame begun under an earlier one (finding B1,
`docs/queue/LIST-IN-THE-PRODUCT-BRANCH-REVIEW/findings.md` on `claude/work-ledger`), the first half of the small jump's
cause under `bbr-bound` (`list-small-jump.md`), so the jumped frame waits behind what the bound let begin. Its fix is
queued on the build's branch; these cells are owed again on the fixed tip. Also seen, not a test: under L every frame was viewable in about half T's time (13.9 s against
26.5 s; 30 MB at 20 Mbit/s is 12 s), with a third of T's window at the session's end (441 against 1 399 kB, median).

**Verdict, by the tests run: by link only.** With the switch on, the list fails the r150 small-frame jump against today
(test 2). With it off, no test run shows a reader any difference: T's 12 visits re-dialled none, handed no frame twice,
missed no step, and sent no `want`. That half rests on 12 visits of one cell; the opening's 60 a link (test 1) and test 5
were not run, so it is **provisional** there. **Step 1, the bound alone:** passes the one test run (0.847); its other test
(no cell over 1.10 × today) was not run. **Step 3, the list:** fails.

**Scope.** One 4-core cloud container, headless Chromium, the TS client, the userspace relay at 20 Mbit/s each way with a
170-packet queue and no loss, r150 only, 600 frames of 50 000 B. The c725 link and `dbts_b1` were not counted (pilot
only). No time here is a reader's on a phone.

**For the owner, in plain words.** Under the network setting the release is to use, the ordered list does not make the
quick jump across a study of small images any faster than today: about 0.58 s either way on the slow test link. Earlier,
under the lab's other setting, it was about three times faster. The rule written before the run said the list must not be
slower than today on this one check, and by 5 thousandths of a second it was, so the trial stopped there as written. The
list stays off. Two other things showed up. The server's pacing limit alone, with today's requests, made that jump 15 %
faster. And with the list on, the whole study arrived in about half the time, with no image's bytes sent twice, where today's
requests sent about 7 % of the study's bytes a second time. Why it lost its advantage is not measured, but a
review of the build has already found the likely reason: the server puts the image you jumped to behind images it
started earlier. That fix is queued, and this check is owed again once it is in.

## 5 · Rerun on the fixed rank (2026-12-27)

The protocol of §1–§3 (`cc1a4388d`) as written, sets 1 to 4 in §2's order, its tests and its stop, nothing rewritten; written
before the first counted row of the rerun. **Built from** `claude/list-under-cubic` `25ae007c3`, which holds
`claude/list-in-the-product` `13df05f20`: the walk ranks a band per list, the newest list's above every earlier one's
(`24bef4c60`). Test 4's written twice is §1's measure, bytes arrived for each byte needed, by arm. Same rig, links and
fixtures as §1, one 4-core cloud container (a different one from §4's: no time here is compared with §4's). Rows, as they
land: [`fixed-tip-small.jsonl`](../../../lab/want-message/rows/fixed-tip-small.jsonl) (sets 1 and 3),
`fixed-tip-opening.jsonl` (set 2), `fixed-tip-gestures.jsonl` (set 4), in the same folder.


**Set 1** ran 2026-12-27 00:58 to 01:30 UTC: 36 visits, none VOID, none failed, every L visit listed and no T or B visit
did, none re-dialled, none handed a frame twice. **Measured.**

| r150, SMALL, 12 visits an arm | the jump to frame 599, median (range), ms | ÷ T | first picture, ms | every frame viewable, ms, median | bytes arrived per byte needed, median (range) |
| --- | --- | --- | --- | --- | --- |
| **T**, today | 588 (565–607) | – | 2 884 | 26 563 | 1.074 (1.070–1.080) |
| **B**, the bound alone | 483 (468–505) | **0.822** | 2 894 | 27 252 | 1.068 (1.067–1.070) |
| **L**, the list | 587 (560–624) | **0.999** | 2 886 | 13 946 | 1.000 (1.000–1.000) |

Paired by round: B's jump under T's in 12 of 12 rounds, L's in 7 of 12. **Test 2 passes for both** (no ratio over 1.00),
L's by a tie: its prediction (L ÷ T 0.3–0.8) is refuted again, B's (under 1) holds. On the fixed rank L's jump is where
it was on `9efbea46d` (§4: 581 ms, 1.010), so the walk's rank (B1) is **not** what held the list's jump back under
`cubic-restart` (**derived**, across two containers, by ratio only). So set 2 runs.

**Set 2** ran 2026-12-27 01:31 to 08:36 UTC: 580 visits. The container restarted at 04:20 during r40's round 59; rounds
0–58 were whole, the partial round was dropped, and the set went on from round 59 in a container of the same size
(**so its r40 rounds span two containers**). Every L visit listed, no T or B visit did. **Measured.**

| JUMP, the opening | visits (VOID) | first picture, median, ms | the jump, median (range), ms | ÷ T | second dials |
| --- | --- | --- | --- | --- | --- |
| r40 **T** / **B** / **L** | 60 (0) each | 1 852 / 1 850 / 1 852 | 936 (897–1032) / 950 (895–1035) / 938 (896–1021) | – / 1.015 / 1.003 | 0 |
| r40 **T-bbr** / **B-bbr** | 20 (0) each | 1 746 / 1 908 | 1 459 (897–3351) / 2 200 (896–3275) | 1.560 / 2.352 | 0 |
| r150 **T** / **B** / **L** | 60 (0) each | 4 399 / 4 400 / 4 400 | 1 009 / 1 010 / 1 009 | – / 1.001 / 1.000 | 0 |
| c725 **T** / **B** / **L** | 60 (9 / 14 / 18) | 832 / 833 / 832 | 201 / 200 / 200 | – / 0.998 / 0.995 | 0 |

**Test 1 passes**: no visit of any arm on any link dialled twice (VOID visits included), as predicted. c725 voided 41 of
180 visits, under half, so the cell is counted.

**Set 3** ran 2026-12-27 08:36 to 09:23 UTC, as set 1 (rows with set 1's). **Measured.**

| SMALL, 12 visits an arm | VOID | the jump to frame 599, median (range), ms | ÷ T | every frame viewable, ms | bytes arrived per byte needed, median (range) |
| --- | --- | --- | --- | --- | --- |
| r40 **T** / **B** / **L** | 0 | 1 160 (126–1174) / 126 (117–130) / 126 (122–134) | – / **0.109** / **0.109** | 13 565 / 12 720 / 12 611 | 1.078 / 1.010 / 1.001 |
| c725 **T** / **B** / **L** | 4 / 3 / 3 | 240 / 240 / 240 | – / 1.002 / 1.002 | 3 834 / 3 824 / 2 862 | 1.000 / 1.000 / **1.072** |

At r40 today's jump is two-moded: 5 of 12 visits near 130 ms, 7 near 1 165 ms; B and L were under T in 12 and 11 of 12
rounds. **Test 3 holds on set 3** (B within 1.10 × T: 0.109 and 1.002), and B is under T at SMALL r40, as predicted.
At c725 the list's visits brought about 7 % of the series' bytes a second time where T and B brought none, the reverse
of r150; test 4 reads it (§1's measure, set 4).

**Set 4** began 2026-12-27 09:23 UTC. Its container stopped after 89 visits (round 0 whole; round 1 through r40 and
r150 to BURST's L and B, the last row at about 10:40); those rows are kept. It was resumed at 15:03 UTC in a new container of the
same size, on a build from the same commit: round 1's r150 BURST T alone (round 1's order, so its arms' order is
unchanged), then round 1's c725, then rounds 2–5 (**so set 4's round 1 spans two containers**). It ended at 18:20 UTC:
324 visits, 20 VOID (all at c725: T 4, B 7, L 9 of 108 each), none failed, every L visit listed and no T or B visit did. Rows:
[`fixed-tip-gestures.jsonl`](../../../lab/want-message/rows/fixed-tip-gestures.jsonl). **Measured**; medians of
`under_cubic.py`, 6 visits a cell less its VOID ones, ms, the stop (JUMPS and BURST their means).

| cell | r40 T / B / L | L ÷ T | r150 T / B / L | L ÷ T | c725 T / B / L (VOID) | L ÷ T |
| --- | --- | --- | --- | --- | --- | --- |
| NORMAL | 4 / 4 / 4 | 1.000 | 4 / 4 / 4 | 1.000 | 4 / 4 / 5 (2 / 0 / 1) | 1.250 |
| RUN | 3 957 / 3 958 / 1 524 | **0.385** | 4 067 / 4 067 / 1 902 | **0.468** | 4 / 4 / 5 (0 / 0 / 1) | 1.250 |
| FLICK | 4 184 / 4 180 / 2 870 | **0.686** | 4 288 / 4 291 / 3 068 | **0.715** | 762 / 760 / 934 (1 / **3** / 2) | 1.226 |
| JUMPS | 3 206 / 3 207 / 974 | **0.304** | 3 243 / 3 243 / 1 084 | **0.334** | 577 / 577 / 689 (1 / 2 / **3**) | 1.193 |
| TURN-CLOCK | 4 / 4 / 1 608 (1 161–2 055) | 402 | 4 / 4 / 1 302 (1 300–1 304) | 326 | 4 / 5 / 5 (0 / 0 / 1) | 1.111 |
| BURST | 2 195 / 2 196 / 1 767 | 0.805 | 2 214 / 2 214 / 1 768 | 0.799 | 282 / 282 / 319 (0 / 2 / 1) | 1.132 |

*Read 2026-12-30 ([`list-losses-traced.md`](list-losses-traced.md) §1):* BURST's mean hides its third burst, L 9 382 and 9 493 ms
against T's 486 and 596 at r40 and r150 in every visit; L's lower mean comes from the bursts after it, held.

B ÷ T is 0.997–1.001 in every cell but TURN-CLOCK, where it is 1.125 (r40, r150) and 1.111 (c725): medians of 4.5 and 4 ms,
or 5 and 4.5, on a step whose frame was already held, recorded in whole milliseconds. L's first picture is at most 14 ms
later than T's in any cell (B's and L's within 19 ms either way), under every link's round trip. No visit re-dialled, missed a step, or
handed a frame twice. *Corrected after set 4's rows were read, `ef28a40eb`:* `under_cubic.py` counted a frame's entries in
`landed`, which also holds an ask made after the frame left the memory window and not answered by the visit's end; at c725
TURN-CLOCK every arm's 6 visits carried 13 such asks (frames 7–19), and it read them as frames handed twice. It now counts
landings, and for `dbts_b1` divides the bytes arrived by the distinct frames landed (a gesture's visit ends before the series
is whole). By that measure (**derived**) every T and B visit is 1.000; three L visits at c725 are not: TURN-CLOCK round 3
1.028 with no frame owed (about one frame's bytes twice), FLICK round 5 1.036 and BURST round 2 0.975 with 8 and 3 frames
still arriving, which the measure cannot separate from bytes sent twice.

**The tests, as §3 wrote them, on sets 1–4.**

1. **Passes** (set 2): no second dial in any arm on any link.
2. **Passes** (set 1): B 0.822, L 0.999 of T. L's prediction (0.3–0.8) refuted; B's held.
3. **Fails, by the rule as written**: B over 1.10 × T at TURN-CLOCK on all three links (1.111–1.125), a difference of half a
   millisecond on a held frame; nowhere else is B over 1.002 × T in set 4, and in set 3 it is 0.109 (r40) and 1.002 (c725).
   The prediction (B within 1.10 × T everywhere) is refuted by that cell only; B under T on SMALL r40 held.
4. **Fails, on every link.** At r40 and r150 the stops are under 0.90 × T (RUN 0.385 and 0.468, FLICK 0.686 and 0.715,
   JUMPS 0.304 and 0.334), but TURN-CLOCK is 1 608 and 1 302 ms against T's 4: over 1.05 × and by more than 17 ms. At c725
   FLICK is 934 against T's 762 ms, not under 0.90 × T; RUN is 5 against 4 ms, a frame already held, within 1 ms at the
   rows' whole-millisecond resolution: the tie §3 predicted, failing the 0.90 bar as predicted (NORMAL and TURN-CLOCK are
   held frames within 1 ms too; JUMPS has 3 of its 6 L visits VOID: the host's limit, not claimed). BURST, not a test-4
   cell, is 319 against 282 ms. The list's bytes came twice, in set 3 (SMALL c725, 1.072, a whole series) and in one
   gesture visit. The first picture passes everywhere. The prediction (passes at r40 and r150; ties of 0.9–1.1 at c725)
   is refuted on both: TURN-CLOCK fails where it was to pass, and at c725 FLICK is 172 ms slower, not tied.
5. **Passes**: no T visit re-dialled, handed a frame twice or missed a step.

Why TURN-CLOCK loses is **not shown** here. Read from the rows: T and B show the turn's frame in 4 ms, already held; L's
turn waits a frame's transfer or two (r150 1.30 s in all 6 visits; r40 two-moded, 1.16 or 2.05 s), so under the list the
frames turned back to were not held when the gesture turned. That the list's want, naming the frames ahead, let the ones
passed leave the memory window or never finish is **theory**, untested.

**Verdict: by link only**, which on these links means off on every one. With the switch off no test shows a difference: T re-dialled
none of its 288 visits of sets 2 and 4 nor 36 of sets 1 and 3, handed no frame twice, missed no step (test 5). With it on, the
list fails test 4 on every link run: TURN-CLOCK at r40 and r150, RUN and FLICK and bytes sent twice at c725. **Step 1, the
bound alone**: passes tests 2 and 1 and every cell of test 3 but TURN-CLOCK, which it fails by the rule's letter on half a
millisecond; by the rule, it fails. **Step 3, the list**: fails. A reviewer recomputes each from the rows with
`under_cubic.py` (sets 1 and 3: `fixed-tip-small.jsonl`; 2: `fixed-tip-opening.jsonl`; 4: `fixed-tip-gestures.jsonl`).

**Scope.** Two 4-core cloud containers for set 2 and two for set 4 (each resumed in a new one after a stop), headless
Chromium, the TS client, the userspace relay, no loss; r40 and r150 at 20 Mbit/s with a 170-packet queue, c725 at
103 Mbit/s with its 725 ms buffer, where 71 of the 324 visits of sets 2–4 were VOID (the relay late) and two cells of set 4 lost
half theirs; `dbts_b1`'s 50 frames padded to their sizes, and 600 frames of 50 000 B. No phone, no loss on the link, no
WebSocket. No time here is a reader's on a phone.

**For the owner, in plain words.** With the server's fix in, the ordered list is now much faster than today on the slow
test links when a reader scrolls or jumps through a study: about a third to two thirds of today's wait. But it fails the
rules written before the run in two places. When a reader scrolls forward and then back, today's viewer shows the image
they turn back to at once, because it still holds it; with the list on, it waits 1.3 to 2 seconds for it. And on the
fast cellular test link, with its large buffer, a quick scroll waits 934 thousandths of a second for its image against
today's 762, and the list sometimes brings an image's bytes twice; images already on screen there show within a
thousandth of a second of today's. With the list off, the product behaves exactly as today. So the list stays off. The server's pacing limit
alone, with today's requests, is a tie with today everywhere but one check, where it is half a thousandth of a second
slower on an image already on screen; the rule written before the run counts that as a failure, and this page says so
rather than reading the rule differently.
