# DECODE: the defence

Read 2026-12-22: the skeptic page `docs/queue/COMPLEXITY-DECODE/page.md`; the code and `docs/` at `claude/release-v0`
`aa8e4958e` (worktree `/tmp/wt-rel`) — `client/decode`, `client/paint`, `client/view`, `client/transport/downloader.js`,
`client/viewer/viewer.js`, `ingest/from-dicom`, `ingest/coded-frames`, `ingest/from-parser/src/optimal.rs`,
`deploy/nginx/wt-pacs.conf.template`, `scripts/gate.sh`; the queue rows `DECODE-OVERLAP-MEASURE/{findings,summary}.md`;
`git log -S`/`--grep` for each mechanism's first commit and its fixes. Not read: other skeptics' pages and any status
file of a COMPLEXITY row but this one. Nothing was run. Every number is quoted from a file, with its label as that
file gives it; *theory* / *derived* / *measured* / *source* marks each claim of this page. **No number here is a
phone's** except one Android phone's per-frame decode (133–135 ms, route unrecorded); the rest are 4-core cloud hosts
or a desktop, headless Chromium 141–158 or Firefox 157, software decode, SwiftShader for paint, loopback or an
emulated link, on three DBT volumes (`dbts_a1`, `dbts_b1`, `dbts_c1`), synthetic 512² sets and lossy-sourced ultrasound.

## Marks

| # | Mechanism | Mark | One-line reason | Experiment if any |
| --- | --- | --- | --- | --- |
| 1 | read-back overlap | **defence holds** | the product's shape (three decoders) was measured: fill −12 to −19 % at 1×, every median outside A/A; the skeptic quoted the one-decoder bench | confirm on a phone: AV1 view fill, overlap against serial, 3 decoders, interleaved; flips if serial ≤ overlapped |
| 2 | settle in `client/paint` | **skeptic holds** | a lab stopwatch; the fence fixed a lab verdict, not a product failure | none |
| 3a | `painter.js` in the product dir | **skeptic holds** | imported only by `check.html` | none |
| 3b | `View.valueAt` | **defence holds** | "pixel value at the cursor" is in the viewer's required set (source); lazy import, no load cost | none |
| 4a | split payload and colour (`merge`, `unrct`, `planar`) | **defence holds** | the product's DICOM ingest still writes them under `--codec av1`; cut them and that series ingests but cannot be shown | none; cut only with ingest's `--codec av1` |
| 4b | 4:2:0 grey (`neutral`), spatial-layer walk | **skeptic holds** | no product ingest writes either (grey8 default `400`, no scalable coding) | none |
| 5 | wire buffer ring | **only an experiment tells** | the cache's copy adds a buffer; it does not undo the ring's reuse (*theory*) | VmHWM, cache on, ring 8 against 0, AV1 view and an exact series, interleaved, desktop first; flips to skeptic if the paired range crosses 0 |
| 6 | per-layout WebCodecs probes | **defence holds** | silent wrong output is on record in two engines (Firefox `BGRX` off by ≤ 20; WebKitGTK wrong copy at 760 wide); the view has no digest | time the probe at start on a phone (cost side only) |
| 7 | WebCodecs first | **defence holds** | W÷Hp 1.16–1.58 even on one capped core against D÷Hp 1.86–2.89 (measured, 15 rounds); the "near tie" is two unpaired passes | M15 on Chrome for Android, as the skeptic names; flips if `refuseWebCodecs` fills sooner |
| 8 | pool of three decoders | **defence holds** | on the dav1d route (every iPhone) untiled view frames get no dav1d threads, so the pool is the only parallel decode | AV1 view, `decoders` 1 against 3, `refuseWebCodecs` on and off, a phone on Wi-Fi |
| 9 | dav1d prefetch at init | **skeptic holds** | form (c) measured better on both routes and keeps the refusers' early fetch | (c) built, rule (3) re-read, then a phone |
| 10 | glue via `new Function` | **skeptic holds** | added for a module worker's lack of `importScripts`, which an ES-module glue also solves; costs `'unsafe-eval'` | ES-module glue against today, ready-decoder time, interleaved |
| 11 | sha256 pin of decoder builds | **defence holds** | the product can run a mixed or stale build today (measured); the pin turns it into a named refusal | `sha256Hex` over `dav1d.wasm` on a phone |
| 12 | JS range pass (`finish`) | **skeptic holds** | runs only with the package stand-in, never in the product | none |
| 13 | own OpenJPH build | **defence holds** | cold ask ×0.715 at 1× and ×0.732 at 4×, 10/10 rounds; the level decode needs the wrapper | the skeptic's phone PSS pair |
| 14 | two-pass paint | **only an experiment tells** | each design wins a different gesture (*theory*); measured only on SwiftShader | `check.mjs bench` on a phone GPU: new frame, window drag, pan; two-pass against one-pass |
| 15 | 256 MiB of decoded frames | **only an experiment tells** | the bound is a guard (5.0–9.7 GB unbounded); the figure is assumed, and with the cache on a smaller window costs a decode, not the link | timed scroll over kept frames, 256 against 64 MiB, a phone, a DBT volume |
| L1 | GL start deferred a task | **skeptic holds** | buys nothing under `dialled: true`; one line | none |
| L2 | `PROGRESS_MS` 100 | **skeptic holds** | no benefit shown; three lines either way | none |
| L3 | depth cut | **defence holds** (with row 7) | the one way a 12-bit DBT reaches Chromium's WebCodecs and any ≤ 10-bit hardware decoder | rides on M15 |
| L4 | level decode, `level.test.mjs` | **skeptic holds** (on the gate gap) | the test is not in `gate.sh`; reach is the owner's | none |
| K1 | the check's second decode | **defence holds** | the only repair of a deterministic decoder fault; costs only on a mismatch | none |
| K2 | `STALL_MS` 2000 | **defence holds** | the view's frames measured 124–147 ms (container) and 133–135 ms (one phone): ≥ 13× under the bound | the 4× fill on the view at G 8 |

