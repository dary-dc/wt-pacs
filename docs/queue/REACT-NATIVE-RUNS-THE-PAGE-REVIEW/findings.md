# REACT-NATIVE-RUNS-THE-PAGE-REVIEW: findings

Reviewed 2026-12-26 by a session that wrote none of the work (blind, `docs/queue-measure-2026-12-22.md` §Reviews and the
row's brief). Under review: `docs/app/evidence/react-native-runs-the-page.md` on `claude/react-native-runs-the-page`
`00fd1fae9`, draft PR 1011 into `claude/app-docs-gather`. Nothing was built or run here; nothing merged.

Fixtures: `client/` at `claude/release-v0` `2c2fc1849` (git archive); npm packages at their latest releases, fetched
2026-12-26 UTC: `react-native` 0.89.1, `react-native-worklets` 0.15.0, `react-native-nitro-modules` 0.37.2,
`react-native-webgpu` 0.30.0, `expo-gl` 58.0.4, `@shopify/react-native-skia` 2.14.0, `@callstack/polygen` 0.2.1;
Hermes at `main` and at tag `hermes-v260318099.0.9` (raw.githubusercontent.com); Nitro's `docs/docs/types/array-buffers.md`
at `main`. Not reached: Maven Central's Hermes Android archive (HTTP 429), GitHub's API for other repositories.

## What was checked and holds

* **Every line count of §1** recomputed by the page's rule (blank and `//`, `*`, `/*` lines dropped) at `2c2fc1849`:
  each of the 26 rows matches, and the sums 884 / 2 086 / 1 568 / 736 are exact (*read*).
* **Every browser call §1 names** found in its module by grep (*read*); the omitted files are lab-only (`viewer/crafted.mjs`,
  `one-port.mjs`, `client/telemetry/*.ts`, which `client/scripts/check_telemetry_absent.sh` keeps out of the product).
* **Versions and dates** of all seven libraries and React Native match the registry; each is the latest release.
* **Quotes checked in the sources**: worklets copies an `ArrayBuffer` between runtimes (`SerializableArrayBuffer.h`:
  `data_(arrayBuffer.data(rt), arrayBuffer.data(rt) + arrayBuffer.size(rt))`); worklets 0.15 supports RN 0.87–0.89
  (`compatibility.json`); Nitro's "zero-copy" and "owning … accessed from different Threads"; Nitro HybridObjects cross
  worklet runtimes as boxes (`src/worklets/installWorkletsSupport.ts`); `react-native-webgpu` `writeTexture` passes the
  `ArrayBuffer`'s pointer (`GPUQueue.cpp`: `_instance.WriteTexture(&dst, data->_data, data->_size, &layout, &sz);`, and
  `ArrayBuffer.h` wraps `arrayBuffer.data(runtime)` with no copy), `"r16uint"` → `R16Uint`, `androidMinSdkVersion` 26;
  `expo-gl` copies (`rawTypedArray` → `arrayBufferToVector`) and opens `kEAGLRenderingAPIOpenGLES3`; Polygen's
  "Exceptions 🟥", "Threads 🟥"; Hermes `main` has `TextEncoder.cpp` (200) and no `TextDecoder.cpp` (404).
* **The web-view drawing of §7** step by step at `2c2fc1849`: the downloader spawns each decoder (`downloader.js:868`),
  hands it coded bytes by transfer (`:862`), gives it a port (`:874`) whose other end goes to the view worker
  (`:902`, `consumer.js:111`); the decoder posts pixels on it, transferred (`decoder.js:67`). It holds.

## Blockers

**B1. The planner's runtime has not the globals §1's "unchanged" is measured against.** §1 defines *unchanged* as
"needs only what React Native 0.89.1's setup installs (timers, `requestAnimationFrame`, `performance`, …,
`structuredClone`, S1)", but §2, §7 and §9 put `controller.js`, `store.js`, `clock.js` and `consumer.js` on a
`react-native-worklets` **worker runtime**, which React Native's setup does not run on. What worklets 0.15.0 installs
there (*read*): `Common/cpp/worklets/WorkletRuntime/WorkletRuntimeDecorator.cpp` builds `performance` with `now` alone
(`jsi::Object performance(rt); performance.setProperty(rt, "now", …); rt.global().setProperty(rt, "performance",
performance);`); `src/initializers/initializers.native.ts` `initializeWorkletRuntime()` adds only
`installNetworking()` (`XMLHttpRequest`, `Blob`, `FileReader`, `FormData`, `DOMException`, `AbortController`,
`AbortSignal`, `WebSocket`, `whatwg-fetch`) and the timers. So on the page's own runtime:
`clock.js:4` `now = () => performance.timeOrigin + performance.now()` is `NaN` (*derived*), and every time the
controller keeps is wrong; `consumer.js:205` calls `structuredClone`, which is not there (*derived*). The earlier trial
the page cites for "ran untouched" measured exactly this kind of gap: `react-native-app.md` R1, "both stand-ins needed,
as predicted (`performance.timeOrigin`, `Promise.withResolvers` absent)". §1's row for `controller.js` quotes the trial
and leaves its stand-ins out. *Why a blocker:* the verdicts "unchanged" for `clock.js` (and through it `controller.js`)
and §9's refutation ("refuted if any of `controller.js`, `store.js`, `clock.js` or `presets.js` must change") are given
against the wrong runtime; the trial that follows is planned from them. *The simplest fix:* name the worker runtime's
globals in §1 (*read* from worklets as above), list the stand-ins the planner needs there (`performance.timeOrigin`,
`structuredClone`; `TextEncoder`/`TextDecoder` where a module there uses them) as lines installed at the runtime's
start, not changes to our files, and let §9 count them as the earlier trial did.

