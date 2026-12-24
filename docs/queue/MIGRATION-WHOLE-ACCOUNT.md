state: done
started: 2026-12-24 22:58 UTC
heartbeat: 2026-12-24 23:03 UTC
by: gN8o8ocw
outputs: claude/native-transport-decision, ff43df61a, PR 823

## Resume

2026-12-24 23:01 UTC: read the brief, the code (admission.rs, planner.rs, quinn-proto 0.11.19 migrate/from_previous) and the evidence; next: decision.md §1's migration paragraph replaced by the table, plain words, row 1; then migrating-client.md, candidate-discovery.md, native-migration.md corrected; branch claude/native-transport-decision
2026-12-24 22:58 UTC: claimed. Next: the brief.

## Result

`docs/app/decision.md` §1 corrected in place, dated 2026-12-24, on `claude/native-transport-decision` `ff43df61a` (PR 823 updated, draft into `claude/app-options`); read, not run (*theory* from code and RFCs, the measured lines cited).
The old paragraph ("only `X(F) − X(f)`"; "a port-only change resets the window") is one table: 13 kinds of state on the server, the wire and the client, each kept, lost or restarted by (a) a port-only change, (b) a move, (c) a reconnect, (d) a connection opened early, (e) one held ready, with what rebuilding costs and what fails only then.
Wrong and corrected: since 2026-12-21 the patched quinn-proto keeps an IPv4 client's window and RTT across a port-only change on the dual-stack bind (measured, `port-only-change.md`); an IPv6 client's still resets.
New on the page: a reconnect needs a second admission place (the old session holds its own to the 30 s idle timeout), so a crowded server costs one more `R` (Retry) and a full one refuses a reader it was serving; a changed series is refused only when rebuilding; a connection held ready costs every reader a second place.
Port-only changes: no rate sourced or measured; every QUIC client, the browser's WebTransport included, survives them, so none of (a) is native's gain.
Plain words, table row 1, the recommendation's migration clause and §2's con restated in balance; row 5's "accepted" made a recommendation.
For the release (not pushed to it): `docs/native/evidence/migrating-client.md` (three places), `candidate-discovery.md` (§2's migration case), `native-migration.md` (§2, §4's table) corrected on the same branch.
Not priced on a phone: the re-ask, the half frame sent twice, slow start from 12 000 B, the refusals. Link check: 3 unresolved links, all in files this row did not touch; line doc 4 356 B.

For the owner, in plain words: you were right, and the page undersold it. When the connection moves, nothing on the server or in flight is thrown away: the list of pictures asked, what was read and half sent, the reader's place. A new connection starts from nothing; our client rebuilds it with one round trip and by resending the half picture, but it also needs a second place on the server while the old one is held for 30 seconds, so a full server can turn away a reader it was serving, and a series changed meanwhile is refused. A move pays about one round trip before full speed returns and, on a new network, restarts its speed estimate like a new connection. When only the port changes, the server now keeps an IPv4 phone's speed, and every browser already survives that, so it is no reason for native.
