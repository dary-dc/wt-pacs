state: done
started: 2026-12-04 13:26 UTC
heartbeat: 2026-12-04 13:49 UTC
by: YiSPkFER
outputs: claude/exact-levers 2e5918039 (087bc06ae summary.mjs test and link label; 2e5918039 README and docs/lines/client.md); ledger 215e8bc68 (docs/queue/EXACT-LEVERS.md and EXACT-LEVERS-FIX.md corrected in place). No PR; for the next release, not merged.
## Resume

Done. Nothing left for this row. EXACT-LEVERS-FIX-2-REVIEW is due. Gate --quick green at 2e5918039 (452 s; skipped by name: nginx,
numpy and the ingest build, Firefox, the decoders' rebuild). The claim was pushed at 13:26, about 18 minutes after the review's
last push (13:08), short of the 20-minute wait; the review was done and its inputs did not move after.

## Result

EXACT-LEVERS-FIX-REVIEW's B1, m1-m3, n1-n2 on `claude/exact-levers`, text and one test, no rerun. Scope as EXACT-LEVERS: one 4-core
cloud container, headless Chromium, `dbts_b1` and its view Q 8 G 1, loopback and 18 Mbit/s 46 ms behind a 20 ms and an 800 ms queue
through a userspace relay, 640 presses committed; no phone, no loss cell, no ultrasound clip.

* **B1**: under reading A (a view delay the exact frame buys is a cost) no lever is shown ready on either link. The 38 400 B start on
  the short queue is a gain (press 1 during -708 ms [-916,-265], *measured*) whose view cost, at least +145 [-185,+305], is not
  excluded, judged as the warm decode's +98 [-14,+172] is. README §Verdict, EXACT-RACE-RUN's set (none under reading A; the 38 400 B
  start with the pause under reading B), both plain words, the owner question, the status files' verdicts: struck and corrected in place.
  Reading B unchanged: the pause and the 38 400 B start ready.
* **m1**: 8 of 50 cut loads, not 9 (README, both status files). **m2**: `boundCut`'s test over two rounds of one arm with different next
  jumps; the review's surviving mutant (round dropped from the load key) now fails it (5 of 5 pass unmutated, 4 of 5 mutated).
* **m3**: `docs/lines/client.md`'s "the 38 400 B start ready" and its bullet; EXACT-LEVERS.md's reading-A sentence under Amendment 12
  struck, its "No owner decision asked here" replaced by the question EXACT-LEVERS-FIX asks.
* **n1**: 96-110 and 121-140 ms. **n2**: `summary.mjs` names a link by rate, round trip and queue; all three committed summaries
  regenerate byte for byte (`node lab/exact-levers/summary.mjs rows/<cell>.jsonl | diff - rows/<cell>.summary.md`, empty).

**In plain words, for the owner.** The write-up of the lossless-button test now applies one rule to every change whose cost is unsure.
If the view waiting for the lossless frame counts as a cost, no change is shown ready yet: starting the lossless line wider saves 0.7 s
on the press on a short-queue link, but there the view's other slices end at least 0.15 s later by an amount the test could not pin down
(between 0.2 s sooner and 0.3 s later), the same uncertainty that keeps the decoder warm-up from being called free. If instead the wait
is simply the order you set (the lossless frame first), the pause and the wider start are both ready to be on, as before. Smaller slips
fixed: eight loads were cut short, not nine; the counting code's test now catches the one breakage it missed; the summaries print the
link the way the write-up names it. No number was remeasured.

**Owner decision** (unchanged, asked by EXACT-LEVERS-FIX): is a view delay bought by the lossless frame a cost, or Amendment 12's order?
Recommended: the order; then the pause and the 38 400 B start are ready to be on, the start's flag still yours (IWDEEP).
