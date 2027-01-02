state: done
started: 2027-01-02 11:56 UTC
heartbeat: 2027-01-02 12:07 UTC
by: PRomcMVv
outputs: claude/work-ledger docs/queue/LIST-SMALL-FRAMES/ at 77f529c162, no PR

## Plan
Decided: theory and the rows on file; a run only if a prediction cannot be checked on them. Output `docs/queue/LIST-SMALL-FRAMES/page.md` here.
1. Gather every SMALL row on file (600 x 50 000 B): the build's rows LIST-LOSSES-TRACED read, ORDERED-LIST-TRIAL's `against-today.jsonl`, the lists-only trial if it ran SMALL. Table them by arm and link.
2. Rerun the model (LIST-LOSSES-TRACED's, as LIST-TWO-GAINS extended it) on SMALL; table model against rows, the gap per arm and link.
3. Each omission the brief names, simplest first, as a term with its size from code or rows: per-frame costs (server read and write, page's landing), acknowledgements and flow-control credit (stream count, MAX_STREAMS), pacing, the relay's per-packet time, the page's own time. Keep a term only if it closes a gap on the rows; say what stays unexplained.
4. The corrected model's SMALL figures; each correction shown against the rows it is fitted on and one it is not.
5. Theory: L, W and the 64 KiB pieces for many small frames; the frame size from which each stops being right.
6. A new figure reaches old choices: grep docs/app, docs/native, docs/client and the spec; a defect found gets its fix row and review.
Checked by: the model rerun byte for byte before any change; every figure recomputed from the rows with the command in the page.

## Resume

2027-01-02 12:07 UTC: 13:20 UTC: page.md, fit, scan pushed; BBR-OVER-A-SHORT-QUEUE appended. Next: line doc, done.
2027-01-02 12:04 UTC: 12:52 UTC: rows.py/rows.txt, small.mjs, model.patch, small-q0/q1.jsonl pushed. Next: theory for L, W, pieces by frame size; page.md; grep earlier figures.
2027-01-02 12:01 UTC: 12:40 UTC: rows of both trials read (rows.py, scratch); model rerun at list-under-way-limit c07d784972: every-frame times match the rows, the jump does not (r150 queue overflow, r40 T's slow mode). Next: drop-tail queue in the model, T's slow mode cause, page.
2027-01-02 11:56 UTC: claimed. Next: the brief.

## Result

Done. `docs/queue/LIST-SMALL-FRAMES/page.md` on the ledger, theory and the rows on file, no run. The rows are SMALL from ORDERED-LIST-TRIAL (`44aaa7deb7`) and ORDERED-LIST-ONLY-TRIAL (`382e57a91e`), with `rows.py`, `fit.py`, `scan.mjs`, `small.mjs` and `model.patch` beside the page.
Measured: on every link the jump is the frames under way ahead of it at the link's rate, +4 to 13 ms for the list, +7 to 11 ms for today but r40's 36, where there were no drops at the jump. The list's big small-frame win is "every frame viewable": r150 12.5 against 24.9 s, c55 2.6 against 5.9. It comes from today's four owed asks, which idle the link wherever F < R × RTT ÷ 3. The model already gave it within 15 %, and earlier pages had tabled only the jump.
What the model left out: the controller's window at the jump, and the relay's finite queue. With both, it gives the list's jump within 20 ms at r40, c725, c55 and f20. At r150 every visit of both trials (585 of 585) overflowed the 170-packet queue, with an episode at the jump in 60 of 60 SMALL visits (the timed drops, not the end-of-visit window), and the jump pays a loss round (model 284 → 852 ms). That is the controller's doing, not the design's.
Not found: today's frames ahead exceed its own window on r40, c725, c55 and f20, not r40 alone (r40 55 frames ahead, 1.1 s; the candidates are stream credit or a held write); not `far-jump-two-modes.md`'s drop-bound slow mode, since 5 of r40's 17 slow visits had no drop at the jump. It is today's path, removed by lists only.
Theory: L, W and the 64 KiB pieces are right from 50 KB up and need no change for small frames. Below that, two limits may bind first: the loop's time per frame (not measured, a floor at R × t_f) and the browser's stream credit (100 in quiche, sourced; Chromium's WebTransport not read), at 100 F.
Actions: BBR-OVER-A-SHORT-QUEUE and its review are appended. No line doc was touched, because the row has no output branch. Fixtures: simulated links through the relay, headless Chromium, one container, trivially decoded frames, no phone, f230 and f140 not claimed.
Corrected in place 2027-01-02 (LIST-SMALL-FRAMES-FIX, from LIST-SMALL-FRAMES-REVIEW's m1–m6): the rest, the 15 %, the ÷ 3, the timed drops, the four links; `frame-store-owner.md`'s "Not timed" timed on `claude/small-frames-fix`, draft PR 1118.
For the owner: the design needs nothing for small images. The slower test link's buffer overflowed in every visit, in every version, and that is queued as a congestion-control question. The proposed §8.2 line for the spec is in the page's §4.
