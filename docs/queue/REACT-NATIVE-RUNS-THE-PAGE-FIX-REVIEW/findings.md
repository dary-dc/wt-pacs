# REACT-NATIVE-RUNS-THE-PAGE-FIX-REVIEW: findings

Reviewed 2026-12-26 by a session that wrote none of the work (blind, `docs/queue-measure-2026-12-22.md` §Reviews and the
row's brief: each finding's fix opened at its source; nothing else of the page changed; the sums recomputed). Under
review: `docs/app/evidence/react-native-runs-the-page.md`, `docs/app/README.md`, `docs/lines/app.md` on
`claude/react-native-runs-the-page` `001db8eed` (from `00fd1fae9`), draft PR 1011 into `claude/app-docs-gather`, against
`docs/queue/REACT-NATIVE-RUNS-THE-PAGE-REVIEW/findings.md`. Nothing built or run; nothing merged.

Fixtures: `client/` at `2c2fc1849` (git archive); npm tarballs fetched 2026-12-26 UTC: `react-native` 0.89.1,
`react-native-worklets` 0.15.0, `react-native-webgpu` 0.30.0, `@shopify/react-native-skia` 2.14.0; Hermes at tag
`hermes-v260318099.0.9` by raw.githubusercontent.com. Limits: sources read, nothing seen running; no phone, emulator or
simulator.

## Each fix at its source

* **B1 holds.** `WorkletRuntimeDecorator.cpp:209-220`: `jsi::Object performance(rt);`, one `setProperty(rt, "now", …)`,
  `rt.global().setProperty(rt, "performance", performance);` (*read*). `initializers.native.ts:183-195`
  `initializeWorkletRuntime()`: under `_WORKLETS_BUNDLE_MODE_ENABLED`, `installNetworking()` (and a dev-only lazy loader);
  `networking/install.ts:29-38` the eight `global.X ??= X;` lines and `require('whatwg-fetch')`;
  `runLoop/workletRuntime/setTimeout.ts:35` `globalThis.setTimeout = setTimeoutPolyfill`,
  `requestAnimationFramePolyfill.ts:103`; `WorkletRuntime.cpp:72` `makeHermesRuntime(config)`; no `structuredClone`,
  `timeOrigin` or URL set in `src/` or `Common/` (*not found*, grep). One premise the fix relied on and did not quote is
  now read: React Native's own setup does **not** run on a Bundle Mode worker runtime, though the whole bundle is
  loaded there: `ScriptLoader.h` `interceptEntryPoints`, "This is necessary to prevent running the App and React Native
  entry-points when evaluating the bundle." So the stand-ins are needed as the page says (*read*).
  The stand-in list is complete for the files it calls unchanged on that runtime: globals used by `controller.js`
  (`setTimeout`, `Promise.race`), `store.js` (`Promise.withResolvers`), `clock.js` (`performance.timeOrigin`, `.now`,
  `setTimeout`), `depth-cut.js`, `voi.js` (none), `wire.ts` (`TextEncoder`, `TextDecoder`, `DataView`) (*read*, grep);
  `consumer.js`'s six `URL` matches are strings in its option help, not calls. Quoted cells: `clock.js:4`,
  `consumer.js:205`, `cache.js:23`, `wire.ts:9,10`, `dial-link.js:18` each say what the page quotes.
* **B2 holds.** §The answer and §1 give a count per form; §7 draws form A (runtime 2: downloader and cache by handle,
  asks back to Rust, decode as a native call; runtime 1: consumer, controller, store) and form B; §2 names both.
* **Sums recomputed** from §1's rows: A unchanged 409+95+35+29+2+56+61+29+51 = 767; changed
  121+141+213+890+91+278+56+63+153 = 2 006; anew 79+59+231+235+94+870 = 1 568; dropped 8+189+736 = 933; total 5 274.
  B: 767−29 = 738; 2 006−(890+91+278+56+63) = 628; dropped 933+1 407 = 2 340; total 5 274. All exact (*derived*).
  Recounted by the page's rule at `2c2fc1849`: `frame-buffer.js`+`av1-probe.js` 8, `av1-payload.js`+`av1-frame.js` 189,
  `wire.ts` 29, `dial-link.js` 51 (*read*).
