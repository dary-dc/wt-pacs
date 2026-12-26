state: done
started: 2026-12-26 17:39 UTC
heartbeat: 2026-12-26 17:50 UTC
by: emE3p6uC
outputs: claude/react-native-runs-the-page, 00fd1fae9, PR 1011

## Resume

2026-12-26 17:49 UTC: 2026-12-26 17:49 UTC: page, README N-rn line and line doc pushed at 33088ac9c; next: gate --brief (log to the ledger), line-doc size on merged scratch tree, draft PR into claude/app-docs-gather, done
2026-12-26 17:44 UTC: 2026-12-26 17:44 UTC: sources read (Hermes wasm blog, worklets 0.15 docs, Nitro, Polygen, expo-gl 58 source, react-native-webgpu 0.30 source, RN Skia 2.14, RN 0.89.1 setup); next: write docs/app/evidence/react-native-runs-the-page.md, push, gate --quick, draft PR into claude/app-docs-gather
2026-12-26 17:40 UTC: 2026-12-26 17:45 UTC: claimed; branch claude/react-native-runs-the-page from claude/app-docs-gather pushed; next: scan client/ modules at release tip, read RN/Hermes docs, write docs/app/evidence/react-native-runs-the-page.md
2026-12-26 17:39 UTC: claimed. Next: the brief.

## Result

Done (*derived*, read and not run): `docs/app/evidence/react-native-runs-the-page.md` on `claude/react-native-runs-the-page` 00fd1fae9, draft PR 1011 into `claude/app-docs-gather`.
Of `client/`'s 5 274 product code lines (release tip 2c2fc1849, no comments, no blank lines, checks and lab harnesses left out): 884 run unchanged, 2 086 run with one browser seam replaced, 1 568 written anew, 736 dropped for our Rust.
Workers: worklets 0.15 worker runtimes (Bundle Mode) load the planner as it is; what crosses between runtimes is copied, so frames stay native and are passed as zero-copy handles (Nitro, JSI).
Decoder: Hermes's WebAssembly is a preview with no SIMD (all three of our builds use SIMD); Polygen has no exceptions support; Wasm3 has had no release since 2023. So the decoder is native, as in client/native.
Picture: expo-gl copies each upload and uses OpenGL ES, deprecated on iOS; react-native-webgpu has r16uint and takes our paint.wgsl; Skia has no 16-bit grey format. Controls: every screen is written again; React Strict DOM only carries React components.
Fixtures: documents and package sources fetched 2026-12-26; no build, emulator, simulator or phone. Gate: stopped at prerequisites (no wasm-pack in this container, and installing it is not allowed); docs steps run alone, pass; CI did not run.
No defect in our product found, so no fix row is needed.
For the owner, in plain words: React Native can run the part of our page that decides which frames to ask for and show, unchanged. It cannot run the browser machinery: helper threads, the SIMD WebAssembly decoders, WebGL in a worker, HTML and CSS. Each needs new code (native decoders, our Rust or a WebGPU painter, new screens). So React Native is not a way to keep our page without a web view. It is a new app that shares our planner with the browser's viewer. It has one JavaScript engine instead of two and no link for frames to cross, but its screens and painter are kept twice. The trial row checks this.
