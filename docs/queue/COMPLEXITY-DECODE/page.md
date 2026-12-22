# What decode, paint, the workers and the frame memory earn

COMPLEXITY-DECODE, `docs/queue-measure-2026-12-22.md` §The skeptic's brief. Read 2026-12-22 from the code at
`claude/release-v0` `aa8e4958e`: `client/decode`, `client/paint`, the decoder workers (`client/transport/downloader.js`'s
pool, `client/decode/decoder.js`), the view worker (`client/view/view-worker.js`) and the frame memory (`frame-buffer.js`,
`client/view/store.js`). Nothing was run, deleted or edited. Every number below is quoted from a file on the release tip, with
its label as that file gives it; nothing here is newly measured.

**Repeated from nowhere.** `docs/paths-inventory.md` (PR 595) already lists C3 (the AV1 route as a switch), C4 (dav1d build
variants), C6 (`level` delivery), C9 (shared or transferred frames), C10 (lab keys), C14 (the wire ring as a switch) and B10
(the settle hook as a lab seam). This page asks what each mechanism **earns**; where an item is listed there, only what it
lacks is added.

**Three facts that move several rows** (each read in the code):

* **What the product decodes.** The default delivery is the AV1 view (grey, 4:0:0, split 0, no colour transform, at most 10
  bits; `ingest/from-parser/src/optimal.rs:86` `--monochrome`) on the pool of decoders, and the exact HTJ2K series on its own
  downloader with **one** decoder (`client/viewer/viewer.js:367` `decoders: 1`). Lossless AV1 serves no series:
  "Measured so far, no series qualifies" (`docs/codecs/README.md:23`).
* **The view's frames carry no digests**: "a lossy frame arrives `unchecked`" (`docs/av1/payload-format.md` §Optimal
  quality). Only the exact series is checked.
* **Nothing in decode is measured on a phone**: "**Nothing has been measured on a phone**" (`docs/decode/README.md:3307`).
  Every number below is a 4-core cloud container's or a desktop's, headless Chromium or Firefox, software decode, a
  userspace link or loopback, unless it says otherwise.

