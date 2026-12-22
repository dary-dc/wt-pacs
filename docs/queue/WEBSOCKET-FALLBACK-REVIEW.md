state: started
started: 2026-12-22 20:43 UTC
heartbeat: 2026-12-22 20:54 UTC
by: j69SKw4R
outputs: (none yet)

## Plan

Decides: does PR 650 (`claude/websocket-fallback-build` 3c3a66c82) merge into `claude/release-v0` as built, or what fix rows.
1. Read the brief of WEBSOCKET-FALLBACK and the design's recommendation (B then C, m1-m5) against the diff, product code first.
2. The brief's question: trace every path that sets the WebSocket (B: dial failure; C: proved silent) and every path that remembers it;
   look for a reader moved with the server reachable over WebTransport (refusal, server down, a network change, a slow first dial,
   one tab's failure leaking to another host or port), and for how a remembered reader comes back (expiry, a failing WebSocket, never).
3. Rerun the claims: downloader unit tests, contract, the viewer's fallback check (before/after rows) where the container can.
4. Redo the mutants (B's and C's guards), check C reverts alone, nothing outside the brief changed, the simpler form looked for.
5. Findings file in docs/queue/WEBSOCKET-FALLBACK-REVIEW/findings.md; ends "ready to merge: branch, commit" or appends fix rows.

## Resume

2026-12-22 20:54 UTC: blip-at-open rows pushed: both paths held >=3 s from navigation -> WebSocket and remembered a day, 20/20; C reverts alone. Next: gate --quick, findings.md, fix rows into the queue file
2026-12-22 20:51 UTC: unit tests pass; 9 mutants, 1 survives (idle change guard); viewer check rerun 11/11 (pushed). Next: blip-at-open check (client/viewer/blip-check.mjs, local scratch), then findings.md
2026-12-22 20:45 UTC: read the diff (downloader dialEither/lost, session.ts unreached, head.js); candidate findings: a blip at the first dial remembered a day; C moves a reader for the page on any 3 s stall. Next: rerun unit tests, viewer check, mutants; write findings to docs/queue/WEBSOCKET-FALLBACK-REVIEW/findings.md
2026-12-22 20:43 UTC: claimed. Next: the brief.

## Result
