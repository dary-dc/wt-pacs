state: done
started: 2026-12-25 05:18 UTC
heartbeat: 2026-12-25 05:27 UTC
by: DN5rjtZS
outputs: claude/zero-rtt-server-cost, 6b0f1524d, PR 857

## Resume

2026-12-25 05:23 UTC: (1) 85972b69a code; (2)-(4) page 81ce4a9de. Next: gate --quick --brief, mutants record in docs/queue/ZERO-RTT-SERVER-COST-FIX/, line-doc size check on merge with release-v0, PR 857 body, done
2026-12-25 05:22 UTC: (1) B1 at 85972b69a: gate lifted only on a resolved handshake with no close reason (quinn's bool is accepted_0rtt, false also on a completed dial: the brief's 'true only' failed only_a_read_is_taken_from_early_data); mutants A,B killed, C survives (no observable effect). Next: (2)-(4) the page docs/transport/evidence/zero-rtt-server-cost.md
2026-12-25 05:20 UTC: Claimed 05:20; on claude/zero-rtt-server-cost from 3fc01819f: (1) B1 gate fix + test, then (2)-(4) the page; next: edit server/src/transport/server.rs serve_raw
2026-12-25 05:18 UTC: claimed. Next: the brief.

## Result

Done 12-25 on `claude/zero-rtt-server-cost` (85972b69a, 81ce4a9de, 6b0f1524d), draft PR 857 updated, not merged.
B1: the brief's "lift on `true` only" was wrong. quinn's server future gives `accepted_0rtt()` (`connection.rs:1120`, *source*), so `false` also comes on a completed dial whose 0-RTT was not accepted. That form failed `only_a_read_is_taken_from_early_data` (mutant D). The gate now lifts when the future has resolved and the connection has no close reason, fused so it is never polled twice: one guard on the same match, no flag.
New test `a_non_read_after_a_read_in_early_data_ends_the_session`. Mutants A and B are killed. C (3fc01819f's code) survives: once the connection has ended, nothing is observable (*theory*). Records: `docs/queue/ZERO-RTT-SERVER-COST-FIX/mutants.diff`.
M1–M3: the page was corrected in place: its reach to every ALPN and why that is safe, the browser's gain from tokens *not measured*, the ticket store's about 128 dials (*derived*) with its size as the lever, and the `early` 262 144 B cell owed before adoption. design.md's 0-RTT line and WIRE.md's test list were updated.
Checked: server tests (default and telemetry) passed 406, failed 0; comment budget ok; line docs within size. The gate stopped at its prerequisites (no WASM build tools here). CI did not run.
Fixtures: loopback, the test relay, synthetic frames. No new counted run.
For the owner: the safety rule that only a request to read may come in early, replayable data now holds even when a connection dies before it is finished. The fix the review asked for would have refused normal requests on fresh connections, so it was made a different way and tested. The page now says plainly that two of the changes reach the browser's connection too, that the gain lasts only while the server remembers about 128 recent visits, and that one large-picture case must be measured before we adopt it. Merging is your decision.
