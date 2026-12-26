state: done
started: 2026-12-26 16:19 UTC
heartbeat: 2026-12-26 16:50 UTC
by: 5gjoS3LU
outputs: claude/relay-miss-remembered, b8d46921c, PR 1003

## Resume

2026-12-26 16:44 UTC: 17:35 b8d46921c: docs and line doc pushed. Next: scripts/gate.sh --quick --no-browser --parts lab,native --brief, then draft PR into claude/app-studies-gather.
2026-12-26 16:43 UTC: 17:15 af8d58c1a: third dropped session, rows and mutants in docs/app/evidence/page-whole-android/relay-miss-remembered/here. Next: page-whole-android.md section, line doc, gate, draft PR into claude/app-studies-gather.
2026-12-26 16:28 UTC: 16:50 1abafe1eb: the probe and udp-passed-back-to-quic (false on parent, 10/10 fixed). Next: a third dropped session after 2 s (catches a forget without an answer), mutants, docs, gate.
2026-12-26 16:20 UTC: 16:30 branch claude/relay-miss-remembered from claude/app-relay-one-endpoint 7268ee38d (claude/app-studies-gather has no lib.rs until PR 1001 merges); plan (a): a session sent to TCP by the memory dials QUIC once in its background, an answer forgets the miss. Next: build, new relay_checks.sh check, mutants.
2026-12-26 16:19 UTC: claimed. Next: the brief.

## Result

Done: claude/relay-miss-remembered b8d46921c, draft PR 1003 into claude/app-studies-gather. It is built on claude/app-relay-one-endpoint (PR 1001, 7268ee38d), because the relay's lib.rs is not on the target until 1001 merges. Not merged.
Built, option (a), the browser's rule: a session the memory sends over TCP makes one QUIC dial in the background, with the same dial and the same 1 s deadline. An answer forgets the network's miss. No day limit: the relay's memory lasts only as long as the app process. native_client is unchanged. (b) and (c), and what each removes, are in page-whole-android.md §The miss forgotten when QUIC answers again.
Measured, this container, loopback, 64 frames of 256 KiB, UDP dropped by iptables:
- relay_checks.sh gains udp-passed-back-to-quic, and the dropped run becomes three sessions, the third 2 s after the second. udp-dropped-asked-once is kept as it was.
- Parent: only the new check false. Built: 12 of 12.
- Four mutants, each caught: miss forgotten unanswered, no background dial, answer not forgetting, miss not remembered.
- Rows: docs/app/evidence/page-whole-android/relay-miss-remembered/here/.
Gate: --quick --no-browser --parts lab,native OK (log on the ledger). The product part did not run because the WASM client's build is missing here; comment budget and line-doc size were run alone and pass. CI's gate did not run. Not rerun on runners or in the apps.
In plain words: one slow connection on a busy test machine made the relay switch every later visit to the slower path for good. Now each such visit quietly tries the fast path once, and the next visit uses it again if it answers. Readers on networks that really block it see no change.
