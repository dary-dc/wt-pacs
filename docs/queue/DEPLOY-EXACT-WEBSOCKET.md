state: done
started: 2026-12-22 23:00 UTC
heartbeat: 2026-12-22 23:06 UTC
by: g444PQPr
outputs: claude/deploy-exact-websocket 8eeea3e50, PR 682

## Resume

2026-12-22 23:02 UTC: 8a28be141 pushed: fix + README correction, test passes, 3 mutants caught. Next: scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/DEPLOY-EXACT-WEBSOCKET/gate.log, line doc, PR.
2026-12-22 23:01 UTC: 4eff70d82 pushed: deploy/compose_test.py fails on exact (no --websocket). Next: command [--websocket] on exact, README check-fastpath line corrected, gate, line doc, PR.
2026-12-22 23:00 UTC: claimed. Next: the brief.

## Result

D1 fixed on `claude/deploy-exact-websocket` `8eeea3e50`, draft PR 682 into `claude/release-v0`, not merged.
Shown first (read, then checked on the resolved config): with `compose.yml` alone under `--profile pair`, `docker compose config` gives `exact` no `command`. The server image has no CMD, so `exact` had no `--websocket` and no TCP listener, while its TCP 4434 was published.
A pair's `?client=ws` dials 4434 for its exact frames because `exact`'s transport file names no `ws_url`. That this dial fails is *derived* from the code and the README; it was not run.
Check: `deploy/compose_test.py` (in the gate's deploy steps, skipped without docker compose) failed at `4eff70d82`. It passes after the fix. Three mutants were caught: the defect itself, the flag dropped from `compose.host.yml`, and the TCP publish moved.
Fix, as `deploy/README.md` already promised ("`exact` needs the flag as well, and keeps its own TCP 4434"): `command: ["--websocket"]` on `exact`. README's `check-fastpath` line was corrected in place: the server image does not ship it.
Fixtures and limits: compose v5.8.1 config only, no daemon. No pair was run over the WebSocket anywhere; CI's deploy job runs no pair.
Local `gate.sh --quick` stopped at its prerequisites because the container has no WASM client (log: `docs/queue/DEPLOY-EXACT-WEBSOCKET/gate.log`). These ran green: the deploy steps, the new check and the comment budget. `gate.yml` does not run on PRs into `claude/release-v0`, so the review's merged-tree gate is the full run.
For the owner: in the default deploy, the second server, which serves an optimal-quality series' exact images, never turned on its TCP fallback. A reader on a network that blocks UDP would have gotten the fast preview but never the exact images. One line in the compose file fixes it, and a new check catches it if it comes back.
