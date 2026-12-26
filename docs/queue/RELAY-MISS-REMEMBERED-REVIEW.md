state: started
started: 2026-12-26 16:56 UTC
heartbeat: 2026-12-26 17:16 UTC
by: 6CJA469J
outputs: (none yet)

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
