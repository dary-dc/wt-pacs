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
frame shown; SMALL's jump, its first step's wait (to frame 599; *corrected during set 1, after its first row was read:* the page at `cc1a4388d` left SMALL to the stop, which there is a held frame, 4 ms; the jump is the first step as in `list-small-jump.md`); **the stop**, the last step's wait (JUMPS: the mean of its three); BURST, the mean of its six bursts' waits; frames twice,
a frame handed to the page more than once (`landed`); the page's messages up by op (`up`), so a visit shows whether it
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
   under 0.90 × T's; NORMAL or TURN-CLOCK over 1.05 × T's and over it by 17 ms; a frame written twice.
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
