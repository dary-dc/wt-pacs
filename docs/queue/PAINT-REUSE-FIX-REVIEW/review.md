# PAINT-REUSE-FIX-REVIEW: claude/paint-reuse a32dd6c38 (PR 645), blind

Reviewer: a session that wrote none of the work, 2026-12-22 17:45–18:30 UTC, one 4-core cloud container,
headless Chromium on SwiftShader (no GPU, no phone, no Firefox, no WebKit).

## The diff against the brief

Code changed only in `client/paint/` (`paint-worker.js`, `check.html`, `check.mjs`, `README.md`); the rest is the
evidence page, one Decided line in `docs/client/design.md`, the client line doc and `lab/paint-reuse/` (the timing
script and raw rows). Nothing outside the paint module changed in product code.

Read against `voi.js`: `windowTable` and `tableShape` read `display.photometric`, `invert`, `rescale`, `voi` and the
frame's `bits`, `signed`, `components`, `cutShift`, and no sample. The new key holds all eight, so it is complete (it
is a superset: `bits` matters only as ≤ 8 or > 8). A new frame always re-runs pass 1 (`fresh`), rebuilding the table
only on a key change. The frame texture is kept only when width, height and internal format all hold, and is bound
before its `texSubImage2D`; the picture is kept when the size holds. A throw in `windowTable` happens before the old
table is deleted and before `cached.table` moves, as before.

## Claims rerun (at a32dd6c38, and on its merge with `claude/release-v0` 524e57ed0, clean, not pushed)

* `voi.test.mjs` 15/15; `settle-check.mjs` exit 0; `check.mjs --zoom1`: every 1:1 cell exact, the limit held,
  "a frame of other bits, sign or samples paints through its own window table". Same on the merged tree.
* `scripts/gate.sh --quick` stops at its prerequisite (`client/transport/wasm/pkg` absent: wasm-pack not in this
  container), as the fix row reported; log `gate.log` here. CI's gate does not run on `claude/paint-reuse` (its
  triggers are `main`, `claude/release-*` and three others), so no gate has run on this branch anywhere.

## Mutants redone (`check.mjs mutants`)

* The key without bits: caught (12-bit after 8-bit: 0, its table gives 230).
* The key without sign: caught (12-bit signed after unsigned: 255 for 102).
* The kept frame texture not bound: caught (another 12-bit frame: 230 for 153).
* The other mutants' lines read as the README's table states.
* Mine, the size test by width only (height ignored): **not caught** by `check.mjs --zoom1` (exit 0, 0 FAIL): no
  probe paints two frames of one width and another height in a row. The code is right on reading; the gap is a test
  one, for a path the reader pays nothing for today.
* Mine, the frame texture kept whenever any frame was painted before (size ignored): caught, 48 cells FAIL (`rgb8
  identity 1:1` max |Δ| 255).

## Counts and times recomputed from the rows

* `rows-count.jsonl`, three sessions, view worker's `gl`: `createTexture` 3, `texStorage2D 1142x1785` 2,
  `texStorage2D 256x256` 1 (the table), `texSubImage2D 1142x1785` 42, `texSubImage2D 256x256` 1, 42 draws of each pass,
  the same in all three. Equal to the page. (Recomputed from the rows, not rerun: `count.mjs` needs the built ingest's
  fixture, not built here.)
* `rows-quiet.jsonl`, 15 rounds × 2 arms × 2 shapes, each round the median of 10: 1142×1785 12-bit before 1.30
  [1.18–1.39], after 0.89 [0.82–0.95], paired difference median −0.42, largest −0.30; 2560×3328 10-bit before 24.26
  [22.30–25.69], after 7.47 [7.24–8.28], paired median −16.79, largest −15.06. Equal to the page to the digit. The
  order interleaves arms and shapes within each round. Protocol `bbc0a6b5e` precedes the first rows' commit
  `a202c2294`.

## The simpler form

Looked for: nothing simpler does the same. A nit only: `cached.table` is tested both in `paint` and in `windowPass`
and set in `paint`; setting it inside `windowPass`'s branch would leave one place. Another: the evidence page cites
the ledger's row page by its row name (`WASTE-DECODE/page.md`), which CLAUDE.md §Names keeps out of `docs/`; several
pages on the base already do the same.

## Verdict

ready to merge: claude/paint-reuse, a32dd6c38 (into `claude/release-v0`; merges cleanly at 524e57ed0). No blocker, so
no fix rows. Scope: SwiftShader in one container; the gate's full run not made anywhere (no wasm-pack here, no CI on
this branch).
