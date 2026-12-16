state: done
started: 2026-12-16 03:30 UTC
heartbeat: 2026-12-16 04:09 UTC
by: 2UnQaegV
outputs: claude/server-limits 5be5a8fe2, draft PR 545 into claude/release-v0

## Resume

2026-12-16 04:05 UTC: 2026-12-16 04:05 UTC: gate still running (PYTHON=.venv/bin/python, log in scratch).
2026-12-16 03:55 UTC: 2026-12-16 03:55 UTC: gate failed at the ingest merge test on a missing xxhash (gate checks numpy only, pre-existing); README venv installed; gate re-running with PYTHON=.venv/bin/python.
2026-12-16 03:48 UTC: 2026-12-16 03:48 UTC: prerequisites built (WASM pkg, decoders fetched, cargo-audit); scripts/gate.sh --brief running.
2026-12-16 03:43 UTC: 2026-12-16 03:43 UTC: gate stopped at prerequisites (no WASM pkg); installing README's prerequisites (wasm-pack 0.15.0, cargo-audit, decoder fetches) and re-running scripts/gate.sh --brief.
2026-12-16 03:34 UTC: 2026-12-16 03:34 UTC: docs pushed (5be5a8fe2); server suite green; 7 of 7 admission mutants killed. Next: scripts/gate.sh --brief, then status result, PR, done.
2026-12-16 03:33 UTC: 2026-12-16 03:33 UTC: admission 256/16 and compose cpus pushed on claude/server-limits 99caa46db; tokio workers measured under docker --cpus. Next: full server tests, mutants, docs corrected in place, gate --brief, PR.
2026-12-16 03:30 UTC: claimed. Next: the brief.

## Result

## Result

`claude/server-limits` 5be5a8fe2 from `claude/release-v0` 458c6c1c3; draft PR 545 into `claude/release-v0`.
Admission: `MAX_SESSIONS` 1024 -> 256, `MAX_SESSIONS_PER_ADDRESS` 64 -> 16. New test `the_defaults_admit_16_from_one_address_and_256_in_all` (16 from one address, the 17th refused; 256 in all, the 257th refused; through unset flags and `Default`): 7 of 7 mutants killed (255, 257, 15, 17, each default path set back to the old literal). Server suite 167 + 7 + 1 + 5 passed.
CPU limit: `cpus: "${SERVER_CPUS:-2}"` on `server` and `exact`; `docker compose config` shows 2 by default, 3 with SERVER_CPUS=3, 2 on both under `-f compose.host.yml --profile pair` (measured, Compose 5.7.1). 2 is a guess, stated as one.
Threads: the server sizes nothing to cores but tokio's workers; tokio 1.53.3 takes `available_parallelism`, which reads the cgroup quota rounded down (sources quoted in deploy/README.md §Container settings). Measured by intervention (tokio 1.53.3 probe, Docker 29.9.3, cgroup v1, 4-core cloud container, interleaved): none 4 workers, --cpus 2 -> 2, 1.5 -> 1, 1 -> 1. They match: no change proposed.
Docs corrected in place: docs/defaults.md (two rows and SERVER_CPUS), docs/WIRE.md, docs/transport/evidence/admission.md, transport-conclusions.md §9 item 9, deploy/README.md, docs/lines/release.md.
Gate: `PYTHON=.venv/bin/python scripts/gate.sh --brief` GATE OK in 804 s, 12 steps skipped by name (ingest build, nginx, lavapipe, netem, fetched stacks, GL display).
Fixtures and limits: unit tests on documentation addresses; the probe is not the server's image; nothing under `compose up` or load; neither number measured on a host.
n1: docs/defaults.md's Deploy rows point at compose.yml lines already stale before this change (exact's MEMLOCK `:40`, now :44); left. n2: without PYTHON the gate fails, not skips, at the merge test: it checks numpy, the test imports xxhash (pre-existing).
For the owner: a server now holds at most 256 sessions at once and 16 from one address (one household or office behind a router), a quarter of before; past half of either, unproved dials prove their address first, as before. Each server container is held to 2 cores by default (SERVER_CPUS, set per host); the server's thread pool shrinks to that limit on its own, so nothing else changed. Both numbers stay guesses: nothing has measured where a host runs out. Owner decision: none.
