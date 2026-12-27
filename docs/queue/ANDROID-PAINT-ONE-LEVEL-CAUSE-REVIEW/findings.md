# ANDROID-PAINT-ONE-LEVEL-CAUSE-REVIEW: findings (2026-12-27, blind)

Reviewed: `claude/android-paint-level` at `250603db1`, draft PR 1059 into `claude/page-whole-iphone` (open, mergeable).
The reviewer wrote none of the work (the row's `by:` MnapCujh; this session BuB7Ub2h).

## What was checked

* **Page before the runs.** The brief (decision, options (a)/(b)/(c), what refutes each) was pushed in `f1030d6be`
  (2026-12-27 00:48 UTC); the first counted run 52053596982 started 03:56 at `eacb232fa`. The cause section was written
  after the rows (`724b5780c`), as a cause row's result; accepted, the brief serving as the page.
* **Rows recounted** (*measured*, by this session, from `lab/page-whole/rows/paint-52053596982/` and `paint-52056130390/`):
  every number in the section's table matches. Fill: 3 + 3 visits, 56 of 56 exact each, 4 of 4 read-backs `worst` 1
  each; in 52056130390 `differ` 2610, 33, 3015, 2121 (the page's "33 to 3015"), all 32 listed values ref − 1. Write
  pass 0 of 256, texture and canvas, every paint visit. Place: the three 64 × 64 geometries 0 wrong, both filters;
  1142 × 1785 at −30, 244 in 1082 × 2273 `LINEAR` 172 254 of 1 931 370 (= 1082 × 1785), `NEAREST` 0, both counted
  visits. Paint module, 12-bit 1142 × 1785: `worst` 6, 2 292 756 of 9 837 544 (= 1082 × 2273 × 4), up 1 148 706,
  down 1 144 050; all 40 listed pixels at source (.5, .5), deltas ±1. Exact cells: only the four `pan` cells off,
  `worst` 1 (the 20 fractional cells are judged by the suite against its baseline, not as exact). Earlier counted rows
  `counted-51905674466`: 36 of 36 read-backs `worst` 1 (the fill row's correction in place holds).
* **Local rerun** (*measured*, this container's headless Chromium, ANGLE on SwiftShader Vulkan, the probe page at
  `250603db1`): DPR 1, everything 0; DPR 2.625, the four `pan` cells `worst` 1 and everything else 0, the demo-geometry
  place `LINEAR` 0 and the paint module 0. The page's local claims hold.
* **Derived:** 1142 / 65 536 = 0.0174 texel; a level shifts when 0.0174 × Δ ≥ 0.5, Δ ≥ 29: the page's "30 or more".
* **Code.** Nothing outside the brief: a probe page (`lab/paint-level`), a `paint` visit in the plain shell (`Lab.kt`,
  `run.sh`), `check-view.js`'s read-backs listing their first differing pixels (no change to `worst`), workflow
  `android-paint-level` (push to its branch only, `contents: read`, no secret, actions pinned by commit), rows, the
  page, the line doc. No product code; no fix ships, so no mutant to redo. Comment budget ok and every line doc within
  12 288 bytes on a scratch merge into `claude/page-whole-iphone` (`84d5459b2`, local); `client/paint/check.mjs` green.
  `scripts/gate.sh --quick` stops at its prerequisites (WASM client unbuilt here), as the row said: `gate.log`. CI's
  gate did not run (no PR into a `claude/release-*` branch); the workflow's two runs read green.

## Blockers

None.

## Minors (for the row that gathers minors; no fix row for them alone)

* **m1.** The miss (52056130390, the second `paint` visit) has its cause in its own row: the relay log reads "the relay
  did not start: --cert-sha256 is not 64 hex digits". The page says only "timed out before its page loaded"; quote the
  line. Harness only, the same APK and `dev-transport.json` served the other five visits: nothing a reader pays, no fix
  row; ANDROID-PAINT-PLACE-FIX's 12 visits show whether it recurs.
* **m2.** "the texture coordinate it filters at is not exactly the centre": the demo geometry ran only through the quad
  (the `uv` varying interpolated over a 1142 × 1785 quad); the `gl_FragCoord` path ran only at 64 × 64. So the varying's
  interpolation and the sampler's coordinate are not separated. The fix (texelFetch weighted from `gl_FragCoord`)
  removes both; the page's *theory* line should say which two it does not separate.
* **m3.** "every listed one is the reference less 1": the listed are the first 8 per read-back in scan order, not a
  sample; the paint module's noise frame shows both signs in equal numbers. Say "the first 8 listed".

## Verdict

Ready to merge: `claude/android-paint-level`, `250603db1`.

In plain words: the author's numbers are all in the rows and add up; the cause is shown on this emulator and only there.
Nothing here says what a phone does.
