state: done
started: 
heartbeat: 2026-12-06 21:51 UTC
by: 1pA5SqPZ
outputs: claude/migration-official 4d7fa2e84, from main; draft PR 507 into main (not merged)
## Resume

Done. MIGRATION-OFFICIAL-REVIEW is next. The transport line file lives only on claude/transport-line (unmerged, not this row's), so its entry is owed there: "2026-12-06 MIGRATION-OFFICIAL: docs/transport/evidence/connection-migration.md, PR 507".

## Result

1. *Document*: no vendor or standard document says a WebTransport session migrates on a network change, and none says it does not.
2. *Document*: the standards allow it. RFC 9000 §9 defines migration and RFC 9114 §10.10 inherits it. draft-ietf-webtrans-http3-17 (2 Nov 2026) and the W3C ED of 4 Dec 2026 never say "migration". A session lives as long as its CONNECT stream does, and no WebTransport session is sent in 0-RTT.
3. *Document*: Chrome Platform Status, WebTransport entry: "The API does not use cookies, HTTP authentication or socket pooling." chromium.org/quic lists "Connection migration" with no platform.
4. *Source code*, Chromium 159.0.8154.59: pooled HTTP/3 migration is enabled by default on Android only ("requires NetworkHandle support, which are currently only supported on Android"). The dedicated WebTransport client creates its socket once and names no migration. This corrects delivery-prior-art §8's "not read".
5. *Tracker*: Firefox bug 1910991 (fixed 2025-01): "After network change, move HTTP/3 connection to the pending list to ensure we always create a new one". Bug 1962425 (open, 2025-04) proposes migration instead. Whether this ends a WebTransport session is not read.
6. *Document*: Safari 26.4's post announces WebTransport, with an HTTP/2 fallback. It says nothing on migration.
7. Edits: a new docs/transport/evidence/connection-migration.md, delivery-prior-art.md §8 corrected in place, ARCHITECTURE.md §Session survival pinned and added to, design.md's handover line pointed at the evidence.
8. Checks: links 0 unresolved, link tests OK, comment budget OK. The full gate stopped at its prerequisites (no WASM build in the container). Docs only.

Fixtures and limits: documents fetched 2026-12-06. Chromium source pinned at 159. Firefox's tracker read up to its last change. No device, no shipping Safari, nothing run.

**For the owner, in plain words.** You asked for official documents, not only a reading of the source code. Every browser vendor says its QUIC can move a connection to a new network, but none of them writes that a WebTransport session does. The standards neither require it nor forbid it. The clearest official line is Chrome's own feature entry: WebTransport "does not use ... socket pooling", and in Chrome only pooled connections move. Even those move by default only on Android. Firefox does not move connections at all: it opens a new one after a network change, and moving instead is an open proposal. Safari's announcement is silent. So when a phone switches from Wi-Fi to mobile data, our client's own quick reconnect is still what keeps a visit going. Only a real phone test would show otherwise.
