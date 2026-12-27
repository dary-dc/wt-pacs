# ANDROID-PAINT-PLACE-FIX-REVIEW: findings

Reviews PR 1062, `claude/android-paint-place` at `5bc451d8a0` (8 commits on `claude/android-paint-level` `250603db18`),
blind: this session wrote none of it (the fix's status file names another session). Against the FIX brief, its plan and
the file's §Reviews. 2026-12-27.

## Claims rerun

* **The fill's read-backs, recounted from the rows** (*measured*, run 52063176083 at `47e0e42038`). The committed
  `lab/page-whole/rows/place-52063176083/{app,parent}.jsonl` are byte-identical to the run's artifact
  (`android-paint-level`, id 17957664307), `device.txt` too. Recount: the fix's 12 `fill` visits give 48 read-backs, all
  `worst` 0, `differ` 0, one digest per frame index across visits; the parent's 6 give 24, all `worst` 1 (`differ` 33 to
  3015). The 21 visits ran in the order `random.Random(20261228)` gives, read from the job's log. The probe's `FETCH`
  rows 0 wrong at all four geometries in 3 of 3 `paint` visits; `LINEAR` still 172 254 of 1 931 370 at the fill's
  geometry; the paint module's demo frame `worst` 0 of 9 837 544. The four `pan` cells at `worst` 1 are the 7.875 device
  pixel pan at DPR 2.625, as the page says. The pre-registration `e740e9303e` precedes the run's commit.
* **The check and the mutants, redone** (*measured*, this container's headless Chromium, SwiftShader over Vulkan):
  `check.mjs check` green: 138 exact lines (69 cells × DPR 1 and 2) all 0; 50 fractional lines, 11 at 0, 39 at 1,
  0.00–0.90 % of samples. `check.mjs mutants`: the weights' half-texel offset dropped, caught by 69 exact cells; the
  weights dropped, no exact cell (expected: 1:1 weighs one texel), 25 fractional cells move; every other row as the
  README's table says, "the viewport's bound dropped" not caught as before. `paint-worker.test.mjs` 3, `voi.test.mjs`
  15/15, comment budget ok.
* **The bench, interleaved** (*measured*, this container, not the fix's: `bench.sh` with seed 20261229, 4 + 4 runs of
  `check.mjs bench --rounds 10`, the parent from a work tree at `250603db18`; `bench-20261229.txt` here). Worker
  median ms, range of the four runs' medians, fix against parent: 512² new frame 6.23–6.58 / 5.65–5.89; 512² window
  change 5.63–6.04 / 4.82–5.61; 4096 × 3072 new frame 116.7–124.3 / 114.9–121.5; window change 104.7–109.8 /
  105.1–108.7. The fix's table recomputes from its `bench.txt` to the digit. Same reading: about +0.5 ms at 512²,
  overlapping at 4096 × 3072, on a software renderer; no GPU's time.

## Code

The shader is `reference.js`'s bilinear term for term (−0.5, floor, clamp, top/bottom, then y); the CPU's inverse
`source()` is `toSource()`'s formula with `gl_FragCoord`'s y from the bottom, the four turns and both flips matching
(each cell exact at DPR 1 and 2). The filter and the `coord` varying are gone, the texture `NEAREST`. Nothing outside the
brief changed (`client/paint`, the probe's arm, the workflow's trigger and visits, docs, rows). The simpler form looked
for: option (2) is a flag and leaves fractional views to the GPU's filter (5 levels off on this emulator); a shared
inverse with `reference.js` would join the two computations the check compares. None simpler found.

## Findings

No blocker.

* **m1 (minor, wording, older than this fix).** `client/paint/README.md` says "54 cells × 2 DPRs" for the exact
  cells, while the check prints 69 per DPR and the fix's own mutant row says 69. For the gathering row.
* **m2 (minor, for the owner).** The brief allows option (2) "unless (1) is shown slower in the suite's bench by more
  than its noise"; it is, at 512² on SwiftShader (both runs here and the fix's). The page says so and keeps (1) for the
  fractional views; a GPU's time would decide whether it matters, and none was measured.
* **n1.** The gate did not run: not here (`client/transport/wasm/pkg` missing, no wasm toolchain in this container,
  `gate.log` here), not in CI (no gate run on the branch; the PR targets `claude/android-paint-level`). It runs on the
  line's PR into `claude/release-v0`.

ready to merge: claude/android-paint-place, 5bc451d8a0
