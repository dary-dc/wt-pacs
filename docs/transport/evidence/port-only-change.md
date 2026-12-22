# Does the server keep a connection's congestion window when only the client's port changes?

Asked 2026-12-21. A carrier's NAT rebinding changes a client's UDP port and
nothing else; QUIC lets the sender keep its congestion window and RTT estimate across that change. The source
reading that raised the question (the migration-mechanics study, draft PR 579, not merged) derived that this server
resets them every time. Labels: **source**, **derived**, **measured**.

## Sources (fetched 2026-12-21)

* RFC 9000 §9.4, <https://www.rfc-editor.org/rfc/rfc9000.txt>: "On confirming a peer's ownership of its new
  address, an endpoint MUST immediately reset the congestion controller and round-trip time estimator for the new
  path to initial values (see Appendices A.3 and B.3 of [QUIC-RECOVERY]) unless the only change in the peer's address
  is its port number. Because port-only changes are commonly the result of NAT rebinding or other middlebox
  activity, the endpoint MAY instead retain its congestion control state and round-trip estimate in those cases
  instead of reverting to initial values."
* ipv6(7), <https://man7.org/linux/man-pages/man7/ipv6.7.html>: "When you get an IPv4 connection or packet to an
  IPv6 socket, its source address will be mapped to v6."
* quinn-proto 0.11.19 (the version `scripts/patch_crate.sh` pins), `src/connection/mod.rs` `migrate()`:
  `// Reset rtt/congestion state for new path unless it looks like a NAT rebinding.` then
  `if remote.is_ipv4() && remote.ip() == self.path.remote.ip()` → `PathData::from_previous` (window and RTT
  estimator kept), else `PathData::new` (both reset).
* quinn-udp 0.5.16, `src/unix.rs` `decode_recv`: an `AF_INET6` source becomes `SocketAddr::V6` as the kernel gave
  it; no crate in the chain (quinn-udp, quinn 0.11.11, quinn-proto) calls `to_canonical` or `to_ipv4_mapped` on a
  received address (searched 2026-12-21).
* `server/src/transport/server.rs` `build_endpoint`: with no `--bind` the server binds `[::]` with `IPV6_V6ONLY`
  off (dual-stack), falling back to `0.0.0.0` only where that fails.

**Derived** from the four: on the default dual-stack socket an IPv4 client is `::ffff:a.b.c.d`, an IPv6 address to
quinn, so `remote.is_ipv4()` is false and every move, port-only included, resets the window and the RTT estimate.
The reset is in quinn's path layer, so it holds for every controller the server offers.

## Protocol (2026-12-21; written and run by the same session)

Two tests in `server/src/transport/server.rs`, on `claude/server-port-change-window`:
`an_ipv4_clients_port_change_keeps_the_congestion_window` and `an_ipv4_clients_new_address_resets_the_congestion_window`.
The server is `build_endpoint` as built, raw QUIC, Cubic (its window shrinks only on a loss, so a reset to the
initial 12 000 B shows). A quinn client on 127.0.0.1 receives 8 MiB; once the server has it all acknowledged, the
client's endpoint `rebind`s to a new port (on 127.0.0.1, or on 127.0.0.2 for the new-address test) with nothing in
flight; the server's `PathStats` (cwnd, min RTT) are read at the handshake, before the move and 100 ms after the
server sees the new address. Two sockets: the IPv4 one (the control, where the cause is off) and the dual-stack one.

**The fixture's limit**: the container has no IPv6 (`socket(AF_INET6)` fails, `EAFNOSUPPORT`), so the dual-stack
socket is emulated: the test's `DualStackView` wraps an IPv4 socket and maps every peer's address to `::ffff:…` on
receive and back on send, reporting `[::]` as its own, which is what ipv6(7) and quinn-udp's decoding above give
quinn. A run on a real `[::]` socket is owed (below).

## Results (measured, loopback, one container, 2026-12-21; the raw rows are on the work ledger, linked from
[`../../lines/transport.md`](../../lines/transport.md) §PRs)

