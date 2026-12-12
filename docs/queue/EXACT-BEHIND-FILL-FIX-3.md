state: done
started: 2026-12-12 19:10 UTC
heartbeat: 2026-12-12 19:11 UTC
by: fdTcqjLS
outputs: `claude/exact-behind-fill` at `050087d5b` (PR 524); findings in `docs/queue/EXACT-BEHIND-FILL-FIX-2-REVIEW.md` §EXACT-BEHIND-FILL-FIX-3
## Resume
Done. Next: EXACT-BEHIND-FILL-FIX-3-REVIEW.
## Result
Fixtures and limits: a correction of a theory page; nothing built or run; code read at `ec48c80dd`; the page's own fixtures unchanged (`dbts_b1` / `dbts_b1-q8-g8`, headless Chromium, one 4-vCPU container, the relay, no phone).
* R's wire column: a wire change, not "no wire change": today a stop on a stream the server writes ends the session (`docs/WIRE.md` §FoD messages, `server.rs:415, 439-441, 510`, read); under R it ends that stream only (RFC 9000 §3.5, §19.5).
* R's code column, §5's re-read, §7 and `docs/lines/client.md` corrected in place, each first wording kept; §8 Decisions records the owner's call of 12-12 18:58.
* The WASM client's stop on an unreadable envelope (`session.rs:294`) named as changing with it; the TS client already stays connected.
* `scripts/check_links.py`: 0 unresolved. The gate's code steps not run: docs only.

**For the owner**, in plain words: the page now says what you decided. When the browser cancels one download stream, that will
mean "skip this stream", not "I'm leaving"; leaving is closing the session. That is a change to the protocol, written as one,
with today's behaviour quoted from the wire document and the server's code. Nothing is built yet: STREAM-STOP-BUILD does that
after this correction's review.
