# Which levers closed for want of a browser peer come back for a QUIC part?

Candidates A and C ([`../design.md`](../design.md) §Open 1) put a quinn client on the phone: the QUIC part (A) or the native
core (C), both speaking `wt-pacs/1` to the server's raw door (`--raw-quic`). Six levers were closed because no browser
could act on them, or because the server had no raw door. This page reads each one again for that peer (§1), and four
more in one line each (§2). Written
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
| Linux v6.12, `kernel/bpf/crypto.c` | the kernel's GitHub mirror, tag `v6.12` | `42224d219be6` |
| Linux v6.12, `include/net/inet_hashtables.h` | the kernel's GitHub mirror, tag `v6.12` | `be728da1a31c` |
| Linux v6.12, `net/ipv4/inet_hashtables.c` | the kernel's GitHub mirror, tag `v6.12` | `3f6571db1137` |
| Linux v6.12, `net/ipv4/udp.c` | the kernel's GitHub mirror, tag `v6.12` | `aef73b6f1327` |
| Linux v6.12, `net/core/filter.c` | the kernel's GitHub mirror, tag `v6.12` | `7c08a0f9164b` |
| Linux v6.12, `include/uapi/linux/bpf.h` | the kernel's GitHub mirror, tag `v6.12` | `7d67e542c00f` |
| draft-ietf-quic-load-balancers-21, August 2025 | ietf.org archive | `3510ae6292c6` |

## 1 · The levers

### 1.1 A UDP payload above 1 472 bytes

* **Why it was closed** (source, [`../../adr/disk-access.md`](../../adr/disk-access.md) §8): "Closed for browser clients:
  Chromium 141 advertises 1 472 and quinn takes the smaller bound … Reopen only for a native peer". Its worth was
  measured: "−35 % CPU, +55 % throughput with a quinn peer". The link was a jumbo-frame LAN
  ([`../../transport/transport-conclusions.md`](../../transport/transport-conclusions.md) §5).
