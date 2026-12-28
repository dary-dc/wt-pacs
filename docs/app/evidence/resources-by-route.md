# Where an app's memory, processor time and battery go, by route

Question: can a phone afford the page kept inside an app, and which of the page's costs could we remove? Written
2026-12-24 by a session that wrote neither the routes page nor the emulator run. **Theory**: nothing here was built or
run. Every number is labelled *measured* (with its run), *read* (from our code at `claude/release-v0` `c5089e005` and the
trial branches it names), *source* (a vendor's page, quoted verbatim in §Sources) or *derived* (arithmetic on those).
What is not known is said.

## In plain words

On the emulator, the app that keeps our page, with its QUIC outside the phone (below), used about twice the memory of the Compose app (*since 2026-12-27*: with our QUIC inside the app, on one S23, a third more: [`../README.md`](../README.md) §Results). **Both held the same frames**:
the whole series, 218 MiB. The gap is the web engine. Its second process holds about 270 MiB besides the frames at the
peak of the fill, and about half of that is gone once the fill ends. Three WebAssembly decoders keep their memory for
good, where Compose has one native decoder. Copies wait in memory to be written to the cache. And the engine has a base
cost. The decoders are not what costs the processor time either. Decoding the 56 frames took about a tenth of the
page's time (*derived*). The rest goes to starting a second engine and running the page in it.

Three things from the emulator do not carry over to a phone:

* **Paint.** The emulator draws on the computer it runs on, so no number counts the paint for any route.
* **The network part.** On the emulator, the page kept's QUIC ran outside the phone. In the product it runs inside the
  app.
* **The decoder.** A phone's processor is Arm. On Arm, our WebAssembly decoder has SIMD and the native one has none,
  which helps the page.

The memory ratio also depends on the series. The page keeps at most 256 MiB of frames. The Compose trial keeps every
frame. On a large series, then, Compose holds more than the page, and the ratio drops below 1. That compares two memory
budgets, not two families.

What can kill each route is the bigger difference:

* **On iOS**, the page's frames live in WebKit's process. Apple documents no limit for that process, and an app can
  neither read it nor raise it. In a native app the frames sit in the app's own process, whose limit the app can read
  and, on some models, raise.
* **On Android**, the system kills the web view's renderer on its own when memory runs short. The app has to catch that,
  or it is killed too.

Some of the page's cost can go with the page kept, each change a few lines:

* let the decoders' memory go once the fill ends;
* write the cache as frames arrive;
* take the frame budget from the app.

Battery: the screen and the radio cost every route the same for the same bytes. The routes differ in the start and the
fill, a few processor-seconds a study, and are equal at rest (*measured*: none of them used the processor once the fill
was over).

## The decision this serves

| Finding | Leads to |
| --- | --- |
| The page's extra cost is mostly fixed (an engine) and transient (a fill), not per frame | the page kept stays a candidate on Android on cost; §6's removals are worth building before a phone judges it |
| On iOS the frames' process has no readable limit | the page kept on iOS stands on a phone's kill test (§7), not on a ratio |
| The ratio depends on the frames each arm holds | the phone cell compares memory other than frames, or holds both arms to one budget (§7, §Defects) |

## The fixtures every number here rests on

`dbts_a1`: 56 frames of 1142 × 1785, 12 of 16 bits, so 2 bytes a sample (`docs/FIXTURES.md`). That is 4 076 940 B, or
3.89 MiB, a frame and **217.7 MiB** for the series decoded. Coded as HTJ2K it is **67 812 443 B, 64.67 MiB**: 56 frames
of 1 060 862 to 1 263 767 B, 1.21 MB on average, the 8 largest 9.64 MiB (*read* from the index of the `dbts_a1.sbnd` the
run served, its `demo-series` artifact; `docs/av1/snr-preview.md` §3 gives the same bytes). The emulator, its WebView 133, the runner and the arms are those of
[`client-cost-emulated.md`](client-cost-emulated.md), run 51510052099, which is **unreviewed**. Its raw rows give each
process's PSS and processor ticks every 2 s (`CLK_TCK` 100). Medians below are over its 7 rounds.

## 1. Where every megabyte is

### On the emulator, K (the page kept) against C (Compose), MiB, median of 7 rounds (*measured* per process)

| process | K at peak | K after | C at peak | C after |
| --- | ---: | ---: | ---: | ---: |
| the app's own | 110.3 | 110.6 | 317.9 | 317.7 |
| the web view's renderer | 489.0 | 357.4 | — | — |
| the provider's `webview_apk` and `webview_service` | 23.8 | 23.8 | — | — |
| sum (the run's median of sums) | 627.9 | 496.2 | 317.9 | 317.7 |

### The parts

| part | K: where, and MiB | C: where, and MiB | known how |
| --- | --- | --- | --- |
| decoded frames held | renderer, the view worker's store: 56 × 3.89 = **217.7**. The budget is 256 MiB (`VIEW_MEMORY`, `controller.js`), more than the series, so every frame is held | app, the trial's `Store::new(frame_bytes × count)`: **217.7**. The whole series, with no budget (`lab/compose-app/core/src/lib.rs`, `claude/app-trial-compose` `91cd4ac4e`) | read, derived |
| coded frames waiting for the cache | renderer, the downloader: up to the series' coded bytes (**≤ 64.7**). The cache writes to disk "never during a fill" (`downloader.js`, `cache.js`) | none in the trial | read |
| coded frames on the way to a decoder | the ring, `decoders × perDecoder + 2` = 8 frames: **~9.2**, ≤ 9.6 (the 8 largest) | jobs `DEPTH` 8 + decoded channel 2: ~9.2 + 7.8 = **~17.0** | read, derived |
| decoders' working memory | 3 WebAssembly heaps (`min(3, cores)`, 4 cores). Each starts at 4 MB and grows to about 3.5 MB + under 3× the frame, **≤ 16 each, ≤ 48**, and never shrinks | 1 decoder. Its `Vec<i32>` is 4 × P = **7.8**, kept for good. OpenJPH's own buffers: not known, freed after each frame | read; growth from `docs/decode/README.md` §What decoding actually demands (*measured*, desktop) |
| a worker's own engine | 5 workers (view, downloader, 3 decoders): ~2.6 each before decoding, **~13** | threads of one process, not counted apart | *measured* on desktop Chrome, `docs/decode/README.md` §What a decoder worker costs |
| transport | in the relay **on the runner, not in the emulator** (§Defects D2). In the product, a native part in the app | quinn's receive credit, **≤ 15** (`Windows::default`) | read |
| the page's remaining transient at the fill's peak | renderer: 131.6 fall once the fill ends, less the cache's ≤ 64.7 and the ring's ≤ 9.6, leaves **≥ ~57 not known by part**. Candidates: link chunks not yet collected (≤ 64.7), the WebGL transfer buffers. The cheapest measurement is a heap reading (`measureUserAgentSpecificMemory`) at the peak | none: C's PSS falls < 3 % | measured total; parts not known |
| the engine at rest | renderer after the visit, less frames, heaps and workers: 357.4 − 217.7 − 48 − 13 = **≥ ~79** (the heaps' 48 is a bound, so this is a floor). The provider's two processes: **23.8** | — | derived; not known by part |
| the app process | 110.3: ART, the WebView's browser side loaded into the app (its compositor and GPU thread), the OkHttp link | 317.9 − 217.7 = **100.2**: ART, Compose, the Rust core (scratch, transport, channels above) and wgpu | measured; not known by part |

**Checked against the totals** (*derived*). K − C at peak should equal (the renderer less frames) + the provider + (K's
app − C's non-frame part). That is 271.3 + 23.8 + 10.1 = **305.2 MiB**, against the run's 627.9 − 317.9 = **310.0**. After
the visit: 139.7 + 23.8 + 10.6 = 174.1, against 178.5. Both gaps are **under 5 MiB**, the difference between a sum of
medians and a median of sums. Of the renderer's 489.0 at peak, the parts read from the code come to 353.0 MiB at most:
frames 217.7, cache ≤ 64.7, heaps ≤ 48, ring ≤ 9.6, workers 13. The other 136.0 MiB or more is ≥ ~57 of the fill's
transient and ≥ ~79 of the renderer at rest. Those are measured as wholes and **not known by part**. So is each app process's own 100–110 MiB.

### Each route family, for the same series (theory, phones apart)

| family | where the frames are | the engine at rest | decoders | what is not known |
| --- | --- | --- | --- | --- |
| the page kept, Android (K-a to K-e) | the WebView renderer, a separate sandboxed process (*source* 3h′), 256 MiB at most | the renderer's ~79 + the app's ~110 + the provider's 24 (emulator, *measured*) | WebAssembly in the renderer, 3 heaps that never shrink | the renderer's base on a phone |
| the page kept, iOS (K-b) | WKWebView's web content process (*source* 2a) | not measured | WebAssembly. Safari has SIMD from 16.4 (*source* 4d); a WKWebView statement: not found (4f) | everything. No iOS number exists |
| React Native | the Rust core, in the app | Hermes, "decreased memory usage … when compared to JavaScriptCore" (*source* 6e). No MB given | native, as C | Hermes's base |
| Flutter | the Rust core, in the app | the Dart VM and Impeller, the default on iOS and on Android API 29+ (*source* 6c). Runtime MB: not found (6d) | native | the engine's base |
| Compose | the Rust core, in the app | ART and Compose: inside C's 100.2 (*measured*, emulator) | native | Compose on iOS (Kotlin/Native and Skia) |
| full Rust | the Rust core, in the app | a Rust toolkit and wgpu. Not run | native | all of it |

**So** (*derived*): every family without a web view holds the frames, the decoders and the transport in one process. They
differ only by their UI runtime's base, which is measured for Compose alone. The page kept adds a second engine. On the
emulator that engine is ≥ ~79 MiB at rest, 131.6 MiB more during a fill (≥ ~57 of it not known by part), and three
heaps instead of one.

## 2. Where every millisecond of processor time is

### The emulator's processor time, ticks of 10 ms, median (*measured* per process, from the samples)

| | K: app | K: renderer | K: provider | K: sum | C: app | B: Chrome, GPU, renderer, zygote |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| at the first sample with the app, ~2.2 s into the launch | 305–326 | 80–113 | — | | 207–347 when sampled | |
| at the visit's end | 454 | 320 | 20 | **766** (748–786) | **443** (425–461) | 317 + 108 + 326 + 9 = **760** |
| the last 14 s, at rest | 0–2 a round, for all four K processes | | | | **0** | **~40** in 5 of 7 rounds, Chrome under DevTools |

These ticks are counted from the process's start (§Defects D1). Counted that way, **K ÷ C is 1.71 × (1.65–1.80)** and
B ÷ C is 1.73 × (1.68–1.75) (*derived* from the committed samples). The run's 1.73 × (1.65–3.56) carries C's "two
values". Those come from the cost script, not from C.

### Per frame, by step (*derived* unless marked)

| step | the page kept | no web view | known how |
| --- | --- | --- | --- |
| receive and decrypt | the native part's QUIC (in the product; on the runner in this trial) | the Rust core's quinn | not measured on a client. The server's QUIC is 5.8–14.6 × WebSocket's processor a MB (*measured*, `routes-compared.md` §3), a bound on its order only |
| the local link | one more copy of the coded bytes into the renderer. The message port took 3.52 ms a paced frame on one S23 (*measured*, *WA* §5.13). That is a wait, not processor time | none | measured wait; processor not measured |
| decode | WebAssembly, one thread a decoder, SIMD128. **14.7 ms a `dbts_a1` frame** on a cloud core (*measured*, `exact-unasked.md`), so 56 frames ≈ 82 ticks. On a phone's fast core 13–21 ms (premium) to 35–50 ms (entry), the device model scaled (*derived* there) | native OpenJPH, one decoder. On x86 its SSSE3/AVX2 kernels predict 1.1–1.5 × faster than WebAssembly (`docs/decode/README.md` P-ARM, *theory*), so ~55–75 ticks. **On Arm, OpenJPH has no SIMD** (*read*, the empty `OJPH_ARCH_ARM` dispatch): scalar is predicted 1.3–2.0 × the SSSE3 arm (§P-ARM). So a phone's native decode is 0.87–1.82 × the page's, 71–149 ticks (*derived*). The README's table of ports states the same prediction as "1.3–2.0× the browser's on the same phone", which would give 1.3–2.0 ×; §P-ARM is used here, since it names the arms | measured in WebAssembly only; native on Arm not measured |
| check (XXH3) and copy out of the heap | 228 MB hashed and copied once each | the same check and a narrowing copy (`decode.rs`) | not measured. Small beside decode (*theory*) |
| upload and paint | `texSubImage2D` R16UI in the view worker. The emulator's GL is "Android Emulator OpenGL ES Translator (Google SwiftShader)" (the page's own report), so its raster runs in the emulator on the runner, outside every counted process (*theory* from that name) | wgpu on the platform's surface; the same translator | not measured on any phone |
| at rest | ~0 (*measured*: 0–2 ticks in 14 s) | 0 (*measured*) | measured, emulator |

**So** (*derived*): decode is ~82 of K's 766 ticks and ~55–75 of C's 443. WebAssembly against native accounts for
**at most ~27 ticks, under a tenth, of the ~323-tick gap**. Most of the gap is the renderer's other ~238 ticks: the page's
start, its six JavaScript engines, the digests, the link's chunks. The provider's 20 ticks add to it. K's app process
(454 ticks, with no decode and no QUIC) costs about what all of C does (443).

## 3. Battery (theory)

* **The radio does not depend on the family.** It depends on the bytes and how they are spaced. Android: the radio stays
  at full power "for the duration of your transfer—plus an additional 5 seconds of tail time" (3G, *source* 7a). Apple:
  "Networking has a high fixed cost" (*source* 7b). The bytes sent per byte needed depend on the **transport** (*measured*
  at the server, `routes-compared.md` §3): WebSocket 1.04–1.10, raw QUIC 1.23–2.76, WebTransport 2.07–2.63, either
  QUIC with the bounded sender 1.06–1.14. Every family can use the bounded sender. The page's own WebTransport (K-f)
  without it receives up to about twice the bytes. Where the extra bytes are dropped, before or after the radio, is not
  known.
* **The processor** differs by family, at the start and in the fill only. Apple's own table: "10% CPU use 2x power draw
  over idle; 100% CPU use 10x" (*source* 7b″). On the emulator the page kept adds ~3.2 CPU-seconds a cold visit (766 −
  443 ticks), on x86 cores. At rest nothing differs (§2).
* **The screen** is the same on every route for the same reading time, and it is the largest share while a reader reads
  (*theory*; no source read gives a share).
* **So**: a study costs the page kept a few processor-seconds more to open, and nothing more to read. The radio's share
  follows the transport and its sender, not the family.

## 4. The emulator's 1.98 × and 1.73 ×, by parts, and what a phone changes

These are K's, the page with a Kotlin WebSocket and its QUIC on the runner (D2), not the page kept over our transport
in the app: that adds the second row of the table below (*corrected 2026-12-26*). *Since 2026-12-27*, the page kept
over our transport on one S23: 1.33 × Compose at peak, 1.83 × its processor ([`../README.md`](../README.md) §Results).

The by-parts arithmetic below is the raw reading; recomputed 2026-12-25 with other apps' processes out the ratios are 1.90 × at peak and 1.49 × after
([`client-cost-emulated.md`](client-cost-emulated.md) §Recomputed).

**1.98 × at peak** (raw) = (frames 217.7 + K's non-frame 410.2) ÷ (frames 217.7 + C's non-frame 100.2). K's 410.2 is the
median of the sums less the frames; the medians per process, the renderer's 271.3, the provider's 23.8 and the app's
110.3, sum to 405.4. Of the renderer's 271.3, 131.6 is the fill's transient (the cache's ≤ 64.7, the ring's ≤ 9.6,
≥ ~57 not known by part), ≤ 48 is heaps, ~13 is workers and ≥ ~79 is the engine at rest (§1). **1.56 × after** is the
same sum without the transient. **Outside the frames** the ratio is 4.1 × at peak and 2.78 × after (*derived*). The frames, equal in both
arms, dilute it.

**1.71 × processor**: the second engine's work (§2), not the decode.

What a phone would change (*theory*, each with its direction for K ÷ C):

| change | memory | processor |
| --- | --- | --- |
| the GPU does the paint, not the runner | GPU buffers may count to the process that owns the GL context: K's app (WebView's GPU thread in the app process) and C's app alike. Not known how `dumpsys meminfo` counts them on a given phone | the driver's processor time moves into counted processes in both arms. Probably close to neutral, not known |
| the native part's QUIC moves into K's app | + ≤ 15 MiB of receive credit to K (as C's quinn) | + K's receive and decrypt, which C already pays, so K ÷ C rises: by 33–272 ticks on 67.8 MB at the server's QUIC cost a MB (§7 R3) |
| Arm, not x86 | — | native OpenJPH loses its SIMD: C's decode rises 1.3–2.0 × (§2), the page's stays, and the gap narrows by up to the decode's share |
| 8 cores, not 4 | the same 3 decoders | the same |
| a larger series | **K's store stops at 256 MiB, the trial's C holds all of it.** `dbts_b1` decoded is 812.5 MiB, so the ratio falls below 1 (*derived*: K ≈ 410 + 244 + ~144 of larger heaps ≈ 800; C ≈ 100 + 812 + 26 of scratch ≈ 940 MiB; ~0.85 ×) | decode's share grows, so the ratio falls toward the decode ratio |

## 5. Which limits kill the app

* **iOS, the app.** Jetsam ends a process that crosses "the resident memory limit imposed by the system on all apps"
  (*source* 1d′). The app reads its room with `os_proc_available_memory()`, "the current memory limit minus the memory
  footprint of your app" (1b). It can ask more with `increased-memory-limit`, "only available on some device models"
  (1a). A limit in MB per device: not found (1f).
* **iOS, the web content process.** It is separate: "Web views use a separate process to render and manage web content"
  (2a). The app learns of its death after the fact, through `webViewWebContentProcessDidTerminate`. WebKit's source
  clamps the process's available memory "to the jetsam limit" (2b, *source* code). Apple states no figure; WebKit's
  own code ends the process at 2 GB on an iPhone, its comment giving jetsam's as "1.5GB (soft), 2GB (hard)"
  ([`route-a-downsides.md`](route-a-downsides.md) §1, *read*; *corrected 2026-12-27*: said no figure), and the app's
  call measures the app, not that process (`memory-that-follows-the-device.md` §1). **So** (*derived*): in the page kept
  on iOS, the frames, heaps and transient of §1 sit in a process whose limit can be neither read nor raised. In every
  other family they sit in the app, whose limit can be both.
* **Android, the renderer.** "WebView separates web content from your app's core functions across multiple processes (on
  low-RAM devices, it might fall back to a single process)" (3h). The system may stop it "to reclaim necessary memory"
  (3j′). Unless `onRenderProcessGone` returns true, the app "will … be killed if render process was killed by the
  system" (3j). Its priority is by default "the same priority as your app's main process" (3l′). The renderer's memory
  "is accounted for separately" from the app's `dumpsys meminfo` (3i).
* **Android, the app.** lmkd kills "the least essential processes" (3a), by `oom_adj_score` (3f′). The Java heap is capped
  (3f; `largeHeap` guarantees nothing, 3d), but frames in Rust or in the renderer are native memory, which "can
  silently grow to gigabytes" (8b′). That cap binds neither family. Android 17's Memory Limiter puts "a hard memory
  ceiling" on the package UID's cgroup (3g′): on a 4 GB phone 2 048 MiB visible, 1 024 MiB not visible (3g's table).
  Whether the isolated renderer, under a UID of its own, counts against it: **not found**. If it does not (*theory*),
  the page kept splits its memory over two ceilings, where a native app has one.
* **So, for `dbts_a1`** (*derived*): each route is under every documented ceiling read here by a factor of 3 or more on a
  4 GB Android phone, visible. What kills first is the device's total pressure (lmkd, jetsam), which no figure here
  measures.

## 6. What of the page's cost can be removed with the page kept

| removal | saving (*derived*, `dbts_a1` unless named) | code | what it costs |
| --- | --- | --- | --- |
| **end the decoder workers once nothing is owed**, and start them again on the next want (the lab's `startOnNeed` already starts them on need) | the 3 heaps that never shrink, ≤ 48 MiB, + ~13 of workers, after every fill. On `dbts_b1` up to ~200 MiB | ~10 lines in `downloader.js` | a WebAssembly start on the next ask (`docs/decode/README.md` §Warming the decoders measures it) |
| **write the cache as frames land**, not after the fill | up to the series' coded bytes at the peak: ≤ 64.7 MiB here, 107 MB on `dbts_b1` (`docs/av1/snr-preview.md` §3) | the `quiet()` wait in `cache.js` | disk writes during the fill. Why they were moved out: `cache-plan.md` §11.6 |
| **the frame budget from the host** (`memory-that-follows-the-device.md` §4) | none on a large phone. Below ~1.1 GB of room it is the difference between a smaller window and a kill | ~3 lines in `controller.js` and a field on the link | none in the browser. On iOS the host can pass only warnings |
| **one decoder after the first frame**, not three | 2 heaps and 2 workers: ≤ 32 + ~5 MiB | one constant | the fill's decode time where decode binds. On Wi-Fi the wire binds (`device-model.md` §1, *derived* there) |
| the fill's transient not known by part (≥ ~57 MiB) | not known until it is measured by part | — | the cheapest measurement is in §1 |

Not removable with the page kept: the renderer's base (≥ ~79), the provider's processes (24) and the WebView's browser
side in the app. That is at least about 100–210 MiB, the price of the family.

## 7. Predictions a phone sitting would refute

For the native phone plan's app cell (A3, in the work ledger), on `dbts_a1`, the
same three arms. Each prediction below is *theory*, and its bound is *derived*.

* **R1. Memory outside the frames.** K's PSS less 217.7 MiB, against C's the same way: **2.78–5.56 × at peak**. The
  emulator read 4.1 × (410.2 ÷ 100.2). The range is the emulator's less, then plus, the whole of the fill's transient
  (131.6 MiB), the upper end with the native part's receive credit (≤ 15) moved into K: (410.2 − 131.6) ÷ 100.2 and
  (410.2 + 131.6 + 15) ÷ 100.2 (*derived*). Refuted outside it. Over 5.56 × also **rules the page out on Android**, by
  choice: past it the phone's renderer holds a second fill's transient that no part of §1 accounts for, so §6's
  removals cannot be priced against it. Beside A3: with the frames, 5.56 × is 2.44 × (774.5 ÷ 317.9), under the cell's
  2.5 ×, which trips only past 5.76 × outside the frames on `dbts_a1`, so R1 is the stricter bound.
* **R2. The ratio as the cell reads it.** 1.6–2.5 × at peak. The cell's own bound, 2.5 ×, is kept.
* **R3. Processor.** K ÷ C **1.48–2.33 ×**, refuted outside it. From the emulator's 1.65–1.80 × over C's 443 ticks
  (*derived*): Arm adds 16–75 ticks to C's decode (82 × (s − 1) ÷ w, s 1.3–2.0 of §P-ARM, w 1.1–1.5 of WebAssembly
  against SSSE3), and the native part's QUIC adds 33–272 to K (67.8 MB at the server's 0.84–2.75 ms/MB times QUIC's
  5.8–14.6, `routes-compared.md` §3, a receiver taken to cost a sender's: *theory*, an order only). Low:
  (1.65 + 33 ÷ 443) ÷ (1 + 75 ÷ 443); high: (1.80 + 272 ÷ 443) ÷ (1 + 16 ÷ 443). Every term is taken to scale alike
  on a phone's cores (*theory*).
* **R4. At rest.** Under 1 % of one core for K and C. Refuted by any arm that keeps a core busy at rest.
* **R5. The renderer is lost** (`onRenderProcessGone`) on no round of `dbts_a1`. One loss refutes the page kept on this
  phone, as the cell writes.
* **R6. On the largest series**, K ÷ C below 1 while C's store holds the whole series. This is a prediction about the
  trial's budget, not about families: the cell must report memory less frames held (R1) there too, or hold both arms to
  256 MiB (§Defects D3).
* **iOS:** no prediction can be quantified. The bound is a kill: the page kept loses on iOS if WKWebView's process is
  ended at a study's peak on a phone where the Compose or Flutter app is not.

## Defects found, and their action

* **D1. The emulator run's processor ticks drop a process's launch when the first sample catches it.** `costs.py`
  subtracts the ticks every pid had in the first sample. In rounds 1 and 5 the cold-started Compose app was already in
  that sample, with 207 and 219 ticks, and in round 2 Chrome was. Those rounds' 252, 221 and 676 ticks are short by
  that much. That is C's "two-valued" processor time, which the page leaves unexplained. Re-derived from the committed
  samples: K ÷ C 1.71 × (1.65–1.80), not 1.73 × (1.65–3.56). The verdict P2 still holds.
* **D2. The run page says K's arm uses "the app's QUIC".** The shell's `serve.sh` runs QUIC in `loopback-relay` on the
  runner, reached over `adb reverse`, and `Carrier.kt` speaks WebSocket to it. K's counted processes therefore pay
  neither QUIC nor TLS, which C pays.
* **D3. The Compose trial's store holds the whole series**, where the page holds 256 MiB. On a series past 256 MiB the
  arms compare budgets.
* **Action**: a fix and its blind review, queued in the work ledger the same day. The fix counts
  ticks from each launched process's start, corrects §The arms, and bounds the trial's store at the page's 256 MiB (one
  line). D1 and D2 also go to the run's own blind review, which is still to run.

