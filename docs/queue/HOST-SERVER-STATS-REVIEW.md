# HOST-SERVER-STATS-REVIEW

state: started
started: 2026-12-09 04:47 UTC
heartbeat: 2026-12-09 04:54 UTC
by: EsiPQBg1
outputs: this file
## Resume
2026-12-09 04:47 UTC: claimed. Next: read HOST-SERVER-STATS's status file and its branch's diff against claude/release-v0, run its tests and the gate.
2026-12-09 04:48 UTC: diff read (badd75039 against claude/release-v0 1eb506963); runner_test.py passes (3 of its new and old tests shown ok). Running: the -stats server image built as image.yml builds it (dockerd started here; COMPOSE_BAKE=false BUILD_CA=<the proxy CA> REGISTRY=mirror.gcr.io/library SERVER_FEATURES=telemetry docker compose -f deploy/compose.yml build server). Next: the two telemetry tests, mutants, findings.
2026-12-09 04:54 UTC: the -stats image builds (1 min 56 s here) and its sampler writes and path-stats.sh collects closing rows (loopback, the native client with --raw-quic). B1 found: `a_session_shorter_than_the_interval_leaves_its_totals` fails 9 of 30 runs (sent_bytes 46 B short of the final count: the close packet the sampled side sends itself). M1 found: a client that exits without a clean close leaves its closing row 30 s later (3 of 5 sessions). Next: B1 fixed on claude/host-server-stats (the test's claim to one close packet, the doc's clause), 40 runs, mutants; findings; HOST-SERVER-STATS-FIX-REVIEW appended.
