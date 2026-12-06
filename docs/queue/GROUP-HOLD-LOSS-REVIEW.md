state: started
started: 2026-12-06 09:36 UTC
heartbeat: 2026-12-06 09:43 UTC
by: iN6hXktB
outputs: findings in this file; nothing merged
## Resume
Claimed 2026-12-06 09:36 UTC, GROUP-HOLD-LOSS's last push 09:17:39 (the clock read 09:36:33, so 19 min quiet, not 20: claimed a minute early). Reviewing `claude/group-hold-loss` at `59d73c70d` against its
base `972b5fe3b`: the cause, the test failing on the parent, the mutants, the gate, the timing rows in `docs/queue/GROUP-HOLD-LOSS/`.

2026-12-06 09:40 UTC: done so far, on `59d73c70d`: the diff read (4 files: the one-line fix, the test, `adr-unit.md` §3's line, the line doc);
`client/view/window.test.mjs` passes (65 s); six mutants of `holdsAGroup` run in copies under the scratchpad: the parent's line,
`order` alone, `wanted` for `order` and `false` killed by the new test only; no keyframe check killed (19 never decoded);
`order.has(d.next + 1)` **survives**. Rows re-summarised by hand: medians and the 3 errors (all arm AA, LOSS rounds 5, 7, 14) match.
Next: the gate (setup running: wasm target, wasm-pack 0.15.0, openjph, xxh3, `.venv`, transport WASM), then the findings.

2026-12-06 09:43 UTC: the surviving mutant is **not equivalent**: a variant of the new test with the run paused at 23 (the group's last frame; want
16-23, then 32-39 and 23) passes on the fix and fails on the parent and on `order.has(d.next + 1)` (copies under the scratchpad).
The new test passes 3 of 3 runs. Gate running (`ingest/tools.sh`, then `PYTHON=.venv/bin/python scripts/gate.sh`, full, dockerd up).
If resumed: redo the setup of 09:40 and this gate on `59d73c70d`, then write the findings.
