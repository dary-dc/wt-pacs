# Does a switch need a new window table and new textures?

A *switch* is a paint of a frame other than the last one painted, of the same size, format and window: the
reading session's common paint. Pre-registered 2026-12-22 by the worker that built the change, before the counted
run; the change is `client/paint/paint-worker.js` on `claude/paint-reuse` at `b18943ed5`.

## Question and decision

Counted on the product's viewer (`claude/work-ledger:docs/queue/WASTE-DECODE/page.md` §Results, 2026-12-22): every switch
deleted and made again the frame's and the picture's textures at the same size, and built and uploaded the 65 536-entry
window table again though nothing it depends on had changed: 34–42 table builds and 102–126 texture allocations a
session where 1 and 3 are the floor. The table is a function of the window, the photometric, the rescale and the
frame's bits, sign, components and depth cut (`voi.js` `windowTable`, `tableShape`), never of its samples.

The change keeps the textures while the frame's size and format hold, uploading a new frame into them, and builds
and uploads the table only when its key changes, the key now holding the frame's bits, sign and components too.

| outcome | leads to |
| --- | --- |
| counts at the floor (1 table, 3 textures a session) and the time a switch lower in every round | the draft PR as built |
| counts at the floor, the paired difference's range spanning 0 | the draft PR on its counts; no time claimed |
| the time a switch higher in every round | not proposed for merge; this page says why |
| a frame of other bits, sign or samples painted through another's table | a bug: the change is not proposed |

**Theory (not measured).** A switch saves one `windowTable` of 65 536 entries (0.75 ms in node on this host,
exploratory, `WASTE-DECODE/page.md`), one 64 KiB upload and three allocations, out of a paint that uploads and
windows S bytes. Predicted: the counts fall to the floor; the time a switch falls by about the table's build, a
small part of a paint on a software renderer. Refuted by: any count above the floor, or `after` slower in every round.

## Protocol

**Correctness.** `node client/paint/check.mjs` (every 1:1 cell against the CPU reference, then `tables()` in
`check.html`: five 4 × 4 frames of other bits, sign or samples painted in a row, each against its own table's
entry); `check.mjs mutants` (the key without bits, without sign, the kept frame texture not bound: each must fail
`tables()`); `voi.test.mjs`.

**Counts.** `lab/waste-decode/count.mjs` (on `claude/waste-decode` at `c1991bcc0`) on `dbts_a1` with this branch's
client, three sessions: `texStorage2D` and `createTexture` calls, and window tables uploaded (`texSubImage2D` of
65 536 bytes), a session.

**Time.** `lab/paint-reuse/time.mjs`: two arms in one headless Chromium (SwiftShader), `before` the paint worker at
`55da266aa` (served in place of the file), `after` this branch's; a canvas of 1024 × 768 at DPR 1, the painter's own
worker settling by a 1-pixel read; two synthetic unsigned frames a shape, painted alternately with one window. Shapes:
1142 × 1785 12-bit (`dbts_a1`'s) and 2560 × 3328 10-bit (`dbts_b1`'s). 15 rounds, the four cells (arm × shape) in
`lab/order.mjs`'s Williams order; a cell paints once untimed (the shape change), then 10 switches, timed by the
worker (`paint`'s `ms`); a round's value is the median of its 10. Reported: each arm's median and range over the
rounds, and `after − before` paired by round. Quoted only between the arms: no time from this container is a phone's
or a GPU's.

## Results (2026-12-22)

Protocol pushed at `bbc0a6b5e`, before every counted run.

**Correctness (measured).** `check.mjs`: every 1:1 cell equal to the reference at DPR 1 and 2, the limit held, and
`tables()`'s five paints each its own table's entry. `check.mjs mutants`: the key without bits caught (a 12-bit frame
after an 8-bit one painted 0 where its table gives 230), without sign caught (255 for 102), the kept texture not bound
caught (the samples before shown: 230 for 153). `voi.test.mjs` 15/15. The other mutants' lines are unchanged from
`55da266aa` (run there too).

**Counts (measured)**, three sessions of `count.mjs` on `dbts_a1`, rows `lab/paint-reuse/rows-count.jsonl`, the same in
each: 42 switches, 42 frame uploads, 42 window passes, **1 table built and uploaded, 3 `createTexture`, 2 frame-size
`texStorage2D`** (the frame's and the picture's; the third is the table's). The waste count before the change, the same
session on the same fixture: 34–42 tables and 102–126 allocations (`WASTE-DECODE/page.md` §Results). At the floor.

**Time (measured, between the arms only)**, ms a switch, median [range] over 15 rounds of each round's median of 10:

| shape | before | after | after − before, paired by round |
| --- | --: | --: | --: |
| 1142 × 1785 12-bit | 1.30 [1.18–1.39] | 0.89 [0.82–0.95] | −0.42 [−0.50 – −0.30] |
| 2560 × 3328 10-bit | 24.26 [22.30–25.69] | 7.47 [7.24–8.28] | −16.79 [−17.83 – −15.06] |

Rows `lab/paint-reuse/rows-quiet.jsonl`. `after` is faster in every round of both shapes. **A miss of the protocol:**
the first counted run (`rows.jsonl`, same script and seedless Williams order) ran while the ingest's coders were
building on the same four cores; its 1142 × 1785 difference spanned 0 (−0.42 [−2.40 – 0.70]), its 2560 × 3328 did not
(−19.24 [−28.93 – −15.52]). The quiet run above is the one quoted; both are kept.

**Verdict.** The first row of the outcome table: counts at the floor, a switch faster in every round, so the draft PR as
built. *Scope*: SwiftShader in one 4-core container, synthetic frames of two shapes, one window, DPR 1; most of the
larger shape's saving is SwiftShader's cost of allocating a 17 MB frame texture and a 34 MB picture, which a GPU driver
may not pay alike. Not
run: a GPU, a phone, Firefox, WebKit, a window drag (the table is still made again at each new window, as before).

**Fixtures and limits.** Counts: `dbts_a1` (56 × 1142 × 1785, 12-bit, its exact HTJ2K series by
`from_dicom.py --codec htj2k`, every bundle digest the pinned frame's), `count.mjs`'s one session shape (open, 20
forward, the jump to the end, the fill, 20 back, 5 s idle), headless Chromium (Playwright's 1243 build), SwiftShader,
loopback, 1024 × 768 at DPR 1. Time: synthetic gradients of `dbts_a1`'s and `dbts_b1`'s shapes, not their samples (a
paint's cost does not read the values), the same browser and renderer. Neither run had a GPU.

**In plain words.** Each time the reader moved to another slice, the painter threw away its three GPU textures and
rebuilt its 65 536-entry brightness table, although none of them had changed; now it keeps them and only pours the
new slice's pixels in. A 56-slice session builds the table once instead of about 40 times and makes 3 textures
instead of about 120, and each slice change paints faster in every round on this software renderer (0.4 ms of 1.3
on a 2-megapixel slice, 17 ms of 24 on an 8.5-megapixel one). What a real GPU or phone saves was not measured.
