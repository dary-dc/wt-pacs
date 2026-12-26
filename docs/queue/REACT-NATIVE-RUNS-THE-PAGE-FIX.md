state: done
started: 2026-12-26 18:08 UTC
heartbeat: 2026-12-26 18:15 UTC
by: VN1xV33h
outputs: claude/react-native-runs-the-page, 001db8eed, PR 1011

## Resume

2026-12-26 18:15 UTC: pushed 001db8eed (page, README row, line doc under size on the merge onto claude/app-docs-gather); running scripts/gate.sh --quick --no-browser --brief --log /tmp/wt-ledger/docs/queue/REACT-NATIVE-RUNS-THE-PAGE-FIX/gate.log; then result and ledger.py done
2026-12-26 18:14 UTC: page corrected at 2517264da (pushed, PR 1011); next: line doc docs/lines/app.md, line-doc size check merged onto claude/app-docs-gather in scratch, gate, result
2026-12-26 18:10 UTC: sources read (worklets 0.15.0, RN 0.89.1, Hermes hermes-v260318099.0.9, webgpu 0.30.0, skia 2.14.0, client at 2c2fc1849) in scratch; next: edit docs/app/evidence/react-native-runs-the-page.md on claude/react-native-runs-the-page (B1, B2 count per form + drawing, m1-m7), commit, push
2026-12-26 18:08 UTC: claimed; next: fetch worklets 0.15.0, Hermes tag hermes-v260318099.0.9, RN 0.89.1 sources; correct docs/app/evidence/react-native-runs-the-page.md on claude/react-native-runs-the-page per REACT-NATIVE-RUNS-THE-PAGE-REVIEW/findings.md
2026-12-26 18:08 UTC: claimed. Next: the brief.

## Result

Done: `docs/app/evidence/react-native-runs-the-page.md` on `claude/react-native-runs-the-page` corrected in place (2517264da; README row and line doc 05f719533, 001db8eed), draft PR 1011 into `claude/app-docs-gather`; reading only, nothing run.
B1: "unchanged" now measured against each module's runtime. The worklets 0.15.0 worker runtime's globals quoted from `WorkletRuntimeDecorator.cpp`, `initializers.native.ts`, `networking/install.ts` (S15): `performance` with `now` alone, timers, rAF, networking; no `timeOrigin`, `structuredClone`, `URL`. Stand-ins named as lines at the runtime's start (`performance.timeOrigin`, `structuredClone`, form A `TextEncoder`/`TextDecoder`, `Promise.withResolvers` only if the runtime's Promise is not Hermes's: not read); R1's stand-ins quoted in `controller.js`'s row; §9 counts stand-ins.
B2: a count for each form, and form A drawn (§7, three drawings). A: unchanged 767, seam 2 006, anew 1 568, dropped 933; B (the trial's): 738, 628, 1 568, 2 340; each sums to 5 274 (recomputed).
Found while fixing, applied: `av1-payload.js`, `av1-frame.js`, `frame-buffer.js`, `av1-probe.js` (197 lines) are imported only by the decoder glue that §3 makes native; moved from unchanged to dropped. For the fix's review to check.
m1: shipped Hermes `hermes-v260318099.0.9` read (S4, S6): classes and private fields supported, no TextEncoder/TextDecoder, no WebAssembly global (not found); m2 Skia `RGBA_F32` possible at 8x the upload; m3 webgpu's frame wait quoted whole; m4 R8I exception; m5 presets' storage; m6 Polygen's exceptions; m7 23 listeners, HTML/CSS not counted. A §Corrections table lists each.
Fixtures: client at 2c2fc1849; npm packages react-native 0.89.1, react-native-worklets 0.15.0, react-native-webgpu 0.30.0, @shopify/react-native-skia 2.14.0; Hermes files at the tag by raw.githubusercontent.com. Limits: nothing built or run; no phone, emulator or simulator.
Gate: `scripts/gate.sh --quick --no-browser` stopped at prerequisites (no built WASM transport client in this container; building it fetches tools, not done); line-doc size step run on a scratch merge onto `claude/app-docs-gather`: 12 257 bytes, within. CI did not run.
In plain words: the review was right on both counts. The planner runs on a separate React Native thread that lacks a few browser basics (a clock origin, a copy function, text encoding), so it runs as it is only with three or four small lines set up first, as the earlier trial also needed. And how much of our code keeps working depends on who plans the downloads: about 2 000 more lines if our JavaScript does, about 600 if the Rust does, which is the form the trial will build. The page's verdict does not move: React Native makes a new app sharing our planner, not our page without a web view.
