state: done
started: 2026-12-12 15:35 UTC
heartbeat: 2026-12-12 15:37 UTC
by: VWgdgfW9
outputs: claude/exact-behind-fill 7c90380e5 (docs/design/exact-behind-fill.md corrected in place; docs/lines/client.md), on PR 524 (already open, draft); nothing built or run
## Resume
2026-12-12 15:37 UTC: **done.** Docs only. scripts/check_links.py green on 7c90380e5 (412 files, 0 unresolved). The gate was not run: docs only. Nothing to resume; EXACT-BEHIND-FILL-FIX-2-REVIEW is next.
## Result

Fixtures and limits: a reading fix, nothing built or run. Code read at `ec48c80dd`; quinn 0.11.11, quinn-proto 0.11.19 and wtransport 0.7.2 fetched from crates.io on 12-12 (the versions in `Cargo.lock` at `ec48c80dd`); RFC 9000 fetched from rfc-editor.org on 12-12, quotes checked word for word. The page's own fixtures stand (`dbts_b1` / `dbts_b1-q8-g8`, headless Chromium, one 4-vCPU container, the relay, no phone).

* **N1** (*read*, confirmed line by line): a client STOP_SENDING wakes the `stopped()` task of a finished frame's stream (`link.rs:139-140`; quinn `connection.rs:1152-1153`); the task ends, the stream drops, `SendStream::drop` (`send_stream.rs:344-363`) gets `Stopped` from `finish()` (quinn-proto `streams/send.rs:44-45`, the stop checked before the state) and calls `reset`, dropping the buffered bytes (`streams/mod.rs:347`). wtransport 0.7.2 has no `Drop` on its streams. R's mechanism, wire and code columns corrected in place: the client's route needs no wire change and no server `reset` call, only a stop landing mid-write must stop ending the session (`server.rs:510`). Added (*theory*): the client can cancel only streams it has seen. §5 re-read: R is cheaper than first written, the arms' order stands (it follows what each removes). §2 and §7 say the same; the line doc's "R, a server change" removed.
* **m4**: RFC 9000 §3.1's "Data Sent" sentence quoted; a finished but still buffered frame is in "Send", where the MUST applies; quinn-proto's `DataSent` is not the RFC's state. Corrected in S1.
* **m5**: the 5.1 MB is T's and Q's, quoted from `ask-during-a-fill.md`; TW and QW cut it to cwnd + M.
* **n2**: EXACT-LEVERS' 1.9 MB labelled *derived* (four asked frames' sizes, `floors.py 2148202 6574218 1878348`) in §2, P's row, §7 and the line doc.

**For the owner, in plain prose.** When you press *Lossless* during the download, the page proposes stopping the download and throwing away what the server has already queued for it. The review found the throwing away is cheaper than the page said: if the browser cancels the download's streams, the network library the server uses already discards what it holds for them, today, without a protocol change or new server code; the one thing to fix on the server is that a cancel arriving in the middle of writing a frame currently ends the whole connection. That is read from the code, not tried. Two numbers were also mislabelled: the 1.9 MB of download in flight was worked out from frame sizes, not measured, and the 5.1 MB figure belongs to the other test arms. Nothing for you to decide here; the second review checks these corrections.
