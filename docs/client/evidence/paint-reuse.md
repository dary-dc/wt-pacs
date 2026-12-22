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

## Results

*Pending: the counted run follows this commit.*
