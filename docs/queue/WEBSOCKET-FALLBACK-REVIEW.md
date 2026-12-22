state: done
started: 2026-12-22 20:43 UTC
heartbeat: 2026-12-22 20:57 UTC
by: j69SKw4R
outputs: claude/work-ledger 5fa56afd1: docs/queue/WEBSOCKET-FALLBACK-REVIEW/findings.md; fix rows appended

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

Done, not ready to merge: fix rows appended. Reviewed `claude/websocket-fallback-build` at `3c3a66c82` (PR 650) blind; findings in `docs/queue/WEBSOCKET-FALLBACK-REVIEW/findings.md`.
Holds: downloader tests ok; the viewer's fallback check rerun, 11 of 11, same carriers (headless Chromium, loopback, 40 x 38 KB HTJ2K frames, one run a case; behaviour, not time); 9 mutants redone, 8 caught; C reverts alone; nothing outside the brief changed; no smaller form found.
B1 (measured, 20 of 20 rows): both paths down for 3 s or more from a page's open, then back, and the page ends on the WebSocket and the next page too: remembered a day. The PR's check refuses TCP while "down" (a server down), so the WebSocket never won there; held TCP (a dropped SYN's stand-in) lets it. The brief ruled this case out. Rows and script: `blip-at-open-3c3a66c82.txt`, `blip-check.mjs`. Limits: loopback, no phone, no change event; held SYN accepted at once.
m1: the `!idle` guard's mutant survives. m2: C moves a reader for the page on any 3 s silence (accepted by the design); the PR's outage case stays on WebTransport only because its relay refuses TCP (derived).
Coming back: a remembered host stays on the WebSocket 24 h from the first failure, or until its WebSocket fails and WebTransport works.
Not run: the full gate and the contract (no WASM package here; gate.log).
Appended: WEBSOCKET-FALLBACK-FIX (a background WebTransport probe before remembering; m1, m2) and its review. The line doc is left to the fix row, which owns the branch.
In plain words: the switch works, but a reader whose network is down for a few seconds as they open a study is kept on the slower backup for a day; the fix checks once more before remembering.
No owner decision is asked.
