state: started
started: 2026-12-30 19:27 UTC
heartbeat: 2026-12-30 19:44 UTC
by: ewLQUUwy
outputs: claude/ordered-list 00b8c6208c, no PR yet

## Plan

Decided by the brief: LIST-DESIGN/page.md draft 3 as written; branch `claude/ordered-list` from `claude/release-v0`; two switches, both off by default, off = today's bytes on the wire.
1. Read release-v0's transport (server.rs, link.rs, pipeline.rs) and list-under-cubic's diff; take only the `want` message, the switch and the unsent-bytes count (quinn-proto patch).
2. Simplest server loop of §4: newest list, one written bit a frame, `again` clears bits; write the first clear frame whole while unsent < L. No bands, no delivery timer, no cwnd wait.
3. Shallow buffer switch: the same unsent < L gate on today's asks path.
4. Lab levers: bound = four frames written and not acknowledged; the acknowledged way of §4 beside `again`.
5. Tests: §9 model test (random gestures, pretend link with clock, four promises asserted after each write), each promise's mutant, the build's three faults put back one at a time; switches off = today's messages unchanged.
6. WebSocket: the list if simple there, else today's requests, said so. WIRE.md and glossary.md.
Checked by: cargo test, scripts/gate.sh --brief, mutants run by hand and listed. Unclear spec: stop, note the proposed line here, take the simplest reading.

## Resume

2026-12-30 19:44 UTC: 2026-12-30 21:45 UTC: docs pushed (claude/ordered-list 8b067fd41f). Running scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/ORDERED-LIST-BUILD/gate.log. Next: draft PR into claude/release-v0, result.
2026-12-30 19:42 UTC: 2026-12-30 21:20 UTC: page built and pushed (claude/ordered-list 00b8c6208c): ?list=1 sends want with again; page test + 5 mutants caught; server model + QUIC tests + 11 mutants caught. Next: docs/WIRE.md §The list, glossary, server/README flags, line doc, gate, draft PR.
2026-12-30 19:37 UTC: 2026-12-30 20:50 UTC: model test pushed (claude/ordered-list 72d4f1a143), 8 mutants all caught (list in the result). Next: planner unit tests, a QUIC test of want+again, switches-off test; then the page; then WIRE.md, glossary, line doc, gate, draft PR.
2026-12-30 19:34 UTC: 2026-12-30 20:25 UTC: server built on claude/ordered-list a6df6e8ae5 (want message, planner list + written bits, --shallow-send-buffer, lab --four-unacknowledged/--forget-acknowledged, unsent-bytes patches); 214 server tests pass. Next: planner unit tests, then §9's model test in server.rs tests, then the page (client/transport/downloader.js from list-under-cubic's sendWant), WIRE.md, glossary.
2026-12-30 19:28 UTC: 2026-12-30 19:45 UTC: plan pushed (c9021a2827); reading release-v0's transport and list-under-cubic's diff; branch claude/ordered-list local, nothing pushed. Next: the server loop of §4.
2026-12-30 19:27 UTC: claimed. Next: the brief.

## Result
