# Which levers closed for want of a browser peer come back for a QUIC part?

Candidates A and C ([`../design.md`](../design.md) §Open 1) put a quinn client on the phone: the QUIC part (A) or the native
core (C), both speaking `wt-pacs/1` to the server's raw door (`--raw-quic`). Five levers were closed because no browser
could act on them, or because the server had no raw door. This page reads each one again for that peer. Written
2026-12-23 from sources and the repository's own documents. **Nothing was built, run or measured.** Every claim is
labelled **source** (quoted, or read at a named version), **theory** (reasoned from sources), **derived** (arithmetic on
measured terms) or **measured** (an earlier run, cited with its fixture). Base: `claude/release-v0` at `d38be878b`.

**The decision.** Which levers come back for the QUIC part of A and C, and which existing cell or rig would settle each.
The possible outcomes for each lever are: *back*, with the run that settles it; *back, but not for a network change*;
or *stays closed*, with the reason that still holds.

## Sources

Fetched 2026-12-23. The sha256 column gives the first 12 hex digits of each fetched file.

| source | where | sha256 |
| --- | --- | --- |
| quinn-proto 0.11.19, the version in `Cargo.lock`. The three patches under `patches/` touch none of the code read here. | static.crates.io `.crate` | `0e750cca55fe` |
| RFC 9000 (QUIC) | rfc-editor.org `rfc9000.txt` | `f88aae47f8b1` |
| socket(7) | man7.org `socket.7.html` | `45a08136d02b` |
| Linux v6.12, `net/core/sock_reuseport.c` | the kernel's GitHub mirror, tag `v6.12` | `4822e988a545` |
| draft-ietf-quic-load-balancers-21, August 2025 | ietf.org archive | `3510ae6292c6` |

## 1 · The levers

### 1.1 A UDP payload above 1 472 bytes

* **Why it was closed** (source, [`../../adr/disk-access.md`](../../adr/disk-access.md) §8): "Closed for browser clients:
  Chromium 141 advertises 1 472 and quinn takes the smaller bound … Reopen only for a native peer". Its worth was
  measured: "−35 % CPU, +55 % throughput with a quinn peer". The link was a jumbo-frame LAN
  ([`../../transport/transport-conclusions.md`](../../transport/transport-conclusions.md) §5).
* **What a quinn peer changes** (source, quinn-proto `config/mod.rs:96–99`). quinn's own default sets the peer's bound
  to the Ethernet size: the value "Defaults to 1472, which is the largest UDP payload that can be transmitted in the typical
  1500 byte Ethernet MTU. Deployments on links with larger MTUs (e.g. loopback or Ethernet with jumbo frames) can raise
  this". MTU discovery searches only up to "the minimum of `MtuDiscoveryConfig::upper_bound` and the
  `max_udp_payload_size` transport parameter received from the peer" (`config/transport.rs:682–683`). That upper bound
  defaults to 1452 (`:750`). So a native client could advertise 4 000. Whether a path carries 4 000 is the path's
  business, not the client's.
* **On a network change** (theory, from source). A move to a new IP address builds a new `PathData`
  (`connection/mod.rs:3069–3080`). Its MTU discovery starts again from the initial MTU, keeping the peer's original bound
  (the test `migrate_detects_new_mtu_and_respects_original_peer_max_udp_payload_size`). A phone's Wi-Fi or mobile path
  to a server has a 1 500-byte hop somewhere, in the typical case quinn's doc names. So the gain stays 0 there. A higher
  bound costs only a few more probes after each move. A re-dial pays the same search.
* **Verdict: stays closed for A and C on a phone.** The reason is now the path, not the peer. It comes back only for a
  LAN with jumbo frames, which is not this goal.
  One related open item applies to a quinn peer as it does to Chromium: raising quinn's 1 452 upper bound to 1 472
  ([`../../transport/transport-conclusions.md`](../../transport/transport-conclusions.md) §9 item 6). quinn advertises 1 472
  by default.