**B2. The frame's way drawn in §7 has no downloader, while §1 and §The answer count it as running.** §1 puts
`downloader.js` (890), `cache.js` (91), `frame-session.ts` (278), `wire.ts` (29) and `ws-session.ts` (56) among the
2 086 lines that "run with a seam replaced"; §2 leaves open whether the plan of asks runs "on a second worker runtime
over the Rust session" or "is `client/native`'s, in Rust"; §7's drawing shows only the second: coded frames go from
Rust QUIC straight to native decoder threads and only "index, state" reach the runtime, so none of those modules is on
the drawn way (*read* against §2). In the second form those lines are dropped, as `react-native-app.md` found
("Not run: `downloader.js`, `consumer.js`, `cache.js` … because the bytes stay in Rust"), and the 2 086 is about 1 340
lower (*derived*). *Why a blocker:* the brief asks for the thread drawing checked step by step, and the page's headline
numbers rest on a form it does not draw. *The simplest fix:* pick one form for the count and the drawing (or give the
count of each form) and, for the downloader-on-a-runtime form, draw it: coded bytes by handle into the runtime,
its asks back to Rust, the decoders as native calls, and which runtime the cache's writes are on.

## Minors (no fix row for these alone; the fix row takes them)

* **m1. The Hermes read is not the Hermes shipped.** React Native 0.89.1 names its Hermes in the package:
  `sdks/.hermesv1version` = `hermes-v260318099.0.9` (`hermes-compiler` 260318099.0.9). At that tag: `doc/Features.md`
  lists classes and "Public and Private Instance Fields" as supported and ES modules as "Intentionally Excluded";
  `lib/InternalJavaScript/01-Promise.js` has `core.withResolvers`; `lib/VM/JSLib/TextEncoder.cpp` is 404 and
  `GlobalObject.cpp` creates no `TextEncoder` (Hermes `main`'s does, `createTextEncoderConstructor`). So S4 and S6 read
  the legacy engine, the Fixtures' "Which Hermes … **not read**" could be read, and `TextEncoder` is absent in the
  shipped engine (*read*), which moves `dial-link.js`, `wire.ts` and `cache.js` (it too uses `TextEncoder`, not named).
* **m2. Skia is ruled out on a missing format.** `ColorType.ts` at 2.14.0 also has `RGBA_F32` ("C float for red, green,
  blue, alpha"), which holds every 16-bit integer exactly (*theory*: a float's 24-bit significand), at 16 bytes a pixel
  against 2. Skia is then possible at 8× the upload, not ruled out; the page's choice does not move.
* **m3. `react-native-webgpu`'s frame wait stops the planner.** Its `src/animationFrame.ts` goes on past the quoted
  line: "On a worklet runtime of your own, the runtime waits on its thread for the next frame of the display (the rest of
  the current frame at most), then runs them. Nothing else runs on the runtime during that wait." §7 puts the paint call
  on the planner's runtime, so the consumer's messages wait behind each frame (*derived*). Its own `devDependencies`
  pin `react-native-worklets` 0.13.1 (peer `>=0.7.2`); 0.15 with it is not documented.
* **m4. `paint.wgsl` is not quite the page's contract.** `client/native/src/paint.rs:181` paints 1–8-bit unsigned (1 or 3
  components) and 9–16-bit (signed by an offset table); `paint-worker.js:70` also paints 8-bit signed (`R8I`), which
  `paint.rs` refuses. §4's "the same contract" needs that exception.
* **m5. `presets.js` asks for storage.** Its row says "nothing"; `presetOf`, `chosen` and `choosePreset` default to
  `globalThis.localStorage` (`presets.js:19,28,37`). It runs unchanged because the store is a parameter and a missing one
  is caught (the device's choice then forgotten); the row should say so.
* **m6. Polygen's red cell is not our build's exceptions.** `inside.sh:47` builds OpenJPH with `-fexceptions` and
  `--bind`: Emscripten's JavaScript-based exceptions and Embind's glue, not the WebAssembly exception-handling proposal
  Polygen's table marks (*theory* from Emscripten's flags). The verdict holds through the glue; SIMD is not in Polygen's
  table at all.
* **m7. Counting.** `viewer.js` has 23 `addEventListener` and `on…=` uses, not 15 (*read*, the same grep rule); the
  screens' HTML and CSS (`index.html` 134 lines, about 90 of them its style; `list.html` 46) are not in the 1 568 written anew.

## Verdict

Two blockers: **fix rows appended** (REACT-NATIVE-RUNS-THE-PAGE-FIX and its review), not ready to merge. The page's main
answer (React Native runs the planner, not the browser side; a new app sharing a JavaScript core) is not contradicted
by anything read here; B1 adds stand-ins under the planner and B2 moves the shared count, both before the trial.