## Arguments

### 1. The read-back overlap

* **Added by** `7a2c31ef3` (2026-11-24): "One frame in flight: a unit is sent once the frame before it is out and the one
  before that is read". Reason in the row: the read-back is "**39.1–45.6 %**" of a frame at 1× (*measured*,
  `docs/decode/README.md:2186`), above the row's 10 % bar.
* **Measured by** two rigs. The skeptic quotes only the first: one decoder, `dbts_b1-q8-g8`, 4 rounds, "6733 ms serial,
  6968 overlapped at 1× (+3.5 %)" (README:2200–2201). The second, **DECODE-OVERLAP-MEASURE** (2026-11-25, by a session
  that built none of it; `docs/queue/DECODE-OVERLAP-MEASURE/findings.md`) is the product's shape — **three decoders**, three
  DBT volumes, 6 rounds in a Williams period, an A/A arm: fill "−15 % `a1`, −12 % `b1`, −19 % `c1`; per round 0.76–0.93" at
  1×, "−16 %, −10 %, −10 %" at 4× (*measured*), "every median outside the A/A medians", every frame's XXH3 the same in all
  arms. Requests at 1×: +4 % to −4 %, no change.
* **The case the skeptic missed:** the skeptic names DECODE-OVERLAP-MEASURE as owed; it ran, and its result never reached
  `docs/` (README:2207 still calls it owed). The 4-core host ran the branch at 2.9–3.6 of 4 cores and "claims nothing past
  it"; a phone's 6–8 cores give the overlap the free core the pooled gain needs (*theory*).
* **What broke before it:** nothing; a speed change. Its fixes (`cccac3363`, `cfb7c6a04`, `b6bc3a2c5`) were caught before
  merge by the dispatch rig and the depth-cut browser check (findings §Standing review).
