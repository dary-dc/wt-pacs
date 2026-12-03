# WINDOW-V1-READER: which reader the window must serve, and what should judge it

*Row WINDOW-V1-READER (`docs/queue-2026-11-30.md`, §The WINDOW-V1 rows), 2026-12-03. **Theory and sources; nothing
built, run or timed.** Labels as `ask-model.md` §1: **(S)** a source quoted below, **(M)** measured in this repository and
cited, **(D)** arithmetic on (S) or (M), **(T)** a model of this file, **(A)** assumed. Code and design read at
`claude/eval-release` `9a55bca81`: `client/view/controller.js` (`memoryWindow`, the window by whole groups),
`docs/client/evidence/ask-model.md` §2, §12.3, §12.6, §12.14. The arithmetic is [`paces.py`](paces.py).*

## 1 · The answer, short

* **Readers of a stack scroll at 5 to 10 slices a second on average, faster in bursts, and pass the stack more than
  once.** The measured means are 6 slices/s on chest CT (50 radiologists, S-W), 5.4 to 9.4 on MR by input device (S-A),
  and **about 9.4 on DBT, derived** from 3.8 slices a fixation at a mean fixation of 405 ms (S-Z; D). Bursts reach
  25–30 slices/s (S4, at detection on CT); DBT cine is read at 9, 14 or 25 frames/s, and 9 was "ruled out as
  inefficient" (S-T). A case takes 24–44 s a DBT volume (S-T, medians) and 66 s a two-view DBT case (S-C, median).
* **§12.6 judged the scroll at 3.3 slices/s** (300 ms a frame), below every published mean, so its "no step over 100 ms
  on LTE" (M, §12.14) says nothing about readers. At the reader's pace today's window runs dry on the first pass on
  most links (§3): `dbts_b1`'s view dries above ~6 slices/s on LTE at 22 Mbit/s and LOSS at 20, its exact series above
  ~5 on CLEAN and ~1.3 on LTE at 22 (D).
* **Only the first pass is link-bound.** The cache keeps every coded frame (Amendment 1, no eviction), so every later
  pass, every turn and every backward leg is decode-bound: a reader who has passed a frame once never waits on the link
  for it again (T, from the design; M for the reopen, §12.14 and the cache's tabs check). So **the cells that judge the
  next window are first-pass cells at the reader's paces**; turns and rocks are guards.
* **A far jump is a guard, not a goal.** No source measures one; DBT reading is drilling and passes (S-Z, S-W, S-A), and
  IHE forbids skipping slices while scrolling (S1). A jump must not regress beyond its tolerance; nothing is designed for it.
* **T = 10 s is replaced by the reader's time on a series, ~30 s for a DBT volume** (D, between S-T's 24–44 s medians
  and S-C's 66 s ÷ two views), and for DBT it matters little: a reader passes every slice at least once (two passes on
  average, S-W, S-A), so fetching a DBT volume whole wastes nothing on a read-through. T binds only a series larger than
  the link carries in ~30 s, the large series of Amendment 3.

## 2 · Sources

Quoted verbatim, fetched 2026-12-03. The repository's own reading survey came first:
`docs/client/evidence/how-viewers-and-readers-ask.md` and
`docs/client/evidence/scroll-rate-and-skipping.md` on `claude/eval-release`
(S1, S4, S5 and S6 as `ask-model.md` §11 has them); the rest is new here.

* **S-Z** Aizenman et al., *Comparing search patterns in digital breast tomosynthesis and full-field digital
  mammography: an eye tracking study*, J Med Imaging 2017;4(4):045501, full text at
  `https://pmc.ncbi.nlm.nih.gov/articles/PMC5658515/`: "On average, radiologists scrolled through 3.8 image slices
  during a single fixation while reading DBT."; "radiologists make significantly longer fixations while searching DBT
  cases (mean: 405 ms) than FFDM"; "The overall impression is of many more sawtooth plots as the observer moves back
  and forth through the stack multiple times."; "The nine DBT cases contained 54 to 78 slices with a 1-mm thickness on
  average."; "our readers had freedom over the speed and direction with which they moved through the stack." Eleven
  radiologists, a 2-minute limit a case. **This verifies** the "3.8 image slices" and "sawtooth" that `ask-model.md`
  §11 marked not verified.
* **S-T** Timberg et al., *Investigation of viewing procedures for interpretation of breast tomosynthesis image
  volumes: a detection-task study with eye tracking*, Eur Radiol 2013;23(4):997–1005,
  `https://pmc.ncbi.nlm.nih.gov/articles/PMC3599177/`: "three were combined with initial cine loops at three different
  frame rates (9, 14 and 25 fps)"; "Cine loops at slow frame rates were ruled out as inefficient."; "medium frame rates
  are comparable to fast ones in terms of reading time"; free scroll's "median time, 25 s" (horizontal) against 30 s
  (vertical); "the median time for the abnormal cases was 24 s", "for normal cases (median time, 44 s)". Four
  observers, 55 cases a trial.
