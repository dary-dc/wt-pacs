state: done
started: 2026-12-22 02:35 UTC
heartbeat: 2026-12-22 02:46 UTC
by: DVgPd5Tb
outputs: claude/safari-session, f9b459403, PR 607

## Resume

2026-12-22 02:45 UTC: 2026-12-22 02:45 UTC: rerun 50955671007 rows 2d194d39f, results+verdict f9b459403 (R1 holds: 7 frames whatever size); gate stops at prerequisites (no wasm-pack); next: PR 607 title/body, ledger done
2026-12-22 02:37 UTC: 2026-12-22 02:37 UTC: rerun pre-registered 61faa8148; lab tool 1e8540f01 pushed (fires safari-session.yml); next: read the run (gh api 'repos/dary-dc/wt-pacs/actions/runs?branch=claude/safari-session&per_page=3'), download both artifacts into lab/safari-session/rows/frame-128k/<runner>/ (strip ANSI from server.log and where.txt), commit [skip ci], results + verdict into the page's §Rerun, T9, line, PR 607 body
2026-12-22 02:36 UTC: 2026-12-22 02:36 UTC: B1, m2, m3 corrected in place at f5ca46af4 (evidence page, T9, line); next: pre-register the 128 KiB rerun section on the page, push, then the lab tool change (size, alternate order) and push to fire safari-session.yml
2026-12-22 02:35 UTC: claimed. Next: the brief.

## Result

done: B1 corrected in place at f5ca46af4 (one uni stream a frame, link.rs:132; macOS 15 waits at `open uni`, stream credit; macOS 26 at `write frame`, byte credit; measured close lines, credits derived), with a Retracted / What is true table; m1 to m3 closed.
Frames or bytes: section pre-registered at 61faa8148, counted run 50955671007 at 1e8540f01 (after it), rows 2d194d39f in lab/safari-session/rows/frame-128k/, results and verdict f9b459403.
macOS 15.8.3, Safari 27.2: wt stalls at frame 7 after 917 504 B (7 x 128 KiB), 3 of 3, close line `open uni` 3 of 3 (measured): R1 holds, R2 refuted; the bound is 7 frames a session whatever their size.
macOS 26.7.3: wt all 40 frames (5 MiB) exact 3 of 3, no stall; ws all exact 6 of 6 across both runners (measured).
Derived: no recycleAtBytes prevents the macOS 15 stall; at 6 frames a session a 200-frame series takes 34 sessions.
Limits: loopback, two GitHub macOS runners, one Safari version, 3 rounds an arm a runner, two frame sizes (1 MiB, 128 KiB), frames asked one at a time, behaviour only (no time quoted), server built with pool reads; no iPhone or iOS claim.
Gate: stops at prerequisites in the container (no WASM build, wasm-pack missing; log docs/queue/SAFARI-SESSION-FIX/gate.log); comment budget and link check (same 3 unresolved as release-v0) pass. The PR body carries a footer the tool appends.
Outputs: docs/transport/evidence/safari-session.md (corrections, §Rerun), T9 in docs/transport/design.md, docs/lines/transport.md, lab/safari-session (FRAME_KIB, --alternate), PR 607 title and body updated; not merged.
Plain words: on the older macOS, Safari lets our server send only 7 pictures per connection, whatever their size, then freezes; a reconnect based on megabytes can never prevent it, only one based on counting pictures, or the WebSocket backup.
Owner: on macOS 15, recycle WebTransport after fewer than 7 frames a session, or send that Safari the WebSocket; the iPhone check stays owed.
