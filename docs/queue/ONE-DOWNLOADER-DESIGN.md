state: done
started: 2026-12-23 16:28 UTC
heartbeat: 2026-12-23 16:37 UTC
by: im2rnFcx
outputs: claude/one-downloader-design, 91acf7e21, PR 761

## Resume

2026-12-23 16:37 UTC: Page pushed: claude/one-downloader-design 91acf7e21. Next: docs checks of the gate, draft PR into claude/one-connection-trial, ledger done.
2026-12-23 16:30 UTC: Reading code at d9e6158a4 (claude/one-connection-trial); branch claude/one-downloader-design created locally, nothing pushed yet. Next: write docs/client/evidence/one-downloader-design.md, push, draft PR into claude/one-connection-trial.
2026-12-23 16:28 UTC: claimed. Next: the brief.

## Result

Theory only, nothing built or run: `docs/client/evidence/one-downloader-design.md` on `claude/one-downloader-design` at `91acf7e21`, draft PR 761 into `claude/one-connection-trial`; design.md's open line and `docs/lines/transport.md` updated (12 285 B).
* Why (read): the second downloader is an instance (30 lines); the downloader's module state, the session's URL, the server's loop and the store are each one series, so one instance of two series pays in every layer; E's cost was mostly pairing two files at the server.
* Design: one bundle, the exact frames appended to the view's bundle as entries N..2N−1 as a level series is written; asked `N + i` on a side path of the one downloader; an ask >= N goes before the fill without ending it.
* Counted (removed read, added theory): about -4 lines minimal, about +17 with J1 cured (band + a write that does not hold the server's loop); 1 worker, 1 session, 1 admission place, no second dial or fetch. Index-and-quality, E and an HTTP fetch each add more or keep two connections.
* Bytes a press 1.00x (the pause 2.99-3.18x, derived); minimal: J1 +0.09 to +0.84 s (derived, B1); disk 1.82x if the exact bundle is kept.
* Gate: link check 3 unresolved, none in this change (docs/av1/queue.md, docs/cloud-queue.md); no code changed.
* Fixtures and limits: code at d9e6158a4; `dbts_b1` rows of one container, link relay, headless Chromium; added line counts are estimates.
For the owner: the second downloader was cheap in code because it is a copy of the first; folding it in costs lines in every layer. Writing the lossless frames into the view's own file as frames N to 2N-1 removes the copy, a connection and a server slot at about even lines. Yours: accept that a jump right after a lossless press waits for it (up to ~0.8 s), or pay ~21 server lines to avoid it.
