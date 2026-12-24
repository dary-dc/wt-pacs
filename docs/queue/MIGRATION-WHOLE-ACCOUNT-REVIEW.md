state: done
started: 2026-12-24 23:13 UTC
heartbeat: 2026-12-24 23:19 UTC
by: DhMXNkoj
outputs: claude/work-ledger 388ddecc4: findings.md; reviewed claude/native-transport-decision ff43df61a (PR 823); fix row appended

## Plan

Decided: a blind review of `ff43df61a` (PR 823), no run. (1) Each "kept" and "lost" of §1's table against the code at that
commit, quinn-proto 0.11.19's crate (hash checked) and RFC 9000 fetched; (2) the prices against their cited sources; (3) the
three evidence files' corrections; (4) nothing outside the brief, the line doc's size after a scratch merge onto
`claude/app-options`. Blockers append a fix row and its review; else "ready to merge: branch, commit".

## Resume

2026-12-24 23:13 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/native-transport-decision` `ff43df61a` (PR 823), read, not run: the code at that commit, quinn-proto 0.11.19's crate (its hash the page's) and RFC 9000 fetched. Findings with each line: `docs/queue/MIGRATION-WHOLE-ACCOUNT-REVIEW/findings.md`.
Holds: the asks (`ASKS_AHEAD` 8), the send buffer, the admission place (a move frees the key it was taken under; crowded → Retry, full → refused, `server.rs:137–144`), no sign-in, the window/RTT/MTU cells with RFC 9000 §9.4 quoted exactly, the wire and what the client is owed. Nothing outside the brief changed; merged clean onto `claude/app-options` in a scratch tree, line docs within size.
Blockers, appended as MIGRATION-WHOLE-ACCOUNT-FIX and its review:
B1 what a session read ahead is not lost by a reconnect: a fill's read-ahead is `posix_fadvise`, tiles read through the host's page cache, so only the buffers go.
B2 no changed series is refused today: any `?digest=` is refused, no client sends one, a re-dial opens whatever file is at the name; the table, the balance and the plain words describe a check that does not exist.
B3 the move's and the port-only change's wait priced at about one `R`; the page's own source, `native-migration.md` §4, gives `[2R, 3R] + X(f)` for any frame over one datagram.
Minors m1–m4: tickets (no address token in this build, so every crowded reconnect pays the Retry), the 30 s as the minimum of both peers', "every QUIC client" labelled, a bracketed correction.
Not merged; the line doc is left to the fix row, on its branch.

For the owner, in plain words: the page now counts the right things, and most of its account holds when checked against the code and the standard. Three places are wrong. First, when a reader reconnects, the server has not really lost what it read ahead from disk: it is still in the machine's memory for the new connection. Second, the page says a series that changed meanwhile is refused at a reconnect; today nothing checks that, so a reconnect quietly serves whatever file is there now, while a moved connection keeps serving the one it opened. Third, the page says a move costs about one round trip before data flows again; its own source says two to three for any real picture. None of this reverses the direction: a move still keeps everything and a reconnect still needs a second place on the server that a full server can refuse. A fix row corrects the three.