* **S-W** Williams et al., *Characteristics of expert search behavior in volumetric medical image interpretation*, J
  Med Imaging 2021;8(4):041208, `https://pmc.ncbi.nlm.nih.gov/articles/PMC8279070/`: "On average, scrolling speed was 6
  (SD=2) slices per second."; "On average, radiologists made 2 (SD=2) depth passes." (a pass: "the number of times the
  radiologist scrolled through at least 80% of the depth of the full stack"); "On average, there were 148 slices in
  each CT stack."; "On average, radiologists spent 137.9 (SD=61.7) s evaluating each case." 50 radiologists, chest CT.
* **S-A** Atkins, Fernquist, Kirkpatrick and Forster, *Evaluating Interaction Techniques for Stack Mode Viewing*, J
  Digit Imaging 2009;22(4):369–382, `https://www2.cs.sfu.ca/~stella/papers/2009/jdi.pdf`
  (`441f1a2e26b63c3956e859cee126cb8269c8298c85762443362936b742e4f485`): "Interaction technique significantly affected
  forward navigation rate (scroll wheel 5.4 slices/s, click and drag 9.4, and jog wheel 6.9)."; "Most participants
  scanned the data in two passes, first locating anomalies, then scanning for omissions."; "The fastest navigator used
  a unique strategy of moving quickly just beyond an anomaly, then backing up." Nine radiologists, MR.
* **S-C** Connor et al., *A comparison of reading times in full-field digital mammography and digital breast
  tomosynthesis*, Breast Cancer Research 2012, `https://pmc.ncbi.nlm.nih.gov/articles/PMC3542700/`: DBT median 66 s
  (31.9–180.6), FFDM 17 s, two-view cases, four readers; longer "since the reader has to scroll through the images
  slices to visualise the entire breast."
* **S1** IHE RAD TF-2 Rev 23.0 §4.16.4.2.2.1.3.9: "The Image Display shall not skip slices during manual or automatic
  scrolling"; "a maximum scrolling rate of at least 25 frames per second for an entire 5 MP display is desirable".
* **S4** Diaz et al. 2015 (lung CT, abstract): "The scrolling speed … at the moment the signal was detected was
  measured at 25-30 fps."

**Not found** (one search each, 2026-12-03): a measured scroll rate in slices/s for DBT; any study of how breast
ultrasound clips are reviewed (played, stepped or scrubbed) or how long; a count of far jumps in any modality.

## 3 · Where today's window runs dry

