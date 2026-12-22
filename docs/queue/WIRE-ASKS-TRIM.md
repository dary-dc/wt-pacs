state: done
started: 2026-12-22 23:12 UTC
heartbeat: 2026-12-22 23:38 UTC
by: ujKpcfkg
outputs: claude/wire-asks-trim d4f6a7a2a, PR 687

## Resume

2026-12-22 23:37 UTC: 00:20 UTC: PR 687 draft at d4f6a7a2a; line doc done; local gate stops at the WASM prerequisite (no pkg/), the reachable steps run by hand green. Next: read CI's gate on PR 687, then ledger.py done.
2026-12-22 23:33 UTC: 23:58 UTC: server tests green (168), mutations: opening-ask frame arm restored fails the table test; fod retired-asks test failed before the change; dev-server alias test failed with the alias. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/WIRE-ASKS-TRIM/gate.log, then line doc and draft PR.
2026-12-22 23:21 UTC: 23:40 UTC: items 1-4 on claude/wire-asks-trim 622a622aa (stats().inFlight kept: two waiter-leak checks read it). Next: server tests (cargo test -p series-server), mutations, TS type-check, gate --brief, line doc, draft PR into claude/release-v0.
2026-12-22 23:12 UTC: claimed. Next: the brief.

## Result

Done: `claude/wire-asks-trim` from `claude/release-v0` 524e57ed0. Tip d4f6a7a2a, draft PR 687 into `claude/release-v0`, not merged.
Gone: (1) `end_session` from fod, the dispatch and the planner (`Step::End` with it). A peer that sends it is refused by name ("unknown variant `end_session`") and the session ends at WARN. window-harness closes instead. (2) `?ask=frame:N`: ignored and logged at INFO by name; its tests use `fill:3-3`. (3) `stream_frames` needs both ends ("missing field `to`"). ask_during_fill, fill_load and server_ab send the last frame; the telemetry parser reads such a message as `other`. (4) TS `decodeFodMsg` moved into the contract fake. The dev host's `/harness` alias is gone; README, client/README, 8 lab scripts and rig-limits.md link `/lab/harness/`.
Kept, a use found: `stats().inFlight` and its clause. Two waiter-leak checks read it (`ts/test/run.ts` "no waiter is left armed", `clauses.ts` pushedFill), and the census and its review had missed both. `end_stream` kept (R3).
Docs corrected in place: WIRE.md, ARCHITECTURE.md (discrepancy 6 closed), CLIENTS.md (`endStreamIsAPromise`), server/README.md, the transport line.
Tests, each seen failing first: fod `retired_asks_are_refused_by_name`; the opening-ask table (mutated: the frame arm restored fails it); the WebSocket Close test now ends on `end_session` and checks the error names it; the dev-server alias test.
Run here, one cloud container, all green: series-server tests (default, telemetry, lab-levers; 168 in the default); fod and native-client tests; lab cargo tests; the transport-wasm check build; the TS type-check; the TS, telemetry, downloader and consumer unit tests; the session.js pin; dev-server tests; comment budget.
Not run: `scripts/gate.sh` stops at its prerequisite because the container has no WASM `pkg/` and no wasm32 toolchain (log: docs/queue/WIRE-ASKS-TRIM/gate.log). So the transport contract and the browser steps did not run. CI's gate does not trigger on a PR into `claude/release-v0`, so the review's merge-tree gate is the first full run.
Nothing on the send path's timing moved, so nothing was timed.
For the owner: the server no longer accepts three ways of asking that no client of ours used. A client that tried one would be told which one it used. One item planned for removal stayed, because tests use it to catch a leak. The full test gate could not run in this container. The review that merges this must run it.
