state: done
started: 2026-12-26 14:27 UTC
heartbeat: 2026-12-26 14:40 UTC
by: BQqkHoho
outputs: claude/ios-shell-server-lost 377cef9ac (PR 989) ready to merge; findings on claude/work-ledger

## Resume

2026-12-26 14:28 UTC: logs read: cause holds (server alive, relay 1s miss, no TCP door; both earlier runs' relay.log show the same miss); run 51957011027 12/12 exact; m1: 'session before had rtt_us=4075210' is session 4's, session 7 had 658; next: serve_checks.sh on fix, parent serve.sh, mutant (build in /tmp/rv)
2026-12-26 14:27 UTC: claimed; reading claude/ios-shell-server-lost 377cef9ac against c97fdedb3: kept logs, serve_checks.sh on parent and fix, run 51957011027
2026-12-26 14:27 UTC: claimed. Next: the brief.

## Result

No blocker. ready to merge: claude/ios-shell-server-lost, 377cef9ac (PR 989, into claude/app-client-without-webtransport, a fast-forward).
Cause read from the kept logs (measured, CI macOS simulators, behaviour only): run 51949416540's served.log has the server alive, UDP 4433 only, at all 25 checkpoints; relay.log has one "no QUIC answer in 1s" (session 8) then 4 853 sessions Connection refused; the server logged that handshake aborted 1.3 s after the relay's open. The finding's two runs show the same relay line.
Case rerun here (Linux container, root): serve_checks.sh 8 of 8 on the fix; 0 frames, exit 1 with the parent's serve.sh; fails with the drop removed; with its frames clause cut the parent passes, so that clause carries it.
Run 51957011027 at the fix recounted: 12 of 12 checks exact 56 of 56, 6 of 6 returns painted, one miss carried over the WebSocket.
Nothing outside the brief changed; comment budget ok; line docs within size.
Minors: m1, the 4.08 s RTT the evidence page gives "the session before" session 8 was session 4's (session 7 had 658 µs), same words in RELAY-MISS-REMEMBERED's brief; m2, Android and lean.sh links now also get the WebSocket, not rerun (theory: same relay path).
Gate here stops at prerequisites (no WASM client, not installed by rule); CI's gate does not run on a PR into this branch. The line doc's "Owed: its blind review" is left for the merge (not my branch).
Findings: docs/queue/IOS-SHELL-SERVER-LOST-REVIEW/findings.md.
In plain words: I checked the logs myself and the story holds: the server never died, the test relay gave up on the fast path after one slow second and knocked on a door the test setup had left shut. The fix opens it, the new check really fails without it, and every picture arrived in the fixed run.
