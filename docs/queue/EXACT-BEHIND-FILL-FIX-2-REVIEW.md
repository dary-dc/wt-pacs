state: done
started: 2026-12-12 15:42 UTC
heartbeat: 2026-12-12 15:40 UTC
by: k6ZQANPb
outputs: findings in this file; PR 524 (claude/exact-behind-fill at 7c90380e5) read, nothing pushed to it, nothing merged
## Resume
2026-12-12 15:40 UTC: **blocked for the owner** (the third round: the fix loop's two rounds are spent). Read 7c90380e5 against fd7234303 (docs/design/exact-behind-fill.md and docs/lines/client.md only), the code at ec48c80dd, quinn 0.11.11, quinn-proto 0.11.19 and wtransport 0.7.2 from crates.io (the Cargo.lock versions), RFC 9000 from rfc-editor.org. Nothing to resume.
## Result

Fixtures and limits: a reading review, nothing built or run; the page's fixtures (`dbts_b1` / `dbts_b1-q8-g8`, headless Chromium, one 4-vCPU container, the relay, no phone). R's drop path is *read*, not seen on the wire: no test sends STOP_SENDING.

* **N1's drop path: confirmed (read).** `link.rs:139-140` finishes, then awaits `stopped()`; quinn `connection.rs:1152-1153` wakes it on `StreamEvent::Stopped`; quinn-proto `state.rs:382-384` records the stop and queues that event without resetting; the task ends, wtransport's `SendStream` (no `Drop` of its own) drops quinn's, whose `Drop` (`send_stream.rs:344-363`) gets `Stopped` from `finish()` (quinn-proto `send.rs:44-45`, checked before the state) and calls `reset(reason)`; `send.rs:94-96` moves `DataSent` to `ResetSent` and discards the pending bytes. A stop mid-write fails `write_all_chunks` (`link.rs:218`) and leaves `steps` at `server.rs:510`.
* **m4 closed**: the RFC 9000 §3.1 sentence is verbatim. **m5 closed**: the quote matches `ask-during-a-fill.md:127` (bold dropped, an ellipsis over the cell figures). **n2 closed**: every "1.9 MB measured" now reads derived, `floors.py 2148202 6574218 1878348` as at `2e5918039` README:73.
* **B1, blocker (read), new: "no wire change" contradicts `docs/WIRE.md` §FoD messages.** WIRE.md: "a session ends with the client closing it, stopping a stream the server is writing (`STOP_SENDING`, as dropping its receive half does) … Each is a normal end" and "A stream stop is a goodbye whatever its code". Today the stop mid-write is not an error: `server.rs:415` sends it to `closed_by_peer` (`server.rs:439-441`, `WriteError::Stopped`), a normal end at INFO. R's client route makes a stop on a media stream mean "drop this frame" and keeps the session, which changes what that wire signal means. Clients that use a stop to leave, the WASM client on a decode failure among them, would stay connected. So R's wire column ("no wire change"), its code column ("stops treating a stopped stream mid-write as an error"), the §4 re-read ("no wire change, so it costs less … than B's flag move"), §7 and the line doc's "R needs no wire change" are wrong as written. The fix: R's client route is a wire change (the stop's meaning, WIRE.md's goodbye paragraph, the clients that stop to leave), to be weighed against the owner's settled points like B's. The server's route (`reset` on the signal) leaves the stop's meaning alone. N1 itself asked for "no wire change", so this error came from the review, not the fix.
* **n3**: `streams/mod.rs:347` is the send-window bookkeeping; `stream.reset()` is :348, and the discard is `send.rs:96`.

How it serves the value statement: it keeps the owner from picking R as the cheap option when it changes the protocol's goodbye.

**For the owner**, in plain words: the page now explains correctly how the server would throw away a download's leftover bytes when the browser cancels them: the network library already does that. But the page then says this needs no protocol change, and that is wrong. Today, when the browser cancels a stream, the server takes it as "I'm leaving" and ends the session. The repo's wire document says so, and other clients rely on it. Using a cancel to mean "skip this download" changes what that signal means. That is a protocol change, the same kind of cost as option B. The two review rounds are spent, so the page waits for your call: (a) accept the page with R's client route marked a wire change (a short fix), or (b) prefer R's server route, which needs no change to what a cancel means.

## The owner's call

2026-12-12 18:58 UTC, the owner: **(a)**, R's client route, recorded as a wire change. The owner's reasoning: a client's
stop on a stream should end only what belongs to that stream, and leaving the session is its close or the control
stream's end, as QUIC scopes STOP_SENDING; the WASM client's stop on an envelope it cannot read leaves the session only as
a side effect (the TS client stays connected there, and `docs/CLIENTS.md` lists no such difference); and (b)'s new
message adds protocol where (a) removes a meaning. A design change: documented, reviewed and tested, by the rows
EXACT-BEHIND-FILL-FIX-3, its review, STREAM-STOP-BUILD and its review (`docs/queue-2026-12-09.md`).

## EXACT-BEHIND-FILL-FIX-3 (2026-12-12, 19:25 UTC)

B1 corrected in place on `claude/exact-behind-fill` at `050087d5b` (PR 524), theory and reading only, nothing built or run:
R's wire column now reads a wire change (WIRE.md's "A stream stop is a goodbye whatever its code" quoted; RFC 9000 §3.5,
§19.5 as S1 already quotes them); its code column names the stop path read at `ec48c80dd` (`server.rs:415, 439-441, 510`)
and the WASM client's `reader.cancel()` after its read loop (`client/transport/wasm/src/session.rs:294`); its settled-points
cell names the owner's call; §5's N1 re-read corrected ("no wire change, so it costs … less than B's flag move" struck, the
arms' order unchanged); §7 says in plain words that a cancel changes the protocol and that the owner chose it; a new §8
Decisions records the call; the header and `docs/lines/client.md` carry the correction. `check_links` 0 unresolved.
