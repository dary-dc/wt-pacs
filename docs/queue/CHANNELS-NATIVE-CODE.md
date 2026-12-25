state: done
started: 2026-12-25 05:40 UTC
heartbeat: 2026-12-25 05:51 UTC
by: gARCfKXW
outputs: claude/channels-native-code fb983b7d9, PR 864

## Plan

Decides nothing alone: it fills the native routes' cells of the channel table CHANNELS-JOINED merges. Read, not run.
1. Read `routes-without-a-link.md` and `features-by-route.md` (and *WA* §5.7–5.11, §9.3) to cite, not repeat.
2. Read our side: `client/native` and the trials' bindings (`claude/app-trial-compose`, others) for what we write each side.
3. Fetch the vendors' pages and source lines: (1) JNI arrays and `ByteBuffer`, `@CriticalNative`, attach from a native
   thread, UniFFI, Swift's C interop, cinterop, C ABI callbacks; (2) Android and iOS surfaces, their gray formats;
   (3) MediaCodec / VideoToolbox outputs; quote each cell, else "not found".
4. Write `docs/app/evidence/channels-native-code.md`: one table a part, every cell labelled read/source/theory;
   (4) by `client/` module, what each route writes again; fixtures and limits; plain words, 20 lines.
5. Check against the rules (no names, labels), gate's doc steps on the merged tree, draft PR into
   `claude/page-native-channels`, line doc, done.

## Resume

2026-12-25 05:50 UTC: page pushed (44a2841a9) and line doc; next: gate on the branch, draft PR into claude/page-native-channels, done
2026-12-25 05:45 UTC: iOS sources in; Android and Rust-binding sources being read; our code read (compose trial: UniFFI over JNA + one JNI call for Surface; iOS Kotlin->Swift->UniFFI; R16Uint texture, RGBA8 surface). Next: write docs/app/evidence/channels-native-code.md on claude/channels-native-code
2026-12-25 05:42 UTC: 05:55 plan pushed; branch claude/channels-native-code from claude/page-native-channels 230602b40; reading sources and our code; next: write docs/app/evidence/channels-native-code.md
2026-12-25 05:40 UTC: claimed. Next: the brief.

## Result

Done 12-25: `docs/app/evidence/channels-native-code.md` on `claude/channels-native-code` (fb983b7d9), draft PR 864 into `claude/page-native-channels`; read and theory, nothing run; 33 sources quoted (fetched 12-25), our code at 230602b40.
* App language to core: no frame crosses into Kotlin or Swift in the trial (index, JSON state, events by a waiting call). JNI's forms quoted with ART's source (Elements copies, Critical pins); UniFFI copies a `Vec<u8>` about 2–3 times a way (its source), borrows `&[u8]` foreign → Rust only; JNA's interface mapping "~10X" custom JNI, direct mapping (UniFFI from 0.30) "near" it; Swift's C import zero-copy; cinterop Beta, `staticLibraries` Experimental. No call cost measured.
* Core to screen: no surface on either system takes gray (`CAMetalLayer`'s list; wgpu's Vulkan and Metal surface maps); 16-bit gray is a texture, `R16Uint` the one both promise (Android's Vulkan baseline requires nothing of `R16_UNORM`), which our painter already uses. `AHardwareBuffer` `R_16` from API 35, `R_12` 37; `CVPixelBuffer` `OneComponent16/12`; wgpu imports neither natively.
* Hardware decode: HTJ2K not found on either; AV1 hardware (Android 14 handhelds, A17 Pro) is 4:2:0 up to 10 bits, not our gray payload; decode stays software.
* Written again: the screens on all four routes, the planner if the browser's is kept; bindings: 1, 1, 2 (Kotlin Multiplatform), 0 (full Rust).
* No defect or waste the reader pays is shown, so no fix row: the one copy that could go (wgpu's staging upload) is unmeasured theory, and the trial's JNA binding is a lab choice.
* Gate: `scripts/gate.sh` stopped at its prerequisites (the WASM client not built; building it would install a toolchain target, not done); links, personal paths and line-doc sizes checked by hand, green bar 3 links missing on `docs/cloud-queue.md` already. CI did not run.
