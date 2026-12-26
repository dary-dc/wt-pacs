state: done
started: 2026-12-26 18:18 UTC
heartbeat: 2026-12-26 18:24 UTC
by: 9sSbvcx7
outputs: claude/how-the-app-is-stacked, 5b6a61451, PR 1016

## Resume

2026-12-26 18:23 UTC: Page pushed: claude/how-the-app-is-stacked 5b6a61451 (docs/app/how-the-app-is-stacked.md, glossary 4 terms, README pointer, line doc); next: gate on the branch, draft PR into claude/app-docs-gather, ledger done
2026-12-26 18:18 UTC: Claimed 18:20; branch claude/how-the-app-is-stacked from claude/app-docs-gather 863b412e6, nothing pushed yet; next: read pieces-of-work.md (claude/app-pieces-of-work), which-toolkits-run-our-page.md (claude/which-toolkits-run-our-page), shell-react-native page and the three reviews' findings, write docs/app/how-the-app-is-stacked.md
2026-12-26 18:18 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: `docs/app/how-the-app-is-stacked.md` on `claude/how-the-app-is-stacked` at `5b6a61451`, draft PR 1016 into `claude/app-docs-gather` (`863b412e6`, the branch's base, so the merge is clean). Read, not run.
What it holds: what an app is (process, main thread, what the system may do to it); toolkits by who draws the button (Swift/Kotlin, Compose, Flutter, React Native, MAUI); a web view as an engine in a process of its own, with what the app can reach; the three classes of which-toolkits-run-our-page (runs it, runs part, packs it); bindings (C interface, JNI, Swift, dart:ffi, JSI, P/Invoke, UniFFI); how two processes pass a frame; then 0, A plain, A in React Native, B, C, D, each drawn following one frame and one finger; one table of why each costs what it costs; ten questions with answers; the plain-words paragraph.
Sources: 15 official pages, quoted as fetched 12-26 (A1–A4, G1–G6, F1, D1, R1, M1, M2, U1); this repository's pieces-of-work (`0daf67277`), which-toolkits (`ef3b0ed79`) and shell-react-native (`0a71b65ed`) read with their reviews' findings: Cefrium, Hermes's Wasm preview, Android's JavaScriptEngine, Node.js as a packer, the iOS proxy door and no line count as a measure are taken as the reviews corrected them.
Also: four terms in `docs/glossary.md` (web view, renderer, toolkit, binding); one pointer in `docs/app/README.md`; the line doc (trimmed to 12 283 bytes).
Labelled theory: MAUI's controls as system views, the renderer's death, D. Limits: nothing built or measured; trials cited are emulator and simulator behaviour only.
Gate: stopped at its prerequisites (client/transport/wasm/pkg not built in this container); its repo steps run by hand: comment budget, settings and line-doc size green; links 4 unresolved and the personal-path step red, both the base's, none from this change (`docs/queue/HOW-THE-APP-IS-STACKED/gate.log`). CI did not run.
For the owner: a phone app is one program the system may pause or close; a web view is a small browser inside it that runs as a separate program, reachable only through a few doors. Keep the page whole (A) and every picture goes through a door; draw natively under the page (B) and only taps go through, but everything under the buttons is written twice; drop the page (C, D) and the screens are written again. React Native sits beside the page, not on the picture's way.
