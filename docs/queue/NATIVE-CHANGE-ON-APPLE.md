state: started
started: 2026-12-25 16:43 UTC
heartbeat: 2026-12-25 17:55 UTC
by: isgkrxu6
outputs: claude/native-change-on-apple 5896dd0f5

## Plan

Decides which way our own transport takes a network change on Apple's system: (1) quinn reconnecting on the path
monitor's word, (2) quinn moving by a rebind on that word, (3) Network.framework QUIC with `.handover`.
1. Sources first: Apple's documents and the runner's own SDK headers (macOS and iOS) on `.handover` /
   `nw_parameters_set_multipath_service`: entitlement, server support, interface kinds, platform availability. Where
   a runner cannot show (3), say so and do not run it.
2. Fixture: the existing page's runner, a live connection's address taken away; one host cannot route to itself off
   `lo0`, so the client's source lives on a `feth` interface (a second as the standby), the cut deletes the address
   and downs the interface; the server's address stays. `switch-client` gains macOS: a Swift `NWPathMonitor` helper
   whose each update is the OS's word, and a `--sources` list standing in for the route lookup one host cannot make.
3. Page with outcomes and predictions pushed before the first counted run; arms interleaved by seed; Safari's page
   (unchanged) as the control. Check: the monitor's word dropped on purpose (the arms must not act on it).
4. Read: monitor's time against the cut, connection lives, frames exact, sent bytes per byte needed. Name what carries
   to iOS by the shared framework and what does not.

## Resume

2026-12-25 17:55 UTC: 17:55 UTC: run 51821881757 void (every handshake timed out: the wildcard server answered from the client's own address; default monitor lists only en0); amended 5896dd0f5 (server on 10.77.0.1, round_trip.py, three monitors). Run 51825213115 counted. Next: wait it, rows into lab/native-change-on-apple/rows/<runner>/, Results, line doc, PR draft into claude/release-v0.
2026-12-25 17:27 UTC: 17:27 UTC: two setup fixes (ifconfig one interface; restore idempotent, OpenSSL 3) at 17bedc80b; run 51821881757 is the counted one. Next: wait it, download artifacts into lab/native-change-on-apple/rows/<runner>/, write Results, line doc, draft PR into claude/release-v0.
2026-12-25 17:08 UTC: 17:08 UTC: page 38099f44e; code+job on claude/native-change-on-apple cf32c3d2b; first run failed building series-server on macOS (TCP_USER_TIMEOUT), macos_build.py fixed fa507423f; run 51819422713 counted. Next: wait it (gh api .../actions/runs/51819422713), download artifacts into lab/native-change-on-apple/rows/<runner>/, write Results, line doc, draft PR into claude/release-v0.
2026-12-25 16:56 UTC: 17:50 UTC: page pre-registered 38099f44e; switch-client macOS + rounds + job acef63239 on claude/native-change-on-apple; CI run 51818019043 counted (82d8790bd's run cancelled: same code, formatter noise). Next: wait the run, commit rows from its artifacts, write Results, PR draft into claude/release-v0.
2026-12-25 16:43 UTC: claimed. Next: the brief.

## Result
