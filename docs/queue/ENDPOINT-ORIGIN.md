state: started
started: 2026-12-06 01:46 UTC
heartbeat: 2026-12-06 01:53 UTC
by: ZExW8XEu
outputs: claude/endpoint-origin at 624a5a72e (from claude/release-2026-12-07 at 972b5fe3b), no PR yet
## Resume

2026-12-06 01:53 UTC: pushed the code (server/src/transport/origin.rs; handle_incoming and websocket::session admit the Origin, 403 otherwise; --allow-origin), unit and end-to-end tests (9 mutants killed), docs/WIRE.md §Which pages may dial. Next: the full server suite, a headless-Chromium probe (a page on the dialled host and one on another, both wires), the draft PR into claude/release-2026-12-07, the result.
