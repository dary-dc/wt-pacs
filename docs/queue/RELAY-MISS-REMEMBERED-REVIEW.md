state: done
started: 2026-12-26 16:56 UTC
heartbeat: 2026-12-26 17:19 UTC
by: 6CJA469J
outputs: docs/queue/RELAY-MISS-REMEMBERED-REVIEW/ on claude/work-ledger; reviewed claude/relay-miss-remembered b8d46921c, PR 1003; fix rows appended

## Plan

Blind review of PR 1003, claude/relay-miss-remembered b8d46921c against its parent 7268ee38d.
1. Read the relay's rule against downloader.js's (dialEither, probe, DAY_MS): what each probes, when, what forgets.
2. Rerun relay_checks.sh on the parent and the tip here (root, iptables, release builds): the new check false on the
   parent only, 12 of 12 on the tip; if this container cannot, say so and read the pushed rows instead.
3. Redo the four mutants plus one of my own (the probe on the wrong network) and see each caught.
4. A reader moved to TCP for no reason: count the sessions until QUIC, theory against the rows.
5. Nothing outside the brief changed (diff stat), simpler form looked for; cargo test of the relay.
Ends "ready to merge: branch, commit" or fix rows appended with their review.

## Resume

2026-12-26 17:16 UTC: rows in docs/queue/RELAY-MISS-REMEMBERED-REVIEW/ (tip 12/12, parent 11/12, 5 mutants caught). Next: cargo test loopback-relay, the browser-rule variant (probe beside the missed session) run through relay_checks.sh, then findings.md and fix rows.
2026-12-26 17:01 UTC: tip b8d46921c rerun here 12 of 12. Next: parent 7268ee38d's lib.rs and five mutants (author's four, probe awaited) with the tip's relay_checks.sh in /tmp/wt-tip; then findings: M on the missed session not probing (browser's dialEither probes on the page that fell back).
2026-12-26 16:56 UTC: claimed. Next: the brief.

## Result

Not ready to merge: one blocker; fix rows appended (RELAY-MISS-REMEMBERED-FIX and its review). Reviewed PR 1003, claude/relay-miss-remembered b8d46921c, against 7268ee38d.
Measured here (cloud container, loopback, relay_checks.sh's 64 frames of 256 KiB, UDP dropped by iptables, one run per arm, behaviour only): tip 12 of 12; parent false only on udp-passed-back-to-quic; the author's four mutants caught exactly as reported, and a fifth (the probe awaited, not spawned) caught by udp-dropped-2 and -3. cargo test -p loopback-relay passes, the comment budget holds, nothing outside the brief moved. Rows: docs/queue/RELAY-MISS-REMEMBERED-REVIEW/.
B1 (derived from the code): the browser's dialEither probes right beside the page whose dial just fell back. The relay probes only for sessions the memory sends, never for the session that missed. So after one slow handshake a reader spends two sessions on TCP, not one, and the page's "the browser's rule" is off by that session. A variant that also probes after the miss passes all 12 checks, so no current check tells the two apart and the fix needs a check of its own.
Minors: m1 the new check holds only because quinn's first retransmit comes at about the 1 s deadline (theory); m2 PR 1003 carries PR 1001, which is open and not in claude/app-studies-gather, so merge 1001 first; m3 a probe on every TCP session (the browser probes once per page), costing nothing the reader sees. Findings: docs/queue/RELAY-MISS-REMEMBERED-REVIEW/findings.md.
Not run: the gate (CI shows no run on b8d46921c). The line doc is on the author's branch, and this review pushes nowhere else.
In plain words: the fix works. After a slow connection, the relay now goes back to the fast path. But it waits one visit longer than the browser does, because the visit that hit the slow connection doesn't retry the fast path in the background. That is a one-line change, and the next row makes it and adds a test.
