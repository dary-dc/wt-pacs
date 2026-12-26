state: started
started: 2026-12-26 18:36 UTC
heartbeat: 2026-12-26 18:43 UTC
by: fqS4jncs
outputs: claude/list-opening-redials

## Resume

2026-12-26 18:43 UTC: Repro running (target/want-message, rows/redial-trace.jsonl; quinn STREAM trace, Chromium net log via NETLOG, run.mjs SERVER_LOG hook uncommitted). First R visit at r40 re-dialled: the 200 response (client bidi 0, 9 B) was first transmitted 6.3 s after accept, after the media ranked above 0. Next: per-connection timeline for every visit, then r150, then the repair.
2026-12-26 18:38 UTC: Reading done in part: redialling arms (L, LR, R) all rank the opening's frames above 0 (walk = asks, i32::MAX-n; ranks >0), non-redialling (A4, B, A*-bound) open with a fill at 0, -1...; next: wtransport accept + quinn scheduling, build rig (README of lab/want-message), reproduce at r40 with logs. Branch claude/list-opening-redials.
2026-12-26 18:36 UTC: claimed. Next: the brief.

## Result
