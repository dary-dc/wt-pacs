state: started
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
