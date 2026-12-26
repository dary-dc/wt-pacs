state: done
started: 2026-12-26 18:18 UTC
heartbeat: 2026-12-26 18:23 UTC
by: Qqms6Sj9
outputs: claude/which-toolkits-run-our-page, 37119c864, PR 1010

## Resume

2026-12-26 18:22 UTC: Fix pushed: claude/which-toolkits-run-our-page 819f24539 (PR 1010). Next: scratch-merge onto claude/app-docs-gather, gate line-doc size and comment budget, then done
2026-12-26 18:20 UTC: Sources read (Cefrium cef-android README: CEF 8127, Chromium 158.0.8127.108, min API 29, early validation; Hermes Wasm preview; JavaScriptEngine WebView; Valdi FAQ; NativeScript 9/9.1; nodejs-mobile 18.20.4; Lynx; Ekioh Flow). Next: edit docs/app/evidence/which-toolkits-run-our-page.md in place, commit, push to claude/which-toolkits-run-our-page
2026-12-26 18:18 UTC: x
2026-12-26 18:18 UTC: Claimed; reading findings and the page on claude/which-toolkits-run-our-page ef3b0ed79; next: read sources for B1 (Cefrium), M1 (Hermes), M2, then edit the page in place, one commit on PR 1010
2026-12-26 18:18 UTC: claimed. Next: the brief.

## Result

Done: `docs/app/evidence/which-toolkits-run-our-page.md` corrected in place on `claude/which-toolkits-run-our-page` at `37119c864` (PR 1010, three commits from `819f24539`); theory, nothing run; sources re-opened 2026-12-26 through a summarising fetcher.
B1: Cefrium kept (CEF branch 8127, Chromium 158.0.8127.108, API 29 up, pre-1.0, Android only; WebTransport by hashes not documented by it, upstream Chromium has it: *derived*); a row in §3.2, the class "runs it itself" on Android, §5, §2.2's CEF drop corrected; §6: no reading row (the system WebView already meets the needs; refuted if one proves missing there). Ekioh Flow weighed, not kept (WebAssembly, WebTransport not stated; licence by enquiry).
B2: the left modules named by file (planner `store.js`, `clock.js`, `controller.js` with its lab hook unloaded; wire framing; pure decode and paint helpers; telemetry's rows; three screen helpers); the line count removed.
M1 Hermes' WebAssembly preview (interpreted, no SIMD) in §3.1 and the answer. M2 JavaScriptEngine's features are the installed WebView's; Node.js on phones moved to the packers with a Node side (Node 18.20.4). M3 n10, n14, n25, n28, n32, n35 placed in §1, a P10 column, §3's "all met" qualified. M4 NativeScript and Valdi P1 read, WebF P6 made ND, Flutter/Compose/MAUI X restated as W. m1–m5 applied.
Checks: `check_links.py` clean for the page, comment budget, line-doc size on a scratch merge into `claude/app-docs-gather`. `scripts/gate.sh` could not run here (the WASM client's build is missing in this container); CI did not run.
Left for the gathering row (minor): `docs/app/README.md` line 138 still quotes "1 118 lines ... 207 over host globals" (outside this row's page).
For the owner: the review found two real slips. On Android an app can carry its own full Chromium engine (Cefrium, a young project), which this page had missed; it runs our page whole, but the phone's own browser view already does that, so it buys only a fixed engine version at a large size, and nothing on an iPhone. And the "fifth of our code" left in a React Native-style app was the wrong count; the page now names the files that are left: the planner and small helpers. No other conclusion moved.