* **Mark: defence holds** at the product's decoder count, on the fill, at 1×. Owed: those lines in `docs/decode/README.md`
  §The read-back's share; a phone.

### 2. The settle in `client/paint`

* **Added by** `228a59f5f` (2026-11-02): "Firefox's busy-page draw wait was our one-pixel read; a fence settles a paint on
  both engines". The skeptic lists this commit as a defect of the settle; it is the fix — the `read` settle gave the wrong
  verdict, the fence replaced it as the lab's default.
* **Measured by** `client/paint/README.md` §When a paint has executed: "the fence returns 10 ms after the read on an 85 ms
  draw" (*measured*, SwiftShader, median of 5).
* **The case:** the lab times the module the product ships, not a fork. That needs the settle *reachable* from the paint
  worker, not *in* `client/paint`.
* **Mark: skeptic holds.** 14 lines loaded every visit for no product effect; a lab-supplied module keeps the case.

### 3. `painter.js`, `reference.js`, `View.valueAt`

* **Added by** `e37b25ac4` (2026-10-08, the painter and its 1:1 check) and `95b68d8a3` (2026-10-28): "The page sends
  intents (show, setDisplay, play, pause, valueAt)".
* **Measured by:** nothing (an API, not a speed claim).
* **The case the skeptic missed (3b):** the skeptic asks "whether a pixel-value readout is wanted". The design answers:
  `docs/viewer/architecture.md:110–111` "**We build:** everything else in the required set … the ruler, pixel value at
  the cursor" (*source*); l. 45 names `valueAt` as the tools' read for "ROI and its statistics … probe". `reference.js` is
  reached only by a lazy `import()` inside `valueAt` (`controller.js:500`): no bytes until called.
* **3a:** `painter.js` has no product importer; beside `check.html` it loses nothing.
* **Marks: 3a skeptic holds; 3b defence holds** — a required reading tool's backend, tested, at no load cost.

### 4. The lossless-AV1 decode paths

* **Added by** `cbdd781a2` (2026-10-05): "the reader refuses by name, the decoder is chosen per item" — the item format end
  to end (the first `-S` hit in `client/`, `0ceb8bd7a`, is the move into `client/decode`).
* **Measured by:** the skeptic's quotes, checked (*measured*, lossless only).
* **The case the skeptic missed (4a):** the product's own DICOM ingest still writes these formats.
  `ingest/from-dicom/from_dicom.py:5,38` takes `--codec htj2k|av1|auto`; with `av1` it codes through
  `ingest/coded-frames/ingest.py`'s `plan`, which writes `FLAG_RCT` colour (l. 57–60) and a split over 12 bits (l. 63–66).
  "No product series reaches them" holds for the default (`AUTO = "htj2k"`, l. 24), not for an operator's flag. Cutting
  the client paths alone makes a series that ingests "every one exact" (l. 63) and then fails every frame in the viewer.
* **4b:** `neutral` serves `grey8="420"`, a lab argument (default `"400"`, `ingest.py:45`); no ingest writes spatial layers.
* **What broke before:** `2a95e1fd7`, `e945e5742` are defects of the paths, not of their absence.
* **Marks: 4a defence holds** while `--codec av1` stays in the product ingest (the cut is ingest and client together);
  **4b skeptic holds.**

### 5. The wire buffer ring

* **Added by** `b3f3e9bce` (2026-09-22): "a bounded ring of wire buffers, returned by the decoder, in both transports".
  Reason, `docs/decode/README.md:543–547`: a fresh buffer per frame "charged in *both* isolates because neither collects
  during a fill", "up to **~130 MB** of renderer peak on a 237-frame 16-bit fill" (private rig, *measured*).
