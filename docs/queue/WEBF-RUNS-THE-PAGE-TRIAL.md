state: done
started: 2026-12-27 02:50 UTC
heartbeat: 2026-12-27 03:41 UTC
by: oyuVeJTv
outputs: claude/webf-runs-the-page 2a74475502, PR 1013

## Resume

2026-12-27 03:41 UTC: 2a74475502 pushed: §6 Results, app README line, line doc; scratch merge onto claude/app-docs-gather clean, line docs within; next: PR 1013 body, gate log, ledger.py done
2026-12-27 03:26 UTC: Runs 1-2 rows committed (runs/52047931555, runs/52049234462). b2d6df1017 pushed: run 52050445792 adds WebF's touch area; next: download it, commit rows, write §6 Results in docs/app/evidence/webf-runs-the-page.md, line doc, PR 1013 body
2026-12-27 03:14 UTC: Run 1 (52047931555) rows committed: over HTTP the viewer throws ReferenceError Worker at view.js:25 via viewer.js:59 on both; from assets its static imports fail. 36cf82ad80 pushed (probe after layout, page text, adb swipe, series list); run 52049234462 running; next: download it, write §6 in docs/app/evidence/webf-runs-the-page.md
2026-12-27 03:02 UTC: 1b4f45108b pushed (compile fix); run 52047931555 webf-page running; next: read its jobs, download artifacts webf-page-ios/-android, write §6
2026-12-27 02:57 UTC: 6d153b71d8 pushed: lab/shells/webf-page and .github/workflows/webf-page.yml on claude/webf-runs-the-page; next: read run webf-page (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/webf-runs-the-page), fix, then download artifacts and write §6 Results
2026-12-27 02:51 UTC: Claimed 02:52; reading WebF 0.24.27's Dart API, then lab/shells/webf-page (Flutter app, probe page, run scripts) and .github/workflows/webf-page.yml on claude/webf-runs-the-page
2026-12-27 02:50 UTC: claimed. Next: the brief.

## Result

Done. `lab/shells/webf-page` (a Flutter app with WebF 0.24.27, Flutter 3.41.9, debug) and the new workflow `.github/workflows/webf-page.yml` ran §5's cases on an Android emulator (API 36 x86_64) and an iOS 18.6 simulator (iPhone 16): runs 52047931555, 52049234462, 52050445792, eight pages each, rows under `lab/shells/webf-page/runs/`; behaviour only.
Results in `docs/app/evidence/webf-runs-the-page.md` §6 (`2a74475502`, PR 1013 updated):
- Over HTTP the viewer throws `ReferenceError: 'Worker' is not defined` at `view/view.js:25` from `viewer.js:59`, both links, both phones, as predicted. Every API case as predicted (no Worker, WebAssembly, OffscreenCanvas, WebTransport, VideoDecoder, crypto; WebGL2 null; URL.canParse, replaceChildren, insertCell absent); the list shows "error: not a function"; the range input is a blank box; no safe-area inset; a Flutter widget draws in the DOM; a WebSocket binary message is an ArrayBuffer even with no binaryType set.
- New: from the app's files the page never reaches line 59 (WebF resolves a nested absolute import from `assets:` as `/assets:/…`; fetch has no `assets:` scheme).
- New: touch events reach script only inside WebF's `<webf-toucharea>`, never on a plain element; never a pointer event.
- Misses: Android over HTTP, runs 2 and 3, its drags came before the page's listeners. A Texture was not tried (a widget stood in).
Verdict unchanged: below route B in the web view; nothing to do in the product (the route is not taken).
Gate: CI's gate did not run (PR not into release-v0); the local gate stops at prerequisites (wasm-pack absent, not installed). Comment budget ok, line docs within on the merge onto `claude/app-docs-gather`; link and personal-path hits pre-exist in other files.
For the owner: WebF ran our viewer just as its code reading said, stopping where it starts its background worker; it also cannot open our page from files inside the app, and only passes finger touches to our code inside its own special element. WebF stays ranked below keeping our page in the web view.
