state: done
started: 2026-12-26 09:47 UTC
heartbeat: 2026-12-26 09:57 UTC
by: zRfh1E42
outputs: claude/copies-socket-to-screen 14e7adf2e, PR 931

## Resume

2026-12-26 09:52 UTC: 14e7adf2e pushed; CACHE-COPY-OFF-WAIT+review appended 5df96a687; waiting on bench run 51930697310 (m6's push) to confirm the import; then done
2026-12-26 09:51 UTC: 14e7adf2e pushed: B1 section, verdict, m1-m6; next: append CACHE-COPY-OFF-WAIT + review to the queue, docs checks by hand, PR 931 note
2026-12-26 09:47 UTC: claimed; branch claude/copies-socket-to-screen at b68f3234c checked out; next: B1 second clause on the page
2026-12-26 09:47 UTC: claimed. Next: the brief.

## Result

Done: `docs/app/evidence/copies-socket-to-screen.md` on `claude/copies-socket-to-screen` 14e7adf2e, PR 931 updated (draft into `claude/app-docs-gather`); no new run, the rule unchanged.
B1: the rule's second clause weighed for every row of §1, read at its lines (client `aa62b4f8d`), ms a frame derived from the committed rows (median of 5 round medians, beside the decode's 10.553 ms; one ubuntu runner, Chromium 141 on SwiftShader, `dbts_a1`; ratios only, never a phone's).
On the wait and ours: row 12's fresh frame buffer 1.205 ms (11.4 %), queued first by gain to FRAME-BUFFER-REUSE-THEORY (already queued); row 6, the cache's slice before the post to the decoder, 0.478 ms (4.5 %), queued second: CACHE-COPY-OFF-WAIT and its review appended (ledger 5df96a687).
Not queued, labelled: row 12's copy (every exact frame goes into the store, controller.js:187); row 13's 16 KiB copies, 0.145 ms, inside the plain copy's round spread, removal would copy the hash into both decoders' builds. D and the upload are on the wait but the engine's.
Verdict changed: no copy shows by the 5 % clause, two by the wait clause; `docs/app/README.md` line and `docs/lines/app.md` follow.
m1 (BYOB sub-proposal row, quote as the review read it, not re-read), m2 (theory label), m3 (fixed ring out, pointer to the reuse question), m4 (7 copies on shared memory, 10 on the page's WebTransport), m5 (the upload's scope), m6 (one import in bench.js; the bench's workflow ran green on it, run 51930697310, its figures not used).
Gate: stops at prerequisites (WASM client not built, not installed here), log in `docs/queue/COPIES-SOCKET-TO-SCREEN-FIX/gate.log`; by hand: comment budget ok, links 3 unresolved (the same pre-existing 3), line docs within 12 288 B (app.md 6 451), read_test.py OK, read.py 280/280 exact. CI's gate did not run.
In plain words: two things we control delay each new picture: fresh memory for every decoded frame (about a ninth of decoding) and a copy for the disk cache taken before decoding (about a twentieth); the second is moved after the picture by a queued row, the first waits on the reuse question already queued.
Owner's decision: none new.
