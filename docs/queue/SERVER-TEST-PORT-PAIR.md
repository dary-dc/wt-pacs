state: done
started: 2026-12-25 23:58 UTC
heartbeat: 2026-12-26 00:21 UTC
by: Naih8Mka
outputs: claude/server-test-port-pair 4ced36228, PR 946

## Resume

2026-12-26 00:17 UTC: fix 9b5eb24c9, protocol 7897d5912, line doc eb01670cf; gate can't run here (no wasm-pack), its server steps green (docs/queue/SERVER-TEST-PORT-PAIR/server-steps.log); waiting CI run 51868194282; next: results into the evidence page, draft PR into claude/release-v0, ledger.py done
2026-12-26 00:03 UTC: fix 9b5eb24c9, workflow+protocol 7897d5912 pushed (first run 51868083571 cancelled: it started before the protocol page); next: read the run on 7897d5912 (gh api actions/runs?branch=claude/server-test-port-pair), results into docs/transport/evidence/a-test-port-held-on-tcp.md, gate, line doc, draft PR into claude/release-v0
2026-12-26 00:01 UTC: fix pushed 9b5eb24c9 (option a, test helper rebinds on AddrInUse; mutants fail); next: 200-run CI workflow on this branch, then gate, line doc, draft PR
2026-12-25 23:58 UTC: claimed. Next: the brief.

## Result

Done. Option (a): the server's tests bind again, up to eight times, on `AddrInUse` (`binding_again_while_taken` in
`server/src/transport/server.rs`, used by `serving`, the port-0 test and the stop test; `ServeConfig` derives `Clone`).
The product's bind is unchanged. Cause (theory, forced in behaviour): port 0's free UDP number held on TCP by another test.
Forced: `a_bind_that_finds_its_port_taken_binds_again` (first bind's TCP port held) green; mutants one-bind and
never-taken both red. 200 runs each arm, interleaved, ten `ubuntu-24.04` runners (run 51868194282, protocol pushed at
`7897d5912` before it): before 0/200 red, after 0/200 red; idle runner only, so the rate under the gate's load is not
shown and the rebind is kept (derived: idle rate under ~1.5 %). Two runs cancelled, not counted: 51868083571 (started
before the protocol page) and 51870019879 (the results commit). Evidence:
`docs/transport/evidence/a-test-port-held-on-tcp.md` with raw rows. `scripts/gate.sh` not runnable here (no `wasm-pack`):
its server steps green one by one (`docs/queue/SERVER-TEST-PORT-PAIR/server-steps.log`); CI's gate did not run.
Draft PR 946 into `claude/release-v0`; SERVER-TEST-PORT-PAIR-REVIEW next.
For the owner: only tests ask for "any port", so readers are untouched; the tests now ask again when the port they got
is busy for its second use, and 400 runs on GitHub machines were all green.
