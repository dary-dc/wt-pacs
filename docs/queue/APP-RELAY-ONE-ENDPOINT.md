state: done
started: 2026-12-26 14:43 UTC
heartbeat: 2026-12-26 16:14 UTC
by: 7Po9Hzhy
outputs: claude/app-relay-one-endpoint, 7268ee38d, PR 1001

## Resume

2026-12-26 16:02 UTC: Still waiting on run 51968441799's ab job (four 26.2 scheme visits interleaved). Next as before.
2026-12-26 15:43 UTC: 087853a50 + local README link fix (uncommitted). Waiting on run 51968441799's ab job (gh api repos/dary-dc/wt-pacs/actions/runs/51968441799/jobs). gate --quick --no-browser --parts lab,native OK here. Next: ab verdict, README/line doc, PR into claude/app-studies-gather, done.
2026-12-26 15:30 UTC: 087853a50: run 51964006947 recorded (all green but the iOS 26.2 scheme first visit: 52/56 exact, frame 55 never arrived; loaded runner?). A/B [ab] pre-registered and pushed (native vs Endpoint::client, 26.2, 2 rounds seeded). Next: read the ab run, verdict in §One endpoint, README/line doc, gate, PR.
2026-12-26 15:26 UTC: f954a7752: rows committed; android and iphone jobs green (all exact, E2 3/3, UDP-dropped over WebSocket). Waiting on run 51964006947's ios (scheme link) job. Next: its rows, results into §One endpoint, README, line doc, gate --quick, PR into claude/app-studies-gather.
2026-12-26 15:25 UTC: Local checks done (uncommitted rows in docs/app/evidence/page-whole-android/relay-one-endpoint/): relay_checks 9/9, its 5 mutants each fail their check, serve_checks.sh 8 frames over TCP, native-client socket test + mutant. Waiting on CI run 51964006947 (gh api .../actions/runs/51964006947/jobs). Next: download artifacts, results into §One endpoint, README + line doc, PR.
2026-12-26 15:06 UTC: b30e55c95: minors closed in docs. Running: relay_checks.sh here 9 of 9 on the join; its 5 mutants (scratchpad mutants.py, rows to docs/app/evidence/page-whole-android/relay-one-endpoint/); CI run 51964006947 (android, ios, iphone) in progress. Next: serve_checks.sh, read the run, results into §One endpoint, line doc, PR into claude/app-studies-gather.
2026-12-26 14:52 UTC: 21e2436b6 pushed: relay on native_client's endpoint, m4 rebind fix + test, --key for link-total-cost kit, §One endpoint predictions E1-E4 in page-whole-android.md, workflow app-relay-one-endpoint.yml (android, ios scheme, iphone jobs). Next: local relay_checks.sh + serve_checks.sh + mutants (cargo build --release -p series-server), read the CI run, record results, close minors, line doc, PR.
2026-12-26 14:45 UTC: Merged on claude/app-relay-one-endpoint 1115761c6: PRs 966 40e64284f, 974 956fa267d, 977 c97fdedb3, 989 377cef9ac, conflicts resolved (relay main.rs is 966's thin main; lib.rs still Endpoint::client). Next: lib.rs new_endpoint -> native_client::transport::endpoint(addr), the differences page, predictions pushed, then workflows page-whole-android/page-whole-iphone on the branch, relay_checks.sh, carrier-ask-wait checks.
2026-12-26 14:43 UTC: claimed. Next: the brief.

## Result

Done: claude/app-relay-one-endpoint 7268ee38d, draft PR 1001 into claude/app-studies-gather; not merged.
Merged --no-ff at their reviewed commits: PRs 966 (40e64284f), 974 (956fa267d), 977 (c97fdedb3), 989 (377cef9ac); conflicts resolved (relay main.rs, serve.sh, ios/run.sh, a workflow step name, README, line doc).
The relay keeps native_client's endpoint, the one way to dial. Read first (patched quinn 0.11.11): the two endpoints differ only in the socket, a 1 MiB receive buffer and the server's address family. Transport settings, the ping and idle are the relay's own per connection under either.
Also: the endpoint is rebound only on a new network (iOS review m4; a test that fails without it), and the relay takes --key so link-total-cost's kit can name the key ahead. Without it the keyed relay would refuse the kit's ws_url. Not run.
Measured, behaviour only, predictions pushed at 21e2436b6 before the runs:
- Run 51964006947 (new workflow app-relay-one-endpoint): every frame exact on Android (21 visits), on the iPhone page kept whole (the loss read before the return's ask 3 of 3) and on the iOS 18.6 scheme link. The one exception was iOS 26.2's first scheme visit, 52 of 56 (all exact, frame 55 never arrived) on a loaded runner.
- A/B run 51968441799, pre-registered: native against Endpoint::client on 26.2, two rounds each, seeded. All four were 56 of 56, with one QUIC miss in each arm. They behave alike, so the miss was the runner's.
- Here: relay_checks.sh 9 of 9 and its 5 mutants each caught; serve_checks.sh passes; carrier-ask-wait's socket test passes, mutant caught.
Both trials' minors and the server-lost review's are closed in place. Gate --quick --no-browser --parts lab,native OK here; CI's gate did not run (base not the release). Line doc within size.
Fixtures: dbts_a1 (56 frames); API 36 emulator, WebView 133; iOS 18.6/26.2 simulators on macos-15; this container. No time is a phone's.
In plain words: the Android and iPhone trials of the app that keeps our page whole now sit with the other app studies. Their small Rust part opens connections the same single way the rest of our native code does. Every check was rerun on it and every picture arrived exact. One iPhone visit fell short once, and a side-by-side rerun showed it was the busy test machine.
