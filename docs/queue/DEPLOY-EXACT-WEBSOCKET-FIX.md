state: done
started: 2026-12-23 00:11 UTC
heartbeat: 2026-12-23 00:13 UTC
by: bvZjfpfb
outputs: claude/deploy-exact-websocket, c411ad98f, PR 682

## Resume

2026-12-23 00:12 UTC: m1, m3 done at c411ad98f on claude/deploy-exact-websocket (mutant 4434:4434/tcp fails now, passes at 8eeea3e50); next: gate --brief, PR 682 body, ledger.py done
2026-12-23 00:11 UTC: claimed. Next: the brief.

## Result

Done on `claude/deploy-exact-websocket` at `c411ad98f` (PR 682, draft, body updated); the review's m1 and m3 closed, nothing else changed.
- m1 (measured on the resolved compose config, docker compose v5.8.1 in this container, no daemon): `test_exact_publishes_its_tcp` now asserts the publish ("4434", target 4433, tcp). The mutant `4434:4434/tcp` passed at `8eeea3e50` and fails after; the unmutated file passes.
- m3 (read): `docs/defaults.md` §Deploy's start-flags row now says that under `compose.yml` both services add `--websocket`. It quotes `deploy/README.md` verbatim: "The WebSocket fallback is on in both modes (`--websocket`)". Its set-at lines were re-read: `server-start.sh:35–36`, `:22–28`; `compose.yml:21`, `:51`; `compose.host.yml:8`, `:16`.
- Ran green: `compose_test.py`, `server_start_test.sh`, the comment budget. The full gate stopped at its prerequisites because this container has no `wasm-pack` (log: `docs/queue/DEPLOY-EXACT-WEBSOCKET-FIX/gate.log`). `gate.yml` runs on no push to this branch.
- Limits: nothing was run on a deployment or end to end over `?client=ws`.
For the owner: the deploy check now also catches a port mapped to the wrong container port, and the defaults page describes the start flags as they are. DEPLOY-EXACT-WEBSOCKET-FIX-REVIEW is next.