* **Measured by** README:563–567 (*measured*, desktop Chrome 148, loopback, 3 decoders, n 6–8). The skeptic's numbers are right.
* **The case the skeptic missed:** the cache's copy (`downloader.js:213`) runs only `if (cache && !cache.has(index))` and
  is *in addition to* the pooled buffer, which is still transferred to the decoder and returned; the copy lives on the
  downloader side until written to OPFS. So the ring still removes the decoder isolate's dead buffer; whether the copy's
  garbage now sets the peak is the open part (*theory*). The saving grows with the series (3.2 MB at 30 frames, 19.2 at 87,
  ~130 at 237); lossy view frames make it smaller in absolute terms.
* **What broke before:** no defect; the motive was a memory peak, "the peak a tab is killed for" on a device (README:571).
* **Mark: only an experiment tells** — the skeptic's experiment, desktop first.

### 6. The per-layout WebCodecs probes

* **Added by** `cbdd781a2` (2026-10-05): "through WebCodecs when its streams are ≤ 10 bits and the layout's probe passed,
  through dav1d-WASM otherwise or when WebCodecs fails". No further reason given.
* **Measured by** the engine table, `docs/decode/README.md:2268–2275` (*measured*, Chromium 141, Firefox 157, WebKitGTK
  2.52.6, every plane against the encoder's input).
* **The case the skeptic missed:** silent wrong output, not refusals. Same table: Firefox 8-bit grey 4:2:0 "`BGRX`, off by
  ≤ 20"; WebKitGTK + `dav1ddec` "`I420`, wrong copy at 760 wide, exact at 768"; Firefox 10-bit "`BGRX` (8 of 10 bits)". Each
  paints with no error. View frames are `unchecked`, so the per-frame fallback, which reacts only to an error, cannot catch
  them; the probe is the view's only sample comparison. "no phone's WebCodecs AV1 has been probed here"
  (`dav1d-fetched-on-need.md`, *source*): iPhone's hardware path is unseen.
* **Conceded:** a 16×16 unit cannot see a stride defect at 760 wide; no wrong picture caught by it alone is on file.
* **Mark: defence holds** by the failure it stops; ~47 lines against a wrong grey picture shown as the view.

### 7. WebCodecs first for the AV1 view

* **Added by** `cbdd781a2` (2026-10-05) for ≤ 10 bits; `6f61ff0bd` (2026-11-10): "a lossy series … tries WebCodecs over 10
  bits too … WebCodecs is the default route and dav1d follows only a refusal".
* **Measured by** `docs/client/evidence/decode-speed-of-the-optimal-quality-picture.md:107–122` (Chromium 153, 4-core host,
  15 rounds, t-intervals): W÷Hp 1.24–1.74 at 1×, **1.16–1.58** at 4× `cores: 1` (upper bounds to 1.66); "D ÷ Hp
  (dav1d-WASM): 1.86–2.89 on every stream and throttle" (*measured*). WebCodecs is faster on every stream, one capped core
  included (*derived*: W's highest upper bound 1.66 < D's floor 1.86).
* **The case the skeptic missed:** the "near tie" (138 against 141 ms, `copying-a-frame-out-of-the-decoder.md:230`) is each
  route's own before/after of the copy change, unpaired across routes (the skeptic says so); the paired protocol says
  otherwise. On Android, AV1 hardware decoders are reachable only through WebCodecs, never through dav1d-WASM (*theory*).
* **What broke before:** dav1d alone was the route before 2026-10-05; no defect, a speed choice.
* **Mark: defence holds** on every host measured; M15 on a phone confirms or flips it.

### 8. The pool of three decoders on the AV1 view

* **Added by** `7b13f0991` (2026-09-16, "one downloader worker"), the per-decoder bound `2ca98869f`; no reason stated.
* **Measured by** `docs/ARCHITECTURE.md:1263–1268` on HTJ2K (*measured*, 4 cores, 7 rounds); DECSPEED (`docs/av1/queue.md`
  row 27): "dav1d-WASM threads do nothing untiled" (*measured*, lossless AV1).
* **The case the skeptic missed:** the view is coded untiled (`optimal.rs:84–86`: `--threads=1`, no `--tile-columns`), so on
  the dav1d route — every iPhone ("every AV1 frame on an iPhone goes to dav1d", `dav1d-fetched-on-need.md`), Firefox for
  Android, any refused layout — dav1d's threads do nothing and the pool is the only second core (*derived*). The HTJ2K pool
  is the same shape, a single-threaded WASM decoder: 1 508 → 899 → 723 ms. DECSPEED's "within −3 to +4 %" pitted the pool
  against threads **on 4-tile frames**, which the view is not.
* **What broke before:** `31e42be9b`, `2e16d8870`, `066f8b83c`, `426432c92` are respawn, port and double-decode guards one
  decoder needs too; only `55db3a367`, `49228e16a` are the pool's own.
* **Mark: defence holds** on the dav1d route (derived); on the WebCodecs route only the named experiment tells.

### 9. Prefetching dav1d while the session dials

* **Added by** `151c1d9d7` / `cc479887f` (2026-10-07): "the AV1 decoders loaded at init, not after the first item". COLDRTT
  (`docs/av1/queue.md:4607`): "−1.0 round trips through WebCodecs and −3.0 through dav1d" (*measured*).
* **The case:** the refusing device (every iPhone) gains the early fetch — but form (c) keeps it ("fetches dav1d at once on a
  refusal") and measured "(c) −128 ms" refused, "(c) −128.5 ms" accepted (`dav1d-fetched-on-need.md:44–47`).
* **Weak defence:** (c) is unbuilt and its rule (3) "not met" on its letter; neither makes (a) better than (c).
* **Mark: skeptic holds.**

### 10. The glue evaluated with `new Function`

* **Added by** `7b13f0991` (2026-09-16), before any pin. Reason, `wasm-glue.js:2`: "in a module worker, which has no
  importScripts". The pin (`80a7b8ac8`) came 2026-10-09, so "it makes the pin possible" is a later use.
* **Measured by** `docs/decode/README.md:718–720`: "the whole 22.9 → 13.1 ms fall in time to a ready decoder. The product
  does not get it" (*measured*, desktop headless). That fall needs the HTTP cache too, and the decoder's names are not
  content-hashed (l. 723), so an ES-module glue alone would not collect it (*derived*).
* **The case:** an ES-module glue loads in a module worker as well; `'unsafe-eval'` on every page has no answer here.
* **Mark: skeptic holds.**

### 11. The decoder builds pinned by sha256 at load

* **Added by** `80a7b8ac8` (2026-10-09): "the client loads the product's decoder builds, each checked against the manifest
  before it is instantiated".
* **Measured by** the mutant only ("a descriptor over another build's `.wasm` or glue is refused"). Cost: not measured.
* **The case the skeptic missed:** a mixed build is the present state. `docs/client/evidence/stale-client-code.md`: "Modules,
  workers and WASM are sent no `Cache-Control` at all … The new page then runs beside old modules … a mix of two builds"
  (*measured*, headless Chromium; seen on Chrome for Android 2026-11-22). The skeptic's replacement (option 2, versioned
  URLs) is "the owner's call", unbuilt. Until then the pin turns a glue and WASM from two deploys into a named refusal
  rather than whatever the mismatched pair does (*theory*).
* **Conceded:** the documented ≥ 6.0.2 bypass; the manifest is itself served without `Cache-Control`.
* **Mark: defence holds** until versioned URLs ship; then the skeptic's replacement is right.

### 12. The JS range pass

* **Added by** `7b13f0991` (2026-09-16); `043c50e95` (2026-09-25) "decoder.js skips its pass where the decoder supplies one"
  made it the stand-in's path only.
* **The case:** parity compares the packed range with this pass ("its packed range identical to the JS pass") — a lab oracle.
* **Mark: skeptic holds.**

### 13. Our own OpenJPH build

* **Added by** `80a7b8ac8` (2026-10-09, the decoder builds).
* **Measured by** README:290–295 (*measured*, headless Chromium 141, 4 cores, g512, 10 rounds Williams-ordered, every frame
  exact): cold ask ×0.715 (10/10) at 1×, **×0.732 (10/10) at 4×**, fill ×0.927 (9/10); by series README:1335–1343:
  projections ×0.70 (10/10), synthesized 2D ×0.74 (9/10), full-field ×0.83 (10/10).
* **The case the skeptic missed:** the cold ask is the exact series' first diagnostic frame after a jump; the gain holds under
  the 4× throttle 10/10, largest on mammography sizes. `decodeLevel` exists only in the wrapper. The PSS point is right
  ("reserved more than touched").
* **Conceded:** parity is not in the gate though the doc says it "should run in CI".
* **Mark: defence holds.**

### 14. The two-pass paint

* **Added by** `e37b25ac4` (2026-10-08): "a WebGL2 painter … equal to a CPU reference at every 1:1 cell; the 1:1 check in
  the gate".
* **Measured by** SwiftShader only (210.9 ms new frame, 97.1 window change at 4096×3072; *measured*).
* **The case the skeptic missed:** pan and zoom on a held frame run pass 2 only (one filtered fetch a display pixel); a
  one-pass pays four fetches and four table lookups a display pixel on every pan or zoom (*theory*). On a phone the display
  (≈3 Mpx) is smaller than a DBT slice (8.5 Mpx) or FFDM (13.6 Mpx), so one pass wins new frames and window drags (*theory*).
  Which gesture binds a reader is unmeasured; a one-pass also owes its own 1:1 exactness proof.
* **Mark: only an experiment tells** — one-pass wins if ≤ two-pass on pan and faster on window drag.

### 15. The frame store's 256 MiB

* **Added by** `4cc8df2b3` (2026-11-23): "The view holds 256 MiB of decoded frames by default … the farthest frame goes
  first and is asked again on return, as before".
* **Measured by:** the bound's need — "a cine past the window piled shared frames to 5.0–9.7 GB in 90 s"
  (`transferred-buffer-per-frame.md:84`, *measured*, container). The figure: "**Assumed**" (`what-a-view-asks-for.md:152`).
* **The case the skeptic missed:** with the frame cache on (default, `docs/defaults.md:174`) an evicted frame is re-read
  from it (`downloader.js:706`), so a smaller window costs a cache read and a decode (~138 ms a DBT frame, *measured*,
  container), not the link — cheaper than the skeptic says. A 2560×3328 16-bit slice is ~17 MB: 256 MiB holds ~15 of a
  50-slice volume (*derived*).
* **Mark: only an experiment tells.**

### L1–L4, one line each

* **L1 GL start deferred** (`view-worker.js:93`): "A task later, so the dial has been posted"; buys nothing under
  `dialled: true` (`frame-store-owner.md:226`). **Skeptic holds.**
* **L2 `PROGRESS_MS`**: fewer page tasks on a busy page is theory only. **Skeptic holds.**
* **L3 depth cut** (rule `6f61ff0bd`): without it a 12-bit DBT never reaches WebCodecs ("headless Chromium refuses a 12-bit
  stored-form unit at decode", `6f61ff0bd`). Its bytes claim is mixed (below). **Defence holds with row 7.**
* **L4 level decode**: `level.test.mjs` is absent from `gate.sh:154–161` (checked). **Skeptic holds** on the gate gap.

### K1. The check's second decode

* **Added with** the check (`decoder.js:29` points to `adr/exactness-in-production.md` §2).
* **The case:** `integrity-model.md:300–301`: for a deterministic decoder, engine or processor fault a second decode "mends
  only on another decoder"; a re-ask "cannot" (*derived*). Withholding at once leaves that frame *NOT EXACT* on every
  step. Its ×2.1–2.3 is paid only on a mismatch.
* **Mark: defence holds.**

### K2. `STALL_MS` 2000

* **Added by** `687ebc7b0` (2026-10-04): "a stalled unit flushed after 2 s".
* **The case:** the 4× trip (`docs/av1/README.md:1716`) was a **lossless** 10-bit series at "up to 2.8–3.2 s" a frame. View
  frames: 124–147 ms (container, README:2186), 133–135 ms on one Android phone (`fill-bound-on-phone.md`, *measured*):
  ≥ 13× under the bound (*derived*).
* **Mark: defence holds** for the view.

## Numbers corrected

| Where (page, row) | Said | Correct | Source quoted |
| --- | --- | --- | --- |
| row 1, Benefit / Experiment | at 1× it loses (+3.5 %); DECODE-OVERLAP-MEASURE owed | +3.5 % is one decoder; at three decoders the fill is −15 %, −12 %, −19 % at 1×; the row ran 2026-11-25 | `DECODE-OVERLAP-MEASURE/findings.md`: "fill \| −15 % `a1`, −12 % `b1`, −19 % `c1`; per round 0.76–0.93" |
| row 2, Cost | `228a59f5f` a defect of the settle | the commit that added the fence, fixing the `read` settle's wrong verdict | `228a59f5f`: "Firefox's busy-page draw wait was our one-pixel read; a fence settles a paint on both engines" |
| row 4 | "no product series reaches them" | the product ingest writes split and colour under `--codec av1` | `from_dicom.py:5`: "`[--codec htj2k\|av1\|auto]`" |
| row 7, Benefit | "nearly a tie" at the default | paired across routes, WebCodecs is faster on every stream, one capped core included | `decode-speed-…-picture.md`: `cores: 1` W÷Hp "1.16 … 1.58"; "D ÷ Hp (dav1d-WASM): 1.86–2.89 on every stream and throttle" |
| row 8, What it misses | DECSPEED: every arm "within −3 to +4 %" of three decoders | that compared arms on **4-tile** frames; the view is untiled | `docs/av1/queue.md` row 27: "dav1d-WASM threads do nothing untiled, and with 4 tile columns … × 3 threads" |
| row 10, Benefit | it makes the pin possible | added three weeks before the pin, for a module worker | `wasm-glue.js:2`: "in a module worker, which has no importScripts" |
| row 15, replacement | "a step over held frames would wait on the link" | with the cache on it waits on a cache read and a decode | `downloader.js:706`: "`if (cache?.has(index)) return read(index, rec);`" |
| one line, depth cut | "6–8 % fewer bytes at Q 8" | right at Q 8; at Q 24 the cut is more bytes | `payload-format.md:461–466`: "At Q 24 the cut is 1.12–1.28 times the 12-bit view's bytes … more, not fewer" |
| the defence's own evidence | `docs/decode/README.md:2207`: "Whether a phone … is DECODE-OVERLAP-MEASURE's" | the row ran; its result is missing from `docs/` | as row 1 |

Checked and right: +3.5 % and −21.5 % (README:2200–2201); "+39 ms" (README:2196); 1 508 / 899 / 723 ms (ARCHITECTURE:1263);
−19.2 [−20.9…−16.0], −10.8, −3.2 (README:565–567); ×0.715, ×0.927, 157.4 → 21.7 MB, 246 → 239 MB (README:290–295); "1.4–1.9×
… median 1.55, 32/32" (README:2383); 138 / 141 ms (copying…:230); (b) +192.5, (c) −128.5 / −128 (dav1d-fetched-on-need:44–47);
+26 / +67 ms (queue.md:4607, which adds "1/6 rounds", "0/10"); 22.9 → 13.1 ms (README:719); "Assumed" (what-a-view-asks-for:152);
108.4 MB (README:477); 5.0–9.7 GB; 2–3 of 16 (av1/README:1716); the CSP line (template:53); `decoders: 1` (viewer.js:367);
"Nothing has been measured on a phone" (README:3307).