## Corrected 2026-12-24, after the blind review

* The coded size was 34 MB, from `switch-designs.md`'s per-cycle size, not this series: the bundle the run served holds
  67.8 MB. With it the cache's wait is ≤ 64.7 MiB (was ≤ 32.4), the ring ~9.2 (was ~4.6), C's ~17.0 (was ~12.4), and
  the transient not known by part ≥ ~57 (was ~99, which also left the ring in).
* R1's rule-out was "over 6 ×, or over 600 MiB", which its own derivation did not give (541.8 MiB is 5.4 ×) and which
  left 5–6 × neither predicted nor refuting. R1 now has one range and is refuted, and rules out, past its ends.
* R3 was "at most 1.71 ×, and 1.3–1.9 ×", refuted over an underived 2.2 ×; it now has one derived range. The QUIC row of
  §4 had its direction wrong: moving the receive into K raises K ÷ C.
* The sources' second home named all; it holds five. §4's 2.7 × is 2.78 ×, C's Arm decode 1.3–2.0 × (was 1.2–1.8 ×),
  the check's 10.4 is 10.6, the renderer's base and the transient are floors, and 410.2 is a median of sums.

## Fixtures and limits

* One series, `dbts_a1`, decoded 217.7 MiB. Other series are by arithmetic only.
* One emulator (Android 16 x86_64, WebView 133, 4 cores, 4 GB, `swiftshader_indirect`) on one runner. The run is
  unreviewed (D1–D3). Its process figures are PSS, which shares pages in proportion.
