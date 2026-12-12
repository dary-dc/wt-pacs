state: started
started: 2026-12-12 19:14 UTC
heartbeat: 2026-12-12 19:18 UTC
by: fY48T34n
outputs: claude/stream-stop at 8889c21fc (server step; clients and docs next)
## Resume
Server step pushed: claude/stream-stop 8889c21fc (link.rs Media::send returns Ok on WriteError::Stopped; tests a_stop_mid_write_skips_that_frame_and_the_session_serves_on, a_stop_on_the_control_stream_ends_the_session_cleanly; both mutants fail). Next: TS client cancels the reader after an unreadable envelope and both clients fail the frame of an invalid length; contract clause in client/contract/clauses.ts (runSessionClauses) with FakeTransport.pushUnreadableFrame; WIRE.md goodbye paragraph, docs/transport/design.md decided line; gate; draft PR into claude/release-v0.