**How the costs were counted.** Lines: the function or file named, with `wc -l` or the line span, comments included unless
said. Tests: the blocks that exercise the mechanism, attributed by grep and by each test's doc comment. Defects: `git log
--all --min-parents=1 -S<identifier>` and `--grep`, root commits dropped (they re-add the whole tree); each sha was opened.
"None found" names the query.

## Ordered by cost over benefit

Rows 1–15 in full; the rest in one line each. A row that guards a wrong picture, lost data or security is placed by the
failure it stops (§Kept by the failure they stop), never by speed.

### 1. The read-back overlap inside an AV1 group (`av1-webcodecs.js` `decoder()` `picture`, the `out()` callback)

* **Does:** inside a group, sends the next unit to WebCodecs while the last frame is still being copied out, with a
  `setTimeout(0)` yield (`av1-webcodecs.js:137`) so the send is not queued behind the copy.
* **Cost:** about 43 of `decoder()`'s 105 lines (`sendable`, `read`, `mid`, `sent`, the yield), `out` threaded through
  `decoder.js:66` and `av1.js:169`; tests `av1.test.mjs` 676–797 (122 lines) and `decoder.test.mjs` 75–106. Seven states.
  Defects: `cccac3363`, `cfb7c6a04` (2026-11-24: out-of-order and message handling in the overlap itself), `b6bc3a2c5`
  (2026-11-24: without the yield the next send went "+39 ms after its start").
* **Benefit, measured** (`docs/decode/README.md` §The read-back's share; 4-core container, headless Chromium,
  `dbts_b1-q8-g8`, 4 rounds): "**6733 ms serial, 6968 overlapped** at 1× (+3.5 %)"; −21.5 % at 4× CPU throttle, which the
  same section labels *derived* as "the throttle's … the overlap fills time no phone would have free".
* **Against the real case:** at 1× it **loses**; the only gain is under an emulated slow CPU, which that file itself
  discounts. No phone run.
* **Simplest replacement:** read each frame before the next send (the code before `7a2c31ef3`). Lost: nothing measured at 1×.
* **Experiment:** the same bench on one Android phone, serial against overlapped, interleaved, 3 decoders (owed there as
  DECODE-OVERLAP-MEASURE).

### 2. The settle machinery shipped in `client/paint`

* **Does:** `settle.js` waits for a draw to execute (a fence polled every 1 ms), and `paint()` takes a `settle` of `fence`
  or `read`; it exists so a lab can time a paint.
* **Cost:** `settle.js` 14 lines, **imported statically** by the product's paint module (`paint-worker.js:6`) and so
  loaded on every visit; the `settle` argument in `paint-worker.js`, `view-worker.js`, `view.js`, `viewer.js`. Check-only
  files in the product directory: `settle-check.mjs` 114, `settle-check.html` 12, `settle-check-worker.js` 64,
  `settle-count-worker.js` 29, `settle-count.html` 11; a gate step (`gate.sh:210`). Defect: `228a59f5f` (2026-11-02) —
  the `read` settle was itself the cause of a wrong lab verdict ("Firefox's busy-page draw wait was our one-pixel read").
* **Benefit:** none to a reader. "The product stops there: nothing it does waits for the draw" (`client/paint/README.md`
  §When a paint has executed); the product page never passes a settle (`head.js` loads levers only where `lab/` is served).
  Lab only, measured: "the fence returns 10 ms after the read on an 85 ms draw" (SwiftShader).
* **Simplest replacement:** the settle passed in by the lab's own module (B10's seam already proposes it). Lost: nothing in
  the product.
* **Experiment:** none needed.

### 3. `painter.js` and `reference.js` in the product's paint directory, and `View.valueAt`

* **Does:** `painter.js` (62 lines) is the page half of a worker painter; `reference.js` (70) repaints the contract on the CPU.
* **Cost:** `painter.js` is imported only by `check.html`: the product paints through the view worker. `reference.js` is
  the check's oracle, and the product reaches it only through `controller.valueAt` (`controller.js:496`, a lazy import),
  exposed as `View.valueAt` (`view.js:142`) — which **no product or `lab/` code calls**; only `view.test.mjs` and
  `controller.test.mjs` do (grep of `client/` and `lab/` for `.valueAt(`).
* **Benefit:** none to a reader today. `valueAt` is a pixel-value probe with no UI.
* **Simplest replacement:** `painter.js` beside the check that uses it; `valueAt` wired to a UI or removed. Lost: nothing shown.
* **Experiment:** none; the owner's question is whether a pixel-value readout is wanted (it is a common reading tool).

### 4. The lossless-AV1 decode paths no series reaches

Four mechanisms, one row because one fact settles them: **no product series reaches them** (lossless AV1 serves none;
the view is grey, unsplit, unsigned in every fixture).

* **Does and costs:**
  * the split payload (a top stream and an 8-bit low stream on two decoders, `merge` `av1-frame.js:39`, `lowChecked`, `end`,
    `units`): about 50 lines, tests `av1.test.mjs` 72–98, 130–227 (124 lines);
  * colour: the reversible colour transform undone (`unrct` `av1-frame.js:129`) and Firefox's RGBX/BGRX returned as planes
    (`planar`, `grey` `av1-webcodecs.js:191`, `206`, the `RGB` table): about 57 lines, tests 534–580 and the probes `c8`,
    `c10`, `g8f`;
  * grey read from 4:2:0 with mid-grey chroma (`neutral` `av1-frame.js:14`): 14 lines, tests 229–269; product streams are
    4:0:0 so it never runs on them (`docs/av1/payload-format.md` §8-bit grey as 4:2:0: "not adopted");
  * dav1d's spatial-layer walk (`av1-dav1d.js:35`, 13 lines of C in `wasm/dav1d/dav1d_wrap.c`): rig checks about 94 lines;
    "built, not timed", and the low-resolution preview it served was removed 2026-12-01 (`9cc11ddfe`).
* **Defects:** `2a95e1fd7` (2026-10-05, the split's signed mask "reports a wrong range"); `e945e5742` (2026-10-07, identity
  colour refused by WebCodecs).
* **Benefit, measured, on lossless AV1 only:** the split at k = 3 "0.91–0.98 on every cell" of bytes (`payload-format.md`
  §The split per depth); Firefox's colour "0.77× dav1d-WASM's time … at 1×" on ultrasound, 40/40 exact
  (`docs/decode/README.md` §Why, and what would make it exact). No series is served this way.
* **Correctness:** each is needed **to decode its format**; none guards the formats the product serves.
* **Simplest replacement:** refuse split, colour, non-mono 4:2:0 and scalable units by name in AV1, as the optimal-quality
  ingest already does. Lost: lossless AV1 over 10 bits and in colour — served as HTJ2K today.
* **Experiment:** none; it is the owner's question of reach: does lossless AV1 stay in the product?

### 5. The wire buffer ring (`decoders × perDecoder + 2`; C14)

* **Does:** reuses the buffers frames are read into, returned by the decoder in its `done` message.
* **Cost:** about 20 lines (`WireBuffers`, `frame-session.ts`, call sites); `client/contract/ring.ts` 119 lines. Defects:
  none found by `-S wireBuffers`, `-S releaseWireBuffer`.
* **Benefit, measured** (`docs/decode/README.md` §The wire buffer ring; desktop Chrome 148, loopback, 3 decoders, n 6–8):
  peak "**−19.2 [−20.9…−16.0]**" MB on 87 × 512² 16-bit, −10.8 on colour, −3.2 on 30 frames; "The clock does not move".
* **What C14 lacks:** that measurement **predates the frame cache**, which is on by default (`docs/defaults.md`) and copies
  every frame's coded bytes at dispatch (`downloader.js:213` `rec.bytes.slice()`) — a fresh buffer a frame again. Whether
  the ring still saves anything with the cache on is not measured.
* **Simplest replacement:** `wireBuffers: 0`, a value its one path already takes. Lost: up to 19 MB of desktop peak, perhaps
  nothing with the cache on.
* **Experiment:** the same peak (VmHWM) with the cache on, ring against 0, on the AV1 view, interleaved; then a phone.

### 6. The per-layout WebCodecs probes (`av1-probe.js`, `probe`, `checksum`)

* **Does:** once a worker and layout, decodes a bundled 16×16 unit and compares its size and an FNV-1a of its planes; a
  failure sends that layout to dav1d.
* **Cost:** about 47 lines and 3 766 B of base64; tests `av1.test.mjs` 309–375, 800–840 (108 lines). Defect: `820e9b3e2`
  (2026-12-01) — per-layout routing split a group across decoders on Firefox, "every inter frame failed by name".
* **Benefit, measured before it existed:** Firefox 157 and WebKitGTK failed every ≤ 10-bit frame, "0/240 a cell"
  (`docs/decode/README.md` §AV1 in WebKit and Firefox) — failures, which the per-frame fallback catches anyway. Source: the
  configuration query "does not tell" (`browser-av1-profile-support.md`). A 16×16 unit cannot see WebKitGTK's stride bug
  (exact at 768 wide, wrong at 760; §Why, and what would make it exact). Startup cost: not measured.
* **Correctness:** partly. It is the view's only check of a sample, since the view has no digests; no wrong picture caught
  by it alone is on file.
* **Simplest replacement:** the per-frame fallback alone. Lost: a guard against an unknown silent error.
* **Experiment:** the probe stubbed true, the demo series in Firefox, one Safari device with AV1 hardware and Chrome for
  Android, every frame compared to native dav1d's codes with the decoders-agree harness.

### 7. WebCodecs first for the AV1 view (C3, as a speed choice)

* **Does:** a payload of ≤ 10 bits goes to WebCodecs when its probe passes, dav1d-WASM otherwise.
* **Cost:** about 371 lines (`av1-webcodecs.js` 219, `av1-probe.js`, about 28 of `av1.js`, the sequence-header parse in
  `av1-payload.js`), about 538 of `av1.test.mjs`'s 844 lines, the rig's WebCodecs spy. dav1d is fetched on every AV1 page
  anyway (636 484 B raw, 243 779 B gzipped; `dav1d-fetched-on-need.md`). Defects: `301c5e246`, `820e9b3e2`, `9cc11ddfe`.
* **Benefit, measured:** "1.4–1.9× faster than dav1d-WASM (median 1.55, 32/32 rounds)" (Chromium 141, ultrasound, lossless;
  `docs/decode/README.md:2383`); W÷Hp 1.24–1.74 against D÷Hp 1.86–2.89 on DBT cuts (Protocol C,
  `decode-speed-of-the-optimal-quality-picture.md`). **Derived, not paired across routes:** with today's row copy,
  `dbts_b1-q8-g1` is 138 ms a frame on WebCodecs and 141 on dav1d (`copying-a-frame-out-of-the-decoder.md` §3.5) — at the
  product's default, on that cell, **nearly a tie**.
* **Against the real case, theory:** iPhone and Firefox for Android go to dav1d alone (WebKit's AV1 is hardware-only and
  returns 10-bit `format` null; Firefox has no Android WebCodecs; `browser-decode-routes.md`). Only Chrome for Android can
  gain, and it is unmeasured there (the one phone's 133–135 ms a frame recorded no route; `fill-bound-on-phone.md`).
* **Simplest replacement:** dav1d alone. Lost: 1.4–1.9× on desktop Chromium where the copy does not dominate.
* **Experiment:** phone row M15 (`docs/phone-rows/next-round.md`): `refuseWebCodecs` against the default on `dbts_b1-q8-g8`
  and one cut, interleaved, fill and per-frame decode, the route recorded.

### 8. The pool of three decoders on the AV1 view (`decoders`, `perDecoder`, group dispatch)

* **Does:** up to `min(3, hardwareConcurrency)` decoder workers, 2 frames outstanding each; a keyframe to the least busy,
  a frame inside a group to its keyframe's decoder; a crashed or hung decoder replaced.
* **Cost:** about 180 code lines of `downloader.js` (dispatch, groups, deadlines, respawn, spawn), seven per-decoder fields,
  config `decoders`, `perDecoder`, `decodeMs`, `frozenMs`; tests about 95 lines of `downloader.test.mjs` and about 210 of the
  dispatch rig. Defects: `31e42be9b`, `2e16d8870`, `066f8b83c`, `426432c92`, `55db3a367`, `49228e16a` (a failed decoder
  kept, frames left `decoding` forever, a frame lost on Firefox's port collection, a frame decoded twice, a group taken
  mid-way).
* **Benefit, measured on HTJ2K:** "A second decoder shortens the fill in 7 of 7 rounds everywhere, a third in 7 of 7 on four
  cores" (1 508 / 899 / 723 ms; `docs/ARCHITECTURE.md` §Resources); "today's pool already decodes on one decoder in 9 of 12
  cells" on emulated links (§The decoders). `perDecoder: 2`: "a wash" on a long queue, "20 % sooner" on a short one
  (`docs/decode/README.md` §Dispatch). `defaults.md`: "measured at two and four cores only. No phone".
* **What it misses:** in the release the HTJ2K exact series runs on **one** decoder; the pool serves the **AV1 view**, where
  WebCodecs runs its own threads. No pool measurement on the AV1 view; DECSPEED found every threads × decoders arm "within
  −3 to +4 %" of three decoders (`docs/av1/queue.md` row 27, desktop).
* **Correctness:** the group routing and the respawn do guard (a frame decoded against the wrong references; a frame lost) —
  they are needed for any pool, and respawn for one decoder too.
* **Simplest replacement:** one decoder on the view. Lost: the 4-core HTJ2K speed-up on `exact` and `level` links; on the
  view, unknown.
* **Experiment:** on a phone over Wi-Fi, the AV1 view at `decoders` 1 against 3, fill and first picture, interleaved.

### 9. Prefetching dav1d while the session dials (`av1.js` `init`)

* **Does:** imports both AV1 modules and fetches dav1d's glue and WASM at start, whichever route will run.
* **Cost:** 4 lines, plus 243 779 B gzipped a page where WebCodecs serves every frame. Measured: "+26 ms at 10 ms and +67 on
  loopback" for a ≤ 10-bit series (COLDRTT, `docs/av1/queue.md`).
* **Benefit, measured** (`dav1d-fetched-on-need.md`; one 4-core host, headless Chromium, 3 DBT volumes, 20 Mbit/s, 5
  rounds): against fetching on a refusal, "(b) +192.5 ms" where WebCodecs refuses — the prefetch pays there. But form (c),
  probing WebCodecs at start and fetching dav1d only on a refusal, measured "**(c) −128.5 ms**" first picture where
  WebCodecs accepts and "−128 ms" where it refuses: **better than today's on both routes.**
* **Simplest replacement:** form (c), about 13 lines per that page's verdict. Lost: nothing measured.
* **Experiment:** (a) against (c), cold, a phone on Wi-Fi with a tomosynthesis view — after the phone's WebCodecs AV1 is
  probed at all ("owed").

### 10. The classic Emscripten glue evaluated with `new Function` (`wasm-glue.js` `instantiate`)

* **Does:** runs the decoders' classic glue in a module worker, so the glue's bytes can be hashed before they run.
* **Cost:** 1 code line; **a security cost**: the deploy's CSP carries `script-src 'self' 'unsafe-eval'`
  (`deploy/nginx/wt-pacs.conf.template:53`) for it; and the glue loses the browser's code cache — measured, desktop
  headless: "the whole 22.9 → 13.1 ms fall in time to a ready decoder. The product does not get it"
  (`docs/decode/README.md` §Instantiating by streaming).
* **Benefit:** it makes the glue pin (row 11) possible. No number.
* **Simplest replacement:** an ES-module glue (`-sEXPORT_ES6`) loaded by `import()`, allowing `'wasm-unsafe-eval'` in place
  of `'unsafe-eval'`. Lost: hashing the glue before it runs (the WASM bytes can still be hashed).
* **Experiment:** time to a ready decoder, cold and warm, ES-module glue against `new Function`, on a phone, interleaved.

### 11. The decoder builds pinned by sha256 at load (`wasm-glue.js` `pinned`, `built`, `builtWasm`)

* **Does:** every worker hashes each decoder glue and WASM it fetches (about 634 KB of dav1d, 315 KB of OpenJPH) and
  refuses a build the manifest does not name.
* **Cost:** about 30 of `wasm-glue.js`'s 48 lines, `wasm-glue.test.mjs` 38. Time: **not measured anywhere**. A latent
  bypass, documented: under Emscripten ≥ 6.0.2 the glue "ignores the bytes `wasm-glue.js` checked against the manifest and
  fetches its own `.wasm`, unchecked" (`docs/decode/README.md`, the build section); the pinned toolchain predates it.
* **Benefit:** no refusal observed outside tests (docs searched for "not the pinned build"). Its role is a stale or mixed
  build: a phone did run older modules from its HTTP cache (`stale-client-code.md`, Chrome for Android, 2026-11-22).
* **Guards:** integrity of the decoder bytes. The same-origin server is trusted anyway (`adr/exactness-in-production.md` §7).
* **Simplest replacement:** content-hashed file names served `immutable` (`stale-client-code.md` option 2). Lost: the
  in-page refusal.
* **Experiment:** time `sha256Hex` over `dav1d.wasm` in a worker on a phone; decide by its cost.

### 12. The JS range pass (`htj2k.js` `finish`, two loops)

* **Does:** sign-extends and takes min and max when the decoder build cannot.
* **Cost:** 21 lines, `htj2k.test.mjs` 27, the rig's range cell. Defects: none found.
* **What it earns:** **nothing in the product.** The product always loads our build, which takes the range as it packs
  (`getRange`), so `finish` runs only when the published package stands in (the contract rigs, parity). The range itself is
  read only for the default window of a series whose metadata carries none (`controller.js`); how many real series lack a
  window: none found.
* **Simplest replacement:** `finish` dropped with the package stand-in, or kept in the rig. Lost: the stand-in's range.
* **Experiment:** count windowless series in the fixtures' metadata, offline.

### 13. Our own OpenJPH build

* **Does:** OpenJPH 0.33.0 from source behind our wrapper (`htj2k_decoder.cpp`, 233 lines), single-threaded, with the
  range in the pack and `decodeLevel`; no patch to OpenJPH itself.
* **Cost:** the wrapper; the build shared with dav1d and xxh3 (`build.sh`, `inside.sh`, `pins.sh`, a container); about 3
  min of docker in the full gate; tracking upstream (the 0.31.0 → 0.33.0 bump for a CVE, 2026-11-21). Defect: `352b82e12`
  (2026-09-16, signed clamp, caught by parity). **Parity (`lab/decode-bench/parity.mjs`) is not run by the gate**, though
  §What adopting it costs says it "should run in CI".
* **Benefit, measured** (`docs/decode/README.md` §The build, as delivered; headless Chromium 141, 4 cores, synthetic g512,
  10 rounds): cold ask ×0.715 at 1×, fill ×0.927; JS + WASM heap 157.4 → 21.7 MB; **but renderer peak PSS "246 MB" → "239
  MB"** (line 295). The phone claim is theory: "on a phone it is expected to be" the binding constraint.
* **Simplest replacement:** the published package. Lost: about 28 % off a cold ask in a container, the pack's range, the
  level decode as written.
* **Experiment:** on one Android phone, the package against the build, 3 decoders, a tomosynthesis series: renderer PSS and
  an ask's decode, about 10 interleaved pairs.

### 14. The two-pass paint (window into an RGBA8 texture, then a bilinear quad)

* **Does:** pass 1 windows every sample through a table into a texture at source size; pass 2 draws it scaled.
* **Cost:** `paint-worker.js` 266 lines, `voi.js` 72; checks `voi.test.mjs` 158, `check.mjs` 202, `check.html` 125,
  `cells.mjs` 97, `reference.js` 70. GPU memory, derived: "6 bytes a pixel" (`non-cine-series.md` §4.3). An edge-row defect
  documented and not fixed (`docs/client/design.md`; fixes on PRs 506, 508, not merged).
* **Benefit:** source: "WebGL2 cannot filter integer textures, so bilinear filtering needs the 8-bit picture"
  (`client/paint/README.md`). Measured **on SwiftShader only**: 4096×3072 new frame 210.9 ms, a window change 97.1 ms
  "because pass 1 rewindows every sample"; "Until that run, the fractional zooms are unproved" on a GPU.
* **Simplest replacement:** one pass at display size, the table looked up per fetched sample with a manual bilinear. Lost:
  a view change without rewindowing; gained: no source-size texture.
* **Experiment:** `check.mjs bench --renderer gl` on one phone or GPU, two passes against one.

### 15. The frame store's 256 MiB of decoded frames (`store.js`, `memoryWindow`)

* **Does:** keeps decoded frames up to 256 MiB, evicting the farthest first.
* **Cost:** `store.js` 130 lines; about 39 lines of `controller.test.mjs`. A documented latent defect ("a partial last group
  not asked ahead", `docs/client/design.md`).
* **Benefit:** the figure is "**Assumed**" (`what-a-view-asks-for.md:152`). Measured cost: 87 held 768 KB frames take 108.4
  MB of renderer memory (`docs/decode/README.md` §Retention, synthetic). A timed scroll over kept frames: "*Evidence:* none
  yet" (`docs/client/design.md`).
* **Simplest replacement:** a smaller window, or the `on-demand` preset's. Lost: a step over held frames would wait on the link.
* **Experiment:** a timed scroll over kept frames on a phone, window w against 1.

### In one line each

* **The view worker's GL start deferred a task after the dial** (`view-worker.js` `connect`): "buys nothing" once the page
  dials (`frame-store-owner.md`), and the page dials (`dialled: true`); not measured apart. A few lines.
* **`PROGRESS_MS` 100**: no benefit measured, "harmless" (`defaults.md`); caused the WORKER-FLAKE check (`c38442ccb`).
* **The XXH3 SIMD build** (`xxh3.js` 31 lines, `xxh3.c`): measured "28–35 % faster", "6.0–6.3 ms to 4.0–4.7 ms" on a
  mammogram (x86, Chromium 141, Firefox 157); "nothing is claimed for ARM". About 2 ms a large exact frame: pays on x86.
* **The depth cut** (`depth-cut.js`, 6 lines plus paint's shift): lets 12-bit DBT reach WebCodecs (Chromium refuses 12-bit
  AV1) and is 6–8 % fewer bytes at Q 8; the paint is exact on SwiftShader ("0 of 7 984 … differ"). Its worth rides on row 7.
* **The level decode** (`levels`, `decodeLevel`): a few lines in `htj2k.js` and the wrapper; `level.test.mjs` (73 lines)
  is **not in the gate**; C6 is the owner's switch.
* **The `refuseWebCodecs` lever**: 3 lines; the one way to run dav1d in Chromium, and the cheapest lever for row 7's phone
  run. Pays.
* **`unranged`** (8-bit colour skips the range): 1 line, "−2.8 % and −1.2 %" of the WASM call (Node). Pays its line.
* **The `copyRows` path** (`av1-frame.js:114`, 15 lines): measured "D halves a DBT frame's time on both routes" (Chromium
  158, one 4-core host; blind rerun 0.551, 0.610). Runs on every view frame. **Pays.**
* **The view worker itself**: decided by the owner (2026-12-01, `docs/client/design.md` §Decided) on a phone measurement —
  "a busy page drops about 6 cine frames in 100 with the page view, none with the worker". Pays.
* **Painting the same frame again without an upload**: on a GPU the upload is "5.70 of 5.74 ms at 12.58 Mpx" (laptop GPU,
  Chrome 148, a one-pass route, not the shipped one). Pays, by a measurement of a sibling design.

## Kept by the failure they stop

Judged by the failure, not by speed. None of them is a candidate.

| mechanism | the failure it stops | observed? | cost |
| --- | --- | --- | --- |
| frame digest check (XXH3 per exact frame, `decoder.js` `checked`) | a wrong pixel shown as lossless; "a truncated HTJ2K codestream is not an error to OpenJPH, so only the digest stands between it and a silent wrong frame" (`adr/exactness-in-production.md`) | injected faults only; no field mismatch on record | ~35 lines; "4–12 % of an HTJ2K decode" (measured, desktop) |
| its second decode on another route | a transient fault taken as a loss | never observed; costs "×2.1–2.3 of a decode" (`integrity-model.md`) when it runs | ~15 lines. The one part of the check a skeptic could cut: withhold at once instead |
| the header-size check after a reused HTJ2K decoder | the previous frame's pixels shown under a new index: "the previous frame's, byte for byte" | on the published package, crafted input; whether our build reaches it is not established | 6 lines |
| `continues()` (a delta after its predecessor only) | a well-formed out-of-order delta "decodes exactly, to the wrong picture" — and the view has no digest | not observed | 5 lines |
| signed output widened to 9 bits | values wrapped in Int8, "and its frame digest wrapped the same way, so the per-frame check passed" (`30e8228fd`) | yes, reproduced 2026-10-31 | ~12 lines |
| the texture-size refusal and the cleared canvas | "an 8193 × 1 frame painted black, no error" (SwiftShader); the frame before standing in | the blank: yes, on SwiftShader | ~7 lines |
| transferred frames, not shared (C9) | a cine past the window "piled shared frames to 5.0–9.7 GB in 90 s" (`navigation-memory.md` §7) — a killed tab | yes, in a container | 4 lines |
| the in-order chain per decoder (`decoder.js` `queue`) | an AV1 frame decoded before its references | — (by construction) | 3 lines |
| the STALL_MS watchdog (2000 ms) | a group's decoder held forever by a unit with no frame | yes (Chromium, a delimiter-only delta). But a slow frame at 4× tripped it: "only 2–3 of 16 decode" against 16/16 with 10 s; fixed on the lab path only (`docs/av1/README.md` §7) | 3 lines. **The bound itself may lose groups on a phone** (derived there); a phone run would say |

## Fixtures and limits

Read, not run. Every number is quoted from the file named, at the release tip; the conditions are those files': 4-core cloud
containers or a desktop, headless Chromium 141–158 or Firefox 155–157, SwiftShader for paint, software decode, loopback or an
emulated link; fixtures `dbts_a1`, `dbts_b1`, `dbts_c1` (DBT), synthetic 512² frames, and the ultrasound pair `usb_cine`,
`usb_cine_rgb`, which are lossy-sourced and so a function check only (`docs/FIXTURES.md`). The only phone numbers are round
2's view-worker read and one Android phone's per-frame decode time without its route. Line counts are of the release tip and
include comments unless said; test attribution is by grep and may be off by a block. Defect lists are what `git log -S` and
`--grep` found with root commits dropped; a defect fixed in a commit whose message names neither the identifier nor the
mechanism is missed. Three evidence reads were delegated to subagents of this session and spot-checked (viewer.js:367,
downloader.js:213, the CSP line, the `valueAt` callers, the README figures at 2200, 2383, 295, 565, the dav1d page's 44–47,
six defect shas); line numbers taken from them were re-read where cited.

## For the owner, in plain words

Most of the decoding and painting code earns its place, and about a third of it is there because it stops a wrong or stale
picture — those parts are cheap and should stay whatever they cost in speed. The doubtful parts fall in three groups.
**Code that does nothing for a reader:** the paint "settle" (a lab stopwatch shipped in the product), the page half of the
painter and a pixel-value probe nothing calls. **Code for pictures no series is served as:** the lossless-AV1 paths (two-stream
frames, colour, 4:2:0 grey, scalable layers) — whether those stay is your call on reach, not a measurement. **Speed and memory
tricks whose proof is from a desktop and not from the product's case:** sending the next AV1 frame while the last is still being
copied (measured 3.5 % *slower* at normal speed), the reusable read buffers (measured before the frame cache made them
redundant), three decoders on the AV1 view (measured only on HTJ2K), and WebCodecs ahead of dav1d (a near tie at today's
default on one cell; iPhones never use it). For those, one phone evening settles most: rows 1, 5, 7, 8 and 9 each name the run.
Two points touch security rather than speed: the decoders' loader needs `'unsafe-eval'` in the site's security policy (row 10),
and the build pinning has a documented way round it under a newer compiler (row 11).