* **What a quinn peer changes** (source, quinn-proto `config/mod.rs:96–99`). Each endpoint advertises its own
  `max_udp_payload_size`, and quinn's default for it is the Ethernet size: "Defaults to 1472, which is the largest UDP payload that can be transmitted in the typical
  1500 byte Ethernet MTU. Deployments on links with larger MTUs (e.g. loopback or Ethernet with jumbo frames) can raise
  this". MTU discovery searches only up to "the minimum of `MtuDiscoveryConfig::upper_bound` and the
  `max_udp_payload_size` transport parameter received from the peer" (`config/transport.rs:682–683`). That upper bound
  defaults to 1452 (`:750`). So a native client could advertise 4 000, and nothing would change: the server's
  discovery toward it stays capped by the server's own `upper_bound`, 1 452, which the server leaves at quinn's default
  (`server/src/transport/tuning.rs` sets neither value), until that bound is raised too. Whether a path carries 4 000 is
  the path's business, not the client's. (*Corrected*; *was*: "quinn's own default sets the peer's bound", and "a
  native client could advertise 4 000" with no word of the server's cap.)
* **On a network change** (theory, from source). A move builds a new `PathData` unless the remote is IPv4 with its IP
  unchanged (`connection/mod.rs:3068–3080`): a new IP address, and also an IPv6 port-only rebind. Its MTU discovery starts again from the initial MTU, keeping the peer's original bound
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
  * On a new IP address, and on an IPv6 port-only rebind (`connection/mod.rs:3068`: the old path's state is kept only
    when the remote is IPv4 and its IP is unchanged), the RTT estimator restarts at `initial_rtt` (`paths.rs:72`).
    (*Corrected*; *was*: "On a new IP address", true but narrower than the code.) quinn's default is 333 ms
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
    draft's encrypted server-ID format meets §5.1.
  * **The program named above cannot decrypt it** (source). At v6.12 the BPF crypto kfuncs are registered for
    `BPF_PROG_TYPE_SCHED_CLS`, `SCHED_ACT`, `XDP` and, for the context's creation only, `SYSCALL`
    (`kernel/bpf/crypto.c:383–386`); `SK_REUSEPORT` is not among them, and cBPF has no call at all. (*Corrected*;
    *was*: the encrypted format named as the way to meet §5.1 inside the reuseport program, which it is not at v6.12.)
  * **The options, and their costs** (theory, none built or measured):
    1. A plaintext index. The simplest, and forbidden: it carries "information … to correlate" a connection's IDs,
       which §5.1 rules out at any W > 1.
    2. The block cipher written in BPF bytecode in the reuseport program. No kfunc needed; a cipher per short-header
       packet inside the verifier's limits, unwritten.
    3. A TC (`SCHED_CLS`) program on the interface, which has the kfuncs, decrypts the ID. **It cannot simply assign
       the socket** (source). `bpf_sk_assign` marks the packet's socket as prefetched (`skb->destructor = sock_pfree`,
       `filter.c:7495–7511`). For such a UDP socket `inet_steal_sock` returns it as is only `if (sk->sk_state !=
       TCP_CLOSE)`, otherwise it calls `inet_lookup_reuseport` (`inet_hashtables.h:460–475`), which, `if
       (sk->sk_reuseport)`, runs `reuseport_select_sock` (`inet_hashtables.c:351–367`). UDP's receive takes that path
       (`udp.c:2425`). A quinn server endpoint's socket is unconnected, so the group's program or hash replaces the TC
       program's choice: the lottery steering exists to avoid (the consequence theory). Two ways it can work (theory,
       neither built):
       * *Sockets outside a reuseport group*: W sockets each bound alone (W ports, or W addresses), the TC program
         assigning every packet, long headers by a hash. Replies leave from each socket's own port or address, so the
         one the client dialled must be restored on egress (a third program) or the client sees the server move, which
         RFC 9000 leaves to clients: "Clients are responsible for initiating all migrations" (§9).
       * *A hand-off the reuseport program reads*: the TC stage writes the decrypted index into a map for that packet
         (keyed by its 4-tuple), and the reuseport program returns it. The reuseport program's context carries no mark
         from TC, only "A hash of the packet 4 tuples" (`bpf.h`, `struct sk_reuseport_md`). A map write and read per
         packet, entries to expire, and two programs that must agree on every packet.
       (*Corrected*; *was*: "decrypts the ID and assigns the socket. Two programs, the key shared through a map, and
       the program on the interface rather than the socket", which does not hold inside a reuseport group at v6.12.)
    4. A userspace demux: one socket reads, decrypts and hands the packet to the endpoint's core. One more handoff
       per packet, paid out of the per-core gain.
  * The rest is unchanged: a generator per endpoint, the lottery of the per-core ask
    (transport-conclusions §6), and the scale cell, never run.
* **On a network change** (theory). Without steering, per-core breaks candidates A and C: a move reaches its connection
  only 1 time in W, and the client times out at quinn's idle timeout. With steering, a move costs what it costs on one
  endpoint. The gain is server CPU, not the reader's wait.
* **Verdict: back only with connection-ID steering, and only for server CPU.** Two cells settle it, in order:
  1. The same port-only rebind cell at four endpoints, steered: 0 of 16 lost, or the design is wrong.
  2. The switch client in `migrate` mode to a new address (`lab/switch-client/emulate.sh`), at one and at four steered
     endpoints.

  Then the scale cell (transport-conclusions §6, `lab/scripts/runtime_ab.sh`) decides whether per-core is worth it.
  The steering program must be one of the four options above; option 1 is not open.

### 1.6 The client's keep-alive

* **Why it was closed** (source, [`../../adr/transport-idle-sessions.md`](../../adr/transport-idle-sessions.md) §Why the
  server sends it): "A browser is the product's client, and the WebTransport API exposes no keep-alive knob at all." So
  the server is the end that may send one, and it sends none by default (`--keep-alive-interval-ms`, off).
* **What a quinn peer changes** (source, quinn-proto `config/transport.rs:261–266`). `TransportConfig::keep_alive_interval`:
  "`None` to disable, which is the default. Only one side of any given connection needs keep-alive enabled for the
  connection to be preserved. Must be set lower than the idle_timeout of both peers to be effective." quinn's idle
  timeout defaults to 30 s (`:376`), and the server keeps it (`max_idle_timeout_ms: None`, `server/src/transport/tuning.rs`). The timer restarts on each authenticated packet received
  (`connection/mod.rs:1938`, `:1995–2000`) and, when it fires, sends a PING (`:1205–1207`).
* **On a network change** (theory, from source and the repository).
  * The network-change work already names the case: "C0 is a dead arm during a fill on Wi-Fi lost, in a client that
    sends no keep-alive (the switch client sets none; quinn's default is none) … *Theory*, not run: a keep-alive under
    the idle timeout would move C0 at its first PING"
    ([`migration-arms-emulated.md`](migration-arms-emulated.md) lines 217–223; 78 of 80 fills stalled).
  * Why: after Wi-Fi is lost the client receives nothing, so its timer runs out one interval after the last packet. The
    PING leaves from the address the OS now routes from (C0 at the reading pace: "the next ask left from b's address",
    `lab/switch-client/README.md`), the server sees a new address and validates it (RFC 9000 §9), and the connection
    moves with no code of the client's beyond the setting.
  * The prediction: C0's fill on Wi-Fi lost survives, its stall bounded by about one interval plus the validation and the
    server's resend, against a death at 30 s without it. Refuted if C0 with a keep-alive still dies in most rounds.
  * The cost: one PING per interval of silence, on the phone's radio. Not measured on a phone; the server's measured
    cost is packets, not state (the ADR's table, container).
  * A server-sent keep-alive does not do this: its PING goes to the old address.
* **Measured 2026-12-30 on a stand-in** ([`lab/migration`](../../../lab/migration/README.md), one container, veth, no loss
  or delay, 5 runs a case): a quinn 0.11.11 client bound to the wildcard address that sends nothing, with a 1.5 s
  keep-alive, moved 5 of 5 times 2.50–2.52 s after the handshake (its last packet received at about 1.0 s, the cut at 2 s);
  without the keep-alive it never moved and timed out, 5 of 5. The mechanism holds; C0 on a fill, below, is still owed.
* **Verdict: back, for a network change.** Of the levers here it is the one most likely to change a move's outcome.
* **The run that settles it:** C0 (`--mode none`) on a fill on Wi-Fi lost in the switch client's emulated run
  (`lab/switch-client/emulate.sh`), with a keep-alive under the idle timeout, interleaved with C0 without it and with
  E-err. The switch client needs a flag for it (one `keep_alive_interval` call, not built here).

## 2 · What it changes

| lever | for A and C | on a network change (theory) | settled by |
| --- | --- | --- | --- |
| payload above 1 472 B | stays closed: the path caps it, not the peer | 0; a few probes more per move | — (a LAN only) |
| 0-RTT, resumption | back | one round trip off a re-dial | `reconnect-0rtt.md` (PR 588); the switch client's `--zero-rtt` |
| ACK frequency | back | ≤ 20 ms off a lost tail's PTO, small beside a reset RTT | CLIENTS.md's three cells, then the ask under loss |
| raw-QUIC receive cost | back | none; it prices A's and C's cost | `lab/recv-cost` at `e0dd6d4fb` plus a raw arm |
| one endpoint per core | back only with connection-ID steering, decrypted outside a reuseport program at v6.12 | without steering a move survives 1 in W | the rebind cell steered, then the switch client's move |
| client keep-alive | back | C0's fill on Wi-Fi lost moves at the first PING instead of dying at 30 s | the switch client's emulated C0 fill, with a keep-alive flag |
| FEC (transport-conclusions.md:748: "needs the receiver to decode: no browser's QUIC does") | back for A and C in principle: a quinn receiver could decode | none; it answers loss, not a move | — (not proposed; no QUIC FEC carried) |
| a forecasting receiver (Sprout; transport-conclusions.md:747: "Sprout needs a receiver that forecasts, which a browser is not") | back for A and C in principle: a native receiver could forecast | none; it shapes a controller | — (not proposed) |
| `RESET_STREAM_AT` | stays closed: quinn-proto 0.11.19 has no such frame (`frame.rs`) | none | — |
| the client's congestion controller | stays closed in effect: a quinn client sets its own (`config/transport.rs:333`), but it shapes only the uplink's asks (CLIENTS.md:72–73: "it shapes only the browser's send side, which carries only asks") | none | — |

**`native/design.md` gains one clause** in Open 2. (*Corrected*; *was*: "unchanged".) The client's keep-alive adds an
option to the move-or-re-dial question: neither, with a keep-alive that lets the connection move by itself. The other
levers change no choice:

* The move-or-re-dial question (Open 2) assumes one endpoint, and the server has one.
* 0-RTT is already an arm there.
* Per-core endpoints are parked, and with steering they would not change the move's outcome.

**No row appended.** No defect or waste is found here. The two server changes are the owner's listed decisions
([`../quic.md`](../quic.md) §7.7 items 2 and 3). Per-core waits on its own conditions. And no QUIC part is built for
any of them to act on.

**The value statement, in one line each.** A client keep-alive keeps a reader's fill alive across Wi-Fi lost. ACK frequency and 0-RTT make a moving reader's first frame after a loss or a
change sooner. Steering keeps a moving reader's connection if the server ever spends a core per endpoint.

**What binds.** On the target's links the link binds a fill, not the decode or the receiver: the receive path is
≤ 0.05 cores at 50 Mbit/s (measured, [`../quic.md`](../quic.md) §7.6 item 3, desktop container).

**Limits.** Nothing here is measured on a phone or on a real network change. The earlier numbers are a 4-vCPU container
or an 8-core workstation, on loopback or a userspace relay, with headless Chromium 141 as the browser. The path-MTU
reading is the typical case quinn's doc names, not a survey of carriers. The steering design is unbuilt, and its
privacy cost was read from a draft, not measured.

## 3 · For the owner, in plain words

A phone app with its own QUIC code can use some tricks that browsers refused. Three of them are worth having:

* **A keep-alive from the app**: a tiny packet sent after a few seconds of silence. When the phone loses Wi-Fi in the
  middle of a download, that packet goes out over mobile data and tells the server where the phone now is. Without it
  the connection waits 30 s and dies. This is the one most likely to matter, and an existing test can check it.

* **Resuming a connection with 0-RTT** saves a round trip when the app reconnects. That is already being worked out
  elsewhere.
* **ACK frequency**: the server can ask the app to acknowledge data sooner, which trims up to about 20 ms off a recovery
  after a packet is lost.

Two others do not help a phone:

* **Bigger packets** need a network that carries them, and the internet between a phone and the server does not.
* **The receive-cost measurement** can now be run, but it compares CPU cost, not what happens when the network changes.

The last, one server thread per CPU core, saves server CPU but drops any phone that moves between networks. It drops
three out of four at four cores, unless the server routes each packet by the connection's ID rather than by its
address. Linux can do that routing, but the IDs must then be encrypted so an observer cannot follow a phone across
networks, and the kernel's routing hook cannot decrypt them today: it needs the cipher written by hand, a second
program in front of it that passes its answer on through shared memory or gives up the shared port, or the server
sorting packets itself. (*Corrected*; *was*: "Linux can do that routing. The IDs must then be encrypted", which made it
sound simpler; and *was*: "a second program in front of it", which alone is re-chosen by the kernel's own lottery.) Nothing here needs a decision before a QUIC part exists.
