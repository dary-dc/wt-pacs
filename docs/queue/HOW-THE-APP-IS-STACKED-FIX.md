state: done
started: 2026-12-27 00:50 UTC
heartbeat: 2026-12-27 00:57 UTC
by: xEKBaPFr
outputs: claude/how-the-app-is-stacked, c5d3ea7e0, PR 1016

## Resume

2026-12-27 00:56 UTC: Page and glossary fixed at e32a71c99 on claude/how-the-app-is-stacked (B1, B2, M1, M2, m1-m7); next: line doc, scratch-merge check_links and line-doc size, PR 1016 body, ledger.py done
2026-12-27 00:50 UTC: Claimed; reading the page and findings on claude/how-the-app-is-stacked at 5b6a61451; next: B1, B2, M1, M2, m1-m7 edits in docs/app/how-the-app-is-stacked.md and docs/glossary.md
2026-12-27 00:50 UTC: claimed. Next: the brief.

## Result

Done 2026-12-27: the review's findings closed on `claude/how-the-app-is-stacked` at `c5d3ea7e0` (page and glossary `e32a71c99`; PR 1016, draft, into `claude/app-docs-gather`, not merged). Read, not run.
* B1: the web view's process is "the web view's process" throughout (WebKit's *web content process* named, BrowserEngineKit's `BEWebContentProcess` quoted, A6); the glossary's *renderer* row is now *web view's process*. *Relay* replaced by the glossary's **QUIC part**; *shell* is the glossary's **app shell** (a *plain* one is Kotlin or Swift alone); *local link* used as the glossary has it.
* B2: class (a) redrawn: the app's process holds the engine's API; the page sits in the engine's own process(es), Cefrium's as "renderers as Android services" ([wt] §3.2), the other engines *not read*; what the app reaches stated (*theory*). Q6 unchanged.
* M1: [wt] at `37119c864`, [srn] at `4882f9218`; Cefrium's Chromium 158 (CEF 8127), Android 10 up, pre-1.0, WebTransport undocumented by it; Hermes' share named by file as [wt] §4 does (Q7 too); every ledger citation and "still to land" gone.
* M2: a clause at first use for each listed term, eight sources added (A5–A8, G6, G7, M3, W1; opened 12-27, quoted); the iPhone's main-thread wait given its mechanism (*theory*, `port-to-worker.md`) and its scope (simulators, behaviour only); §9 extended.
* m1 *measured* in the legend; m2 G1 quoted as its cached-process passage says; m3 iOS's "UI thread" dropped; m4 route 0's nested decoders and pixel ports; m5 A's survival rules and the system's news in §7 and §8; m6 D's finger to the network; m7 wording, labels renumbered (G4 filled).
Checks: on a scratch merge onto `claude/app-docs-gather`, `check_links.py` 4 unresolved (the base's 4); every line doc under 12 288 bytes (`docs/lines/app.md` 12 284). `scripts/gate.sh --quick --no-browser` stops at prerequisites in this container (the WASM client's build missing); documents only; CI did not run.
Fixtures and limits: documents and official pages only; nothing built, timed or measured.
For the owner, in plain words: the page now uses one name for the separate program a web view runs in, and the project's own names for our network part and the app around the page, so no word means two things. It no longer suggests that a browser engine carried inside an Android app shares memory with our page; where its sources do not say, the page says so. Each phone word gets a short explanation where it first appears.
