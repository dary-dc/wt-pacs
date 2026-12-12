state: done
started: 2026-12-12 19:50 UTC
heartbeat: 2026-12-12 20:18 UTC
by: PECBCJey
outputs: review of PR 527 (`claude/stream-stop` at `51abe088c`); merged `--no-ff` into `claude/release-v0` at `600b96832` (parent `ee46397bf`)
## Resume
Done. No blocker; nothing queued after it.
## Result
Fixtures and limits: loopback only, no link and no host; the server's tests on their fixtures (a 3-frame series with one 8 MiB frame, the 4-frame test series); the clients against the contract's fake WebTransport in Node and headless Chromium against the real server; nothing timed or measured.
* **Server's stop path vs quinn 0.11.11 / quinn-proto 0.11.19 (read in the patched build's sources):** quinn-proto returns `WriteError::Stopped(code)` once the peer's STOP_SENDING arrives (`streams/send.rs:66`); quinn's `SendStream::drop` then fails `finish()` as `Stopped` and resets the stream with the peer's code (`send_stream.rs:344-363`). So `Media::send` returning `Ok` drops `uni` and the stream is reset at once; no data is held for retransmission. Control-stream writes keep reaching `closed_by_peer`'s `Stopped` arm: a goodbye at INFO. Correct.
* **Planner (read):** a stopped frame counts served; a fill goes on past it; a stopped `RequestFrame` inside a fill is also in the fill's `served` set, so the fill will not resend it: the client must ask again, as WIRE.md says. Consistent.
* **Clients (read, run):** TS and WASM equal: an envelope of length < 4 or > 64 MiB reads the index behind it, fails that frame with `invalid frame length N`, breaks, cancels the reader (new in TS; WASM already did). The contract checks the reason, the cancel, the next ask and no close on both.
* **Docs:** WIRE.md true to the code; RFC 9000 §19.5's two quoted phrases match the RFC's text; the retracted rule corrected in place; design §Rules and §Decided and CLIENTS.md agree.
* **Mutants (run), each caught:** server `Stopped` an error again (`a_stop_mid_write…` fails); `closed_by_peer` without `Stopped` (`a_stop_on_the_control_stream…` fails); TS cancel removed, TS throw restored, WASM cancel removed (contract 251/252 each). Unmutated: 252/252.
* **Gate (measured) on the merged tree `600b96832`:** green; the decoders' rebuild run by hand after starting a docker daemon (rebuilt to the committed bytes), the three absence checks by hand, OK; 13 steps skipped by name for tools this container lacks (ingest build, nginx, lavapipe, netem, cargo-audit, fetched stacks).
* **Minor (no fix row):** the `link.rs` comment says "quinn has reset the stream"; the reset happens at the drop on return, one line later. Telemetry's `emit_sent` counts a stopped frame's whole envelope as sent (lab builds only).
* **Risk, as named by the build:** a page loaded before the change keeps a session its stop used to end, until its tab closes; a client that stops every stream and never closes keeps the server writing a fill to its end (theory).

**For the owner**, in plain words: I checked the change that makes "stop sending me this picture" mean only that, and it holds. When a browser stops one picture's stream, the QUIC library underneath tells our server "stopped", the server drops that picture, the library cancels the stream on the wire, and the connection carries on to the next picture; I read this in the library's own code, not just in our tests. A stop on the control channel still ends the session cleanly. Both browser clients now handle a garbled picture the same way: mark it failed, stop its stream, stay connected. I broke each piece on purpose five times and each test caught it. The whole check suite passed on the combined code, so the change is now in the release branch. Nothing was measured on a real network.
