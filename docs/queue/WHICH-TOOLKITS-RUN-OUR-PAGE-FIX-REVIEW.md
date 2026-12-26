state: done
started: 2026-12-26 18:32 UTC
heartbeat: 2026-12-26 18:36 UTC
by: 7iYMjVtM
outputs: docs/queue/WHICH-TOOLKITS-RUN-OUR-PAGE-FIX-REVIEW/findings.md; ready to merge claude/which-toolkits-run-our-page 37119c864, PR 1010

## Resume

2026-12-26 18:34 UTC: B2 and M3 checked in repo (by-file.md, controller.js:513-514, store.js:102, downloader.js:933, features-by-route n10-n35); C1, C2, H2, A2 re-opened and hold; next: K1, M2, M3, N2, N3, V2, Y2, Y3, W1, W2
2026-12-26 18:33 UTC: Claimed; reading the fix ef3b0ed79..37119c864 on claude/which-toolkits-run-our-page against findings B1-B2, M1-M4, m1-m5; next: open each source
2026-12-26 18:32 UTC: claimed. Next: the brief.

## Result

Done: ready to merge: `claude/which-toolkits-run-our-page`, `37119c864` (draft PR 1010 into `claude/app-docs-gather`; not merged). Theory, nothing run.
Blind: every fix of B1, B2, M1–M4 and m1–m5 opened at its source (Cefrium's site and README, Ekioh's page, Hermes' post, Android's JavaScriptEngine guide, nodejs-mobile's releases, Node 18's globals, NativeScript 9 and 9.1, Valdi's FAQ, Lynx's WebAssembly and `<webview>` pages, WebF's two pages; in the repository `by-file.md`, `features-by-route.md`, `controller.js:513–514`, `store.js:102`, `downloader.js:933`): each holds.
Nothing else of the page changed; the two classes that moved (Node.js on phones to the packers, Cefrium into "runs it itself" on Android) each rest on a quoted source.
Minors only, for the gathering row (no fix row): a Cefrium commit date (12-23 against 12-24 read), Lynx's iOS "Unknown" table not found in the page's text, NativeScript's `import.meta` line, and carried from before the fix: `docs/app/README.md` line 138's old count and queue row names in the page's §6. `docs/queue/WHICH-TOOLKITS-RUN-OUR-PAGE-FIX-REVIEW/findings.md`.
Checks on a scratch merge onto `claude/app-docs-gather`: no conflict, comment budget ok, line docs within size, links as the base (4 old ones elsewhere). `scripts/gate.sh` stops at its prerequisites here (no WASM build); CI did not run. `docs/lines/app.md` left as is so the reviewed commit stays the one to merge; its "review owed" clause is for the merge.
For the owner: the corrections the first review asked for are all made and each one matches what its source says today. The page now counts an Android app carrying its own Chromium (Cefrium) and says what it would buy (a fixed engine, at a large size, nothing on iPhone), names the small part of our code a React Native-style app would keep, and moves Node.js for phones among the tools that just show our page in the phone's browser view. It can be merged.
