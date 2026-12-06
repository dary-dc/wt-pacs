# Is the scroll window the one mode? MODES-ONE-RUN, 2026-12-06

The protocol is `docs/design/modes.md` §6, pre-registered by MODES-ONE and corrected by MODES-ONE-FIX before any run
(`claude/modes-one` `f9d5f9be6`). This run was made by a session that wrote none of it. Labels: **measured** (these rows),
**derived** (arithmetic on them), **theory** (a mechanism the rows do not show). Corrected in place 2026-12-06 by
MODES-ONE-RUN-FIX on MODES-ONE-RUN-REVIEW's blocker and five minors (`claude/work-ledger:docs/queue/MODES-ONE-RUN-REVIEW.md`):
§Predictions against the rows added, the LOSS mechanism labelled as written after its miss, T's start, the long clip's
second 10 s, H's queued cells, one provisional call, the dropped failed visits. No row, call or verdict changed.

## Fixtures, host, what was run

* **Tree**: `claude/release-2026-12-07` `972b5fe3b` for P, AA, F (`&fill=0`) and V (`&window=v0`). H is that tree plus
  `lab/modes/headfirst.patch`, a hand port of the head-first lever (`?headfirst=1`: the want's first group is dispatched
  alone until it decodes).
* **Fixtures**: `dbts_b1-q8-g1`, `dbts_b1-q8-g8` and the exact `dbts_b1`; `usb_cine_long-q8-g8` (515 frames, 25/s);
  `uscine_crc1-q8-g8` (21 frames, 32/s). All were built by `scripts/demo-series.sh`. **Limits**: one DBT volume of one
  system. The long clip is lossy-sourced. The sound clip is liver B-mode. Both clips fit the memory window, so no clip
  tests a window smaller than the series.
* **Host**: one 4-vCPU cloud container (Xeon 2.30 GHz) with headless Chromium, SwiftShader and dav1d in wasm (software
  decode). The servers and the browser run on cores 0-2; the relay (`lab/scripts/link_impair.py`, CLEAN, LTE without its
  blackout, LOSS) runs on core 3. **Where it saturates**: on CLEAN the host is decode-bound. Even P passes 25-28 of R's 37
  slices there, so CLEAN's cells claim an order on this host only. On LOSS every arm is link-bound: P passes all 37 slices
  of R and its last step hits the 5 s cap, so on LOSS the R and T sums mostly measure how soon the last slice shows.
* **Harness**: `lab/modes/run.mjs`, built from `lab/window-v0/jump.mjs`. Arms are interleaved by `lab/order.mjs`'s
  Williams order, with a fresh browser each visit. Cells are as §6.3:
  * **RT**: R then T in one visit. T's first step comes one step period (106 ms) after R's last slice is shown or its 5 s
    cap passes (`lab/modes/run.mjs:104,125`), not at once as §6.3 says. The same for every arm, so no call moves.
  * **B**: slices passed counted over all 32 steps.
  * **C**: a frame is *on time* when its `shown` lands by its due time plus one period, counted from the cine button's
    click. The long clip (515 frames at 25/s, 20.6 s) never wraps in C's 20 s: its second 10 s are frames 250-499, not
    §6.3's "second loop". Only the short clip (21 frames at 32/s) times the wrap.
  * **X**: the press is timed from the click to slice 0's `shown` with quality `lossless`.
* **Judging**: `lab/modes/summary.mjs` applies §6.5's difference rule in ms with a bootstrap interval of the difference,
  plus *unresolved*, counts beyond one frame, and the joint reading call.
* **Visits**: 1 194 in all (876 main, 192 re-runs of unresolved cells, 126 H re-checks). 10 were void (the relay fell
  behind) and 3 failed (below). Void and failed visits are left out of the medians (`lab/modes/summary.mjs:53`). A failure
  is the default's worst outcome, so leaving the 3 out favours P; F ties P on that cell, so counting them would only
  favour F and no call moves.
* **Raw rows**: `lab/modes/rows-1206.jsonl`, `rows-1206-h.jsonl`. **Summaries**: `summary-1206.txt`, `summary-1206-h.txt`.

Runs per cell: 15 a side on LTE and LOSS, 9 on CLEAN. §6.5 re-ran each unresolved cell once with as many runs again:
`g1` RT on LTE and CLEAN, `g8` RT on LTE, `uscine_crc1` C on CLEAN. Not re-run: X on LOSS, whose unresolved calls are V's.
§6.5.2 says X under V decides nothing.

