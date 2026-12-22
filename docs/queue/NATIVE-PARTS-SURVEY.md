state: done
started: 2026-12-22 16:00 UTC
heartbeat: 2026-12-22 16:09 UTC
by: AiqkSVVL
outputs: claude/native-parts-survey, c449555c9, PR 630

## Resume

2026-12-22 16:08 UTC: Page pushed: docs/native/evidence/native-parts.md (7e406c3e7). Next: design.md Open 4 line, docs/lines/native.md entry, gate --quick, draft PR into claude/release-gather-studies, ledger done.
2026-12-22 16:01 UTC: Branch claude/native-parts-survey from claude/release-gather-studies 55da266aa (the studies it starts from live there; PR 627's pattern). Next: sources fetched for (b)-(f), page docs/native/evidence/native-parts.md, plain-words section, draft PR into claude/release-gather-studies.
2026-12-22 16:00 UTC: claimed. Next: the brief.

## Result

Survey, nothing run: `docs/native/evidence/native-parts.md` on `claude/native-parts-survey` at c449555c9, draft PR 630 into `claude/release-gather-studies`; the native design's Open 4 and the native line each gain one line.
Six options by boundary, official sources verbatim (N1–N43, fetched 12-22). The client already has three message boundaries: the wire, `TransportSession` and the downloader's messages. A native part speaking the wire needs nothing new in the page.
Eliminated on sourced constraints: a shipped engine on iOS (2.5.6; the entitlements are EU and Japan only and, for an embedded engine, for apps whose focus is browsing); a helper app beside the browser on iOS (a backgrounded app is suspended); `addJavascriptInterface` as a frame's link (an ArrayBuffer arrives as null).
Worth a trial (§8, emulator, behaviour only): (a) the real viewer page in the shell over the loopback relay; (d) one Rust transport crate passing the contract suite in headless Chromium and natively by adb on the emulator; (b) Android's SharedArrayBuffer message (alpha) for decoded frames.
No defect or waste found in the product, so no fix row. The gate's `--quick` run stopped at its prerequisites because wasm-pack is absent in this container. The link check is unchanged from the base (3 old links) and the personal-path check passes.
For the owner: the page can stay exactly as it is while the transport goes native. The app answers our wire protocol on the phone itself, which costs a few ms a frame against about 60 on the network (theory, from the local-link study). The frame cache can later move into the app behind the same link. Decoders can move only at the downloader's messages, and only Android shares memory to avoid the copy. Writing the transport once in Rust for both the browser and the app removes the second copy we keep today. The choice of which trial runs first is yours: (a) is the cheapest and the closest to shipping.
