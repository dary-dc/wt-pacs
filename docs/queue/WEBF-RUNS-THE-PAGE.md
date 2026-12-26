state: done
started: 2026-12-26 17:57 UTC
heartbeat: 2026-12-26 18:03 UTC
by: UGs7d5iZ
outputs: claude/webf-runs-the-page, 3a6d489ce, PR 1013

## Resume

2026-12-26 18:02 UTC: Pushed b8305a36a: docs/app/evidence/webf-runs-the-page.md on claude/webf-runs-the-page. Next: README.md line 143, docs/lines/app.md, draft PR into claude/app-docs-gather, gate, done.
2026-12-26 17:57 UTC: Claimed; branch claude/webf-runs-the-page from origin/claude/which-toolkits-run-our-page (ef3b0ed79), not pushed yet. Source: pub.dev archive webf-0.24.27 (sha256 783b528a…) in scratchpad; github repo unreachable from this session. Next: read source for P1-P10, write docs/app/evidence/webf-runs-the-page.md.
2026-12-26 17:57 UTC: claimed. Next: the brief.

## Result

Done: `docs/app/evidence/webf-runs-the-page.md` on `claude/webf-runs-the-page` (`3a6d489ce`), draft PR 1013 into `claude/app-docs-gather`; read, nothing run.
* Source: `webf` 0.24.27 from pub.dev (Dart as source; the C++ bridge and QuickJS read by the names in their binaries, the bridge's source not in the package; its GitHub repository was not reachable from this session).
* Not in WebF, either phone: Worker, OffscreenCanvas, WebGL, WebAssembly, VideoDecoder, WebTransport, origin private files, IndexedDB, crypto, sendBeacon, Fullscreen. So P2 to P5 and P10 do not run; P7 is fetch and a WebSocket that sends strings only; P8 is localStorage.
* Screens in part: touch events, not pointer events, no setPointerCapture; no range input; env(safe-area-inset-*) and @starting-style not applied. viewer.js stops at load on crypto.randomUUID() (derived).
* A Flutter widget can be a DOM element (WidgetElement), so a texture can sit among its elements: route B's form, with a second engine; ranked below route B in the web view (derived).
* Bytes Dart to script: a copy into native memory; native to Dart: a view.
* Licence: GPL-3.0; its exception covers paying subscribers only (quoted). Our MIT app would ship under GPL-3.0 with its source, or under WebF's commercial agreement.
* Runs unchanged by file: 1 009 code lines by their source, 1 254 if four screen modules' APIs hold; the trial's eight cases written.
* No defect or waste the reader, server or network pays for: nothing to fix.
* Gate: CI did not run; gate --quick --no-browser stops at prerequisites (WASM client unbuilt); line-doc size passes merged onto the target (12 284 bytes).
For the owner: WebF draws HTML and CSS itself but has none of our viewer's heavy parts (workers, WebAssembly, WebGL, video decoding, WebTransport), and our screens would need porting too. A plain web view runs all of it as is, so WebF ranks below it, and its free licence is the GPL. Owner decision only if WebF is kept: GPL the app or buy its licence.