## Results (measured; the difference of medians to P in ms, with its 95 % interval)

**On demand (F) against the default (P), reading cells:**

| cell | LTE | LOSS | CLEAN (this host only) |
| --- | --- | --- | --- |
| R, `g1` | **worse**: wait a tie (−4 [−208, 130]), 8 more slices passed (36 vs 28) | **better**: −1 400 [−1 475, −1 384] | worse: 9 more slices passed |
| T, `g1` | **worse**: +2 283 [2 072, 2 437] (×2.95) | **better**: −715 [−849, −541], 4 fewer passed | tie |
| B, `g1` | tie | **better**: −2 273 [−2 409, −2 187] (×0.63) | **better**: −388 [−571, −82] |
| R, `g8` | **better**: −1 006 [−1 304, −832] | tie | **better**: −319 [−480, −67] |
| T, `g8` | **worse**: +1 965 [956, 2 198] (×2.62) | tie (3 fewer passed) | **worse**: +316 [168, 571] |
| C, long clip | **worse**: 30 of 250 frames skipped in each 10 s (P 0-1) | **worse**: 31-35 skipped (P 0) | better by 2 frames in the first 10 s (250 vs 248) |
| C, short clip | worse in the first 10 s (3 skipped vs 1), a tie after | worse in the first 10 s (14 vs 5), a tie after | tie |

**The exact press (X, `g8`)**: F ties with P on all three forms (LTE 655 vs 669 ms, LOSS 1 230 vs 1 257, CLEAN 319 vs
312). So X adds nothing (§6.5.1), and this run asks for no pause row.

**§6.5.1's re-check, H against F** (9 runs a side), on each cell and form where F was better:

| cell and form | H against F | so, by §6.5.1 |
| --- | --- | --- |
| R `g8` LTE | wait a tie, 2 fewer slices passed | H not worse: the loss is the reader-first break's |
| C long clip CLEAN | tie | H not worse |
| R and T `g1` LOSS | worse: R +1 376 [1 058, 1 580]; T 4 more slices passed | **the claim is wrong there** |
| B `g1` LOSS | worse: +2 005 [1 322, 2 330] | **the claim is wrong there** |
| B `g1` CLEAN | worse: +335 [252, 423] | **the claim is wrong there** (this host) |
| R `g8` CLEAN | wait unresolved (+186 [−29, 454]), 2 more slices passed: worse by the joint call | **the claim is wrong there, provisional** (this host). The count takes no interval (+2 [−3, 5] over 9 runs), and the unresolved wait was not re-run once as §6.5 asks |

H was also run against F on `g1` RT CLEAN, where F was not better than P once that cell was re-run (R worse, T a tie), so
§6.5.1 asks nothing there. H: R better (−371 [−528, −210], 11 fewer passed), T worse (3 more passed). It decides nothing.

**H's "not worse" cells** (`g8` R on LTE, the long clip's cine on CLEAN): §6.5.1 says the reader-first break's fix is queued.
It is not queued as a product change, because H has not been timed against P. H beat F by 1 920 ms [−2 203, −1 051] on `g8` T
on LTE, where F lost to P by about 2 s. MODES-ONE-RUN-REVIEW also gives a theory that H can stall at `g8`. So the next step is
a measurement, queued as HEAD-FIRST-AGAINST-P (lab only): H against P and F on `g8` RT on LTE and on the long clip's cine on
CLEAN, with a stall shown as a slice never shown.

**`?window=v0` (V) against P** (R3):

* V is worse on `g1` R on LTE (+388 [138, 512]) and on CLEAN (+301, 5 more slices passed).
* V is worse on `g1` T on CLEAN (+264).
* V is worse on `g1` B on LTE (+1 047 [365, 1 688], ×1.30) and on CLEAN (+429, ×1.29).
* V ties everywhere else, including every `g8` cell and both clips' cine.
* V is worse on X on LTE (+51) and CLEAN (+857, ×3.75) since v0 has no pause, as predicted in direction (CLEAN beyond the
  predicted ×2). This decides nothing.

**First picture** (§6.5.3): neither F nor V regresses beyond the tolerance on any cell. **Bytes** (relay packets, a
proxy): F used ×0.50 on X on LTE and CLEAN, ×0.63-0.85 on B, on `g1` RT on LOSS and CLEAN and on `g8` RT on CLEAN, and
×0.96-1.02 on RT on LTE, `g8` RT on LOSS, X on LOSS and both clips. V used ×0.98-1.25 on every cell but X, and ×1.09-3.14 on X.

