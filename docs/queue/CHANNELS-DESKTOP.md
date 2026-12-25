state: done
started: 2026-12-25 13:14 UTC
heartbeat: 2026-12-25 13:23 UTC
by: foryrwQc
outputs: claude/channels-desktop 627525365, PR 875

## Plan

Decides: which desktop shell lets one core serve phones and computers, and what each channel costs a frame (the brief).
1. Read `routes-without-a-link.md` (§7 the model) and `features-by-route.md` on `claude/page-native-channels`, and the
   three sibling channel pages, so nothing they hold is repeated and the frame (columns, labels) is theirs.
2. One section a shell, simplest first by what our code writes: Electron, WebView2, WKWebView on macOS, CEF, Tauri,
   Qt (WebEngine, and Qt Quick with no web view), Compose for desktop. Each channel: who starts it, direction, binary or
   text, event or waiting call, threads and processes, copies counted from the source, frame or gestures only,
   oldest version, state, what our code writes on each side. Every cell from a vendor page or source line, quoted;
   "not found" where no line says it does not exist.
3. A table of shells by channel, then: which carry a decoded frame with no copy through a script; which share a core
   with the phone routes (the same Rust or C core, a web view the phone routes also use); pros, cons and needs.
4. Labels: read, theory; nothing measured on this row (no desktop run is in the brief). Nothing ruled out.
5. Pointer in `docs/app/README.md`, line doc `docs/lines/app.md`; draft PR into `claude/page-native-channels`;
   scratch merge and the gate's line-doc size step; owner's paragraph, 20 lines at most.

## Resume

2026-12-25 13:22 UTC: 14:20: page pushed, claude/channels-desktop f4b72f186 (docs/app/evidence/channels-desktop.md, README pointer, line doc). Next: gate, line-doc size step, draft PR into claude/page-native-channels, done.
2026-12-25 13:17 UTC: 13:45: sources fetched for Electron, WebView2, WKWebView macOS, CEF (scratch only). Next: Tauri desktop, Qt, Compose desktop, then write docs/app/evidence/channels-desktop.md on claude/channels-desktop from claude/page-native-channels.
2026-12-25 13:14 UTC: claimed. Next: the brief.

## Result

done 2026-12-25: `docs/app/evidence/channels-desktop.md` on `claude/channels-desktop` 627525365, draft PR 875 into `claude/page-native-channels`; read and theory, nothing run.
Shells: Electron, WebView2, WKWebView (macOS), CEF, Tauri desktop, Qt (WebEngine, Quick), Compose for desktop; every cell quoted from vendor pages or sources pinned to a commit (D0–D36).
Three ways give a frame to the page's script with no copy, each at a price: CEF's V8 backing store in the renderer (API 14600), Electron's addon in an unsandboxed renderer, WebView2's shared buffer (main frame only, not a worker). Every other channel: ≥ 2 copies (theory).
WKWebView on macOS has iOS's channels, with macOS version numbers. GPU handles across the page boundary (Electron `sharedTexture`, Experimental; CEF off-screen paint) carry colour only.
One core for phones and computers: Tauri alone shares both the page and the Rust core on five systems, at ≥ 2 copies a frame; Compose and Qt Quick share the Rust core under native screens.
No defect or waste in the product found: nothing to fix.
The gate did not run here (the WASM client build `client/transport/wasm/pkg` is missing; log in `docs/queue/CHANNELS-DESKTOP/gate.log`). The line-doc size step and the comment budget were run by hand: both pass. The branch merges cleanly onto its target. CI did not run.
