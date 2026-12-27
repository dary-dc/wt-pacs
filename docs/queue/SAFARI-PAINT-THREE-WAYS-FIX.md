state: done
started: 2026-12-27 21:12 UTC
heartbeat: 2026-12-27 21:51 UTC
by: 9CMZrkas
outputs: claude/safari-paint-three-ways, c5a7ed419, PR 1071

## Resume

2026-12-27 21:32 UTC: 21:45 all pushed, tip c5a7ed419 (§10 result 89bc121c4, rows c3de1c4ae, line doc 12287 B merged); PR 1071 body updated; container gate stops at prerequisites (no wasm-pack). Next: CI gate run 52174583837 on c5a7ed419, then ledger.py done.
2026-12-27 21:30 UTC: 21:35 run 52172914196 done, rows at c3de1c4ae: the 8th frame, not the last step; the WT session stalls after frame index 7's ask is written (T9, macOS 15 stream credit), stall guard 3 s + WebSocket ~1 s. Next: §10 result, §7/§8 and design.md lines (client, transport T9), line doc, PR body, gate, done.
2026-12-27 21:18 UTC: 21:19 pushed 62d90e0a0 (§5/§7/§8, design.md, bitmap-hand-off.md corrected; §10 pre-registered) and c9be1e156 ([diagnose], ways.py steps10 + stamps, macos-15 only); run 52172914196 in progress. Next: wait for it (gh api runs/52172914196), download artifact, commit rows to lab/safari-draws/rows/diagnose-52172914196/, read §10's outcome, write the result in §10 and §8.
2026-12-27 21:16 UTC: 21:17 claimed; rows read: the 4 s is always step 7 = frame index 7 on macos-15, both bitmap ways, and in the 3 diagnose runs; rows cannot split step-last vs frame 8 nor where (no ask/receive stamps). Next: correct §5/§7/§8/design.md line + m1, pre-register §10 one [diagnose] run macos-15 only (steps 7 and 10, stamps: sent, ask written, received, shown), on claude/safari-paint-three-ways.
2026-12-27 21:12 UTC: claimed. Next: the brief.

## Result

B1 and m1 corrected in place (62d90e0a0): §5 P2 now gives the wait (the seventh step 4.03–4.08 s in 12 of 12 macos-15 rounds,
runs 52155497485 and 52158863764, both bitmap ways; none on macos-26 or in Chrome), §7 and §8 no longer say "never froze", P5 says
8–14 ms; client design.md's 796 line and bitmap-hand-off.md's owner text carry it. The rows could not split the last step from the
8th frame, so §10 was pre-registered (62d90e0a0) before the one [diagnose] run 52172914196 (c9be1e156; macos-15 15.8.3, Safari 27.2,
PR 796's way, 7 and 10 steps, 2 rounds each, the driver's stamps, the page's log, the server's asks; measured, rows c3de1c4ae).
Result (89bc121c4): the 8th frame, not the last step (in 10 steps the seventh still waits 3.07–4.07 s and steps 8–10 arrive with it).
Its ask is written at the step; the WebTransport session then ends 3.0 s later with the server still opening that frame's stream:
transport design.md T9's known macOS 15 stall after 7 frames a session. The 3 s is the viewer's stall guard (stallMs), then the
frames come over the WebSocket 0.04–1.05 s later. Not the paint, not the harness; no fix row: T9's fix is already the owner's open
choice. transport design.md's T9 cell gains the reader's figure. Fixtures: GitHub macos-15 runner, virtual GPU, safaridriver,
loopback, 80 copies of one 16-bit frame; behaviour, times compared within a round only. Container gate stops at prerequisites (no
wasm-pack); CI gate green on c5a7ed419 (run 52174583837). PR 1071 body updated; line doc 12 287 bytes merged on claude/release-v0.
For the owner: the 4-second pause on one of the test Macs is not caused by PR 796's way of drawing. On that Mac Safari's fast
connection stops after the 7th picture of a session, a fault we already knew; the viewer waits 3 s, then fetches over its slower
connection. Fixing it is the choice already waiting for you on that fault (a fresh connection before 7 pictures, or the slower one).