* Decode times are from a cloud core and the device model's ranges. Worker sizes and heap growth are from desktop
  Chrome. **No number here is a phone's.** No iOS number exists.
* The sources were read on 2026-12-24 and quoted verbatim. WebKit's is source code on `main`, read without a commit
  hash. Where a vendor states nothing, the page says "not found".

## Sources (read 2026-12-24, verbatim)

The quotes are cited above by number. Of them, 1a, 1b, 1d′, 2a and 3l′ are also in
[`../../client/evidence/raw/memory-window-by-device-sources.md`](../../client/evidence/raw/memory-window-by-device-sources.md)
§8–§9; this page is the home of the rest.

* 1a `developer.apple.com/documentation/bundleresources/entitlements/com.apple.developer.kernel.increased-memory-limit`:
  "An increased memory limit is only available on some device models. Call the os_proc_available_memory function to
  determine the amount of memory available."
* 1b `developer.apple.com/documentation/os/os_proc_available_memory`: "The returned value corresponds to the current memory
  limit minus the memory footprint of your app at the time of the function call."
* 1d′ `developer.apple.com/documentation/xcode/identifying-high-memory-use-with-jetsam-event-reports`: "`per-process-limit`:
  The process crossed the resident memory limit imposed by the system on all apps."
* 2a `developer.apple.com/documentation/webkit/wknavigationdelegate/webviewwebcontentprocessdidterminate(_:)`: "Web views
  use a separate process to render and manage web content."
