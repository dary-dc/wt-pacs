state: started
started: 2026-12-21 17:03 UTC
heartbeat: 2026-12-21 17:12 UTC
by: fuXV8Lmk
outputs: claude/server-port-change-window e5c58db78

## Resume

2026-12-21 17:12 UTC: 17:12 UTC: evidence, Decided row, line doc pushed (e5c58db78). Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/SERVER-PORT-CHANGE-WINDOW/gate.log, then draft PR into claude/release-v0, upstream issue text in the status file, ledger.py done.
2026-12-21 17:10 UTC: 17:10 UTC: fix pushed (b4ad1c174): patches/quinn-proto-0.11.19-port-only-mapped.patch; both tests pass 5/5, mutants M1-M4 and the emulation's killed. Next: docs/transport/evidence/port-only-change.md, design.md Decided row, line doc, gate, draft PR into claude/release-v0.
2026-12-21 17:08 UTC: 17:08 UTC: test pushed (e4013edac), fails 5/5 on the dual-stack view (cwnd to 12000), control kept 5/5; raw in docs/queue/SERVER-PORT-CHANGE-WINDOW/raw-before-fix.txt. Next: patches/quinn-proto-0.11.19-port-only-mapped.patch (migrate() compares to_canonical IPs), mutate, evidence line, gate, PR.
2026-12-21 17:03 UTC: claimed. Next: the brief.

## Result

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
