state: done
started: 2026-12-12 19:14 UTC
heartbeat: 2026-12-12 19:45 UTC
by: fY48T34n
outputs: `claude/stream-stop` at `51abe088c` (server `8889c21fc`, clients and docs `e1b3694e9`), draft PR 527 into `claude/release-v0`
## Resume
Done. Next: STREAM-STOP-BUILD-REVIEW on PR 527.
## Result
Fixtures and limits: loopback only, no link and no host; the server's tests on a 3-frame series (one 8 MiB frame, two of about 2 KB) and the 4-frame test series; the clients against the contract's fake WebTransport in Node; nothing timed or measured.
* **Server (built, tested):** a STOP_SENDING on a media stream mid-write declines that frame alone (`link.rs` `Media::send`): counted served, the fill goes on, a re-ask serves it whole; a control-stream stop, close and FIN stay INFO goodbyes.
* **Clients (built, tested):** TS and WASM fail an invalid-length envelope as `invalid frame length N` for its index (before: neither named the frame), cancel that stream's reader (new in TS), stay connected. Leaving already calls `close()`.
* **Docs:** WIRE.md goodbye paragraph rewritten, RFC 9000 §19.5 quoted verbatim (checked against rfc-editor.org's text), the old rule corrected in place; design §Rules and §Decided; CLIENTS.md; `docs/lines/transport.md`. They landed with the clients' commit, not the server's (pushed first; no force-push).
* **Tests, each failing on its mutant (run):** `a_stop_mid_write_skips_that_frame_and_the_session_serves_on`, `a_stop_on_the_control_stream_ends_the_session_cleanly`, contract `anUnreadableEnvelopeStopsItsStreamAlone` (TS cancel removed, TS throw restored, WASM cancel removed: each fails).
* **Gate:** green through every step up to the decoders' docker rebuild, which failed for want of a docker daemon (no decoder touched); the three absence checks run by hand, OK; 13 environmental skips. Contract 252/252.
* **Risk:** a page loaded before the change keeps a session its stop used to end, until its tab closes; a client that stops every stream and never closes keeps the server writing a fill to its end (theory, not measured).

**For the owner**, in plain words: until now, when a browser said "stop sending me this one stream", the server took it as
"I am leaving" and hung up the whole connection. With your call built, that message now means only what it says: the
server stops that one picture, keeps the connection, and answers the next request; leaving is the browser closing the
session. Both browser clients now behave the same when a picture arrives garbled: they mark that picture failed, tell
the server to stop sending it, and carry on. The protocol document says this and quotes the QUIC standard's own words
for it. The one cost: a page opened before this release keeps its connection in a case where it used to be cut, until
the tab is closed. Nothing was measured on a real link; the review row checks it next.
