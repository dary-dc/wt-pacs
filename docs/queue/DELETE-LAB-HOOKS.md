state: started
started: 2026-12-06 08:21 UTC
heartbeat: 2026-12-06 08:25 UTC
by: a1bWuMfv
outputs: claude/delete-lab-hooks 8e69011fd (probes startOnNeed b3c61c639+5701ac1ca, recycleAtBytes 8e69011fd); not merged
## Resume

2026-12-06 08:25 UTC: probes 1 (startOnNeed) and 2 (recycleAtBytes) committed on claude/delete-lab-hooks, each with the tests that only test
it removed (probe 1's test kept as the pool's asks-first and per-decoder clause, two mutants killed). The keep-going gate not run yet
(the WASM client and wasm-pack were building). Next: probe 3 readMin (TS transport; dist/session.js rebuilt and its pin), then
survival overrides, cfg.transport, View lab/ledger/check/tick, the view worker's check import, server lab_frame_cache.rs,
lab_levers.rs; then a keep-going copy of scripts/gate.sh (run() records a failure and continues) at each probe, each probe's own
breakage seen by restoring its removed tests on the parent. Evidence page: docs/client/evidence/lab-hooks-probe.md on the branch.
