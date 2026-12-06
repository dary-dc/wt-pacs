# Is the scroll window the one mode? MODES-ONE-RUN, 2026-12-06

The protocol is `docs/design/modes.md` §6, pre-registered by MODES-ONE and corrected by MODES-ONE-FIX before any run
(`claude/modes-one` `f9d5f9be6`). This run was made by a session that wrote none of it. Labels: **measured** (these rows),
**derived** (arithmetic on them), **theory** (a mechanism the rows do not show).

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
  * **RT**: R then T in one visit. T starts once R's last slice is shown or its 5 s cap passes.
  * **B**: slices passed counted over all 32 steps.
  * **C**: a frame is *on time* when its `shown` lands by its due time plus one period, counted from the cine button's
    click.
  * **X**: the press is timed from the click to slice 0's `shown` with quality `lossless`.
* **Judging**: `lab/modes/summary.mjs` applies §6.5's difference rule in ms with a bootstrap interval of the difference,
  plus *unresolved*, counts beyond one frame, and the joint reading call.
* **Visits**: 1 194 in all (876 main, 192 re-runs of unresolved cells, 126 H re-checks). 10 were void (the relay fell
  behind) and 3 failed (below).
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
| R `g8` CLEAN | wait unresolved (+186 [−29, 454]), 2 more slices passed: worse by the joint call | **the claim is wrong there** (this host; it rests on a 2-slice count over 9 runs) |

**`?window=v0` (V) against P** (R3):

* V is worse on `g1` R on LTE (+388 [138, 512]) and on CLEAN (+301, 5 more slices passed).
* V is worse on `g1` T on CLEAN (+264).
* V is worse on `g1` B on LTE (+1 047 [365, 1 688], ×1.30) and on CLEAN (+429, ×1.29).
* V ties everywhere else, including every `g8` cell and both clips' cine.
* V is worse on X on LTE (+51) and CLEAN (+857, ×3.75), as predicted, since v0 has no pause. This decides nothing.

**First picture** (§6.5.3): neither F nor V regresses beyond the tolerance on any cell. **Bytes** (relay packets, a
proxy): F used ×0.50 on X, ×0.63-0.83 on B and roughly the same as P on a clip, since every frame is shown. V used
×1.04-3.1.

**Three failed visits**: P and AA on `g8` RT LOSS, rounds 2, 10 and 14, all with "frame: frame 18 of its group did not
decode". That is 3 of 30 default visits on that cell and form; F and V had no such failure. The default arm itself showed
a decode failure under the bursty-loss form. This finding is outside this question.

## Verdict, with its scope

* **§6.5.1, on demand: removal not proposed. The claim is wrong in two cases on this host.**
  * On the lossy form, with a series of single frames (`g1`), on demand beats the default for read-through, turn and
    bursts, and the head-first lever does not recover it.
  * On the decode-bound CLEAN host, it does the same for `g1` bursts and `g8` read-through.
  * On demand loses badly everywhere a reader turns back on LTE (×2.6-2.95) and in cine on LTE and LOSS. It is a
    trade, not a dominated mode.
  * **Theory, not measured**: on LOSS the default has the fill's and the asks' bytes queued ahead of the reader's slice on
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
