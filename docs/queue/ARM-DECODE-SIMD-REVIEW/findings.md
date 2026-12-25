# ARM-DECODE-SIMD-REVIEW: findings

Blind (the reviewer wrote none of the work), 2026-12-25. Work read: `claude/arm-decode-simd` at `9e9f221c0` (PR 879).
Review branch: `claude/arm-decode-simd-review` at `1ddef8872`, draft PR 884 into `claude/arm-decode-simd`.

## What was checked, and holds

* **Page before rows.** The protocol (`936db2cb7`, 13:55:33) precedes the workflow (`a0162c351`, 13:55:43) and the first
  run (`51795715302`, created 13:55:47); there is no earlier run of `arm-decode.yml`. Between `936db2cb7` and `9e9f221c0`
  the protocol, predictions and decision table are unchanged; only Results, Verdict and the raw-rows line were added.
* **Rows recomputed** by a script of the review's (not `summary.py`), for both committed runs: every median and range in
  the page's two tables and its rerun paragraph matches to the hundredth. 12 rounds × 4 variants × 157 frames = 7 536.
* **Rerun once** (the brief): run `51797992700` attempt 2 at `9e9f221c0` (bench code identical to `a0162c351`), both
  runners green, 7 536 / 7 536 exact each, broken kernel 0 / 157. Measured, median [range] over 12 rounds, MR / US / DBT:
  N2 a1÷b 0.79 / 1.02 / 1.03, c÷a1 1.79 / 1.43 / 1.38 (repeats to the hundredth);
  M1 a1÷b 1.15 [1.06–1.42] / 1.23 [1.03–1.28] / 1.38 [1.18–1.56], c÷a1 1.19 [0.86–1.38] / 1.13 [0.91–1.28] / 1.00 [0.74–1.15],
  a2÷a1 1.01 / 1.09 [0.91–1.22] / 1.03. Rows: `lab/arm-decode/raw/rerun-review-9e9f221c0/` on the review branch.
* **Arm (a) is the app trials' build recipe** (`lab/compose-app/core/decoders.sh`, identical in `lab/rn-app`, `lab/flutter-app`):
  the same OpenJPH 0.31.0 pin from `ingest/tools.sh`, CMake Release static PIC, no TIFF, no executables, the call
  `ingest/coded-frames/decode.cpp` at `-O2`, the function `client/native/src/decode.rs` calls. CMake's Release is
  `-O3 -DNDEBUG`, and so is the NDK's (source: `android-legacy.toolchain.cmake` on the NDK's `main`, read 2026-12-25:
  "list(APPEND ANDROID_COMPILER_FLAGS_RELEASE -O3)"). Limits in m1.
* **Mutant**: the broken kernel's rows (0 / 157 on each runner, all three runs) are what the page says.

## Blocker

**B1. The verdict departs from the pre-registered decision on M1 without saying so.** The table (pushed before the run):
"a ÷ b over 1.2, and b at or under c | the port is part of those routes' price". On M1, tomosynthesis meets it in all
three runs (a÷b 1.37, 1.39, 1.38; b under c in each), ultrasound in two of three (1.24, 1.29; 1.23 [1.03–1.28] inside
this run's A/A spread 0.91–1.22). The page instead calls the port "an optional gain" and "slower exact decoding" overstated
for the routes as a whole, which is the table's second row, met only on N2 and on M1's MR. The table did not foresee
a ≈ c (the native build level with WebAssembly before any port); that is a fair reason to read it otherwise, but the
reading must be labelled as a departure and the pre-registered outcome stated per machine and set. Fix: in place
(`docs/adr/disk-access.md` §2 the model) in the Verdict, the plain prose, `docs/decode/README.md`'s P-ARM line and
`docs/codecs/README.md`'s row; the owner's question stays, worded from the pre-registered outcome. The app pages' cost
line, which APP-ORDER-AGAIN writes from this result, should be read from the corrected verdict.

## Majors

**M1. "About 10 % slower on tomosynthesis" is not distinguished from level.** c÷a1 on M1 tomosynthesis: 0.91 [0.87–1.06],
0.96 [0.85–1.04], 1.00 [0.74–1.15] over the three runs: every range crosses 1 and overlaps the A/A spread, which the
page's own rule calls not distinguished. The Verdict, the plain prose and `docs/decode/README.md` ("0.91–1.09") say so.

**M2. N2's losing arm was not re-checked for losing to its build** (`CLAUDE.md` §Measurement, the last rule). b on N2 is
0.79 on MR in all three runs. The page names two readings and defers the re-check. Also unnamed: b differs from a by more
than the kernels, since `OJPH_EMSCRIPTEN` also sets `byte_alignment` 64 → 16 in `src/core/openjph/ojph_arch.h` (0.31.0,
line 343), so `build.sh`'s "nothing else in the library reads them" is wrong. Simplest fix: the N2 verdict scoped to
"no gain through SIMDe's translation of the WebAssembly kernels; a NEON port not tried", the alignment named as a second
difference between a and b (theory, not measured), the comment corrected. A re-check run is not needed for this row's
decision (on N2 arm a already beats c by 1.38–1.79), only before a port is chosen.

## Minors

* m1. "As the app trials build it" holds for the recipe, not a shipped Arm binary: the Android trial builds `x86_64` only,
  so no Android trial runs OpenJPH on Arm today; the iOS trial is `ios-sim` arm64. Theory (clang 18 `-###`, Apple clang 17
  not checked): `arm64-apple-ios15.1-simulator` and macOS both default to `-target-cpu apple-m1`, so the M1 runner's a
  matches the ios-sim build's tuning; an `iphoneos` device build defaults to `apple-a7`. Say so beside "Named, not made".
* m2. a and b time `htj2k_decode` alone; the app's `decode.rs` then narrows to bytes (one pass, untimed), while c times
  copy-out and the range pass. The page names c's extra work, not the app's own.
* m3. The broken-kernel step keeps only b's exact lines, so it does not show that a and c stayed exact under `BREAK=1`
  (they share no code with the broken header; not a defect).

## Is any arm below its best

b (M2). a is the recipe as shipped. c is the product's own WebAssembly in V8, not WebKit's engine (the page says so).

Not merged (the brief). Fix rows ARM-DECODE-SIMD-FIX and its review appended.
