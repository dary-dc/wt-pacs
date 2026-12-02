state: done
started: 2026-12-02 12:06 UTC
heartbeat: 2026-12-02 12:29 UTC
by: WWBh5CEu
outputs: PR 464 merged --no-ff into claude/eval-release as 78283ea2a (on 9be698166, holding PR 463); the review's doc minor and docs/lines/release.md in 13ddf0ffe; findings in PR 464's body; evidence in RELEASE-WS-SWITCH-REVIEW/ (mutants.jsonl, gate-quick.log, check-equivalence-local.log, ws-end-to-end.log, check-ws.patch); merged trees also on claude/release-ws-switch-merged (first, superseded) and -merged-2
## Resume
Done. Nothing owed by this row. WS-VS-WT-CELLS' need (PR 464 merged) is now met.
## Result
1. No blocker. PR 464 is merged --no-ff by the rule. The gate (--quick) is OK on the merged tree: 620 s on the first merge, 293 s on the re-merge after PR 463.
2. deploy/check_equivalence.sh --local is OK (nginx 1.24.0). This was the step the PR could not run: both servers named as https: and wss: in the CSP.
3. Mutants M1-M6 re-run on the merged tree: 6 of 6 caught.
4. End to end (measured, loopback): series-server with --websocket, page with ?client=ws, the transport file saying ts. Result: 3/3 frames exact by digest, page and worker views, cine and on demand, cache in place. Without --websocket the dial fails (1006).
5. The timing rows read again: B/A per-round median 1.024, range 0.90-1.17, a tie (measured).
6. Minors: (1) the mutant count in docs/CLIENTS.md, fixed in 13ddf0ffe. (2) Under ws the HTML preloads the unused session.js and fetches ws-session.js late (derived): WS-VS-WT-CELLS should time from the dial. (3) Firefox and Safari not checked for wss: in connect-src.
7. Fixtures and limits: the grey-16 contract codestream, 3 frames, loopback; headless Chromium 1.63 trusting the certificate by flag; 4-core cloud container. No image built, no phone, no real link, the WebSocket path itself not timed.

For the owner: ?client=ws now works end to end. With the server started with --websocket, a whole series came over TCP and every frame checked bit-exact, in both views. Without the server flag it fails at the dial, as it should. A link without the setting is unchanged, a timing tie with the parent. When comparing the two transports, time from the dial, not from opening the page: a WebSocket page loads its client code slightly later.