* 2b `github.com/WebKit/WebKit/blob/main/Source/WebKit/UIProcess/Cocoa/WebProcessProxyCocoa.mm`: "Since availableMemory is
  clamped to the jetsam limit, a value this large likely means that the device doesn't impose a per-process jetsam
  limit on WebContent."
* 3a `source.android.com/docs/core/perf/lmkd`: "killing the least essential processes to keep the system performing at
  acceptable levels."
* 3d `developer.android.com/guide/topics/manifest/application-element`: "Enabling this also doesn't guarantee a fixed
  increase in available memory".
* 3f, 3f′ `developer.android.com/topic/performance/memory/manage-app-memory`: "Android sets a hard limit on the heap size
  allotted for each app."; "the lmkd (low memory killer daemon) terminates processes based on their oom_adj_score."
* 3g, 3g′ `source.android.com/docs/core/perf/memory-limiter`: "the platform specifies standard memory and swap limits in
  /system/etc/memory-limiter-config.xml across common physical RAM tiers"; "A hard memory ceiling applied to the package
  UID cgroup at 100% of the platform memory limit."
* 3h, 3h′, 8b′ `developer.android.com/develop/ui/views/layout/webapps/manage-webview-memory`: "On Android 8.0 (API level 26)
  and higher, WebView separates web content from your app's core functions across multiple processes (on low-RAM devices,
  it might fall back to a single process)"; "Isolated Renderer process: A separate sandboxed process
  (SandboxedProcessService)"; "native memory can silently grow to gigabytes."
