state: started
started: 2026-12-06 05:42 UTC
heartbeat: 2026-12-06 05:51 UTC
by: n2N4NDcS
outputs: `claude/health-probe` (from `claude/cert-renewal` a985c55f9) at 2aca884d2; not merged
## Resume

Done and pushed: `2aca884d2` (probe binary, server's PROBE_ALPN answer, 3 tests, compose healthcheck on server and exact and
under compose.host.yml, both Containerfiles, server-start.sh's /certs/serving.pem link, deploy/README.md §Health). Mutants
M1-M5 killed, M6 (server closes without awaiting the handshake) survives as equivalent: script in the result.
Running: `scripts/gate.sh --quick`. Next: a real container run if a docker daemon starts here; docs/lines/release.md; result.
