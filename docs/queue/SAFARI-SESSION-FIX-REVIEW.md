state: done
started: 2026-12-22 02:48 UTC
heartbeat: 2026-12-22 02:51 UTC
by: ucSp1kpJ
outputs: docs/queue/SAFARI-SESSION-FIX-REVIEW/findings.md at 5d08005c9; reviewed claude/safari-session f9b459403, PR 607

## Resume

2026-12-22 02:49 UTC: page diff, lab tool diff, T9, line read; next: download run 50955671007 artifacts, compare with lab/safari-session/rows/frame-128k, recompute; then findings
2026-12-22 02:49 UTC: claimed; read brief, findings, the fix's 5 commits; page-first checked (61faa8148 pushed 02:37:12, run 50955671007 created 02:37:29). Next: read the page diff, recompute rows, download artifacts, check scope; findings into docs/queue/SAFARI-SESSION-FIX-REVIEW/findings.md
2026-12-22 02:48 UTC: claimed. Next: the brief.

## Result

done: no blocker. Ready to merge: claude/safari-session, f9b459403 (PR 607, draft into claude/release-v0; not merged).
B1 closed in place: the "one stream" sentence, P4, What follows, plain words, T9 (design and line) say one uni stream a frame; macOS 15 waits at `open uni` (stream credit, re-derived from wtransport 0.7.2 source: connection.rs:212 -> driver/mod.rs:191 -> streams/mod.rs:466), macOS 26 at `write frame`; a Retracted / What is true table.
Page first: the rerun section pushed alone at 61faa8148 (02:37:12 UTC); counted run 50955671007 at 1e8540f01 created 02:37:29.
Rows: both artifacts byte-identical to lab/safari-session/rows/frame-128k (server.log, where.txt after the stated ANSI strip); recomputed: macOS 15 wt stalls at frame 7 after 917 504 B 3 of 3, close `open uni`; macOS 26 wt 40/40 3 of 3; ws 40/40 6 of 6. R1 holds, R2 refuted.
Nothing else changed: page, T9, the line, lab/safari-session only; m1-m3 closed. Comment budget and links pass; the full gate not runnable here (no wasm-pack), no product file changed.
Fixtures: loopback, two GitHub macOS runners, Safari 27.2, 128 KiB and 1 MiB frames, 3 rounds an arm, behaviour only; no iPhone claim.
Minor: n1 run.sh forces FRAME_KIB=128 and --alternate (the original run needs an edit); n2 --alternate also drops the viewer. Findings: docs/queue/SAFARI-SESSION-FIX-REVIEW/findings.md.
Plain words: the fix says correctly that older macOS Safari stops after 7 pictures per connection, whatever their size, and the second run proves it; the work is ready for the owner to merge.
Owner: merge PR 607 into claude/release-v0; on macOS 15, recycle after fewer than 7 frames or send the WebSocket.
