state: done
started: 2026-12-28 03:48 UTC
heartbeat: 2026-12-28 04:52 UTC
by: UWT5PSzH
outputs: claude/fill-frames-sent-twice, f5b937970b, PR 1090

## Resume

2026-12-28 04:37 UTC: Run 52221653610 ios job still running at 04:37; next: its rows, results, WIRE/design lines, line doc
2026-12-28 04:18 UTC: Run 52221653610: series done, ios job running. gate --quick --no-browser stops at its prerequisites here (no WASM build), as in the review; cargo test 196 and telemetry 202 passed, comment budget ok. Next: the run's rows, results, WIRE/design lines, line doc
2026-12-28 04:07 UTC: (5)(6) pushed aa287b3e8b. Waiting on run 52221653610 (fix db93d4a3d7+ vs 7116106679); then rows into runs/52221653610-758352d81/, results, WIRE.md and design.md lines, gate, line doc
2026-12-28 04:06 UTC: Protocol pushed 02d801a651, job base 7116106679 at 758352d816; run 52221653610 in progress (52221507454 at db93d4a3d7, d88c05ddec base, started before the protocol: cancelled, not counted). Next: (5) page corrections, (6) m4 grep, gate, then the run's rows
2026-12-28 04:05 UTC: (2)(3) pushed db93d4a3d7: FillStreams, the reader marks an ask on arrival; 3 tests (one fails on 7116106679, D fails the stop test), mutants M1-M3 caught. Next: the rerun's protocol, then the CI job fix vs 7116106679
2026-12-28 03:57 UTC: (1) pushed 51f73030d9: the loop decides between writes, each write waits on quinn's 10 MB send window. Next (2): the fill's stream answers an ask that arrived while it was underway (reader marks at arrival, link.rs FillStreams), tests (3), gate
2026-12-28 03:52 UTC: Reading (1): the six frames' delays are the loop's in-progress write (0.15-1.2 s, a fill frame's write_all waiting on quinn's send window) plus earlier asks' writes; next: the reader-time rank-up on claude/fill-frames-sent-twice
2026-12-28 03:48 UTC: claimed. Next: the brief.

## Result

Done. M1's six frames: the server decides an ask only between two writes, and each write waits for room in quinn's 10 MB send window (about 8 frames of dbts_a1). So an ask waited 0.15 to 2.57 s behind the write already going and behind earlier asks' writes. By the time the server served it, the fill's copy was acknowledged and forgotten, and the frame went out again (read, from the rows and the source).
Fix (db93d4a3d7): the ask reader marks an ask on arrival if the fill's stream for that frame is still on its way. When the server serves the ask, the stream answers it: ranked up if still going, nothing written if delivered since. The stream's state is read from quinn both times, and forget_acked is gone.
Tests: three new ones in server.rs, each mutated. The arrival test fails at 7116106679. Mutant D fails the stop test 3 of 3 times on 7116106679.
m2's race: a stop the server reads before the ask is closed in code. An ask and then a stop of the same stream is not something this client sends (read, frame-session.ts).
Rerun 52221653610: protocol pushed first at 02d801a651; 12 seeded pairs, fix against 7116106679. Outcome A. No fix frame sent twice was asked before the fill's copy was whole (base: 4 of 11). Frames twice in all visits: 5 against 11. Fix 12 of 12 whole. Byte medians tie at 1.042×.
Three base visits came up short during redial storms on a saturated host (path RTTs up to 18.5 s). They are the scheme check's stops, not read here, and nothing is claimed from them.
Pages corrected in place, dated: "What the fix leaves" and the verdict's last sentence. m4: P's twice-sent bytes are request_frame asks; a dated note in exact-frame-behind-the-fill.md. WIRE.md and the transport's design moved.
Not run: scripts/gate.sh stops at its prerequisites here (no WASM build). cargo test 196, telemetry 202, comment budget ok. Merged onto #1084's tip in a scratch tree: no conflict, line docs within size.
For the owner: when you scroll while the series loads, the page asks for frames that are already on their way. The server now notices at the moment the ask arrives and lets the copy already in flight answer it, so in this run none of those frames was sent twice. The few frames still sent twice are ones the page asked for after the relay had already passed them on, which belongs to the app's own hop.
