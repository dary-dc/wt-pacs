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
  copy out of the heap and the range pass; a and b time decode into 32-bit samples. *Between 0.31.0 and 0.33.0 the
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

The exact digests on every run; CI's last step builds b with the broken kernel and fails unless b's frames go inexact.

## Raw rows

`lab/arm-decode/raw/<runner>/`: `rows.tsv`, `exact.tsv`, `machine.json`, `machine.txt`, from the workflow
`arm-decode.yml`'s artifacts, committed by the session. `python3 -I lab/arm-decode/summary.py lab/arm-decode/raw/*`
recomputes every table below.

## Results

Not yet run.
