state: done
started: 2026-12-12 19:12 UTC
heartbeat: 2026-12-12 19:13 UTC
by: R7WjZVjR
outputs: findings here; reviewed `claude/exact-behind-fill` at `050087d5b` (PR 524), diff `7c90380e5..050087d5b`; nothing pushed to the line branch
## Resume
Done. Next: STREAM-STOP-BUILD (no blocker open).
## Result
Fixtures and limits: a review of a theory page's correction; reading only, nothing built or run; code read at `ec48c80dd` as the page cites it; `scripts/check_links.py` on `050087d5b`: 412 files, 0 unresolved; the gate's code steps not run (docs only, two files). Taken one minute after FIX-3's done line, under the procedure's 20-minute rule for inputs: FIX-3 had already written `done`, and its branch has not moved since.
* **B1 closed, as the owner's call states it (read).** R's wire column now says the client's route is a wire change: today a stop on a stream the server writes ends the session, under R it ends that stream only; WIRE.md quoted verbatim and found at `ec48c80dd` line 31 ("A stream stop is a goodbye whatever its code"). Code column: `server.rs:415` (`Err(err) if closed_by_peer`), `:439-441` (`closed_by_peer`, `WriteError::Stopped`), `:510` (`serve(...).await?` inside `steps`), each checked at `ec48c80dd`. The WASM client's `reader.cancel()` after its read loop is `session.rs:294` (checked); the TS client's `pumpFramedStream` catches an unreadable envelope and cancels nothing, so it does stay connected (`frame-session.ts:183-220`, read).
* §5's re-read struck in place ("no wire change, so it costs … less than B's flag move"), arms' order unchanged; §7 says it plainly; §8 Decisions records the call with the session's end as its close or the control stream's end; header and `docs/lines/client.md` corrected, each first wording kept. The one remaining "no wire change" (§5, P's) is P's own and true.
* Nothing else changed: the diff is two files, 28 + / 10 −, every hunk on B1 or the call.
* **m1, minor, no fix needed now:** "as QUIC scopes STOP_SENDING (S1 §3.5, §19.5)" cites quotes that do not themselves say the frame names one stream; §19.5's Stream ID field does (RFC 9000 §19.5, not quoted on the page). STREAM-STOP-BUILD may quote it when it rewrites WIRE.md.
* No blocker: STREAM-STOP-BUILD may start.

**For the owner**, in plain words: the design page now says exactly what you decided, and says it correctly. Today, when a
browser cancels one download stream while the server is still writing it, the server takes that as the browser leaving and
ends the whole session. Your call changes that: cancelling a stream skips that stream only, and leaving means closing the
session. The page now calls this a change to the protocol, quotes today's rule and the server lines that enforce it, and
names the one client (the WASM one) whose behaviour changes too. Nothing was built; the build row comes next.