| server | socket | port-only change: cwnd before → after (5 runs) | kept |
| --- | --- | --- | --- |
| as built (`release-v0` `aa8e4958e`) | IPv4 | 582 819 → 582 819; 395 592 → 395 592; 363 132 → 363 132; 3 926 194 → 3 926 194; 440 256 → 440 256 | 5 of 5 |
| as built | dual-stack (emulated) | 647 831 → 12 000; 780 486 → 12 000; 383 888 → 12 000; 462 149 → 12 000; 663 957 → 12 000 | 0 of 5 |
| with the patch below | IPv4 | 5 of 5 unchanged (317 872 to 857 041) | 5 of 5 |
| with the patch below | dual-stack (emulated) | 5 of 5 unchanged (370 454 to 4 989 736) | 5 of 5 |

* A move to a new IP (127.0.0.2) resets the window to 12 000 B on both sockets, with and without the patch
  (measured, the second test).
* The RTT estimate: where the window was kept, the minimum RTT never rose across the move (20 of 20); where it was
  reset, it rose in 2 of 5 (366 → 658 µs, 459 → 500 µs) and fell in 3, since a fresh estimator's first loopback
  samples land near the old minimum. On loopback the RTT reading does not tell a reset apart; the window does.
* Under the default-built BBR (the test's first form) the same reset showed once, 6 842 181 → 244 325 B (BBR's
  initial window); BBR's window moves with its own state, so three other runs could not show one.

## The fix (built, measured above)

`patches/quinn-proto-0.11.19-port-only-mapped.patch`, applied at build time with the two patches already carried:
`migrate()` compares `remote.ip().to_canonical()` with the old path's, so an IPv4-mapped peer whose IPv4 address is
unchanged keeps its path state as a plain IPv4 peer does. An IPv6 peer's port-only change still resets, as quinn
chose upstream (RFC 9000 allows either). Mutants: canonicalising one side only, taking the family from the raw
address, and comparing the address with itself each fail a test; `||` for `&&` fails the new-address test.

The cause is upstream's: a draft issue for quinn is on the work ledger beside the raw rows, not filed.

## Verdict and scope

**Measured on loopback, dual-stack emulated: the server as built reset an IPv4 client's congestion window on every
port-only change (5 of 5), and with the patch keeps it (5 of 5); the IPv4 socket kept it throughout.** Not shown: a
real `[::]` socket (no IPv6 here), a real NAT, any timing (the brief rules it out), and what the kept window is worth
on a link: a NAT-rebound phone on a cell link resumes at its old rate rather than from 12 000 B (*theory*, from
RFC 9000 above; unmeasured).

Owed: the two tests on a host with IPv6 against a real `[::]` socket, found by this measurement; run 2026-12-22
(§IPv6 below).

## IPv6: a real `[::]` socket (protocol 2026-12-22, written and run by the same session)

**Decides** whether the fix above is complete: whether what the emulation showed holds on the kernel's own
dual-stack socket, and what an IPv6 client gets. Outcomes: (a) every prediction below holds: the fix is complete as
scoped, and the IPv6 port-only reset stands as quinn's choice, recorded for the owner; (b) the IPv4-mapped port-only
change resets with the fix, or a new address keeps the window: the fix is incomplete, fixed here with its failing test
first; (c) the tests cannot run (no IPv6 on the runner): owed again, scope unchanged.

