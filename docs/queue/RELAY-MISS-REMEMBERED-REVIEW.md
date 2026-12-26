state: started
started: 2026-12-26 16:56 UTC
heartbeat: 2026-12-26 16:56 UTC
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

2026-12-26 16:56 UTC: claimed. Next: the brief.

## Result
