state: done
started: 2026-12-24 04:00 UTC
heartbeat: 2026-12-24 06:00 UTC
by: EX7NUdLr
outputs: claude/want-message-trial 35fa2d651, PR 812 (draft)

## Resume

2026-12-24 05:53 UTC: 05:53 UTC: results pushed at 49e93dc41; next: gate --brief, line doc, draft PR into claude/release-v0, done
2026-12-24 05:35 UTC: 05:35 UTC: counted run near its end, rows pushed at 3daf174fa; next: results in the page, gate, line doc, PR
2026-12-24 05:25 UTC: 05:25 UTC: counted run going, rows pushed at ec784bc0c; next: rows, summary, results, gate, line doc, PR
2026-12-24 05:05 UTC: 05:05 UTC: counted run going (started 04:54 at 3f6551917, about 55 min), rows pushed at 547f3e5e6; next: rows, summary, results, gate, line doc, PR
2026-12-24 04:53 UTC: 04:53 UTC: counted run restarted at 3f6551917 (second start's tallies late on SCROLL, set aside); next: rows, summary, results, gate, line doc, PR
2026-12-24 04:42 UTC: 04:42 UTC: counted run restarted at 6d2eea262 (the first start's server tallies were read a visit late, its rows set aside); count pushed in the page; next: rows, summary, results, gate, line doc, PR
2026-12-24 04:30 UTC: 04:30 UTC: counted run started at c8e81b695 (48 visits, about 50 min), rows to lab/want-message/rows/counted.jsonl; line count done in notes (client +46/-138, server +41/-117); next: commit rows, summary.py, page results. Times in the two Resume lines above are wrong by about 20 min
2026-12-24 04:27 UTC: 04:50 UTC: client wantOnWire pushed at c6c8a3df0; counted run started (48 visits, ~45 min) writing lab/want-message/rows/counted.jsonl; next: line count, rows commit, summary, page results. Resume a cut run with FIRST=<round> per README
2026-12-24 04:20 UTC: 04:40 UTC: server want walk + written tally pushed at ae17cee2d (tests mutated); client wantOnWire built, smoke run in progress; next: commit client, count lines, counted run (lab/want-message/README.md commands)
2026-12-24 04:08 UTC: 04:12 UTC: protocol and margins pushed at 78d35d62e (docs/transport/evidence/want-on-the-wire.md, lab/want-message/); next: build the server's want walk and its written tally under lab-levers, then the client's wantOnWire, count, run
2026-12-24 04:00 UTC: claimed. Next: the brief.

## Result

Done: the messages proposal's C (one `want` the server walks, no memory that skips, `request_frame` kept) built under a lab key (server `lab-levers`, client `wantOnWire`) on `claude/want-message-trial`, draft PR 812 into `claude/release-v0`; page `docs/transport/evidence/want-on-the-wire.md`, protocol and margins pushed at 78d35d62e before the count.
Count (non-blank lines, product code): client +46 / −142 (§5: +25 / −130; over the 37 margin on what it adds), server +41 / −117 (§5: +50 / −90; within). Not built: the opening want on the dial, the wider preset's keep part, the WASM and native clients.
Measured (48 visits, 4 rounds, interleaved, none failed): on RETURN and SCROLL C wrote 1.46–1.55 × the bytes of the distinct frames written (A 1.000), 16–27 frames twice a visit, and took 1.8–2.1 × as long; JUMP 1.00 both, waits overlapping; messages up tens of bytes either way (C 27 vs A 20 on RETURN, 35 both on SCROLL).
Refuted: §7's bound (one round trip's bytes, 1.05 / 1.17); the send window, not the round trip, holds what C re-sends. Confirmed: §7's withdrawal of C.
Fixtures and limits: 50 frames at `dbts_b1`'s exact sizes as padded 16×16 HTJ2K (trivial decode, groups of one), metadata at 2560×3328 so the window is 15; the userspace relay at 20 Mbit/s, 40 and 150 ms, no loss; headless Chromium in one 4-core cloud container, times between interleaved arms only; nearby preset only. Two earlier starts set aside (server tallies read a visit late), named on the page.
Gate: stops at its prerequisites here (no wasm-pack; nothing installed); the server, fod, client unit, type-check, comment and link steps run by hand and pass (gate log on the ledger). PR 771 not chosen, so the one-downloader paragraph is not owed.
Nothing to fix in the product: the waste is C's, behind its key; today's messages stay.
In plain words: built for real, the one-message idea is about as small as promised in the server and a little bigger in the browser, but because the server keeps no record of what it sent, every move of the reader re-sends images already on their way: a scroll sent half as much data again and took twice as long. The proposal was right to withdraw it.
