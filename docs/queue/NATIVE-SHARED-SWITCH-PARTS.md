state: done
started: 2026-12-24 00:25 UTC
heartbeat: 2026-12-24 01:22 UTC
by: YwvGVS2C
outputs: claude/native-shared-switch-parts, 1847dba7b, PR 788

## Resume

2026-12-24 01:20 UTC: c78db28c8: results, verdict, design.md, line doc pushed. Next: the lab suite's flaky test checked, the draft PR into claude/native-nearby-depth, done
2026-12-24 01:08 UTC: waiting on run 51476455108 (started 00:51 UTC), then its artifact into §4
2026-12-24 00:56 UTC: gate (lab,native --quick --no-browser) green, log on the ledger e5292c007; waiting on run 51476455108 (gh api repos/dary-dc/wt-pacs/actions/runs/51476455108), then its artifact into §4
2026-12-24 00:52 UTC: 91f3cd77a: §3 lines on top written; run 51476455108 running; local gate: full gate refused at its prerequisites (no WASM build here), --quick --no-browser --parts lab,native running. Next: read the run's artifact into §4, design.md line, line doc, draft PR into claude/native-nearby-depth
2026-12-24 00:49 UTC: 515e78ed0: page pushed at 7e5463048, check run 51476455108 asked (native-shared-switch-parts.yml). Meanwhile: lines on top counted, line doc, design.md; then read the run: gh api repos/dary-dc/wt-pacs/actions/runs/51476455108
2026-12-24 00:47 UTC: cfdfa4ad9: lab --mode native tested (2 tests, 4 mutations killed, rerun after a stale-build fault in the mutation script). Next: first_version.py arm native, a workflow on this branch for the trial's cells
2026-12-24 00:43 UTC: cfdfa4ad9: lab --mode native tested (2 tests, 4 mutations killed). Next: first_version.py arm native, a workflow on this branch for the trial's cells, reconnect vs native interleaved
2026-12-24 00:41 UTC: 97951de7e: redial tested (4 tests, 6 mutations killed), lab --mode native builds. Next: lab tests for --mode native (re-ask, silence, frames exact), then the trial workflow on this branch
2026-12-24 00:36 UTC: 421bf213c: redial.rs builds, untested. Next: lab/switch-client --mode native driving it (same rows), its tests from rows_of, mutations; then the trial workflow
2026-12-24 00:32 UTC: 2f16bd524: transport Dialer + read hook, tested and mutated. Next: client/native/src/redial.rs (asks owed, silence, return check, tries, old closed from the new socket)
2026-12-24 00:31 UTC: 07eb80e0a: path.rs and netlink.rs moved into client/native, lab imports them, both test suites green. Next: transport's Dialer (one config, dial on a given endpoint, 0-RTT, a read hook), then redial.rs
2026-12-24 00:29 UTC: Plan: the seven are the plain reconnect (switch-cases §4). client/native gets path.rs and netlink.rs moved from lab (lab imports them), transport's Dialer (dial on a given endpoint), redial.rs (asks owed re-asked, silence, return check on the boot clock, tries; old closed from the new socket by rebinding the one endpoint); lab gains --mode native driving it; the trial's reconnect arm vs native interleaved on a runner (new workflow on this branch); lines on top counted from lab. Next: step 1 the move of path/netlink.
2026-12-24 00:25 UTC: branch claude/native-shared-switch-parts made from claude/native-nearby-depth 2f8e2b6ad, pushed; next: read lab/switch-client/src and client/native/src/transport.rs, write the plan
2026-12-24 00:25 UTC: claimed. Next: the brief.

## Result

The seven parts both orders share (the plain reconnect, switch-cases.md §4) are in `client/native`: `netlink.rs` and `path.rs` moved whole from `lab/switch-client`, which imports them; `transport.rs`'s `Dialer` (one configuration, a session on a given endpoint, a read hook); `redial.rs` (the dial off the loop with the browser's six tries, owed asks re-asked, the 3 s silence rule, the return check on the boot clock, the old connection closed from the new socket). The tries and the return check are new: no lab code had them.
Checked (*measured*, emulated): `lab/switch-client --mode native` through the trial's 7 cells, 12 rounds, interleaved with the harness's reconnect on one runner (run 51476455108; page pushed first at 7e5463048): no miss in 168 runs, 888 of 888 native frames byte-identical to the bundle, native − reconnect within ±7 ms a wait in every round, the new connection ready at the same millisecond; no core over 20 % busy. Scope: Linux rtnetlink, one runner; the silence rule, tries and return check exercised only by loopback tests.
Tests: 4 in client/native, 2 in the lab, 1 on the read hook; 11 mutations, each killed.
On top, in lines (*derived* from the lab's code, docs/native/evidence/shared-switch-parts.md §3): the move about 4 (its reachability check unbuilt); make-before-break at least about 110 (take-back, the mobile callback and the deadline re-ask unbuilt).
Gate: --quick --no-browser --parts lab,native green (log on the ledger); the full gate stops here at its prerequisites (no WASM build): CI's run is the full one.
Seen once in 6 runs of the lab suite here, not in 4 more: `a_frame_slower_than_the_silence_is_no_change` (the migrate arm's 300 ms silence on a 1 ms-a-datagram loopback relay, untouched code) failed under the suite's parallel load; nothing to be done in this row: it is a lab timing test with no product path, and the gate's run passed it.
For the owner: the parts every version needs to survive a network change are now in the native client itself, and on the trial's emulated switches they behave as the lab's reconnect did, every frame correct. No decision asked.
