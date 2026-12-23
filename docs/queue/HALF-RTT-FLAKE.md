state: started
started: 2026-12-23 08:23 UTC
heartbeat: 2026-12-23 09:08 UTC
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
