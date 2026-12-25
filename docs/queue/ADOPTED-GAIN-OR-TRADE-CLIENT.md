state: done
started: 2026-12-25 17:25 UTC
heartbeat: 2026-12-25 17:34 UTC
by: p1rsME1o
outputs: claude/work-ledger 1920c321b (page.md); claude/adopted-gain-or-trade-client 1c6651116, draft PR 902

## Resume

2026-12-25 17:31 UTC: 18:30 UTC: ~60 client merges read (the clone was shallow; unshallowed), evidence of the trade candidates read. Next: page.md on claude/work-ledger, three in-place corrections on claude/adopted-gain-or-trade-client (draft PR into claude/release-v0), at most 3 appended rows.
2026-12-25 17:28 UTC: 18:05 UTC: evidence read for fallback, want order 3:1, dav1d on need, pagehide, paint reuse, one downloader, dial fill once. Found: Safari has no connection.type so the fallback's switch exception never fires there; design.md says paint reuse not merged (it is, #741). Next: re-dial tries, outage, ranked, presets; then page.md.
2026-12-25 17:27 UTC: 17:45 UTC: 190 client commits on claude/release-v0 since 12-01 listed, grouped into ~45 behaviour changes; reading evidence for trade candidates (fallback C, want order 3:1, dav1d on need, pagehide reload, switch by connection type). Next: write docs/queue/ADOPTED-GAIN-OR-TRADE-CLIENT/page.md on claude/work-ledger.
2026-12-25 17:25 UTC: claimed. Next: the brief.

## Result

done: 39 client behaviour changes merged into claude/release-v0 since 12-01 judged (61 merges, 433 commits read; #450, the November product, the baseline): 31 gain, 6 bounded, 0 trade, 2 not shown. Page: docs/queue/ADOPTED-GAIN-OR-TRADE-CLIENT/page.md on this branch.
Not shown (1): the WebSocket after a silent session (C). Its switch exception reads navigator.connection.type, which WebKit does not implement (webkit.org/tracking-prevention, fetched 12-25), so on an iPhone a Wi-Fi to cellular handover that never goes offline moves the page to TCP for the rest of the page (derived from downloader.js, not run on WebKit). Keep; FALLBACK-SWITCH-WITHOUT-TYPE and its review appended.
Not shown (2): one finger's 8 CSS px a slice, built and never tried on a phone. Keep; FINGER-SCROLL-CELL (a cell for the one sitting, nothing run) and its review appended.
Bounded and leaning furthest: transferred frames, adopted 12-03 on the memory cell alone (Chromium 0.85–1.0 GB against 5.0–9.7 GB); its cost cell T (Firefox, 4×) never ran, a slowdown of up to 7 % not excluded. Re-dial tries starting redialMs apart: about 1 s gained after a 3 s loss, up to about 0.4 s possibly lost after a 20 s one (3 rounds, Chrome).
Corrected in place, draft PR 902 into claude/release-v0 (claude/adopted-gain-or-trade-client 1c6651116): design.md said paint reuse was not merged (it is, #741); transferred-buffer-per-frame.md said unmerged; websocket-fallback.md now states the exception's Safari scope; the client line doc's stale line was removed, keeping it under 12 288 bytes.
Gate: --quick --no-browser stops at its prerequisites here (no WASM build); the link check gives 0 unresolved; CI did not run. Docs only, no product code.
Limits: a reading of the evidence pages and the code, nothing run; the server, wire and deploy changes belong to ADOPTED-GAIN-OR-TRADE-SERVER.
Plain words: none of the client changes trades one reader's loss for another's gain. Two are unproven, and both concern phones: an iPhone that switches networks can be left on the slower TCP link until the reader leaves the study, and the finger scroll has never been tried on a phone. Two pages had wrongly said that a change had not shipped.
Owner: whether the rule should count "no picture at all" as the worst loss. Read literally, it would have refused the TCP fallback and the memory fix, and both are changes we are glad of.
