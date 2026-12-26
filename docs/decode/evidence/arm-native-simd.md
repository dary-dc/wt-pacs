# Does exact decoding in an app with no web page need SIMD kernels on Arm?

Protocol written 2026-12-25 by the session that builds the candidate (queue row of the app routes), pushed before the
first counted run. It runs P-ARM of [`../README.md`](../README.md) §Not yet tried on Arm hosts, as the brief asks,
instead of P-ARM's x86 first step; P-ARM's predictions are kept as written.

## The decision

Every app route with no web page decodes HTJ2K with native OpenJPH, whose Arm dispatch is empty, while a browser on
the same phone runs OpenJPH's WebAssembly SIMD kernels. The pages of the app routes carry "slower exact decoding" as a
cost of those routes.

| outcome, on every set | leads to |
| --- | --- |
| a ÷ b over 1.2, and b at or under c | the port is part of those routes' price; "slower exact decoding" goes from their pages |
| a ÷ b within 1.2 | no port; the cost was overstated |
| b still over c | the cost stands, with its number |

Read per machine; a ratio whose rounds' range overlaps the A/A pair's spread around 1 is called not distinguished. Sets
that disagree are reported per set and the verdict says so.

## Upstream first (read 2026-12-25)

* **OpenJPH 0.33.0** (`345a8bcd`) and **`main` at `27f647d8`** (2026-11-29): the `OJPH_ARCH_ARM` branch of the dispatch
  is still empty in all three places, `src/core/codestream/ojph_codeblock_fun.cpp` (`#elif defined(OJPH_ARCH_ARM)` then
  a blank line, then `#elif defined(OJPH_ARCH_PPC64LE)`), `src/core/transform/ojph_colour.cpp` and
  `ojph_transform.cpp`. What was added since 0.31.0 is POWER's VSX kernels. Nothing to take.
* **OpenHTJ2K** `main` at `7a370ab8` (2026-12-24) keeps NEON kernels for the block decoder, the inverse wavelet and the
  colour transform (`source/core/coding/ht_block_decoding_neon.cpp`, `source/core/transform/idwt_neon.cpp`,
  `color_neon.cpp`), maintained to the day before. It is another decoder, not a build of ours: taking it is a decoder
  change for both routes, out of this question; it is named, not run.
* So variant b is OpenJPH's own `*_wasm.cpp` kernels, unchanged, over SIMDe as P-ARM says.

## Variants

All decode only, in one process each, process start excluded (each decode timed in-process), the codestreams read
before the first is timed:

* **a1, a2** — OpenJPH 0.31.0 built as the app trials build it (`lab/compose-app/core/decoders.sh`, the pin of
  `ingest/tools.sh`: CMake Release, static, no TIFF, no executables) under `ingest/coded-frames/decode.cpp`'s
  `htj2k_decode`, the call `client/native/src/decode.rs` makes. One binary run as two variants: the A/A pair.
* **b** — the same library and call with `-DOJPH_ENABLE_WASM_SIMD -DOJPH_EMSCRIPTEN` and the four `*_wasm.cpp` files
  compiled in: OpenJPH's dispatch then takes its WebAssembly kernels, which include `<wasm_simd128.h>`; that header is
  `lab/arm-decode/simde-shim/wasm_simd128.h`, SIMDe 0.8.4 (`2a00b791`) with native aliases (NEON on Arm), plus the
  `*_const` and `*_shuffle` forms SIMDe lacks (from `make` and `__builtin_shufflevector`). No kernel line changes.
* **c** — the product's WebAssembly (`client/decode/wasm/built/openjph`, OpenJPH 0.33.0 under emscripten 3.1.74) through
  `client/decode/htj2k.js`'s `decodeFrame` in Node 22.22.0 on the same machine. It times what the page times: decode,
  copy out of the heap and the range pass; a and b time decode into 32-bit samples (the app's `decode.rs` then narrows them to bytes in one pass, which no
  variant here times). *Between 0.31.0 and 0.33.0 the
  WebAssembly kernels differ by six lines* (`git diff 0.31.0 0.33.0`): five shifts written as products in the wavelet,
  and one mask in the block decoder's U-VLC (`0xFU` → `0xFFU`), a correctness fix that b at 0.31.0 lacks. Any frame it
  touches shows as inexact here.

Compiled by clang on both hosts (the NDK's and Xcode's compiler); OpenJPH at `-O3`, the call at `-O2` as `decoders.sh`.

## Frames and machines

