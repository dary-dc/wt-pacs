state: done
started: 2026-12-24 23:37 UTC
heartbeat: 2026-12-24 23:42 UTC
by: pppDf8ne
outputs: findings docs/queue/ASK-DEPTH-BY-LINK-REVIEW/findings.md; PR 839 c8e60fe99 not ready to merge (B1 owned by ASK-DEPTH-BY-LINK-FIX)

## Plan
Review PR 839 (`claude/ask-depth-by-link` c8e60fe99) and its rig/rows (`claude/ask-depth-by-link-metrics` 1fcb02e50), blind.
1. The bound: read `askDepth()` and every caller; does the depth stay <= the server's command bound (16) and within the
   control stream's credit (bytes or messages the server or QUIC allows unanswered)? Find the server's bound in `server/src`.
2. 2.15 MB frames: do they move at depth 16 (rows complete, no stall, no fail); recompute big rows' waits and depths.
3. Measurement: pre-registration 6bd7f9a6e before the first counted row; rows match the page; 0.742 recomputed; VOID rule as written.
4. Code: rerun the test, redo the mutant, diff outside the brief, the simpler form.
Blockers append fix rows (ASK-DEPTH-BY-LINK-FIX already exists for the overshoot); else "ready to merge: branch, commit".

## Resume

2026-12-24 23:40 UTC: 23:55 UTC: read PR 839 diff, server bound (planner ASKS_AHEAD 8 + channel 8), rows recomputed (match), pre-reg pushed 22:04:54 before first row 22:05:09; test passes, depth-4 mutant killed, clamp-removed mutant survives. Next: check the Jump-behind-owed cost, simpler form, write findings.
2026-12-24 23:37 UTC: claimed. Next: the brief.

## Result

Blind review of PR 839 (`claude/ask-depth-by-link` `c8e60fe99`) and its rows (`claude/ask-depth-by-link-metrics` `1fcb02e50`): **not ready to merge**, one blocker, owned by the existing ASK-DEPTH-BY-LINK-FIX.
Bound (read from the code): the clamp of 16 matches the server's intake (`ASKS_AHEAD` 8 in hand plus a channel of 8); the control stream's credit is not reached (16 asks ≈ 600 B, derived). The depth does reach 16 (all 4 big SCROLL visits at L, measured).
2.15 MB frames move: 16 of 16 big visits complete, 50 of 50 frames on SCROLL, none twice; L/A4 0.993 and 1.007 (recomputed).
B1 (derived, not measured): no per-ask cancel exists and asks are served in order, so a jump while 16 big frames are owed waits ≈ 12.6 s at 20 Mbit/s (≈ 2.5 s at depth 4). The FIX row's "depth over 5" rule and its JUMP-after-SCROLL cell cover it.
M1: no test pins the 16 bound (the clamp raised to 64 passes); m1: bytes sent per byte needed not quoted (big r150 DOWN 1.13 at A4, to 1.20 at L, from the rows). Both added to ASK-DEPTH-BY-LINK-FIX's brief. m2: ARCHITECTURE.md names the branch.
Measurement holds: pre-registration pushed 22:04:54 UTC before the first row 22:05:09; every median and ratio recomputed exactly; the test passes and its depth-4 mutant fails.
Fixtures: 16×16 HTJ2K stand-ins padded to 50 kB and to dbts_b1's 2.08–2.20 MB, links r150/r40 at 20 Mbit/s, headless Chromium in a 4-core container; times between arms only.
Not run here: the gate stops at prerequisites (no WASM build in this container); no CI runs on this branch.
Plain words: choosing how many images to ask for at once based on the connection makes a jump through small images over a slow-to-answer link about a quarter faster. But with large images it currently asks for 16 at once, and since asks can't be withdrawn, a reader who jumps would wait about 12 seconds behind images they no longer want (calculated, not measured). The queued fix must close that before this merges.
Findings: `docs/queue/ASK-DEPTH-BY-LINK-REVIEW/findings.md`.
