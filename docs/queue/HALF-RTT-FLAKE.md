state: started
started: 2026-12-23 08:23 UTC
heartbeat: 2026-12-23 08:31 UTC
by: 9i1H1Tma
outputs: (none yet)

## Resume

2026-12-23 08:31 UTC: 08:55: branch claude/half-rtt-flake pushed (= release-v0 d38be878b). Usual flight: 49 B Initial ACK, 1200 B handshake, then NCIDs and the control stream in 1 or 2 short-header datagrams. Hypothesis: a third is a PTO probe (~1 s, probe-every-space repeats 1-RTT) logged inside the window when the relay drains late. Running 120 whole-suite runs with a local per-flight print (uncommitted) to catch one; next a stall-injection check.
2026-12-23 08:27 UTC: Claimed 08:25; branch claude/half-rtt-flake from release-v0 d38be878b (not pushed yet); reading the cause: instrumented the test locally (uncommitted) to print each first flight; 6 whole-suite + 30 loaded solo runs passed. Next: classify what makes a third 1-RTT datagram.
2026-12-23 08:23 UTC: claimed. Next: the brief.

## Result