* **Frames**: the public sets the decode pages use, coded by the product's ingest (`lab/av1/tools/ingest_coded.py
  --codec htj2k`: reversible, 5 decompositions, 64² blocks, RPCL): `mr_ispy1` (MR, 58 × 512², 16-bit signed),
  `us_liver` (ultrasound cine, 70 × 760×421 RGB), `dbt12_ea1141` (breast tomosynthesis, 29 × 614×1359, 12 bits).
  Every decode of a run's last pass is held to the source's SHA-256 (`NNN.sha256`); a miss is reported, never dropped.
* **Machines**: GitHub's `ubuntu-24.04-arm` and `macos-15` (Apple silicon) runners, the CPU recorded with each run.
  Neither is a phone: a server's Arm cores and Apple's M cores have wider back ends, larger caches and no thermal limit
  like a phone's. Ratios between variants on one machine are quoted; no time is a phone's.

## Order and counting

12 rounds; each round runs the four variants in an order drawn from `random.Random(20261225)`; each run decodes every
frame 4 times, the first pass not counted. A set's time in a round is the mean over its frames of each frame's median
over the counted passes; a ratio is taken per round, then its median and range over rounds.

## Predictions (theory, P-ARM's)

* a ÷ b: 1.3 to 2.0.
* c ÷ b: 1.1 to 1.5.
* a2 ÷ a1: within the runner's noise, which this run measures.

Refuted by a median outside the band on any set. *A dry run in the x86 container (not counted; x86 dispatch, not
Arm's), on the way to a build that compiles:* SIMDe's swizzle-based shuffle left b 50× slower than a; with
`__builtin_shufflevector` b decoded every frame exactly at 1.1 to 1.7 × a, which there takes its SSE and AVX2 kernels; a kernel broken on purpose
(`BREAK=1`: `wasm_i32x4_add` as a subtraction) made 0 of 58 MR frames exact.

## Checked by

The exact digests on every run; CI's last step builds b with the broken kernel and fails unless b's frames go inexact (b's
only: a and c share no code with the broken header, so their exactness under it is not shown).

## Raw rows

`lab/arm-decode/raw/<runner>/` (a rerun under `raw/rerun-<commit>/`): `rows.tsv`, `exact.tsv`, `machine.json`, `machine.txt`, from the workflow
`arm-decode.yml`'s artifacts, committed by the session. `python3 -I lab/arm-decode/summary.py lab/arm-decode/raw/*`
recomputes every table below.

## Results (measured 2026-12-25, run `51795715302` at `a0162c351`)

Both runners green; every decode of every run exact (7 536 of 7 536 on each); the broken kernel left variant b 0 of
157 exact on each (`broken-exact.tsv`). ms a frame, median over 12 rounds; each ratio its median [range] over rounds.

**`ubuntu-24.04-arm`**: Neoverse-N2, 4 CPUs, Ubuntu clang 18.1.3.

| set | a1 | a2 | b | c | a1 ÷ b | c ÷ b | c ÷ a1 | a2 ÷ a1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MR 512² | 1.73 | 1.73 | 2.21 | 3.11 | 0.79 [0.78–0.79] | 1.41 [1.40–1.42] | 1.79 [1.79–1.81] | 1.00 [1.00–1.00] |
| ultrasound 760×421 RGB | 4.80 | 4.82 | 4.71 | 6.87 | 1.02 [1.01–1.03] | 1.46 [1.45–1.47] | 1.43 [1.41–1.44] | 1.00 [0.98–1.01] |
| tomosynthesis 614×1359 | 4.40 | 4.40 | 4.27 | 6.04 | 1.03 [1.03–1.04] | 1.42 [1.41–1.42] | 1.38 [1.37–1.38] | 1.00 [1.00–1.00] |

**`macos-15`**: Apple M1 (virtual), 3 CPUs, Apple clang 17.0.0.

| set | a1 | a2 | b | c | a1 ÷ b | c ÷ b | c ÷ a1 | a2 ÷ a1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MR 512² | 1.95 | 1.95 | 1.64 | 2.10 | 1.17 [1.09–1.25] | 1.28 [1.15–1.48] | 1.09 [1.01–1.30] | 1.00 [0.95–1.18] |
| ultrasound 760×421 RGB | 5.09 | 5.14 | 4.13 | 5.28 | 1.24 [1.17–1.34] | 1.28 [1.18–1.49] | 1.03 [1.00–1.19] | 1.00 [0.91–1.11] |
| tomosynthesis 614×1359 | 4.96 | 4.97 | 3.59 | 4.60 | 1.37 [1.19–1.50] | 1.26 [1.11–1.46] | 0.91 [0.87–1.06] | 0.99 [0.92–1.17] |

**Predictions.** a ÷ b of 1.3 to 2.0: refuted on every set on Neoverse-N2 (0.79–1.03) and on two of three on M1 (1.17,
1.24; tomosynthesis 1.37 inside). c ÷ b of 1.1 to 1.5: held everywhere (1.26–1.46).

**Not distinguished** from the A/A pair's spread: N2's ultrasound a ÷ b (1.01–1.03 against 0.98–1.01) and M1's MR
a ÷ b (1.09–1.25 against 0.95–1.18).

**Rerun, 2026-12-25, run `51796829270` at `525e58547`** (started by the push that committed the rows above; the same
code, nothing of the protocol changed): 7 536 of 7 536 exact on each runner, the broken kernel 0 of 157. a1 ÷ b: N2
0.78, 1.02, 1.03; M1 1.19 [0.97–1.42], 1.29 [0.97–1.45], 1.39 [1.27–1.56]. c ÷ a1: N2 1.79, 1.43, 1.38; M1 1.12, 1.06,
0.96 (MR, ultrasound, tomosynthesis). Every verdict below stands; M1's ranges are wider this time (its A/A 0.81–1.27).
Rows: `lab/arm-decode/raw/rerun-525e58547/`.

**Rerun by the review, 2026-12-25, run `51797992700` attempt 2 at `9e9f221c0`** (the same bench code as `a0162c351`;
the ratios recomputed from the rows by a script of the review's, not `summary.py`; both agree): 7 536 of 7 536 exact on
each runner, the broken kernel 0 of 157. Median [range] over 12 rounds, MR, ultrasound, tomosynthesis:

| machine | a1 ÷ b | c ÷ a1 | a2 ÷ a1 |
| --- | --- | --- | --- |
| Neoverse-N2 | 0.79 [0.79–0.79], 1.02 [1.00–1.02], 1.03 [1.03–1.03] | 1.79, 1.43, 1.38 | 1.00, 1.00, 1.00 |
| Apple M1 | 1.15 [1.06–1.42], 1.23 [1.03–1.28], 1.38 [1.18–1.56] | 1.19 [0.86–1.38], 1.13 [0.91–1.28], 1.00 [0.74–1.15] | 1.01 [0.95–1.16], 1.09 [0.91–1.22], 1.03 [0.82–1.13] |

N2 repeats to the hundredth. On M1, tomosynthesis's a ÷ b (1.37, 1.39, 1.38 over the three runs) holds; ultrasound's
falls inside this run's A/A spread; and tomosynthesis's c ÷ a1 (0.91, 0.96, 1.00) crosses 1 in every run, so the
"about 10 % slower" is not distinguished from level. Rows: `lab/arm-decode/raw/rerun-review-9e9f221c0/`. What they
change is in the Verdict, corrected in place.

## Verdict, with its scope

*Corrected in place 2026-12-25, after the review's third run.* This section said the port was "an optional gain" on
Apple M1 and the app's build "about 10 % slower" there on tomosynthesis. The first departed from the pre-registered
table without saying so; the second is not distinguished from level. Both are restated below, the departure labelled.

**By the pre-registered table, per machine and set over the three runs** (measured: runs `51795715302`, `51796829270`,
`51797992700` attempt 2; a ÷ b medians in run order; "distinguished" by the rule above, against the same set's A/A
spread in the same run; b is under c in every run on every set, c ÷ b 1.26–1.46):

| machine | set | a ÷ b | distinguished | the table's outcome |
| --- | --- | --- | --- | --- |
| Neoverse-N2 | MR | 0.79, 0.78, 0.79 | 3 of 3 (b slower) | within 1.2: no port |
| Neoverse-N2 | ultrasound | 1.02, 1.02, 1.02 | 0 of 3 | within 1.2: no port |
| Neoverse-N2 | tomosynthesis | 1.03, 1.03, 1.03 | 3 of 3 | within 1.2: no port |
| Apple M1 | MR | 1.17, 1.19, 1.15 | 0 of 3 | within 1.2: no port |
| Apple M1 | ultrasound | 1.24, 1.29, 1.23 | 1 of 3 (the first run) | over 1.2, b under c: the port is part of the price |
| Apple M1 | tomosynthesis | 1.37, 1.39, 1.38 | 3 of 3 | over 1.2, b under c: the port is part of the price |

* **Neoverse-N2: no port**, as pre-registered, on every set. The app's build today is 1.38–1.79 × *faster* than the
  product's WebAssembly in Node on the same cores (c ÷ a1, all three runs).
* **Apple M1: the sets disagree.** Pre-registered, the port is part of the app routes' price on tomosynthesis (all three
  runs distinguished) and on ultrasound (its median over 1.2 in every run, distinguished in one); not on MR. "Slower exact
  decoding" goes from the routes' pages under either outcome the table gives these sets.
* **Without the port, M1's build is level with the WebAssembly**: c ÷ a1 0.91–1.19 over the sets and runs, every range
  overlapping its set's A/A spread, so not distinguished from 1. *Was:* "about 10 % slower" on tomosynthesis (0.91, the first run
  alone; 0.96 and 1.00 since).
* **A departure, labelled.** The table did not foresee the build without the port level with the WebAssembly. Read
  against that, the port would buy 1.23–1.39 × over a decoder already level with the browser's, so a gain rather than
  a gap; that reading is this page's, not the table's. *Was:* "an optional gain on Apple's cores", given as the verdict.
* **Scope.** Two cloud runners, three sets, one thread, decode only. Not a phone (a phone's cores are narrower and
  throttle); not Safari or Chrome (c is V8 in Node, not WebKit's engine, and times the copy out and the range pass,
  which a and b skip). *Theory, not measured:* Neoverse-N2 is built from the Cortex-A710 core design, an Android phone's
  big core of 2022, and Apple's phone cores share M1's family; so an Android phone may sit nearer N2's row and an iPhone
  nearer M1's.
* **N2's verdict is scoped to SIMDe's translation.** No gain through SIMDe's translation of OpenJPH's WebAssembly
  kernels; a NEON port, as OpenHTJ2K carries, was not tried, so b may lose to its build, not to SIMD. *Why b gains
  nothing there: not measured.* Readings that fit: clang already vectorises OpenJPH's plain wavelet and colour loops for
  Arm at `-O3`; SIMDe has no single NEON instruction for WebAssembly's `bitmask`, which the block decoder uses; and b
  differs from a in a second way besides the kernels (theory, not measured): `OJPH_EMSCRIPTEN` also sets OpenJPH's
  `byte_alignment` from 64 to 16 bytes (`src/core/openjph/ojph_arch.h`, 0.31.0, line 343: "#ifndef OJPH_EMSCRIPTEN /
  const ui32 byte_alignment = 64; // 64 bytes == 512 bits", and under `#else` "const ui32 byte_alignment = 16; // 16
  bytes == 128 bits"). The re-check, a NEON port and b with the alignment kept at 64 bytes, is owed before a port is chosen;
  this page's decision does not wait on it (on N2, a already beats c by 1.38–1.79 ×).
* **If the port is taken**, it is built on OpenJPH 0.33.0, whose WebAssembly block decoder has the U-VLC mask fix that
  0.31.0's lacks, and carried by the two builds the app trials already have: `lab/compose-app/core/decoders.sh` (and
  `lab/rn-app`, `lab/flutter-app`'s copies) for Android, with `ANDROID_ABI=arm64-v8a` beside today's `x86_64`, and its
  `ios-sim` case plus an `iphoneos` arm64 one for iOS, each adding this page's two defines, the shim and the four
  kernel files. Named, not made. *Today no trial runs OpenJPH on Arm:* the Android trial builds `x86_64` only and
  the iOS trial is `ios-sim` arm64, so "as the app trials build it" holds for the recipe, not a shipped Arm binary.
  *Theory* (clang 18 `-###`; Apple clang 17 not checked): `arm64-apple-ios15.1-simulator` and macOS both default to
  `-target-cpu apple-m1`, so the M1 runner's a matches the `ios-sim` build's tuning; an `iphoneos` build defaults to
  `apple-a7`.

## For the owner, in plain words

An app that decodes images itself, with no web page, uses OpenJPH compiled for the phone's processor. OpenJPH has
hand-written fast paths (SIMD) for Intel chips and for WebAssembly, but none for Arm chips, which phones use; so the
worry was that the app would decode more slowly than a browser on the same phone, which gets WebAssembly's fast
paths. We measured it three times on two Arm machines GitHub rents out: a server chip related to Android phones' big
cores, and Apple's M1, related to iPhones'. Every image decoded bit-for-bit exact. On the server chip the app's decoder
as built today is already 1.4 to 1.8 times faster than the browser's, and adding fast paths (we reused OpenJPH's
WebAssembly ones through a translation library) changes nothing; by the rule written before the runs, no port there.
On the M1 the app's decoder ties the browser's on all three image kinds (an earlier "about 10 % slower" on
tomosynthesis did not hold up over three runs), and the fast paths make it 1.2 to 1.4 times faster on ultrasound and
tomosynthesis, not on MR. By the rule written before the runs, that makes the port part of the price of the app routes
on iPhone-class chips. This page reads it differently, as an optional gain, because the rule did not foresee the app's
decoder already tying the browser's; that reading is ours, not the rule's. Either way "slower exact decoding" comes off
the list of the app routes' costs. On the server chip the fast paths were only tried through the translation library,
not written for Arm directly. None of this ran on a phone.

**For the owner:** on Apple's cores, the rule written before the runs makes the Arm fast paths (OpenJPH's WebAssembly
kernels through the translation library, built on OpenJPH 0.33.0) part of the app routes' price; take it as that price, or accept this page's departure and carry it as an
optional gain?
