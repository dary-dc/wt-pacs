state: done
started: 2026-12-25 21:02 UTC
heartbeat: 2026-12-25 21:12 UTC
by: EdFV33Mo
outputs: claude/computer-native-reasons 0f00d6127, PR 926

## Resume

2026-12-25 21:11 UTC: Page pushed 0f00d6127 on claude/computer-native-reasons; next: gate steps, scratch merge line-doc size check, draft PR into claude/app-docs-gather, done
2026-12-25 21:05 UTC: Inputs read (app-on-computers, channels-desktop at f424c0e11, native-quic-on-wifi at 048c515a2, display.md, decision.md §7); file counts taken at aa62b4f8d; framework and browser sources being fetched; next: write docs/app/evidence/computer-native-reasons.md
2026-12-25 21:03 UTC: Branch claude/computer-native-reasons made from claude/app-docs-gather aa62b4f8d, pushed. Reading inputs; next: write docs/app/evidence/computer-native-reasons.md
2026-12-25 21:02 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: `docs/app/evidence/computer-native-reasons.md` on `claude/computer-native-reasons` 0f00d6127, draft PR 926 into `claude/app-docs-gather`. Read only, nothing run. Sources fetched 2026-12-25; 7 checked word for word.
Verdict (theory, provisional on COMPUTER-RECEIVE-COST, still running): no reason stands that a browser cannot meet for a group of readers we can name, so the browser stays on computers.
(1) One product: the page, decoders, painter, server ends and WebSocket are one codebase in every form. The browser's WebTransport (993 client lines plus the server's HTTP/3 layer) is kept anyway as the way back, so a browser on computers adds only Firefox to the tests. An app on computers adds a shell, signing, installers and updates on three systems.
(2) Tauri 2, Flutter, Compose Multiplatform and Qt 6 cover all five systems officially. Only Tauri and Qt also carry our page in a web view on all five.
(3) Transport: only batched receive above ~1 Gbit/s on Windows and macOS might stand (on paper). That needs a native transport.
(4) Wider vectors: WebAssembly SIMD is 128-bit only; native AVX2 decoding is unmeasured, so it is an open decoder question. Cores: the 3-decoder cap is ours, not the browser's. 10-bit grey: open, and it starts in our 8-bit painter in any form. Calibration read, mmap and a cache in a place we choose: true but no need shown. Launch from a RIS and telemetry: not reasons.
Corrected in place: app-on-computers.md's "page does not run on Linux". The page has not needed shared memory since ad333f40f; on WebKitGTK it would take the WebSocket (theory).
Nothing to fix in the product: no defect or waste found.
Gate: --quick stops at its prerequisites (WASM client build missing). Run alone, the link check (same 3 unresolved as the base), the comment budget and the line-doc size pass. CI did not run.
For the owner: keeping the browser on computers costs no new code. Three things could reopen it: the running receive-cost test, a faster native decoder on desktop processors, and true 10-bit grey on medical displays.