**Three failed visits**: P and AA on `g8` RT LOSS, rounds 2, 10 and 14, all with "frame: frame 18 of its group did not
decode". That is 3 of 30 default visits on that cell and form; F and V had no such failure. The default arm itself showed
a decode failure under the bursty-loss form. This finding is outside this question.

## Predictions against the rows

§6.4's predictions, written before the run, against the calls in `lab/modes/summary-1206.txt` (derived: the calls are
`summary.mjs`'s, the ratios its medians). *Met*: the call is the predicted one. *Missed*: it is not. A reading call is the
joint call of the wait and slices passed. CLEAN's cells are this host's order only.

**F (on demand) against P.** Predicted: first picture a tie; R, T, B worse on LTE (×2.4 a step's period), a tie or worse
×1.1-1.25 on LOSS, worse or a tie on CLEAN; C worse on LTE and LOSS, a tie at best on CLEAN; X a tie or better; packets
×0.4-0.7.

| cell | LTE | LOSS | CLEAN |
| --- | --- | --- | --- |
| first picture, every cell | tie: met | tie: met | tie: met, but `g1` RT better (−77 [−111, −19]): **missed** |
| R `g1` | worse (wait ×1.00, 8 more passed): met by the count; the wait is not ×2.4 | better ×0.84: **missed** | worse (9 more passed): met |
| T `g1` | worse ×2.95: met | better ×0.89: **missed** | tie: met |
| B `g1` | tie (×0.93): **missed** | better ×0.63: **missed** | better ×0.74: **missed** |
| R `g8` | better ×0.88: **missed** | tie: met | better ×0.92: **missed** |
| T `g8` | worse ×2.62: met | tie: met | worse ×1.23: met |
| C long clip | worse, 30-31 skipped: met | worse, 31-35 skipped: met | better by 2 frames in the first 10 s: **missed** |
| C short clip | worse in the first 10 s: met | worse in the first 10 s: met | tie: met |
| X `g8` | tie: met | tie: met | tie: met |
| packets | RT ×0.99-1.02, B ×0.74, clips ×1.00-1.02: **missed**; X ×0.50: met | B ×0.63: met; RT `g1` ×0.79, `g8` ×1.00, X ×0.96, clips ×1.01-1.02: **missed** | X ×0.50: met; RT ×0.84-0.85, B ×0.83, clips ×1.00-1.01: **missed** |

**V (`?window=v0`) against P.** Predicted: first picture a tie; R, T, B a tie on LTE and on LOSS, slower ×1.1-1.2 on CLEAN
(CPU); C a tie (clips, CLEAN only); X worse, up to ×2; packets ×1.3-1.9.

| cell | LTE | LOSS | CLEAN |
| --- | --- | --- | --- |
| first picture, every cell | tie: met | tie: met; X unresolved (−623 [−653, 130]) | tie: met; `g1` RT unresolved (−45 [−79, 24]) |
| R `g1` | worse ×1.07: **missed** | tie: met | worse ×1.08 (5 more passed): met in direction, under ×1.1 |
| T `g1` | tie: met | tie: met | worse ×1.17: met |
| B `g1` | worse ×1.30: **missed** | tie: met | worse ×1.29: met in direction, beyond ×1.2 |
| R `g8` | tie: met | tie: met | tie: **missed** |
| T `g8` | tie: met | tie: met | tie: **missed** |
| C, both clips | not run | not run | tie: met |
| X `g8` | worse ×1.08: met | unresolved (×1.38): neither | worse ×3.75: met in direction, beyond ×2 |
| packets | RT ×1.02-1.04: **missed**; B ×1.18: **missed**; X ×1.09: **missed** | RT ×1.01-1.02, B ×1.05: **missed**; X ×2.80: **missed** | RT ×1.04-1.11, B ×1.25, clips ×0.98-1.00: **missed**; X ×3.14: **missed** |

**What the misses say** (derived from the two tables). The theory got the turn on LTE and cine on lossy links right for F,
and LOSS and LTE's `g8` cells right for V. It got wrong: F on LOSS (better on `g1` R, T and B where a tie or worse was
predicted), F's bursts on every form, F on `g8` R on LTE and CLEAN, V on `g1` reading on LTE (worse where a tie was
predicted), V on `g8` CLEAN (a tie where ×1.1-1.2 slower was predicted), and every packet ratio but three of F's: F saves
less than ×0.4-0.7 except on X on LTE and CLEAN and B on LOSS, and V costs less than ×1.3 everywhere but X on LOSS and
CLEAN, where it costs more than ×1.9. The verdict's LOSS mechanism was written after this miss.