**Today** (the release's default, `?window=v0` off): the view holds W decoded frames, whole groups, nearest first;
past W the frame farthest from the current one leaves memory and the cache keeps its coded bytes. While a reader
scrolls, about A = W ÷ 2 frames are held ahead (T: the farthest goes first, so the window centres); each step asks the
frame (its group) entering at the front. **The model** (T, `paces.py`): the pipeline delivers μ = 1 ÷ max(8b ÷ G, d)
frames a second (`link-profiles.md` §2, the rule); a reader at v > μ empties A frames in A ÷ (v − μ) seconds and is
then held at μ; a first pass from the open, with the opening window held, waits about (n − 2A) ÷ μ − n ÷ v in all. A
frame asked A steps ahead also needs its lead RTT + 8b ÷ G + d under A ÷ v, which never binds before μ here (D).

Inputs: b and n from the bundles (M, `FIXTURES.md`; `dbts_b1` view 0.464 MB, exact 2.148 MB, 50 frames; `dbts_c1` view
0.090 MB, 69); W from `memoryWindow` (D: 16, 15, 54); d the phone's view decode, 133–135 ms over three decoders, ~45
ms (M, one phone, `link-profiles.md` §2); the exact frame's 31 ms and `dbts_c1`'s 13 ms are **assumed** (A: the
unmeasured 26–36 ms, and 45 ms scaled by pixels). Links: the relay's CLEAN, LTE and LOSS (`lab/delivery/plan.mjs`:
90, 50 and 20 Mbit/s; RTT 2, 38, 40 ms) and their low ends, 22 and 6 Mbit/s (§12.3's points).

| series | link | μ, frames/s | dries above (slices/s) | first-pass wait at 3.3 / 6 / 9.4 / 14 / 25 slices/s |
| --- | --- | --- | --- | --- |
| `dbts_b1-q8-g8` view | CLEAN 90 | 22 (decode) | 22 | 0 / 0 / 0 / 0 / 0 s |
| | LTE 50 | 13.5 | 13.5 | 0 / 0 / 0 / 0 / 0.5 s |
| | LTE 22 | 5.9 | 5.9 | 0 / 0 / 0.4 / 2.2 / 3.7 s |
| | LOSS 20 | 5.4 | 5.4 | 0 / 0 / 1.0 / 2.7 / 4.3 s |
| | LTE or LOSS 6 | 1.6 | 1.6 | 5.9 / 12.7 / 15.7 / 17.5 / 19.0 s |
| `dbts_b1` exact | CLEAN 90 | 5.2 | 5.2 | 0 / 0 / 1.6 / 3.3 / 4.9 s |
| | LTE 50 | 2.9 | 2.9 | 0 / 4.0 / 7.1 / 8.8 / 10.4 s |
| | LTE 22 | 1.3 | 1.3 | 13 / 20 / 23 / 25 / 26 s |
| `dbts_c1-q8-g8-cut` view | every link above 6 Mbit/s | ≥ 8.3 | ≥ 8.3 | 0 everywhere: W = 54 of 69 frames, the window is nearly the series |

All derived (D). A burst before the first wait at 9.4 slices/s: 2.3 s on LTE 22 and 2.0 s on LOSS 20 for the view; 0.3–0.4
s at 25 slices/s on every link but CLEAN (D). `dbts_a1` and the ultrasound clips are held whole (W ≥ n): they wait only
during the opening fill, and a clip's cine needs G ≥ rate × 8b (D; `usb_cine` at 25 frames/s, b not read here).

**One check on rows already in hand** (D, a fit, not a prediction): at §12.14's 3.3 slices/s the model gives no wait for
the view on LTE (measured: no step over 100 ms, M), and LOSS's measured 14.5 s forward wait fits G ≈ 4.3 Mbit/s, inside
the ~3–6 Mbit/s that §12.3 derived for 1 % loss. So the model is consistent with the two scroll rows there are; it is
not tested at any reader pace.

## 4 · The cells that should judge the next version, and their weights

Every cell is on `dbts_b1-q8-g8` and its exact series (the one fixture whose window is smaller than the series) and
`dbts_c1-q8-g8-cut`, on CLEAN, LTE and LOSS, the current and the candidate interleaved with an A/A arm, by
`docs/client/evidence/measurement-noise-floor.md`'s rule (21 runs a cell under
loss, 9 on CLEAN). The measure is the reader's **total wait**, the sum over steps of the time from a step's input to its
frame shown beyond the step's own period, and the count of waits over 100 ms.

| cell | the reader (from the sources) | role, weight | why |
| --- | --- | --- | --- |
| **R1, one pass at 9.4 slices/s** from the open, frame 0 to n − 1 | DBT's derived mean (S-Z) | **goal, 3** | the DBT reader's own pace; dries on LTE 22 and LOSS (§3) |
| **R2, two passes**: R1, then back to 0 at 9.4 and forward again | "2 depth passes" (S-W), two passes (S-A), sawtooth (S-Z) | **goal, 3** | the second and third legs read the cache: they test that a turn costs decode only |
| **R3, a drilling burst**: 25 slices/s for 8 slices, a 405 ms dwell, repeated to the end | 3.8 slices a fixation, 405 ms fixations (S-Z); 25 fps (S1, S4) | **goal, 2** | the burst empties A in 0.3–0.4 s; the dwell is when the pipeline refills |
| **R4, one pass at 6 slices/s** | CT's mean (S-W); the scroll wheel's 5.4 (S-A) | goal, 1 | the slower readers |
| **R5, one pass at 25 slices/s** | IHE's desirable rate (S1); detection (S4) | goal, 1 | the bound: no link but CLEAN keeps up with the view |
| **C, cine** at 9, 14 and 25 frames/s, two loops | S-T's three rates | guard | the play gate must not stall where it did not; clips at their file rate likewise |
| **O, the open**: first picture and the opening window | — | guard | today's path; the next version must tie |
| **J, a far jump**: §12.6's J1 (49, 0.5 s after the window filled) | none measured; IHE's no-skip rule (S1) | guard | must not regress beyond its tolerance |
| **B, bytes** a reader who leaves after 30 s has made the server send | the time on a volume (§5) | guard | the cost cap T stands for |

