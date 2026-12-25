state: done
started: 2026-12-25 16:43 UTC
heartbeat: 2026-12-25 18:27 UTC
by: isgkrxu6
outputs: claude/native-change-on-apple 4c498a1b2, PR 907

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

Done: `claude/native-change-on-apple` `4c498a1b2`, draft PR 907 into `claude/release-v0`; page `docs/transport/evidence/native-change-on-apple.md`, pre-registered at `38099f44e`, amended after one void run (`5896dd0f5`), counted run CI 51825213115.
Sources (§1): `.handover` = "Only use the expensive interface when the when the primary one is not available" (SDK 26.5 headers); Network.framework takes it on macOS and iOS, URLSession only on iOS; the Multipath entitlement is iOS/iPadOS/visionOS only, and whether QUIC handover needs it no Apple page says; our server allows migration. A runner reaches its own server only over `lo0` and has no cellular, so the handover arm is not run.
Measured (macos-15, macos-26, loopback, a `feth` address deleted under a live quinn connection, 28 seeded rounds each): controls 64/64, 1 connection, 1.024 bytes in per byte needed; under the loss Apple's path monitor (default, wired, other) never spoke, 0 of 48: it lists only `en0`, no fake interface. The client heard of the loss at its next send, `EADDRNOTAVAIL`, 93–113 ms after the cut at a 100 ms pace; both arms timed out at 17/64, as the monitor-dropped check did.
Verdict (the page's third outcome): nothing decided between reconnect and migrate on the monitor's word; the failed send is a word our client can act on. Follow-up NATIVE-CHANGE-ON-APPLE-SEND-ERROR and its review appended (both arms on `--trigger stall`, no new code).
Also fixed: switch-client builds on macOS (`--monitor`, `--sources`, two tests, each mutated); the server's macOS build patch was the release's own (merged in).
Gate: `scripts/gate.sh --quick` stops at its prerequisites here (no WASM build in the container); CI did not run beyond the row's job.
Plain words: on Apple's cloud Macs we can pull an address out from under a live connection but not a real Wi-Fi radio, and Apple's network watcher does not see the fake card, so it never said "the network changed"; our app learned of the loss the moment it tried to send. The next row tests both of our ways acting on that refusal. No time here is an iPhone's.
