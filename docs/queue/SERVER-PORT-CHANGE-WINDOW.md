state: done
started: 2026-12-21 17:03 UTC
heartbeat: 2026-12-21 17:16 UTC
by: fuXV8Lmk
outputs: claude/server-port-change-window cb9cb82ca, PR 589

## Resume

2026-12-21 17:12 UTC: 17:12 UTC: evidence, Decided row, line doc pushed (e5c58db78). Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/SERVER-PORT-CHANGE-WINDOW/gate.log, then draft PR into claude/release-v0, upstream issue text in the status file, ledger.py done.
2026-12-21 17:10 UTC: 17:10 UTC: fix pushed (b4ad1c174): patches/quinn-proto-0.11.19-port-only-mapped.patch; both tests pass 5/5, mutants M1-M4 and the emulation's killed. Next: docs/transport/evidence/port-only-change.md, design.md Decided row, line doc, gate, draft PR into claude/release-v0.
2026-12-21 17:08 UTC: 17:08 UTC: test pushed (e4013edac), fails 5/5 on the dual-stack view (cwnd to 12000), control kept 5/5; raw in docs/queue/SERVER-PORT-CHANGE-WINDOW/raw-before-fix.txt. Next: patches/quinn-proto-0.11.19-port-only-mapped.patch (migrate() compares to_canonical IPs), mutate, evidence line, gate, PR.
2026-12-21 17:03 UTC: claimed. Next: the brief.

## Result

Confirmed and fixed. Measured (loopback, one container without IPv6, the dual-stack socket emulated by the test's DualStackView, Cubic): the server as built (release-v0 aa8e4958e) reset an IPv4 client's congestion window to 12 000 B on every port-only change on its default dual-stack socket (5 of 5); the IPv4-only socket, the control, kept it (5 of 5).
Cause (source): quinn-proto 0.11.19 migrate() keeps path state only if remote.is_ipv4(); a dual-stack socket gives IPv4 peers as ::ffff:a.b.c.d (ipv6(7)) and nothing in quinn-udp/quinn canonicalises them.
Fix: patches/quinn-proto-0.11.19-port-only-mapped.patch (canonical-address compare), the repo's third build-time quinn-proto patch; after it, kept 5 of 5 on both sockets; a new IP still resets (second test). Mutants: four of the patch and one of the emulation, each killed.
RTT: kept estimators never raised min RTT (20 of 20); on loopback a reset is not visible in RTT, only in the window.
Outputs: claude/server-port-change-window cb9cb82ca, draft PR 589 into claude/release-v0; docs/transport/evidence/port-only-change.md, a Decided row in docs/transport/design.md, docs/lines/transport.md; raw rows, gate steps and the upstream quinn issue draft (not filed) in docs/queue/SERVER-PORT-CHANGE-WINDOW/ and this file.
Gate: gate.sh --quick --no-browser stops at prerequisites here (WASM client unbuilt; nothing installed); server, patch, budget, link and lab-patch steps run by hand, pass (3 link misses pre-exist on the base). Client, browser, ingest, deploy-audit and decoder steps not run.
Limits: no real [::] socket, no real NAT, no timing; the line for migration-mechanics.md §3 is written above for PR 579 (that file is not on release-v0).
In plain words: when a phone's carrier changes its port, the server threw away the speed it had learned and restarted from 12 kB; a one-line library patch keeps it, and a test holds it.
Owner: whether to file the drafted quinn issue upstream (text above).

## Upstream draft (quinn; not filed)

**Title:** NAT-rebinding exception in `migrate()` misses IPv4 peers on a dual-stack socket

`Connection::migrate()` (quinn-proto 0.11.19, `src/connection/mod.rs`) keeps congestion and RTT state only when
`remote.is_ipv4() && remote.ip() == self.path.remote.ip()`. On a server bound to `[::]` with `IPV6_V6ONLY` off,
an IPv4 client's address arrives IPv4-mapped (`::ffff:a.b.c.d`; quinn-udp decodes `AF_INET6` as `SocketAddr::V6`
and nothing canonicalises it), so `is_ipv4()` is false and every NAT rebinding of an IPv4 client resets the
congestion controller and RTT estimator, which RFC 9000 §9.4 allows a port-only change to keep.

Reproduction: a server endpoint on a dual-stack socket, a client on 127.0.0.1; grow the window with a transfer,
then `Endpoint::rebind` the client to a new port on 127.0.0.1; the server's `stats().path.cwnd` falls to the
initial window. On a `0.0.0.0` socket it is kept.

Suggested change: compare canonical addresses,
`let (ip, prev_ip) = (remote.ip().to_canonical(), self.path.remote.ip().to_canonical());`
`if ip.is_ipv4() && ip == prev_ip { ... }`. A move to a new IPv4 address still resets.

## The line owed to migration-mechanics.md §3

The brief puts the measured line in `docs/transport/evidence/migration-mechanics.md` §3; that file is on
`claude/migration-mechanics` (PR 579, into `claude/migration-official`), not on `claude/release-v0`, and a worker
pushes only its own branch. The result is in `docs/transport/evidence/port-only-change.md` on
`claude/server-port-change-window` instead; the line for §3's quinn row, for PR 579's next fix or merge:
"*Measured* 2026-12-21 (loopback, dual-stack emulated, `port-only-change.md`): as built, every port-only change of an
IPv4 client on the dual-stack socket reset the window to 12 000 B (5 of 5), the IPv4 socket kept it (5 of 5); PR 589's
quinn-proto patch keeps it on both."
