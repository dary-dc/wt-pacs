state: started
started: 2026-12-06 04:06 UTC
heartbeat: 2026-12-06 04:25 UTC
by: AYLiSu1Q
outputs: findings here and in PR 499's body; not merged
## Resume
2026-12-06 04:25 UTC: gate --quick still running (built client/transport/wasm first; its first run stopped at that prerequisite).
2026-12-06 04:12 UTC: server suite green (157+7+1); m2/m3 mutants killed (3 of 3); scripts/gate.sh --quick running at f865dfd5f in /home/user/eo.
2026-12-06 04:10 UTC: B1 reproduced closed and reopened (fix reverted) with docs/queue/ENDPOINT-ORIGIN-FIX-REVIEW/run.sh (Chromium WebTransport from three page origins against the servers demo-pair.sh starts with DIAL=127.0.0.2; raw WebSocket upgrades against a twin with the same arguments plus --websocket); demo-pair_test.sh fails 4 lines with the fix reverted, ok with it. Next: server suite, m2/m3 mutants, scripts/gate.sh --quick in worktree /home/user/eo (needs cargo install wasm-pack, fetch_openjph.sh, fetch_xxh3.sh, pip install xxhash), then the result and PR 499's body.
