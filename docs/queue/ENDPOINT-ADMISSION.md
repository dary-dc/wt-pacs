state: started
started: 2026-12-06 02:11 UTC
heartbeat: 2026-12-06 02:18 UTC
by: uiRZW2wK
outputs: claude/endpoint-admission at f18849842 (from claude/release-2026-12-07 at 972b5fe3b), no PR yet
## Resume

2026-12-06 02:18 UTC: pushed `server/src/transport/admission.rs` (sessions in all 1024, per client address 64, an IPv6 one by its /64; both guesses), checked in the accept loop before `Incoming::accept` (refused with `Incoming::refuse`) and in the WebSocket accept loop (TCP closed before TLS); its unit tests and one end-to-end test on both carriers; 10 mutants killed (scratch, listed in the evidence to come); `lab/admission/probe.cjs` and its result (Chromium 158: `WebTransportError source=session "Opening handshake failed."`, WebSocket close 1006). Next: release builds of the parent and the tip, `cold_open` interleaved on loopback (the open's cost), then docs (`docs/WIRE.md` section, `docs/defaults.md` rows, `docs/transport/transport-conclusions.md` §9 item 9 in place, `docs/lines/release.md`), the gate, the draft PR into claude/release-2026-12-07, its review row appended.
