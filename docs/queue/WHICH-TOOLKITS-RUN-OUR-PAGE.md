state: done
started: 2026-12-26 17:38 UTC
heartbeat: 2026-12-26 17:45 UTC
by: iAhYjV43
outputs: claude/which-toolkits-run-our-page, ef3b0ed79, PR 1010

## Resume

2026-12-26 17:43 UTC: evidence page pushed 71afb24c2; next: README pointer, line doc, append WEBF rows on ledger, draft PR into claude/app-docs-gather, gate
2026-12-26 17:39 UTC: branch claude/which-toolkits-run-our-page made from claude/app-docs-gather 863b412e6, nothing written yet; next: read sources per toolkit, write docs/app/evidence/which-toolkits-run-our-page.md
2026-12-26 17:38 UTC: claimed. Next: the brief.

## Result

Done: `docs/app/evidence/which-toolkits-run-our-page.md` on `claude/which-toolkits-run-our-page` (`ef3b0ed79`), draft PR 1010 into `claude/app-docs-gather`; theory from official pages, nothing run.
* Runs the page itself: on Android only GeckoView and WPE's view (Servo not stable); none on the iPhone (other engines only for EU browser apps).
* Runs part: React Native, Expo, NativeScript, Lynx, Valdi, Node.js on phones, engines alone run the planner only (about 1 325 of 6 022 code lines); workers, WASM, WebGL2, WebCodecs, WebTransport, OPFS replaced natively: route C. WebF runs DOM, CSS, fetch and WebSockets itself; Workers, WebGL, WASM not documented: at best route B.
* WASM in an app's own engine on iOS: interpreted (WAMR, wasm3, Pulley) or compiled before shipping (wasm2c, Polygen), never at run time (JSC's developers; Apple's JIT entitlement only for BrowserEngineKit).
* Packs it: Capacitor, Cordova, Ionic, Tauri, Expo DOM components, MAUI HybridWebView and Blazor Hybrid, every web-view plugin.
* Appended: WEBF-RUNS-THE-PAGE, its trial, and both reviews. React Native's queued study and trial already cover the rest of its class.
* No defect or waste found the reader, server or network pays for: nothing to fix.
* Gate: CI did not run; `scripts/gate.sh --quick --no-browser` stops at its prerequisites here (the WASM client unbuilt, building it fetches tools); the line-doc size step passes, `check_links.py` has 4 unresolved, all already on the base.
