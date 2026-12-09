state: started
started: 2026-12-09 13:36 UTC
heartbeat: 2026-12-09 13:38 UTC
by: m8CRuwFa
outputs: findings in this file; scratch in docs/queue/API-V0-D2-PROBE-REVIEW/
## Resume
Done: the diff read; callers found (only viewer.js makes a View; it calls none of the moved names, before or after); the
door's callers in lab/viewer/hooks.js (4) and levers.js (1) all moved; surface 22 -> 16 reproduced (constructor and
`current` counted; 21 -> 15 methods); mutants R1-R3 in API-V0-D2-PROBE-REVIEW/mutants.txt (R1 survives).
Drafted: m1 clock.js keeps source "posted" (dead with tick gone); m2 close's page half untested (R1, pre-existing).
Per-commit cheap claims in per-commit.txt (all as claimed). Next: the gate --quick on the tip is running; wasm-pack installed (cargo install wasm-pack --locked);
client/transport/wasm/build.sh; then scripts/gate.sh --quick in /tmp/claude-0/d2 (detached at deb80c254) and on a3907b5fb,
26f976163 (expect the comment budget only), 281f35ae1.
## Result