* **The fix's own move (197 lines dropped) holds**: imports at `2c2fc1849` (*read*): `av1-payload.js` by `av1.js`,
  `av1-dav1d.js`, `av1-webcodecs.js`; `av1-frame.js` by `av1.js`; `av1-probe.js` by `av1-webcodecs.js`;
  `frame-buffer.js` by `decoder.js`, `htj2k.js`, `av1-frame.js`. `list.js:70,74` and `head.js:49` name them only as
  strings of files to preload.
* **m1 holds**: `sdks/.hermesv1version` = `hermes-v260318099.0.9`, `package.json:164` `"hermes-compiler":
  "260318099.0.9"`, and the pods (`react_native_pods.rb:136` `ENV['RCT_HERMES_V1_ENABLED'] = '1'`) and Android
  (`build.gradle.kts:85`) take that file; at the tag `TextEncoder.cpp` and `TextDecoder.cpp` 404; `GlobalObject.cpp`
  names none of `TextEncoder`, `TextDecoder`, `structuredClone`, `WebAssembly`; `01-Promise.js:403`
  `core.withResolvers = function () {`; `Features.md:17,34,61` as quoted (*read*).
* **m2** `ColorType.ts:20` `RGBA_F32` as quoted; the enum's list as §4 gives it; `ImageFactory.ts:96` `MakeImage(info,
  data: SkData, bytesPerRow)`; 16 bytes against 2 is 8× (*derived*). **m3** `animationFrame.ts:35-37` quoted whole;
  `devDependencies` 0.13.1, `peerDependencies` `>=0.7.2`. **m4** `paint-worker.js:70` `gl.R8I`; `paint.rs:181-184`
  as quoted. **m5** `presets.js:19,28,37` `storage = globalThis.localStorage`. **m6** `inside.sh:47` `-fexceptions`.
  **m7** `viewer.js`: 15 `addEventListener`, 8 `.on…=` (7 lines, one with two), 33 `document`; `index.html` 134 lines,
  89 inside `<style>`; `list.html` 46, 24 (*read*).
* **Nothing else of the page changed** but what the findings moved: a word diff `00fd1fae9..001db8eed` shows each
  change tied to B1, B2, the 197-line move or m1–m7, the head's correction note, §Corrections and §In plain words (the
  numbers only). `README.md`'s row and `docs/lines/app.md`'s entry carry the new counts. Merged in a scratch tree onto
  `claude/app-docs-gather` `863b412e6`: clean; every line doc within 12 288 bytes (`app.md` 12 257).

## Minors (no fix row; for the row that gathers minors)

* **n1. A "not read" that can be read.** §1, `store.js`'s row and §Fixtures leave open whether the worker runtime's
  `Promise` is Hermes's own. At the tag Hermes's `RuntimeConfig.h` has no flag for its `Promise` (`ES6Promise` is
  gone; `MicrotaskQueue` remains), the `Promise` comes from `lib/InternalJavaScript/01-Promise.js` with
  `withResolvers`, and React Native's setup, which could replace it, does not run there (`ScriptLoader.h` above), so
  `Promise.withResolvers` is present and the conditional stand-in falls away (*read*; not seen running).
* **n2. Form B's 738 counts `voi.js` (56)**, which §1's own row says runs "not with our Rust painter"; §7's form B
  draws "wgpu or Dawn". With the Rust painter B keeps 682 (*derived*); with `react-native-webgpu`, the trial's (§9), 738
  holds. One clause would say so.
* **n3.** §3's Polygen cell cites `inside.sh:47` for `-fexceptions` and `--bind`; `--bind` is at `inside.sh:44`.
* **n4.** `frame-buffer.js`'s row lists `htj2k.js` among the glue §3 makes native, while §1 keeps `htj2k.js` (changed)
  in form A. Its only use of `frameBuffer` is in `decodeFrame` (`htj2k.js:71`), the part that becomes the native call,
  so the verdict holds; the reason reads better as that.
* **n5.** §Corrections lists neither m5 (`presets.js`'s storage) nor m7's uncounted HTML and CSS, though §1 and §5
  correct both.

## Verdict

No blocker. **ready to merge: claude/react-native-runs-the-page, 001db8eed.** Not merged by this row (its brief). Each
fix holds at its source, the sums are exact, nothing outside the findings changed, and the one premise the fix left
unquoted (React Native's setup not run on the worker runtime) is now read and confirms it. Gate not run: this row
pushes to no code branch; CI did not run for this row.
