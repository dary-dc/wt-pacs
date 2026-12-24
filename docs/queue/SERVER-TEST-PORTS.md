state: done
started: 2026-12-24 14:02 UTC
heartbeat: 2026-12-24 14:39 UTC
by: 224yH95s
outputs: claude/server-test-ports 24da600da, PR 819; CI gate run 51602074861 green

## Resume

2026-12-24 14:33 UTC: PR 819 open at 24da600da; CI gate run 51602074861: parts, native, lab, deploy green; product still running. Next: its conclusion, then ledger.py done.
2026-12-24 14:13 UTC: PR 819 draft into claude/server-bound-address at 24da600da. Waiting on CI gate run 51602074861 on claude/release-server-test-ports, then ledger.py done.
2026-12-24 14:12 UTC: 24da600da pushed (line doc); 3x runs green, mutations done; local gate stops at WASM prereq (container can't build it); CI gate on claude/release-server-test-ports. Next: read CI run, open draft PR into claude/server-bound-address, done.
2026-12-24 14:07 UTC: cff82e98e pushed: tests bind port 0 via serving(); probes and dial retries gone; one run each of default/telemetry/lab-levers green. Next: 3 runs per feature set, mutations (single dial w/o bound; key-before-bind), gate, line doc, PR.
2026-12-24 14:02 UTC: Branch claude/server-test-ports from 7145fc00b pushed, no commits yet. Next: rewrite server/src/transport/server.rs tests' Fixture to BoundServer::bind wt_port 0.
2026-12-24 14:02 UTC: claimed. Next: the brief.

## Result

Done: `claude/server-test-ports` at `24da600da`, draft PR 819 into `claude/server-bound-address`. Tests only, in `server/src/transport/server.rs`.
One helper, `serving`, binds with `BoundServer::bind` on port 0 and returns the bound port with the spawned server. Removed: `free_port`, `free_port_for_both`, `until_bound` and its own test, the Fixture's port, and the retries in `dial`, `connect_tcp` and the held-dial test. Each is now one dial with its old deadline.
Measured (cloud container, x86_64, loopback; behaviour only, no times): three runs each of default (168 passed), telemetry (174), lab-levers (187), lab-classify filtered (1) and the image's whole feature set (204). No failure.
Mutation 1: `serving` put back to a probed port that is not waited for. 7 tests fail, all of them TCP dials. QUIC dials pass because QUIC resends its first flight.
Mutation 2: an early UDP bind of the configured port. The key test fails with the bind's error. That test now holds a UDP port and so proves the key is read before the bind. This replaces the old after-the-fact probe.
Gate: green in CI, run 51602074861 on `claude/release-server-test-ports` (product, lab, native, deploy). It could not run here: this container cannot build the WASM transport, the gate's first prerequisite. Line docs checked within size on the tree merged onto `claude/release-v0`.
Raw rows: `docs/queue/SERVER-TEST-PORTS/`.
For the owner: the server's tests used to guess a free port, let it go, and hope the server got it, so a busy machine could make them fail at random. Now the server picks the port itself and the test asks it which one it took. Nothing in the product changed.