## Verdict, with its scope

* **§6.5.1, on demand: removal not proposed. The claim is wrong in two cases on this host.**
  * On the lossy form, with a series of single frames (`g1`), on demand beats the default for read-through, turn and
    bursts, and the head-first lever does not recover it.
  * On the decode-bound CLEAN host, it does the same for `g1` bursts and, provisionally, `g8` read-through (above).
  * On demand loses badly everywhere a reader turns back on LTE (×2.6-2.95) and in cine on LTE and LOSS. It is a
    trade, not a dominated mode.
  * **Theory, written after the run to explain its miss** (§6.4 predicted a tie or F worse on LOSS; see §Predictions
    against the rows), not measured: on LOSS the default has the fill's and the asks' bytes queued ahead of the reader's slice on
    a 3-5 Mbit/s link, while on demand has only the reader's. The head-first lever reorders decodes, not the wire, so it
    cannot help there. That points at the wire's bound on outstanding asks (O4, ASK-BOUND), not at a mode. On CLEAN, the
    default's neighbour decodes compete for three software cores.
* **§6.5.2, R3 by default: stays off.** V regresses beyond the tolerance on `g1` R, T and B.
* **§6.5.1's X**: on demand does not beat the default on the exact press, so the decided pause is not needed for this
  claim.
* **Scope**: one DBT volume at `g1` and `g8` and two clips. One cloud host with software decode: CLEAN's cells are this
  host's order only. A userspace relay, scripted paces, no far jump, no phone, no real link, Chromium only. The H
  re-check has 9 runs a side, where its cells had 15 on LTE and LOSS (MODES-ONE-FIX-REVIEW's n3). Two of its calls rest
  on a slice count beyond one frame over 9 runs.

## Head-first against the default, 2026-12-06 (HEAD-FIRST-AGAINST-P)

Pre-registered in the queue's brief by a session that ran none of it: arms P, AA, F, H interleaved by `lab/order.mjs` on `g8`
RT on LTE (15 a side) and the long clip's cine on CLEAN (9); H not worse than P on both cells and no stall proposes a product row
for the head-first lever. Same trees and harness as above; a stall is counted by `lab/modes/run.mjs` (amended after five visits,
before any summary: a slice never shown is T's rest slice unseen after its 5 s cap and 10 s more, a cine gap over 1 s, or a failed
visit; R's rest hitting its 5 s cap is reported beside it and decides nothing). Rows `lab/modes/rows-1206-hp.jsonl`, summary
`lab/modes/summary-1206-hp.txt`.

**Measured, `g8` RT on LTE** (60 visits, none void or failed; difference of medians to P, 95 % interval):

| arm | R | T | slices never shown | R's rest past its 5 s cap |
| --- | --- | --- | --- | --- |
| P | 8 136 ms | 1 271 ms | 0 of 15 | 3 of 15 |
| AA | +200 [−567, 419], tie | −6 [−178, 56], tie | 0 | 6 |
| F | −619 [−1 184, −313], better | +615 [−152, 2 006], unresolved | 0 | 0 |
| H | +351 [−193, 470], tie | −65 [−232, 38], unresolved | 0 | 5 |

H is not worse than P on this cell, and no arm left a slice unshown: the stall the review's theory allows did not occur in 15
visits. The run above measured F's T at +1 965 ms against P; here it is unresolved (+615, the interval reaching 2 s), so F's
turn on LTE varies widely from run to run on this host.

**Not run: the long clip's cine on CLEAN.** Its source archive (zenodo.org, 1.48 GB) answered 504 from 08:44 to 10:05 UTC, then
about one 16 MB range in ten minutes. **So no product row is proposed**: the pre-registered call needs both cells. Owed: that
cell, with the command in `lab/modes/run.mjs`'s header (`ID=usb_cine_long-q8-g8 FORMS=CLEAN CELLS=C ARMS=P,AA,F,H RUNS=9`).

**Scope**: one DBT volume at `g8`, one cloud host (4 vCPU, software decode), a userspace relay, LTE without its blackout,
Chromium only, no phone, no real link; 15 runs a side.