**Fixture**: a GitHub-hosted `ubuntu-24.04` runner (IPv6 on loopback; `fd00::2/128` added to `lo`), the workflow
`.github/workflows/ipv6-port-change.yml` at `4a427f523` (on its own branch, not carried into the release) driving `lab/port-change/run.sh`; loopback only, no NAT, no timing quoted.
The server is `build_endpoint` with no `--bind` (the default `[::]`, `IPV6_V6ONLY` off), raw QUIC, Cubic; the move
is the one above (8 MiB, then the client's endpoint rebinds with nothing in flight). Four tests in
`server/src/transport/server.rs`, ignored where IPv6 is missing:

| test | client: from → to | prediction, with the fix | prediction, without it |
| --- | --- | --- | --- |
| `on_a_real_dual_stack_socket_an_ipv4_clients_port_change_keeps_the_window` | 127.0.0.1 → 127.0.0.1, new port | kept | reset to 12 000 B (fails) |
| `on_a_real_dual_stack_socket_an_ipv4_clients_new_address_resets_the_window` | 127.0.0.1 → 127.0.0.2 | reset | reset |
| `an_ipv6_clients_port_change_resets_the_window` | ::1 → ::1, new port | reset (quinn keeps IPv4 only) | reset |
| `an_ipv6_clients_new_address_resets_the_window` | ::1 → fd00::2 | reset | reset |

Each arm (with the fix, without it) is built once and run 5 times, the 10 runs in an order seeded `20261222`.
Refuted by any cell off its prediction, each reported. Two mutants of the fix, run once: comparing addresses without
the IPv4 condition must fail the third test; keeping the window always must fail the second, third and fourth.

### Results (measured, 2026-12-22; one GitHub `ubuntu-24.04` runner, loopback)

Run 50935843171 of `ipv6-port-change` at `4a427f523`; the raw rows (order, per-run logs) are on the work ledger,
linked from [`../../lines/transport.md`](../../lines/transport.md) §PRs. The server's peer was `[::ffff:127.0.0.1]`
for the IPv4 client and `[::1]` for the IPv6 one in every run, so the socket was the kernel's dual-stack `[::]`.

| test | with the fix: cwnd before → after (5 runs) | without it (5 runs) |
| --- | --- | --- |
| IPv4 client, port only | kept 5 of 5 (3 694 272 to 7 132 980 B, unchanged) | reset to 12 000 B, 5 of 5 |
| IPv4 client, 127.0.0.1 → 127.0.0.2 | reset to 12 000 B, 5 of 5 | reset, 5 of 5 |
| IPv6 client, port only | reset to 12 000 B, 5 of 5 | reset, 5 of 5 |
| IPv6 client, ::1 → fd00::2 | reset to 12 000 B, 5 of 5 | reset, 5 of 5 |

Every cell on its prediction; no miss. Mutants: without the IPv4 condition the IPv6 port-only test failed (window
kept, 3 906 518 B) and nothing else; keeping the window always failed the other three as predicted.

**Verdict and scope**: on a real `[::]` socket the fix does what the emulation showed: an IPv4 client's port-only
change keeps the window, every new address resets it, and an IPv6 client's port-only change resets it, as quinn
chooses upstream. The fix is complete as scoped. Not shown: a real NAT or carrier, a phone, any time, and what a kept
window is worth on a link (*theory*, as above). Whether an IPv6 client's port-only change should keep its window too
is a choice RFC 9000 §9.4 leaves open; nothing here measures how often an IPv6 client's port changes alone (*theory*:
IPv6 paths are seldom NATed, so it is rarer than for IPv4), so it is left as quinn has it.

## For the owner, in plain words

When a phone's carrier quietly changes the port its traffic leaves from, the server is allowed to keep sending at
the speed it had learned. Ours did not: because the server listens for both IPv4 and IPv6 on one socket, every IPv4
phone looked like an IPv6 one to the QUIC library, which then threw the learned speed away and started over from
12 kB. A one-line change to the library's copy we already patch fixes it, and a test now holds it. The library's own
authors should get the same fix; the text is drafted, not sent.

The fix was first checked on a machine without IPv6, by imitating the dual-listening socket. On a machine that has
IPv6 it held exactly: an IPv4 client whose port changes keeps its speed, any client that really moves to a new
address starts over, as the standard requires. An IPv6 client whose port alone changes still starts over; the
standard allows either, the library chose that, and such changes are rarer on IPv6 since it seldom goes through NAT.
Keeping its speed too would be a one-line change to the same patch, if you ever want it.
