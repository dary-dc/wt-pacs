# HOST-SERVER-STATS

state: started
started: 2026-12-09 03:37 UTC
heartbeat: 2026-12-09 03:47 UTC
by: dz2pYvAu
outputs: (pending) a branch from claude/release-v0
## Resume
2026-12-09 03:37 UTC: claimed. Next: read the brief (docs/queue-2026-12-09.md), docs/lines/transport.md §Open, the lab deploy's
job and the server's session code on claude/release-v0; then the per-session stats, off by default, tests.
2026-12-09 03:47 UTC: read. The sampler exists, lab-only: lab/server-telemetry/src/path.rs (series-server's `telemetry` feature,
`WTPACS_PATH_TELEMETRY`), rtt, min rtt, cwnd, lost packets and bytes, sent packets, a row a second, none after close. Plan on
claude/host-server-stats (from claude/release-v0 1eb506963): (1) the sampler adds sent bytes, a wall-clock stamp and one closing
row a session (a session shorter than the interval leaves none today); (2) the Containerfile takes SERVER_FEATURES (empty by
default), image.yml also pushes wt-pacs-server-lab built with `telemetry`; (3) deploy.sh `stats` deploys that image with the
sampler on, rows in the container's /tmp; a job path-stats.sh moves them into $RESULTS; (4) tests: sampler, runner_test for the
scripts; gate --quick.
## Result
