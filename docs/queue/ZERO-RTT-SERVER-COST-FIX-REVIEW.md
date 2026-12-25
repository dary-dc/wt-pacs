state: done
started: 2026-12-25 05:30 UTC
heartbeat: 2026-12-25 05:34 UTC
by: R4qXiYuf
outputs: findings docs/queue/ZERO-RTT-SERVER-COST-FIX-REVIEW/ at 80f2f360e; PR 857 reviewed at 6b0f1524d; ready to merge, not merged

## Resume

2026-12-25 05:30 UTC: Claimed 05:32; reviewing claude/zero-rtt-server-cost 6b0f1524d against 3fc01819f; building server tests to redo mutants A,B,C (+D) with the new test, then the page's corrected sentences against the findings' sources. Next: cd server && cargo test --locked -q --lib early_data
2026-12-25 05:30 UTC: claimed. Next: the brief.

## Result

Done 12-25: blind review of `claude/zero-rtt-server-cost` at `6b0f1524d` (PR 857), no blocker. Findings: `docs/queue/ZERO-RTT-SERVER-COST-FIX-REVIEW/findings.md` (80f2f360e).
Mutants redone on the new test (cloud container, server lib tests): A and B killed (B by `a_non_read_after_a_read_in_early_data_ends_the_session`), D (the brief's "`true` only") killed by the existing test, C (no close-reason guard) and E (no fuse) survive: both reach only an ended connection, where nothing is observable (*theory*).
The guard is sound by source: quinn's `terminate` sets the error before sending `false`, under the lock `close_reason()` reads (`connection.rs:1212`, `:1225`, `:389`).
B1, M1–M3 closed; the corrected sentences match their sources (RFC 9114 §7.2.4.2 quoted verbatim). Nothing outside the four items changed.
Minors m1–m3 (wording: "within the noise"; the line doc's stale "owed" entry; a two-line comment), gathered later.
Server tests: 200 passed, 0 failed (default features; `telemetry` not rerun). The gate stopped at its prerequisites (no WASM build here); CI has not run on PR 857.
Ready to merge: claude/zero-rtt-server-cost, 6b0f1524d, once CI's gate is green. Not merged.
For the owner: the fix does what the review asked. Early, replayable data can now only ever carry a request to read a frame, and that holds even when a connection dies before its handshake finishes. The page now says plainly that two of the three changes also reach the browser's connection (safely), that the gain lasts only while the server remembers about 128 recent visits, and that one large-picture case on a changed address is still to be measured. Whether to take 0-RTT is still your decision.
