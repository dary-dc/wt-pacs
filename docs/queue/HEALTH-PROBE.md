state: started
started: 2026-12-06 05:42 UTC
heartbeat: 2026-12-06 05:57 UTC
by: n2N4NDcS
outputs: `claude/health-probe` (from `claude/cert-renewal` a985c55f9) at c7d5f99f0; not merged
## Resume

Done and pushed: `2aca884d2` (probe binary, server's PROBE_ALPN answer, 3 tests, compose healthcheck on server and exact and
under compose.host.yml, both Containerfiles, server-start.sh's /certs/serving.pem link, deploy/README.md §Health). Mutants
M1-M5 killed, M6 (server closes without awaiting the handshake) survives as equivalent: script in the result.
Done also: the image built and run (healthy, hung, resumed, supplied cert; README §Health), docs/lines/release.md. Running: `scripts/gate.sh --quick` (prerequisites installed). Next: the result, the draft PR into `claude/cert-renewal`.