* **A cell, if wanted:** the relay cell that counted 85 k datagrams (transport-conclusions §5), run with the switch client
  (`lab/switch-client/`) as the peer. It would show only the size each side discovers.

### 1.2 0-RTT and resumption on a re-dial

* **Why it was closed** (source, [`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §Resumption and 0-RTT): "Chrome never
  offers a PSK on a WebTransport dial: none of 216 dials in Chromium 141 … Revisit when Chrome resumes WebTransport
  sessions."
* **Already covered, not redone here.** The question is open in the network-change work:
  * [`native-migration.md`](native-migration.md) §2 reads, from source, that "A 0-RTT reconnect cannot run against today's
    server". Its arm D0 is predicted but cannot run yet.
  * [`migration-arms-emulated.md`](migration-arms-emulated.md) I3 refused 0-RTT 3 times of 3.
  * `docs/transport/evidence/reconnect-0rtt.md` on `claude/reconnect-0rtt` (PR 588, draft, reviewed) states what 0-RTT,
    resumption and a NEW_TOKEN could take off a re-dial, and what the server would change.
  * The switch client's `--zero-rtt` is the arm.
* **Verdict: back.** It is settled there.

### 1.3 ACK frequency toward the client

* **Why it was closed** (source, [`../../CLIENTS.md`](../../CLIENTS.md) §ACK frequency, by browser): "The flag and the log
  field were removed 2026-10-03 as having no browser to act on". The quinn cells were the controls (1 frame sent with
  the flag, 0 without). Headless Chromium 141 sent 0. The code is kept at
  `archive/arms-2026-10-03:server/src/transport/tuning.rs`.
* **What a quinn peer changes** (source, quinn-proto).
  * Every quinn endpoint advertises `min_ack_delay`, set to `TIMER_GRANULARITY` (`transport_parameters.rs:174–176`).
    That is 1 ms (`lib.rs:334`).
  * Every quinn endpoint obeys a received `ACK_FREQUENCY` (`connection/mod.rs:2980–2986`).
  * The server's `ack_frequency_config` "will be ignored if the peer does not support the acknowledgement frequency QUIC
    extension" (`config/transport.rs:242–243`).
  * The delay requested "will be clamped to be at least the peer's `min_ack_delay` … and at most the greater of the
    current path RTT or 25ms" (`:514–515`).
  * So the server can shorten a quinn client's ACK delay and cannot shorten Chromium's.
* **What it gains** (derived, [`../quic.md`](../quic.md) §7.6 item 4): "up to 20 ms off a lost tail's PTO". This is the
  25 ms half of the depth-1 tail.
* **On a network change** (theory, from source).
  * On a new IP address the RTT estimator restarts at `initial_rtt` (`paths.rs:72`). quinn's default is 333 ms
    (`config/transport.rs:384`). Until the new path is sampled, the PTO is mostly that estimate, so the 20 ms is small
    beside it.
  * The server sends a new request once the RTT moves the wanted delay by more than 20 % (`MAX_RTT_ERROR`,
    `ack_frequency.rs:96, :155`). So the lever follows the client onto the new path without code of its own.
  * Its cost is more ACKs on the phone's uplink. That cost is not measured.
* **Verdict: back, as a latency lever on any path. It is a small term on the change itself.** It is the owner's decision
  2 of [`../quic.md`](../quic.md) §7.7.
* **The run that settles it:** the three cells of CLIENTS.md (`lab/window-harness`) with the server's request restored
  from the archive. Then the ask under loss through `lab/loopback-relay`, the native client against the browser, with
  the p95 as the quantity. Container only: a timed difference between interleaved arms on one machine, never a phone's.

### 1.4 The raw-QUIC arm of the receive-cost measurement

* **Why it was closed** (source, [`../quic.md`](../quic.md) §6, the receive-cost run of 2026-10-11): "Not run: the
  raw-QUIC quinn arm — the server speaks WebTransport only, so it needs a raw-QUIC server, which would make the arms
  differ in more than the client."
* **What changed** (source, [`../../WIRE.md`](../../WIRE.md) §The raw QUIC mapping). The server serves `wt-pacs/1` under
  `--raw-quic`, with the WebTransport path's code from the first FoD message on. So only the client differs.
  [`../../client/evidence/native-client-wire-parity.md`](../../client/evidence/native-client-wire-parity.md) timed the two
  wires to a tie. It did not measure the receiver's CPU.
* **On a network change:** no bearing (theory). The arm measures CPU per MB received, not the wait across a change. It
  would price A's and C's QUIC part against the browser's receive path. On desktop that path was 2.2 against 12.4 ms per
  MB in the 250 KB cell (measured, quic.md §6: 4 vCPU container, loopback).
* **Verdict: back. It weighs A and C on cost, not on a network change.**
* **The run that settles it:** the rig `lab/recv-cost` (removed from the tree; kept at `e0dd6d4fb`, quic.md §6's link).
  Add a sixth arm, `native-fill` over `wt-pacs/1`, to the loopback cells, in one container.

### 1.5 One endpoint per core, read against a migrated connection

* **Why it was parked** (measured, [`../../transport/transport-conclusions.md`](../../transport/transport-conclusions.md)
  §6). The kernel hashes a 4-tuple to one of W endpoints: "12 of 16 rebinds at `--workers 4`, the `(W−1)/W` the hash
  predicts, against 0 of 6 at `--workers 1`". The rebind was port-only, on loopback. A new address was "Not modelled"
  ([`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §Session survival). Its gain: "−39 to −64 % CPU per ask, 6/6 in every
  cell", one session. "It returns if a steering answer exists (reuseport steering on the connection ID; not here) and a
  scale cell passes". The work is at `d9ebe32`.
* **A migrated connection's packets** (source, RFC 9000).
  * A client that moves sends from a new 4-tuple under a new connection ID: "An endpoint MUST NOT reuse a connection ID
    when sending from more than one local address -- for example, when initiating connection migration" (§9.5).
  * Every connection ID it may send to was issued by the endpoint that owns the connection. So the destination
    connection ID names that endpoint, and the 4-tuple does not.
  * A move cannot happen during the handshake: "An endpoint MUST NOT initiate connection migration before the handshake
    is confirmed" (§9).
* **Steering exists in the kernel** (source).
  * socket(7): `SO_ATTACH_REUSEPORT_CBPF` and `_EBPF` "allow the user to set a classic BPF … or an extended BPF program
    which defines how packets are assigned to the sockets in the reuseport group".
  * "If the BPF program returns an invalid index, socket selection will fall back to the plain SO_REUSEPORT mechanism."
  * "Sockets are numbered in the order in which they are added to the group".
  * The program sees the UDP payload: "BPF filter expects skb data pointer at payload data" (`sock_reuseport.c:563`).
* **quinn lets each endpoint choose its connection IDs** (source). Each endpoint's `EndpointConfig::cid_generator`
  (`config/mod.rs:77`) builds a `ConnectionIdGenerator`, and that trait's own contract repeats RFC 9000 §5.1: IDs "MUST NOT
  contain any information that can be used by an external observer … to correlate them with other connection IDs for the
  same connection" (`cid_generator.rs`).
* **The design** (theory). Endpoint i issues connection IDs that carry i. A program reads the short header's
  destination connection ID at its fixed offset and returns i. Long headers return an invalid index and fall back to the
  hash, on the address that is stable through the handshake.
  * A move to a new address or a port, and a NAT rebind (a browser's included), then reach the owner.
  * The prediction for the measured cell: 12 of 16 becomes 0 of 16 at four endpoints.
* **The cost** (source and theory).
  * An index in plain text links a connection's IDs to 1 in W. The load-balancing draft says of such an encoding:
    "An encrypted encoding provides robust protection against this. An unencrypted one provides none" (§9.1). That
    draft's encrypted server-ID format is the way to meet §5.1.
  * The rest is unchanged: a BPF program on the socket, a generator per endpoint, the lottery of the per-core ask
    (transport-conclusions §6), and the scale cell, never run.
* **On a network change** (theory). Without steering, per-core breaks candidates A and C: a move reaches its connection
  only 1 time in W, and the client times out at quinn's idle timeout. With steering, a move costs what it costs on one
  endpoint. The gain is server CPU, not the reader's wait.
* **Verdict: back only with connection-ID steering, and only for server CPU.** Two cells settle it, in order:
  1. The same port-only rebind cell at four endpoints, steered: 0 of 16 lost, or the design is wrong.
  2. The switch client in `migrate` mode to a new address (`lab/switch-client/emulate.sh`), at one and at four steered
     endpoints.

  Then the scale cell (transport-conclusions §6, `lab/scripts/runtime_ab.sh`) decides whether per-core is worth it.

## 2 · What it changes

| lever | for A and C | on a network change (theory) | settled by |
| --- | --- | --- | --- |
| payload above 1 472 B | stays closed: the path caps it, not the peer | 0; a few probes more per move | — (a LAN only) |
| 0-RTT, resumption | back | one round trip off a re-dial | `reconnect-0rtt.md` (PR 588); the switch client's `--zero-rtt` |
| ACK frequency | back | ≤ 20 ms off a lost tail's PTO, small beside a reset RTT | CLIENTS.md's three cells, then the ask under loss |
| raw-QUIC receive cost | back | none; it prices A's and C's cost | `lab/recv-cost` at `e0dd6d4fb` plus a raw arm |
| one endpoint per core | back only with connection-ID steering | without steering a move survives 1 in W | the rebind cell steered, then the switch client's move |

**`native/design.md` is unchanged.** No lever changes a choice in its *Open*:

* The move-or-re-dial question (Open 2) assumes one endpoint, and the server has one.
* 0-RTT is already an arm there.
* Per-core endpoints are parked, and with steering they would not change the move's outcome.

**No row appended.** No defect or waste is found here. The two server changes are the owner's listed decisions
([`../quic.md`](../quic.md) §7.7 items 2 and 3). Per-core waits on its own conditions. And no QUIC part is built for
any of them to act on.

**The value statement, in one line each.** ACK frequency and 0-RTT make a moving reader's first frame after a loss or a
change sooner. Steering keeps a moving reader's connection if the server ever spends a core per endpoint.

**What binds.** On the target's links the link binds a fill, not the decode or the receiver: the receive path is
≤ 0.05 cores at 50 Mbit/s (measured, [`../quic.md`](../quic.md) §7.6 item 3, desktop container).

**Limits.** Nothing here is measured on a phone or on a real network change. The earlier numbers are a 4-vCPU container
or an 8-core workstation, on loopback or a userspace relay, with headless Chromium 141 as the browser. The path-MTU
reading is the typical case quinn's doc names, not a survey of carriers. The steering design is unbuilt, and its
privacy cost was read from a draft, not measured.

## 3 · For the owner, in plain words

A phone app with its own QUIC code can use some tricks that browsers refused. Two of them are worth having:

* **Resuming a connection with 0-RTT** saves a round trip when the app reconnects. That is already being worked out
  elsewhere.
* **ACK frequency**: the server can ask the app to acknowledge data sooner, which trims up to about 20 ms off a recovery
  after a packet is lost.

Two others do not help a phone:

* **Bigger packets** need a network that carries them, and the internet between a phone and the server does not.
* **The receive-cost measurement** can now be run, but it compares CPU cost, not what happens when the network changes.

The last, one server thread per CPU core, saves server CPU but drops any phone that moves between networks. It drops
three out of four at four cores, unless the server routes each packet by the connection's ID rather than by its
address. Linux can do that routing. The IDs must then be encrypted so an observer cannot follow a phone across
networks. Nothing here needs a decision before a QUIC part exists.