* 3i `developer.android.com/topic/performance/memory/guide/webview-memory`: "The memory used by the renderer process is
  accounted for separately."
* 3j `developer.android.com/reference/android/webkit/WebViewClient#onRenderProcessGone(...)`: "application will crash if
  render process crashed, or be killed if render process was killed by the system."
* 3j′, 3l′ `developer.android.com/develop/ui/views/layout/webapps/managing-webview`: "the system stops the renderer to
  reclaim necessary memory"; "At this priority, the renderer has the same priority as your app's main process."
* 4a `usenix.org/conference/atc19/presentation/jangda` (peer-reviewed): "applications compiled to WebAssembly run slower
  by an average of 45% (Firefox) to 55% (Chrome)". This is SPEC CPU, not our decoder; ours is measured in §2.
* 4d `webkit.org/blog/13966/webkit-features-in-safari-16-4/`: "In WebAssembly, we've added support for 128-bit SIMD."
* 5b `github.com/WebAssembly/memory-control/.../Overview.md` (a proposal, not the spec): "WebAssembly memory can only grow
  and never shrink".
* 6c `docs.flutter.dev/perf/impeller`: "As of the 3.27 release, Impeller is the default rendering engine for both iOS and
  Android API 29+."
* 6e `reactnative.dev/docs/hermes`: "using Hermes will result in improved start-up time, decreased memory usage, and smaller
  app size when compared to JavaScriptCore."
* 7a `developer.android.com/develop/connectivity/network-ops/network-access-optimization`: "it will remain at full power
  for the duration of your transfer—plus an additional 5 seconds of tail time".
* 7b, 7b″ `developer.apple.com/library/archive/documentation/Performance/Conceptual/EnergyGuide-iOS/FundamentalConcepts.html`
  (archived): "Networking has a high fixed cost in iOS."; "10% CPU use 2x power draw over idle; 100% CPU use 10x power
  draw over idle".
* Not found: a WKWebView statement on SIMD or threads; a Flutter, Compose or WebView runtime size in MB; Apple's radio
  tail times; a per-device iOS limit in MB.