**The rule, written before any run.** The next version replaces today's only if (1) no guard regresses beyond its
tolerance; (2) the weighted sum of the goals' total-wait ratios (candidate ÷ current, weights as above, each ratio
read only where the current waits at least 100 ms in that cell, else the cell is a guard) is below 1 by more than the
A/A arm's spread; (3) the gate passes and every claim is backed. A goal cell where neither arm waits is a guard. The
weights are this row's judgement (A): the DBT pace and the passes are what the sources describe; 6 and 25 slices/s
are the band's ends.

**Predictions for today, the current arm** (D, from §3; the next version's predictions belong to WINDOW-V1-DESIGN):
R1 on the view waits 0 on CLEAN and LTE 50, ~0.4 s on LTE 22, ~1.0 s on LOSS 20 and ~16 s at 6 Mbit/s; on the exact
series ~1.6 s on CLEAN and ~7 s on LTE 50. R2's second and third legs wait ~0 on every link (the cache, decode-bound at
~22 frames/s on the phone, above 9.4). R3 waits at every burst once A is spent on LTE 22 and LOSS (each burst 8 frames
at 25/s, refilled at 5–6 frames a second through the 405 ms dwell: ~0.6–0.8 s a burst, D). `dbts_c1`: 0 everywhere.

## 5 · What replaces T = 10 s

T was the keep part's cost cap: the most bytes a reader who leaves early has made the link carry (`ask-model.md`
§12.3). Its job is a reader's **time on a series**, which the sources now give for DBT: 24–44 s a volume (S-T, medians,
abnormal and normal), 66 s a two-view case (S-C, median, so ~33 s a view, D), 2 minutes a case allowed and 95.5 % done
within it (S-Z). **T = 30 s** (D). For a DBT volume this means: at 30 s × G the keep part holds `dbts_b1`'s 23.2 MB view
on any link above ~6 Mbit/s and its 107 MB exact series above ~29 Mbit/s (D), against §12.3's 18.6 and 86 Mbit/s at
10 s. Two passes on average (S-W, S-A) mean every slice of a DBT volume is shown at least once on a read-through, so
the bytes T caps are wasted only by a reader who leaves a volume before one pass, which no source measures (unknown).
For ultrasound clips no time on a series was found; a clip is held whole by its window (W ≥ n), so T does not apply.

## 6 · What this changes in the design, and what would refute it

* **Changes** (for WINDOW-V1-DESIGN, held): the judging cells move from one pace (3.3 slices/s) to R1–R5 at 6–25 slices/s,
  with the passes and the drilling burst; first-pass waits are the goal, turns a guard; T becomes 30 s; the far jump is
  a guard, so a design that trades a slower far jump for a faster first pass is allowed within the jump's tolerance.
  §12.6's rule 1 (no cell may regress) is kept for the guards.
* **Refuted by**: a DBT reading study measuring a mean scroll rate under 5 slices/s, or far jumps as a common
  navigation (for example from a synthesized 2D view to its slice, which DBT workstations offer; no source read here);
  the current arm run at R1 on LTE 22 and waiting under 0.1 s (the model's A = W ÷ 2 or its μ wrong); R2's later legs
  waiting on the link (the cache not serving a turn); a phone decoding the view slower than ~106 ms a frame effective
  (then CLEAN itself dries at 9.4).

## 7 · Where it holds

Sources: one DBT eye-tracking study (eleven readers, eight cases, 2-minute cap) gives the pace, derived from two of its
means, not measured as slices/s; the rates in slices/s are CT and MR (50 and nine readers); reading times from two DBT
studies (four readers each). No ultrasound reading study. The model: a fluid first pass, one phone's view decode, two
assumed decodes, the relay's nominal rates, no slow start after a dwell, no loss bursts. Fixtures: `dbts_b1` (107 MB
exact, the largest), `dbts_c1`; `dbts_a1` and the clips are held whole and named only. No phone, no real link; nothing run.

## 8 · In plain words, for the owner

Studies that watched radiologists read show they move through a breast tomosynthesis volume at roughly nine to ten
slices a second, in quick bursts of a few slices while their eyes rest on one spot, and that they go through the
stack at least twice, back and forth. Our window's test scrolled at three slices a second, slower than any reader in
those studies, which is why it looked fine. At a reader's real speed, on a mobile link of about 20 Mbit/s, the viewer
keeps up for a couple of seconds and then makes the reader wait, about half a second to a second on one pass of the
compressed view, and much longer for the exact images. The good news is that this only happens on the first pass:
everything already received stays in the device's cache, so going back and the second pass only cost decoding, which
the phone does fast enough. So the next version of the window should be judged on first passes at nine to ten slices a
second (plus a slower and a faster reader and the burst pattern), with far jumps only checked not to get worse. And the
"read ahead for 10 seconds" limit should become about 30 seconds, how long a reader typically spends on one volume.
