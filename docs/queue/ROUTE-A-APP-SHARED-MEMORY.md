state: done
started: 2026-12-27 18:31 UTC
heartbeat: 2026-12-27 20:41 UTC
by: CNvLhRAA
outputs: claude/route-a-app-shared-memory bdd11dd8e, PR 1076

## Resume

2026-12-27 20:31 UTC: round 3 run 52166133101 at 63455a870 running (crash buffer per visit); results draft in progress locally
2026-12-27 20:21 UTC: round 2 (52162944319): all arms proved and exact incl. wt, but the app died once (SIGKILL, stock WebView 133, port fill, crash buffer lost); round 3 on this commit keeps each visit's crash buffer; next: read crash, fix if ours, then results
2026-12-27 20:15 UTC: round 2 run 52162944319 at 11f280fe8; results being written into app-links-in-the-whole-app.md (uncommitted: page-kept-whole §1 line)
2026-12-27 19:55 UTC: 11f280fe8: counted run 52160371908 rows in docs/app/evidence/app-links-in-the-whole-app/run-52160371908 (13 of 14 proved as labelled incl. wt by h3, every mutant not proved, 16 KB 0x4000, app alive under rubbish; wt refused by the server's origin check); round 2 run 52162944319 at 11f280fe8 running with --allow-origin; next: results section, docs, PR
2026-12-27 19:44 UTC: counted run 52160371908 at 8f852c18e running; next: rows into docs/app/evidence/app-links-in-the-whole-app/, carried.py, results, page-kept-whole §1 gap line, README A row, line doc, draft PR into claude/app-docs-gather
2026-12-27 19:33 UTC: 8f852c18e: protocol amended after setup runs 52154909344, 52157771189 (rows kept in lab/page-whole/rows/links-setup-52157771189); counted run on 8f852c18e next; then results
2026-12-27 19:31 UTC: run 52157771189 at ce44ad4b6 in its visits; next: rows, carried.py, results
2026-12-27 19:12 UTC: ce44ad4b6: run 52154909344 lost its capture (backgrounded sudo), 16 KB read there: both .so LOAD 0x4000, zipalign -P 16 OK, mutant 0x1000; rerun 52157771189 on ce44ad4b6 running; local gate stops at prerequisites (no wasm pkg; wasm-pack not installed here); next: rows, carried.py, results
2026-12-27 18:49 UTC: 0babecf0b (comment budget); run 52154909344 at 37304b307 running (52155030957 on 0babecf0b cancelled: comment only); gate --quick running locally; next: read rows (gh api artifacts of 52154909344), carried.py, results into app-links-in-the-whole-app.md
2026-12-27 18:48 UTC: 37304b307: protocol pushed at b9c50e425 (docs/app/evidence/app-links-in-the-whole-app.md), workflow app-links-whole-app.yml pushed; next: wait for its run, read rows with carried.py, fix and rerun if needed, then results, line doc, draft PR into claude/app-docs-gather
2026-12-27 18:44 UTC: effd90aa0: the app's link (journal/port, ws, wt arms), place-told-whole guard tested and mutated, 16 KB link flag shown 0x4000 vs 0x1000 locally (NDK 27); next: run.sh arms + proofs (tshark ALPN, ring counts, relay log), workflow route-a-app-shared-memory.yml on this branch
2026-12-27 18:34 UTC: bd5beb78c: page-whole-android merged into c523860f46 (relay's endpoint kept); next: the carrier and app-session in lab/page-whole/android (Native, Carrier, the link chosen at start), 16 KB alignment, a workflow route-a-app-shared-memory.yml
2026-12-27 18:32 UTC: started 18:35: branch claude/route-a-app-shared-memory from c523860f46 (local, not pushed); bringing lab/page-whole/android from page-whole-android 40e64284f5 by path (a full merge conflicts in the relay); next: port the carrier's shared memory and port into it
2026-12-27 18:31 UTC: claimed. Next: the brief.

## Result

Done. The whole Android app (`lab/page-whole/android`, PR 966 merged in) runs over `page-kept-whole.md` §1's link: `app-session.ts` unchanged on the carrier, shared memory with its journal only when the flag is offered, the origin allowlisted and the page isolated, else the port; the loopback WebSocket and WebTransport as arms chosen at start.
Measured, three counted runs (52160371908, 52162944319, 52166133101), API 36 emulator, WebView 133 and 162, behaviour only: every arm exact (fill 56 of 56, on demand 3 of 3), each proved by what carried its bytes (ALPN in a capture, the ring's counts, arrays posted, the relay's log): 14/14, 13/14, 14/14; every mutant not proved (0 of 4 each run).
Each of the three conditions false gives the port; all true give shared memory.
Memory full (2 MiB ring, first wake held 20 s): the ring waits, the server sends 0 bytes for whole seconds between the page's re-dials, then 56 of 56 exact; 1.76 bytes sent per byte needed in that visit (fills 1.02 to 1.18).
Rubbish on the shared words and the port: the app alive in all six visits; with shared memory the page breaks itself, over the port 56 of 56 exact.
Found and fixed in the code: a page could give back a place still being written; `giveBack` on ring 0 reached a null pointer; a non-numeric `at` threw on the UI thread (unit test, mutated).
16 KB: both libraries LOAD 0x4000, zipalign -P 16 verified; the 4 KB mutant 0x1000. Android's dialog not seen (no 16 KB image run).
One app death in 54 visits (run 2, stock WebView, port, fill), cause not kept: APP-DEATH-ON-THE-PORT-CAUSE and its review appended.
Gate: `scripts/gate.sh --quick` stops at prerequisites here (no wasm pkg; wasm-pack not installed); CI's gate did not run; carrier and relay tests green, comment budget ok, line-doc size ok on a scratch merge.
Evidence: docs/app/evidence/app-links-in-the-whole-app.md. Draft PR 1076 into claude/app-docs-gather, not merged.
