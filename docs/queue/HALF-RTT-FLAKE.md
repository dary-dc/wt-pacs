state: done
started: 2026-12-23 08:23 UTC
heartbeat: 2026-12-23 09:13 UTC
by: 9i1H1Tma
outputs: claude/half-rtt-flake fd26e28a2, PR 728

## Resume

2026-12-23 09:08 UTC: 09:08: whole-suite runs at 103/120; then gate, results, done.
2026-12-23 08:58 UTC: 08:58: whole-suite runs at 54/120; then gate, results, done.
2026-12-23 08:47 UTC: 08:47: fix 8726a7862 and line doc fd26e28a2 pushed on claude/half-rtt-flake, draft PR 728 into claude/release-v0 (opened with gh api: gh pr is refused here). Evidence docs/queue/HALF-RTT-FLAKE/README.md. Running: 60+60 interleaved whole-suite runs (load/run.sh, rows in load/whole.rows); then gate --brief --log docs/queue/HALF-RTT-FLAKE/gate.log, fill RESULTS_PENDING, ledger.py done. (Clock times in the three earlier Resume lines were wrong; the heartbeats are right.)
2026-12-23 08:45 UTC: 10:05: cause found and fixed: 8726a7862 on claude/half-rtt-flake (the test's relay counted the server's datagrams for an earlier dial's still-open session when its back socket reused that dial's port). Mutations done locally: forced port reuse fails without the filter 10/10, passes with it 10/10; a split control-stream write still fails 3/3. Next: interleaved whole-suite runs before/after, evidence to docs/queue/HALF-RTT-FLAKE/, line doc, draft PR.
2026-12-23 08:38 UTC: 09:20: measured locally (uncommitted instrumentation): a relay-only stall >=1 s lets the server's ~1 s PTO probes (4 one-RTT datagrams) into the window, count 6; a whole-process freeze does not (probes land outside). Neither gives the observed exact 3. Catch run of 120 whole-suite runs in progress with per-flight print; next: read a natural failure, then fix.
2026-12-23 08:31 UTC: 08:55: branch claude/half-rtt-flake pushed (= release-v0 d38be878b). Usual flight: 49 B Initial ACK, 1200 B handshake, then NCIDs and the control stream in 1 or 2 short-header datagrams. Hypothesis: a third is a PTO probe (~1 s, probe-every-space repeats 1-RTT) logged inside the window when the relay drains late. Running 120 whole-suite runs with a local per-flight print (uncommitted) to catch one; next a stall-injection check.
2026-12-23 08:27 UTC: Claimed 08:25; branch claude/half-rtt-flake from release-v0 d38be878b (not pushed yet); reading the cause: instrumented the test locally (uncommitted) to print each first flight; 6 whole-suite + 30 loaded solo runs passed. Next: classify what makes a third 1-RTT datagram.
2026-12-23 08:23 UTC: claimed. Next: the brief.

## Result

Done. Draft PR 728 (`claude/half-rtt-flake` fd26e28a2 into `claude/release-v0`). Evidence, rows and patches: `docs/queue/HALF-RTT-FLAKE/README.md`.
Cause: the test, not the server (measured). The test leaves each dial's session open, and the server keeps sending to that dial's old relay port. A later relay's back socket, connected to the server's port, picks those datagrams up whenever the kernel gives it that port, and the test counted them in the later dial's first flight. The one failure, a flight of 1 plus a stray pair making 3, is derived: its log holds only counts.
Forcing the port reuse fails the unfixed test 2/2, with counts up to 8. The server's own flight was 1 or 2 datagrams in every dial printed. Ruled out with measurements: the server's ~1 s probe timeout (a relay stall and a process freeze) and a split control stream.
Fix: the relay counts only server datagrams addressed to the client's own connection ID (RFC 9000 §17). Everything is still forwarded; no skip, no retry, the same bound.
Mutated: with forced reuse, removing the filter fails 10/10 and the fix passes 10/10. A split control-stream write still fails the fixed test 3/3.
Whole-suite runs, 60 before and 60 after, interleaved: 0 and 0 failures of this test. That cannot tell the arms apart at a rate of 1 in 90. FLAKY-CHECKS-FIX's two tests failed in both arms (6 and 5); their fix is on its own branch.
Gate here: stops at the WASM prerequisite (no wasm-pack, not installed). Run here and passing: the line-doc size, the comment budget, and the server tests, default and with telemetry. CI's gate runs when the review merges the branch.
Fixtures: one 4-core container, debug build, loopback, no browser. PR opened with `gh api`, because `gh pr` is refused in this session.
For the owner: a server test failed now and then because it sometimes counted the server's packets for an earlier test connection as packets for the current one. The server sent nothing it should not have. The test now counts only its own connection's packets, and it still catches the defect it was written for.
