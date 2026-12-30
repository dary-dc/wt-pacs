# What does a migrated connection keep that a new one loses, by what mechanism, and who implements each part?

*2026-12-21. **Documents and sources only: nothing was run, no device tried.** It extends and repeats none of
[`connection-migration.md`](connection-migration.md) (whether a browser's session migrates, §1–§4; by platform, §6 on
`claude/migration-by-platform` at `3210857e9`, PR 577), `claude/network-change-theory:docs/transport/evidence/network-change.md`
§2 (every difference between a reconnect and a migration, at `3045b36c5`, PR 576),
[`../../native/quic.md`](../../native/quic.md) §2 *Mobility* and [`../../native/quic-compared.md`](../../native/quic-compared.md)
§4.5 (which stacks expose a migration call, at the October pins) and §8.5 (the time formulas). It recommends no transport.
Labels: **document** (a standard's or a vendor's published text, quoted verbatim, fetched 2026-12-21), **source code** (a
file at a named tag, with the sha256 prefix of the fetched text where given), **derived** (follows from the quoted
sources by the step written out), **theory** (expected, not read through), **not found** (searched where named, nothing
found). The standards, fetched 2026-12-21 as text: RFC 9000 (`f88aae47f8b1`), RFC 9002 (`3a8a54eea1ad`), RFC 9308
(`ebe07ab0c29b`), RFC 9312 (`032e6c950933`), RFC 10069 (`c5e80af13538`), draft-ietf-quic-load-balancers-22
(`7300e99e467d`).*

**The answer in short.** (1) Of the owner's five benefits, three are the transport's alone and come with any migration:
the half-received frame's stream goes on, the owed asks stay on the wire, and the session keeps the server's per-session
state (its planner and fill, and its one admission place). One is a server's option the standard allows and does not
require: a port-only change *may* keep the congestion window. Two are the client's, not QUIC's: moving to Wi-Fi before
the old network drops needs a client that can send on a network that is not yet the default, and using the OS's signal at
once needs a client that listens to the OS. (2) **The multipath draft is now RFC 10069** (November 2026), with the
draft-21 transport parameter `0x3e` unchanged. (3) Per platform, read from §3 and PR 577's table: no browser's WebTransport
session gets any of the five, because none migrates it; a native client on its own QUIC stack with WebTransport (quinn,
neqo, quic-go) gets the first three and, where the stack probes first (neqo, quic-go) and the app binds to the new
network and listens to the OS, the last two; Apple's handover moves HTTP/3 and QUIC apps only after the primary
interface is lost, with no WebTransport (§4). (4) **This server gives an IPv4 client the port-only benefit, and an IPv6
client not** (*corrected 2026-12-30*: this said no client gets it, true only before the server's quinn-proto patch of
2026-12-21; [`port-only-change.md`](port-only-change.md)).
(5) **Data in flight on the old path** (§5): the server finds it lost from the client's first acknowledgment on the new
path and sends it again there, its first bytes back about `2R + d` after the client first sends from the new network
(98–247 ms on the phone's mobile RTTs, *derived*); a stream's bytes still arrive once and in order; on the release's
server, a stream a frame, a later frame can complete before one begun on the old path, but the client keys every frame
by index and drops a second copy, so a move delays a frame, at worst sends one again, and breaks nothing.

## 1. The mechanisms, from the standards

Each mechanism with what it needs of the client, of the server, and of anything between them.

**Connection IDs** (RFC 9000 §5.1, §9.5, *document*). A connection is found by its connection ID, not by the 4-tuple
(§9: "The use of a connection ID allows connections to survive changes to endpoint addresses (IP address and port)").
A new path takes a fresh one: "An endpoint MUST NOT reuse a connection ID when sending from more than one local address
-- for example, when initiating connection migration as described in Section 9.2 or when probing a new network path as
described in Section 9.1." And: "If the recipient has no unused connection IDs from the peer, it will not be able to send
anything on the new path until the peer provides one". *Needs*: the server issues a non-zero-length connection ID and
spare ones (NEW_CONNECTION_ID, up to the peer's `active_connection_id_limit`); RFC 9308 §9: "Use of a non-zero-length
connection ID for the server is strongly recommended if any clients are or could be behind a NAT." The client keeps
spare server IDs to use on the new path.

**Path validation and the amplification limit** (RFC 9000 §8, §8.2, §9.3, §9.3.1, *document*). "An endpoint MUST perform
path validation (Section 8.2) if it detects any change to a peer's address, unless it has previously validated that
address." Until then the server's sending is capped: "after receiving packets from an address that is not yet
validated, an endpoint MUST limit the amount of data it sends to the unvalidated address to three times the amount of
data received from that address." And the move is not held for it: "An endpoint MAY send data to an unvalidated peer
address, but it MUST protect against potential attacks as described in Sections 9.3.1 and 9.3.2." *Needs*: the server
answers PATH_CHALLENGE and validates the client's new address; the client answers the server's challenge. In a download
the client sends little (ACKs), so for one round trip the server's sending on the new path is bounded by three times the
client's ACK bytes (*derived* from the quoted limit); quinn's figure is §3's. A validation that gets no answer ends by a
timer, not the connection (§8.2.4): "A value of three times the larger of the current PTO or the PTO for the new path
(using kInitialRtt, as defined in [QUIC-RECOVERY]) is RECOMMENDED", and its failure "does not necessarily imply a failure
of the connection". quinn does both, and returns to the previous path
([`../../native/evidence/native-migration.md`](../../native/evidence/native-migration.md) §2). No timer waits for a client
to come back from a new address: only the idle timeout bounds that
([`../../adr/transport-idle-sessions.md`](../../adr/transport-idle-sessions.md)).

**Active migration: probe, then move** (RFC 9000 §9.1, §9.2, *document*). "An endpoint MAY probe for peer reachability
from a new local address using path validation (Section 8.2) prior to migrating the connection to the new local
address. Failure of path validation simply means that the new path is not usable for this connection." The move is the
first non-probing packet from the new address: "An endpoint can migrate a connection to a new local address by sending
packets containing non-probing frames from that address." It may skip the probe: "an endpoint can migrate to a new local
address without first validating the peer's address." Only the client moves: "Clients are responsible for initiating all
migrations." And not before: "An endpoint MUST NOT initiate connection migration before the handshake is confirmed". A
server forbids it with `disable_active_migration`. *Needs*: a client that can open a socket on the new network while the
old one is still up (for a probe before the move) and that decides when to move; a server that has not sent
`disable_active_migration`.

**NAT rebinding, the passive move** (RFC 9000 §9, §9.3; RFC 9308 §3.2, *document*). "Not all changes of peer address are
intentional, or active, migrations. The peer could experience NAT rebinding". The server treats it as a migration: "Receiving
a packet from a new peer address containing a non-probing frame indicates that the peer has migrated to that address."
"An endpoint only changes the address to which it sends packets in response to the highest-numbered non-probing packet."
The limit (RFC 9308 §3.2): "this only helps if one endpoint maintains availability at the address its peer uses and the
peer is the one to send after the timeout occurs." *Needs*: nothing of the client; the server accepts a new peer address
for a known connection ID.

**Congestion and RTT on the new path, and the port-only exception** (RFC 9000 §9.4; RFC 9002 §5.3, *document*). "On
confirming a peer's ownership of its new address, an endpoint MUST immediately reset the congestion controller and
round-trip time estimator for the new path to initial values (see Appendices A.3 and B.3 of [QUIC-RECOVERY]) unless the
only change in the peer's address is its port number. Because port-only changes are commonly the result of NAT
rebinding or other middlebox activity, the endpoint MAY instead retain its congestion control state and round-trip
estimate in those cases instead of reverting to initial values." RFC 9002 §5.3: "Before any RTT samples are available for
a new path or when the estimator is reset, the estimator is initialized using the initial RTT". RFC 9308 §9: "Path
validation takes at least one RTT, and congestion control will also be reset after path migration. Therefore, migration
usually has a performance impact." *Needs*: the sender's choice; for this product's downloads the sender is the server, so
the server's stack decides whether a port-only change keeps full speed (*derived*: the sender owns the congestion
window). A network change changes the client's IP address, so the exception never applies to it (*derived* from "unless
the only change in the peer's address is its port number").

**A server's preferred address** (RFC 9000 §9.6; RFC 9308 §9, *document*). "QUIC allows servers to accept connections on
one IP address and attempt to transfer these connections to a more preferred address shortly after the handshake. This
is particularly useful when clients initially connect to an address shared by multiple servers but would prefer to use a
unicast address to ensure connection stability." "Migrating a connection to a new server address mid-connection is not
supported by the version of QUIC specified in this document." *Needs*: the server sends the `preferred_address` transport
parameter and listens there; the client chooses to validate and move. It serves a fleet behind a shared address, not the
client's network change.

**Multipath** (RFC 10069, *Managing Multiple Paths for a QUIC Connection*, November 2026, Standards Track; it was
draft-ietf-quic-multipath, last draft 21, the one [`../../native/quic-compared.md`](../../native/quic-compared.md) §4.7
read, *document*). "If either of the endpoints does not advertise the initial_max_path_id transport parameter, then both
endpoints MUST NOT use any frame or mechanism defined in this document." The parameter keeps draft-21's code point,
`0x3e` (§6, Table 2). "separate congestion control state is maintained for each path". A standby path:
"PATH_STATUS_BACKUP suggests that a path should only be used as backup, i.e., that no traffic should be sent on that path
if another path is available and usable." *Needs*: both ends implement it; then the client can hold the Wi-Fi and the
mobile path open at once and shift traffic without a migration's reset (*derived* from the per-path congestion state).

**Anything between: load balancers and several server processes** (RFC 9312 §4.3; draft-ietf-quic-load-balancers-22,
23 October 2026, *document*). RFC 9312: "While QUIC's migration capability makes it possible for a connection to survive
client address changes, this does not work if the routers or switches in the server infrastructure route using the
address-port 4-tuple. If infrastructure routes on addresses only, NAT rebinding or address migration will cause packets
to be delivered to the wrong server." QUIC-LB's abstract: "This specification provides a standardized means of securely
encoding routing information in the server's connection IDs so that a properly configured load balancer can route packets
with migrated addresses correctly." Within one host it lists, for several processes behind one port: "Each process could
register the connection IDs it generates with the demultiplexer, which routes those connection IDs accordingly." And for
a server without it: "Servers with no active configuration SHOULD send the "disable_active_migration" transport parameter".
RFC 9312 also: "When clients migrate to a new path, they should be prepared for the migration to fail and attempt to
reconnect quickly." *Needs*: a single endpoint per port, as this server is (`server/src/transport/server.rs`
`build_endpoint`, one socket, `quic.migration(true)`), or routing by connection ID (QUIC-LB in a load balancer; nginx's
`quic_bpf` across its workers, §3).

**The OS's signal** (*document*). Not QUIC's: the client learns of a change from its OS or from a failed send. Android's
`ConnectivityManager.NetworkCallback` (reference, "Last updated 2026-12-17 UTC"): `onAvailable`, "Called when the
framework connects and has declared a new network ready for use."; `onLosing`, "Called when the network is about to be
lost, typically because there are no outstanding requests left for it. This may be paired with a
NetworkCallback.onAvailable call with the new replacement network for graceful handover. This method is not guaranteed to
be called before NetworkCallback.onLost is called, for example in case a network is suddenly disconnected." A page has
only the Network Information API (WICG, a Community Group draft): "Fire an event named `change` at the
`NetworkInformation` object" when the type, downlink or RTT changes; MDN's compatibility data (main, fetched 2026-12-21)
gives the `change` event to Chrome on Android from 38 and to desktop Chrome from 61, and none to Firefox or Safari.
*Needs*: a stack wired to the OS's events (§3, "learns of a network change from the OS"), or an application that hears
them and calls the stack.

## 2. The owner's benefits, each by its mechanism

Each benefit: what a migrated connection keeps, the mechanism of §1 that keeps it, and what a re-dial does instead
today (network-change.md §1 and §2 hold the re-dial's side; only what they do not say is added here).

| benefit | kept by | needs | a re-dial today |
| --- | --- | --- | --- |
| **a half-received frame kept** | the stream belongs to the connection, not the path; lost packets are sent again on whatever path is current: "Application data sent in STREAM frames is retransmitted in new STREAM frames unless the endpoint has sent a RESET_STREAM for that stream" (RFC 9000 §13.3, *document*) | any migration; nothing of the application | the frame is asked again whole (`request_frame` names no offset; network-change.md §1) |
| **requests in flight kept: no re-send** | the same: the asks are stream data already delivered or retransmitted by QUIC | any migration | owed asks are asked again after the dial (`reaskOwed`, `client/transport/downloader.js`) |
| **no new place in the server's queue; the fill's position kept** | the WebTransport session lives as long as its CONNECT stream (draft-ietf-webtrans-http3-17, quoted in connection-migration.md §1), so the server's `Sessions::serve`, its planner and the fill it is reciting go on (*derived*: on `claude/release-v0` nothing under `server/src/transport/` reads the peer address after the accept loop) | any migration the server accepts | a new session gets a new planner; the downloader re-issues the fill's remainder as one run (`nextRun`) and the asks (`reaskOwed`); per [`../../WIRE.md`](../../WIRE.md) §An ask during a fill the server keeps no fill position across messages anyway, so what a re-dial loses here is the round trips, not a position (*derived*) |
| **the admission place kept** | the place is taken per QUIC connection at its first packet and given back when the connection's task ends (`claude/release-v0` at `0318beb2d`, `server/src/transport/server.rs`, the accept loop: `sessions.admission.admit(peer.ip())`, the `Admitted` held by the spawned task); it records the address it was admitted under (`admission.rs`, `Admitted { admission, client }`), so a moved connection keeps its one place, still counted under its first address (*derived*) | the server as built on `claude/release-v0` | a re-dial takes a second place while the dead connection holds its first to the idle timeout (30 s); once half of either bound is taken, an unproved dial is answered with a Retry, one more round trip (WIRE.md §How many sessions a server admits on `claude/release-v0`); the bounds are 256 and 16 (*derived*: a reader that re-dials 8 times within 30 s from one address reaches half of 16) |
| **full speed kept when only the port changes** | RFC 9000 §9.4's exception: the server *may* keep its congestion window and RTT when the client's new address differs only in port (§1) | the **server's** stack chooses (§3, the column "port-only change keeps the window"); nothing of the client | the new connection starts from the initial window (network-change.md §2) |
| **a move to Wi-Fi before the old network drops** | a probe on the new path while the old still carries the data (§1, RFC 9000 §9.1), then the move; or multipath's two open paths (RFC 10069) | a client that sends on a network that is not yet its default (Android: `Network.bindSocket`, quoted in network-change.md §2; Apple: `.handover` keeps the primary until it is lost, so it is not a move *before* the drop, connection-migration.md §6.2) and a stack that probes (§3) | a re-dial is made after the old session dies, so it waits for the drop and the detection (network-change.md §4) |
| **the OS's signal used at once** | not a QUIC mechanism: the client's stack or app hears the OS (§1) and moves or re-dials | a stack that listens (§3), or an app that calls the stack | the browser client hears no signal: it notices by a failed write, the downloader's 3 s stall, or Chromium's own close (network-change.md §2, §4); a page could hear Chrome's `navigator.connection` `change` on Android and re-dial at once (*theory*: not built, not tried; whether the event fires before the old session fails is not known) |

Two of the five are bought only by migration: the half-received frame and a port-only change at full speed. The admission
place and the queue position are the server's own design, which a re-dial could keep too (*theory*: a resumable session
id in the URL), not QUIC's. The move before the drop and the OS's signal are the client's: a re-dial made at the OS's
`onAvailable` on the new network could also be made before the drop (*theory*: the old session keeps serving until the
new one is ready; network-change.md §2's "may bind its new socket" row).

## 3. The table: each implementation, each mechanism

Read 2026-12-21 at each stack's newest release tag; every cell *source code* at that tag unless labelled. Values:
**on** (supported, on by default), **off** (supported, off until the named switch), **no** (not supported: the source
says so), **not found** (searched as the note says, nothing found). Each cell names its file and line; the tags and
commits are below the table. "Probe first" means the new path is validated while the old still carries data (make
before break); "port-only keeps" means a change of the peer's port alone keeps the congestion window and RTT (RFC 9000
§9.4's *may*), as the **sender** applies it.

| stack (tag) | fresh connection ID on a new path | probe first, then move | move without a probe | as server: accepts a move, validates, 3× limit | port-only keeps the window | preferred address | multipath (RFC 10069) | learns of a network change from the OS | WebTransport over the same connection |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **quinn** as this server uses it (read at quinn 0.11.11, quinn-proto 0.11.18, quinn-udp 0.5.15; *corrected 2026-12-22*: the release pins quinn-proto 0.11.19 and quinn-udp 0.5.16, quinn and quinn-proto patched, and neither diff touches the code read, §3) | on: `update_rem_cid`, "Switch to a previously unused remote connection ID, if possible", after a peer's move ("// Break linkability, if possible") | **no** client probe API: `local_address_changed()` is `update_rem_cid(); ping()` (*derived*: nothing validates before the switch) | on: `Endpoint::rebind` (`quinn/src/endpoint.rs:243`), "Allows the endpoint's address to be updated live, affecting all active connections": the whole endpoint, not one connection | **on**: `migration: true`, "Enabled by default." (`config/mod.rs`); a new path gets a challenge and `validated: false`; 3×: `paths.rs` `self.total_recvd * 3 < self.total_sent + bytes_to_send`; this server sets `quic.migration(true)` | **IPv4 only, by IP, not port**: `migrate()`, "// Reset rtt/congestion state for new path unless it looks like a NAT rebinding." `if remote.is_ipv4() && remote.ip() == self.path.remote.ip()` → `PathData::from_previous`; an IPv6 change, port-only included, resets. **On this server's dual-stack socket every IPv4 peer is an IPv6 address** (quinn-udp `unix.rs`, `AF_INET6` → `SocketAddr::V6`, no unmapping; ipv6(7): "When you get an IPv4 connection or packet to an IPv6 socket, its source address will be mapped to v6."), so **every change resets** (*derived*) unless the server is bound to an IPv4 address (`--bind`, or the IPv4 fallback) | server advertises (`preferred_address_v4`/`_v6`); client **not found** using it (only the ID is stored) | not found (grep `multipath`, `initial_max_path_id`) | not found (grep netlink, `NotifyIpInterfaceChange`, `nw_path_monitor`): the app calls `rebind` | wtransport 0.7.2 (this server) and web-transport-quinn 0.14.0: `remote_address()` reads the live connection; nothing pins the address (*derived*: the session rides the `Connection`) |
| **quinn** newest (quinn 0.11.12; quinn-proto 0.11.19, which the release already pins) | as above | as above | as above | as above | as above (the 0.11.18 → 0.11.19 diff of `connection/mod.rs` leaves `migrate()` unchanged) | as above | not found; the fork noq is not read here | not found | as above |
| **Google QUICHE as Chromium ships it** (Chromium `160.0.8195.60`, QUICHE `848d07c2`) | on, server-issued only: the client sets no client ID (`quic_connection.cc:6754`); `UpdateConnectionIdsOnMigration` takes an unused one (`:7372`) | **on in Chromium on Android** (the feature's default, `features.cc:492–497`): "// Probe the alternative network, session will migrate to the probed" (`quic_chromium_client_session.cc:3602`), switching on success; also back to the default network: "// Stay on the current network. Try to migrate back to default network" (`:3155`) | on, Android: "// Current network is being disconnected, migrate immediately to the" → `MaybeMigrateWithoutProbing` (`:3106`, `:3236`) | QUICHE's server (not shipped in Chromium): reverse path validation (`quic_connection.cc:5908`), the anti-amplification factor `3` (`quiche_protocol_flags_list.h:175`) | **on, port-only exactly**: client `if (version().IsIetfQuic() && !is_port_change) { … OnConnectionMigration(/*reset_send_algorithm=*/true);` (`quic_connection.cc:1219–1220`); server "// Update congestion controller if the address change type is not PORT_CHANGE." (`:5777`) | **on**: `bool allow_server_migration = true;` (`quic_context.h:213`); the client probes the address after the handshake | **no** (*derived*: no multipath frame type or parameter in five core files; only the old tag `MPTH`) | **Android only**: `network_change_notifier.h:328`, "// Only implemented for Android (Lollipop and newer), no callbacks issued when"; the pool's `OnNetworkDisconnected`, `OnNetworkSoonToDisconnect` (notifies only), `OnNetworkMadeDefault` | **no**: Chromium's WebTransport client opens its socket once in `DoConnect` (`dedicated_web_transport_http3_client.cc:815`), no `migrat` symbol |
| **Cronet** (same tag) | as Chromium | **off**: "// Explicitly disable network-change migration on Cronet." (`url_request_context_config.cc:963–965`); on with `setEnableDefaultNetworkMigration` | off, as the previous | client only | as Chromium | on (inherits `allow_server_migration`) | no (as Chromium) | Android hooks, migration off by default | **not found**: no WebTransport class in the Java API, none in `components/cronet/android/BUILD.gn` |
| **HttpEngine** (`android.net.http`, reference "Last updated 2026-12-17 UTC", *document*) | not documented | an option, `setDefaultNetworkMigration`: "If enabled, active QUIC connections will be migrated onto the new network when the platform indicates that the default network is changing."; default "platform default value", not stated (*theory*: off, as Cronet) | as the previous | client only | not documented | not documented | not documented | the platform's signal, by the quoted option | **not found** in the package |
| **Cloudflare quiche** (`0.30.2`, `39247d72`) | on, IDs supplied by the app (`new_scid`, `lib.rs:7526`); `migrate` takes the lowest unused one | **on**: `probe_path` (`lib.rs:7390`), "Requests the stack to perform path validation of the proposed 4-tuple", then `migrate` (*derived*: the old path stays active until `set_active_path`) | on: `migrate` (`:7432`), "// Change the active path." | on, no off switch found: "// Automatically probes the new path." (`:9354`), `MAX_AMPLIFICATION_FACTOR: usize = 3` (`:458`); `disable_active_migration` only sets the parameter; tokio-quiche sends it by default ("Defaults to `true` (meaning disabled).", `tokio-quiche/src/settings/quic.rs:131`) | **no**: each path builds its own recovery (`path.rs:302`); no port check (*derived*) | **no**: "// TODO: decode preferred_address" (`transport_params.rs:348`) | not found | not found | **not found** (none in `quiche/src/h3`) |
| **s2n-quic** (`v1.93.0`, `6ecedfc1`) | on (`path/manager.rs:439`, `consume_new_id_for_new_path`) | **no**: "//# Clients are responsible for initiating all migrations." then `debug_assert!(Config::ENDPOINT_TYPE.is_server())` (`manager.rs:334`) | not found | **on**: "Sets whether active connection migration is supported for a server endpoint (default: true)" (`limits.rs:416`); `ANTI_AMPLIFICATION_MULTIPLIER: u8 = 3` (`limits.rs:39`) | **no**, marked `//= type=TODO` against the RFC's MAY (`manager.rs:398–399`) | no (*derived*: a codec only, no use) | not found | not found | **not found** (none in the repository) |
| **neqo** (`v0.37.0`, `7a57baed`) | on (`cid.rs:293`) | **on**: `migrate(local, remote, force, now)` (`connection/mod.rs:2154`), "Otherwise, migration occurs after the path is probed successfully." | on: "If `force` is true, then migration is immediate." | on, no off switch found: `handle_migration`, "Need to probe the old path if the peer migrates." (`path.rs:320`); 3×: `self.received_bytes.checked_mul(3)` (`path.rs:1207`) | **no**: a new port makes a new path with a new sender and `RttEstimate::new` (`path.rs:639`, `:650`) | **on, both sides**: client `PreferredAddressConfig::Default`, `migrate_to_preferred_address` probes first (`connection/mod.rs:2219`) | not found | not found (the `mtu` crate's netlink is a one-time lookup) | **yes**: `neqo-http3` `webtransport_session.rs`; no address in `extended_connect/` (*derived*: rides the connection) |
| **msquic** (`v2.6.5`, `a184457b`) | on for new peer paths (`path.c:97`); the local-address rebind keeps the ID (*derived*, `connection.c:6483–6592`) | **no** (*derived*: no add-path or probe parameter) | on: `QUIC_PARAM_CONN_LOCAL_ADDRESS` (`msquic.h:1048`), then a PING (`connection.c:6592`) | **on**: `MigrationEnabled … 1 (TRUE)` (`docs/Settings.md:55`); `QUIC_AMPLIFICATION_RATIO 3` (`quicdef.h:70`) | **on**: `if (!UdpPortChangeOnly) { QuicCongestionControlReset(` (`path.c:568–569`) | **no**: "// TODO - Implement preferred address feature." (`connection.c:3044`) | not found | not found | **no** WebTransport stack |
| **ngtcp2** (`v1.27.0`, `7e02290f`; nghttp3 `v1.20.0`) | on: "/* New DCID is required. */" (`ngtcp2_conn.c:9257`) | **on**: `ngtcp2_conn_initiate_migration`, "starts a path validation with a new path, and migrate to the new path after successful path validation." (`ngtcp2.h:6305`) | on: `ngtcp2_conn_initiate_immediate_migration` (`ngtcp2.h:6279`) | on: `conn_recv_non_probing_pkt_on_new_path` (`ngtcp2_conn.c:9193`); `return dcid->bytes_recv * 3 - dcid->bytes_sent;` (`:3194–3204`) | **on**: reset only `if (!local_addr_eq \|\| (remote_addr_cmp & (NGTCP2_ADDR_CMP_FLAG_ADDR \| NGTCP2_ADDR_CMP_FLAG_FAMILY)))` (`ngtcp2_conn.c:9398–9400`) | **on, both sides**: `preferred_addr` (`ngtcp2.h:1496`), client callback `select_preferred_addr` (`:3327`) | not found | no: the library does no I/O; the app calls it | **no**: nghttp3 has extended CONNECT and datagrams, no WebTransport |
| **quic-go** (`v0.67.0`, `a5535ff8`) | on (`path_manager_outgoing.go:235`) | **on**: `AddPath` (`connection.go:3309`) → `Probe`, "blocks until the path is validated" → `Switch` (`path_manager_outgoing.go:38`, `:72`) | **no**: `ErrPathNotValidated`, "returned by [Path.Switch] when the path has not yet been validated" (`:19`) | on: `checkPath := c.perspective == protocol.PerspectiveServer && !addrsEqual(…)` (`connection.go:1249`); switches only `path.validated && path.rcvdNonProbing` | **no**: every switch calls `h.rttStats.ResetForPathMigration()` and a new Reno sender (`sent_packet_handler.go:1293`, `:1315`) | **no**: "// We don't support connection migration yet, so we don't have any use for the preferred_address." (`connection.go:2592`) | not found | not found | **yes**: webtransport-go `v0.14.0` ("implements draft-16"), built against quic-go `v0.66.0`; the client holds the `*quic.Conn` (*derived*: `AddPath` applies) |
| **nginx** (`release-1.31.11`, `e9b917e3`; server only; the deploy notes' page server, HTTP/2 today, HTTP/3 listed as a production addition) | on: `NGX_QUIC_MAX_SERVER_IDS 8`; asks the client for 2 (`ngx_event_quic.c:304`) | client: n/a | client: n/a | **on**: `ngx_quic_handle_migration` (`ngx_event_quic_migration.c:462`), NAT rebinding validated (`:497`); `max = path->received * 3;` (`ngx_event_quic_output.c:1396`); across workers only with `quic_bpf on` (below) | **on**: `ngx_cmp_sockaddr(…, 0)` (no port), "/* address did not change */" (`ngx_event_quic_migration.c:166`) | no: `tp->preferred_address = NULL` (`ngx_event_quic_transport.c:2001`) | not found | n/a | **no** |
| **Apple Network.framework / URLSession** (*document*, pages last modified 2026-10-08; WWDC22 10078) | not documented | **no** public call: the system moves when `multipathServiceType = .handover`, "only use other interfaces when the primary interface is lost" (so after the loss, not before); `NWProtocolQUIC.Options` lists no migration option (*not found*) | as the previous | not documented | not documented | not documented | `.interactive`, `.aggregate` documented as multipath modes; that they are IETF multipath QUIC is **not documented** | **on**: `NWPathMonitor`, "An observer that you use to monitor and react to network changes."; `betterPathUpdateHandler`: "If you can migrate your work to a new connection, try establishing a new connection. Once that new connection is ready, cancel the original" | **not found**: no public page for `nw_parameters_create_webtransport_http` (404, 2026-12-21) |

**The quinn row's port-only cell, measured** 2026-12-21 (loopback, dual-stack emulated, `port-only-change.md`): as built, every
port-only change of an IPv4 client on the dual-stack socket reset the window to 12 000 B (5 of 5), the IPv4 socket kept it
(5 of 5); the quinn-proto patch of PR 589 keeps it on both, and on a real `[::]` socket (2026-12-22). *Corrected
2026-12-30*: the patch is in `claude/release-v0`, this said it was not; the cell above describes quinn unpatched.

**nginx across workers** (nginx.org, `ngx_http_v3_module`, Last-Modified 15 Dec 2026, *document*): "Default: quic_bpf off;
Context: main … Enables routing of QUIC packets using eBPF. When enabled, this allows supporting QUIC connection
migration. Since 1.31.7, this also allows established QUIC connections to be preserved during configuration reloads", on
Linux 5.7 and later; the program picks the worker by connection ID (`ngx_quic_select_socket_by_dcid`,
`src/event/quic/bpf/ngx_quic_reuseport_helper.c:70`). The page also: "The module is experimental".

**Moved since the October pins** ([`../../native/quic-compared.md`](../../native/quic-compared.md) §11): quiche 0.30.0 →
0.30.2, s2n-quic v1.90.0 → v1.93.0, neqo v0.32.0 → v0.37.0, msquic v2.6.2 → v2.6.5, ngtcp2 v1.25.0 → v1.27.0, quic-go
v0.63.0 → v0.67.0; quinn-proto 0.11.19 unchanged. For the stacks read here, the migration calls §4.5 there lists are still present at the new tags;
its line numbers are the October ones. Read in shallow clones at the named commits; Chromium and QUICHE files fetched
one by one (sha256 prefixes: `quic_connection.cc` `968dde89e1d4`, `quic_chromium_client_session.cc` `40179ad50058`,
`quic_session_pool.cc` `759e96f51033`, `quic_context.h` `a6efb8f6292c`, `features.cc` `a5f37c0cc8ca`,
`network_change_notifier.h` `7fd6f43561aa`, `dedicated_web_transport_http3_client.cc` `a78377e91093`,
`url_request_context_config.cc` `1417eaabc543`, `quic_sent_packet_manager.cc` `eacd2175c5bb`); quinn-proto 0.11.18's
`connection/mod.rs` `8b5665fa7dc8`, quinn-udp 0.5.15's `unix.rs` `3fecd984d264`. *Re-read 2026-12-22 against the release's pins,
quinn-proto 0.11.19 and quinn-udp 0.5.16 (crate sha256 `0e750cca55fe`, `af66907df186`):* `diff -r` of each pair of crates.io
tarballs leaves `migrate()`, `update_rem_cid`, the path checks and `unix.rs`'s `AF_INET6` conversion unchanged; past the padding
hunks `connection/mod.rs`'s lines sit 3 lower in 0.11.19 (`migrate` :3063), and `unix.rs`'s past :540 14 higher (:781).

**Streams across a move** (the first benefit's premise, at the same tags). No stack resets a stream when it migrates:
quinn's `migrate()` changes only the path and its timers; neqo's `path_migrated` and quiche's `complete_peer_migration`
neither, and quiche resends what was in flight on the released path: "Packets are only declared lost when later packets
sent on the same path are acknowledged, so those still outstanding on a released path might never be. Retransmit their
frames instead." (`lib.rs:9503`). QUICHE on an IP change: "// Treat all in flight packets sent to the old peer address
as lost and" (`quic_sent_packet_manager.cc:1300`). One exception, Chromium's: a request may opt out, and its stream is
reset at a move (`stream->Reset(quic::QUIC_STREAM_CANCELLED)`, `quic_chromium_client_session.cc:4014`;
`LOAD_DISABLE_CONNECTION_MIGRATION_TO_CELLULAR`, `quic_http_stream.cc:532`).

## 4. Which benefits each platform delivers today

*Derived* from §3 and PR 577's table (connection-migration.md §6.3), each row at the versions named there. "Yes" needs
the connection to migrate at all; the third column holds the session's server state and its admission place together,
as both ride the connection (§2). **The server's column**: against this server as it ships (quinn-proto 0.11.19, patched, on a
dual-stack socket; *corrected 2026-12-22*, it said 0.11.18) an IPv4 client whose IP is unchanged gets the port-only
benefit and an IPv6 client does not (*corrected 2026-12-30*, it said no client does: §3); QUICHE, msquic, ngtcp2 and nginx as
servers keep it by port; quiche, s2n-quic, neqo and quic-go never.

| client | half-received frame kept | asks in flight kept | session state and admission place kept | full speed on a port-only change | moves to Wi-Fi before the old network drops | uses the OS's signal at once |
| --- | --- | --- | --- | --- | --- | --- |
| **any browser, WebTransport** (Chromium 159/160 on every OS, Firefox 162.0.1, Safari 27.3 and every iOS browser, WebView, WKWebView) | no | no | no | no | no | no: the page hears only Chrome's `navigator.connection` `change` (Android and desktop Chrome; not Firefox or Safari), and can only re-dial on it (*theory*, §2) |
| Chromium on Android, HTTP/3 `fetch` (not this product's transport) | yes, with a request open | yes, with a request open | n/a (no session) | the server's choice | **yes** towards the default network: Chromium probes and moves back to it (`:3155`, *source code*); away from a lost Wi-Fi it moves at the loss, not before | **yes** (Android's notifier) |
| desktop Chromium and Firefox, HTTP/3 `fetch` | no network-change migration (PR 577) | no | n/a | n/a (no migration) | no | no |
| Android app on Cronet or HttpEngine | as Chromium's `fetch`, once the app turns migration on (off in Cronet, unstated in HttpEngine) | the same | n/a: **no WebTransport** in either (§3) | the server's choice | as Chromium's `fetch`, when on | yes, when on |
| Apple app on URLSession (HTTP/3) or Network.framework (QUIC) with `.handover` | yes (*document*, WWDC22: migration "eliminates those stalls"; *not readable* beneath) | yes (the same) | n/a: **no public WebTransport** (§3) | not documented | **no**: `.handover` uses other interfaces "only … when the primary interface is lost" | the system's own; the app hears `NWPathMonitor` and `betterPathUpdateHandler` |
| a native app on its own QUIC with WebTransport: **neqo** or **quic-go + webtransport-go** | yes | yes | yes | the server's choice (neither keeps it as a server) | **yes, if the app binds a socket to the new network** (Android `Network.bindSocket`) and calls the probe (neqo `migrate(…, false)`, quic-go `AddPath` → `Probe` → `Switch`); none watches the OS itself | **yes, if the app** listens (Android `NetworkCallback`, Apple `NWPathMonitor`) and calls the stack |
| a native app on **quinn** (wtransport, this server's own stack) | yes | yes | yes | the server's choice | **no**: quinn has no probe; `Endpoint::rebind` moves every connection at once, unvalidated | yes, if the app calls `rebind` on the signal |
| a native app on Cloudflare quiche, ngtcp2 or msquic | yes | yes | yes | the server's choice | quiche and ngtcp2: yes, as neqo; msquic: no probe | yes, if the app calls the stack |
| …but **without WebTransport** (quiche, ngtcp2, msquic, s2n-quic) | the stack carries a raw-QUIC mapping only ([`../../WIRE.md`](../../WIRE.md) §The raw QUIC mapping), not the browser's session | | | | | |

**In one line per platform** (*derived*): a browser delivers none of the five for this product's session; Android
delivers all five only to a native app that runs its own QUIC (neqo or quic-go for WebTransport, quinn without a probe)
and binds sockets per network; Apple's own stacks deliver the first two to HTTP/3 or QUIC apps after the primary
interface is lost, not before, and no WebTransport; the port-only benefit is the server's, and this server gives
it to IPv4 clients only (*corrected 2026-12-30*, it said to none).

## 5. The data in flight when the connection moves, and the order frames complete

*Added 2026-12-21 at the owner's question; **redone 2026-12-22 against `claude/release-v0` at `aa8e4958e`** (the note
below says what moved). **Theory from the standards and the code; nothing was run.** Sources: RFC 9000 and RFC 9002 as
fetched above (same sha256 prefixes, re-fetched 2026-12-21); quinn-proto **0.11.19**, the version the release's
`Cargo.lock` pins (crate sha256 `0e750cca55fe`, fetched again 2026-12-22), lines below at that version; the client and
server at `aa8e4958e`, whose `client/transport/` and `server/src/transport/` are unchanged since `f76188be3` (`git diff
--stat`, empty). The brief's "RFC 9002 §9.4" is RFC 9000 §9.4: RFC 9002's §9 is its references.*

*Corrected 2026-12-22.* The first text of this section (2026-12-21, on `claude/migration-mechanics` at `ea5173268`, from
`claude/migration-official`) read a server whose default was "`shared`: one stream" for every frame, and concluded that
nothing overtakes; the release has no such shape ("`--stream-mode` is removed", `docs/adr/stream-shape.md:7` at
`aa8e4958e`), and that conclusion does not hold for it. Its fix of 2026-12-21 read the release at `f76188be3` and quinn
at 0.11.18 (the version `claude/migration-official`'s `Cargo.lock` pins, crate sha256 `a9746dbde176`) and cited 0.11.18's lines; those lines are moved here to 0.11.19 (`connection/mod.rs` three lines earlier past
its line 817, `streams/state.rs:728` now `:732`, `config/transport.rs` one later; the functions read are otherwise the
same, `diff -r` of the two crates), the reset of `pto_count` now says the condition it sits under, and (c) is rewritten
for ranked per-frame streams with every line named.

**(a) How the old path's unacknowledged packets are found lost and their data sent again, and after how long.**

The standards (*document*). The sender keeps one loss-recovery context across paths and declares a packet lost only
from acknowledgments of later packets or a timer. RFC 9000 §9.4: "Packets sent on the old path MUST NOT contribute to
congestion control or RTT estimation for the new path." and "While multiple paths might be used during connection
migration, a single congestion control context and a single loss recovery context (as described in [QUIC-RECOVERY])
could be adequate." RFC 9002 §6.1: "A packet is declared lost if it meets all of the following conditions: * The packet
is unacknowledged, in flight, and was sent prior to an acknowledged packet. * The packet was sent kPacketThreshold packets
before an acknowledged packet (Section 6.1.1), or it was sent long enough in the past (Section 6.1.2)." §6.1.1: "The
RECOMMENDED initial value for the packet reordering threshold (kPacketThreshold) is 3". §6.1.2: "max(kTimeThreshold *
max(smoothed_rtt, latest_rtt), kGranularity)" with "The RECOMMENDED time threshold (kTimeThreshold), expressed as an RTT
multiplier, is 9/8." The probe timeout does not declare loss: §6.2, "A PTO timer expiration event does not indicate packet
loss and MUST NOT cause prior unacknowledged packets to be marked as lost."; §6.2.1, "PTO = smoothed_rtt +
max(4*rttvar, kGranularity) + max_ack_delay", doubled at each expiry. What is lost is sent again in new frames, not new
copies of the packets: RFC 9000 §13.3, "QUIC packets that are determined to be lost are not retransmitted whole." and
"Application data sent in STREAM frames is retransmitted in new STREAM frames unless the endpoint has sent a RESET_STREAM
for that stream." The reset (RFC 9000 §9.4, quoted in §1) puts the new path's RTT estimator at its initial value;
RFC 9002 §6.2.2: "When no previous RTT is available, the initial RTT SHOULD be set to 333 milliseconds."

quinn-proto 0.11.19 (*source code*; `mod.rs` is `connection/mod.rs`):

* The server moves on the client's packet: a non-probing packet from a new address that is the highest numbered yet
  (`mod.rs:3043–3045`) calls `migrate` (`:3054`). `migrate` (`:3063`) keeps RTT and congestion only when
  `remote.is_ipv4() && remote.ip() == self.path.remote.ip()` (`:3069`), else builds a fresh `PathData` (RTT at
  `initial_rtt`, 333 ms by default, `config/transport.rs:384`; the release's server sets none unless
  `initial_rtt_ms` is given, `server/src/transport/tuning.rs:96`, `:118–119`) and a fresh congestion controller
  (`paths.rs:67`); either way the new path's `in_flight` starts empty (`paths.rs:102`, `:131`) and the old path is kept as
  `prev_path` (`mod.rs:3096`).
* Sent packets live in the packet-number space, not the path, so the old path's packets are judged by the new path's
  acknowledgments: `detect_lost_packets` (`mod.rs:1692`) declares lost every packet below the largest acknowledged one
  with `largest_acked_packet >= packet + packet_threshold` (3, `config/transport.rs:382`) or sent at least `loss_delay`
  ago, `max(rtt * 9/8, 1 ms)` (`mod.rs:1697`, the test at `:1723–1724`), the RTT being the current path's
  (`self.path.rtt`).
* The client's first packet from the new address carries its ACK frames, and quinn handles them (`Frame::Ack`,
  `mod.rs:2814`) before it migrates (`:3054`), on the old path's RTT: old-path packets lost **below** the highest one the
  client received are declared lost on its arrival, at `t₀ + R/2`, and their data can go again on the new path a round
  trip before the tail's, within the amplification limit below (*derived*). The times that follow are the tail's, the
  usual case when Wi-Fi is lost.
* Each lost packet's stream ranges go back on their streams (`self.streams.retransmit(frame)`, `mod.rs:1788`;
  `streams/state.rs:732`, which re-queues the stream at its own `priority`, `:742`), and a stream sends its
  retransmissions before new data (`send_buffer.rs:97–98`, "Retransmit sent data"); across streams the highest
  `priority` with data pending goes first (`streams/state.rs:613`).
* The old path's losses cost the new path's window nothing: they leave the old path's `in_flight` (`remove_in_flight`,
  `mod.rs:3730`, matched by path generation, `paths.rs:181–182`), and a congestion event is raised only when the current
  path's bytes in flight fell (`lost_ack_eliciting`, `mod.rs:1803`) (*derived* from the three lines).
* Until the client's new address is validated the server may send three times what it received there
  (`anti_amplification_blocked`, `paths.rs:159`); the PTO uses the current path's estimator (`pto`, `mod.rs:1920`), so
  before the new path's first sample it is `333 + 4 × 166.5 + 25 = 1 024 ms` (`RttEstimator::new`, `paths.rs:303`:
  `var = initial_rtt / 2`; 25 ms is RFC 9000 §18.2's default `max_ack_delay`) (*derived*).

The time (*derived* from the above; one-way delay taken as half the RTT, *theory*). Let `t₀` be when the client's first
packet leaves from its new address, `R` the new path's RTT, `d` the client's ACK delay (at most `max_ack_delay`, 25 ms),
`W₀` the new path's initial window, its fresh controller's, and `L` the bytes the old path lost. The release's default
controller is BBR (`server/src/transport/tuning.rs:16–17`, `#[default] Bbr`), whose quinn default is `200 × 1200 =
240 000` B (`congestion/bbr/mod.rs:534`, `:648`); `CubicRestart`, the earlier default and still a choice (`:19`), starts
at cubic's `14720.clamp(2·1200, 10·1200) = 12 000` B (`congestion/cubic.rs:266`); the server sets neither unless
`--initial-window-bytes` is given (`tuning.rs:28–33`, `:95`).
The server migrates at `t₀ + R/2` and sends its PATH_CHALLENGE with what the amplification limit allows;
the client's ACK of it reaches the server at `t₀ + 3R/2 + d`. That ACK makes every old-path packet three or
more numbers below it lost at once; the last two old-path packets, sent just before the server moved, go lost by the time
threshold at most `9/8·(R + d)` after their sending, which is about `R/8` later. The retransmission's first bytes reach
the client at about **`t₀ + 2R + d`**; all of `L` at about **`t₀ + (n + 1)·R + d`**, `n = ⌈log₂(L/W₀ + 1)⌉` slow-start
rounds (*theory*: the window doubles each round, as both controllers grow it by the bytes acknowledged until their first
loss, cubic in slow start, `cubic.rs:113`, BBR in startup, `bbr/mod.rs:330`; pacing and ACK timing are ignored). If the
new path's first flight is lost, nothing is declared lost until a later ACK; the PTO fires at `1 024 · 2^k` ms, then
doubles, `k` being the connection's `pto_count` at the move. quinn keeps one per connection, not per path
(`mod.rs:224`), raises it at each PTO fired, the dead old path's included (`:1688`), multiplies the PTO by `2^k`
(`pto_time_and_space`, `:1831–1832`, `k` capped at 16, `:4053`), and sets it back to 0 only on an ACK that newly
acknowledges a packet (the early return at `:1499–1500`) and, on a client, once the peer has validated its address
(`:1558–1559`; `peer_completed_address_validation` is always true on a server, `:1869–1871`). So on this server a client
whose first packet from the new address acknowledges something new starts the new path at `k` = 0; one that
acknowledges nothing new inherits the old path's backoff, and three PTOs fired on the dead old path make the new path's
first one 8 192 ms (*derived*). Where quinn keeps the old path's state (an IPv4 client, same IP; on this server's
dual-stack socket too since its patch, §3) the window is the old one and `n` is 1 for any `L` within it.

| | `R` (min – median – max) | first bytes again, `2R + d` | a whole 262 144 B frame lost, BBR (the default; `W₀` 240 000 B, `n` = 2): `3R + d` | the same, `CubicRestart` (`W₀` 12 000 B, `n` = 5): `6R + d` |
| --- | --- | --- | --- | --- |
| to mobile, Wi-Fi lost | 49 – 62 – 111 ms | 98 – 124 – 222 ms, +0–25 ms | 147 – 186 – 333 ms, +0–25 ms | 294 – 372 – 666 ms, +0–25 ms |
| back to Wi-Fi | 33 – 37 – 48 ms | 66 – 74 – 96 ms, +0–25 ms | 99 – 111 – 144 ms, +0–25 ms | 198 – 222 – 288 ms, +0–25 ms |

`R` is the server's first RTT sample on the new path in the phone's rows of 2026-12-10
([`network-change.md`](network-change.md) §5, *measured* there; those were re-dials, so the band borrows a new path's
RTT from a reconnect's, *theory*); the rest is *derived*. Fixtures: one phone, one carrier at one place, one host, eight
rounds (there). The band counts from `t₀`: the time before the client sends from the new network (it noticed, it bound a
socket) is the client's, not QUIC's (§1, *The OS's signal*), and is not in it.

**(b) Twice, or out of order?**

*Within one stream: neither, to the application.* RFC 9000 §2.2 (*document*): "Endpoints MUST be able to deliver stream
data to an application as an ordered byte stream." and "An endpoint could receive data for a stream at the same stream
offset multiple times. Data that has already been received can be discarded. The data at a given offset MUST NOT change if
it is sent multiple times". Why it holds across a move (*derived*): the stream's bytes are placed by offset, not by the
path or the packet that carried them, and the retransmission repeats the same offsets; a copy that arrives twice (an
old-path packet that was only late, after its data was sent again) is the same bytes at the same offset and is dropped.
quinn's receiver does exactly this (*source code*, `connection/assembler.rs:60–73`): an ordered read returns nothing while
the next chunk starts past the read position, and pops a chunk whose end is at or before it ("Next chunk is useless as the
read index is beyond its end"). Chromium's receiver (QUICHE's stream sequencer) is not read here; RFC 9000 §2.2's MUST
covers it (*theory* for that stack). On the release a stream carries one frame, so a frame begun on the old path
completes, intact, after its lost bytes are sent again.

*Across streams: yes, a later frame can complete first.* RFC 9000 §2 (*document*): "QUIC does not provide any means of
ensuring ordering between bytes on different streams." and §13: "When a packet loss occurs, only streams with data in
that packet are blocked waiting for a retransmission to be received, while other streams can continue making progress."
quinn ranks only the data it holds as pending (`streams/state.rs:613`), and an old-path packet's data is not pending
again until that packet is declared lost (`mod.rs:1788`). So in the round trip between the move and the ACK that
declares the old tail lost (about one `R`, within the amplification limit and `W₀`), any frame whose bytes all go out on
the new path can finish before the old frame's retransmission lands, whatever the two frames' ranks (*derived*). After
that ACK the ranks decide; (c) reads them.

**(c) What the client and server assume about the order frames complete, and whether (b) breaks it.**

*The server* (*source code*, `server/src/transport/link.rs` at `aa8e4958e`): "A uni stream a frame, every ask's ranked
above every fill's." (`:46`). `Media::send` opens a uni stream for each frame, ask or fill (`:132`), sets its rank
(`:133–134`) and writes the frame whole (`write_frame`, `:222–228`). Fill frames rank `-seq`, one below the last
(`fill_priority`, `:203–205`, "Earlier fill frames outrank later ones, so quinn sends a lost frame's retransmit before
newer frames' data instead of behind every stream already queued."; `take_priority`, `:208–212`); asks rank from
`i32::MAX` down, one an ask (`take_ask_priority`, `:214–219`, "Above every fill's rank (≤ 0), earlier asks above later
ones."). A written frame's stream is left to quinn to deliver: the server resets none, and drops a frame only when the
peer stops its stream (`:135–139`). The planner holds the fill as a range: a new `stream_frames` replaces it with one
that has served nothing (`server/src/transport/planner.rs:97–98`, `:104–105`), and frames of the old fill already
written stay on their streams. `docs/adr/stream-shape.md` there (*document*), superseded 2026-12-02: "one stream a frame, every ask ranked above the
fill, is the only shape; `--stream-mode` is removed" (`:6–7`); "**Adopted 2026-12-11** with `bbr` as the default
controller and the downloader's fix […]: the release ships ranked streams." (`:8–10`).

*Which frames can complete out of order after a move* (*derived* from (a), (b) and the lines above). While nothing is
lost, frames complete in rank order: the asks, earliest first, then the fill, in index order. A move breaks that in two
windows and no third:

1. *The first round trip* after the server moves, before the declaring ACK: frames whose bytes all leave on the new path
   complete ahead of frames whose tail was lost on the old path. These are an ask written after the move (it ranks above
   every fill) and fill frames later in the run whose bytes were still queued at the move. An ask begun before the move
   with its tail lost is overtaken here too: its lost bytes are not pending, so its rank does not yet count.
2. *From the declaring ACK on*: the lost data rejoins its own stream at that stream's rank (`streams/state.rs:742`), and
   quinn sends, in this order, the lost asks' retransmissions, earliest first; asks not yet sent; the lost fill frames'
   retransmissions, earliest first; the later fill frames' unsent data. A lost ask now completes before every fill frame
   still owed bytes, and a lost fill frame before every later fill frame not yet complete. What overtook in window 1
   stays overtaken; nothing new overtakes.

*How the client takes them* (*source code*, at `aa8e4958e`). Arrival order never names a frame:

* Each incoming uni stream is read on its own (`client/transport/ts/session.ts:64–72`, `pumpFramedStream`,
  `frame-session.ts:183–228`), and each envelope is delivered by the index it carries (`deliver`, `:147–155`): to the
  ask's waiter for that index if one is armed, else to the current fill's callback if the index is still in the fill's
  `pending`, and otherwise dropped there.
* `arrived` (`downloader.js:254–270`) takes the index out of `wanted` (`:257`); `landed` (`:291–296`) keeps a frame only
  while its record is on the wire (`rec?.state !== "wire"`): "so is a second copy of a frame in hand" (`:294`). A level
  series' rest that lands before its prefix is held in `parked` (`:76`, `:267`) and joined when the prefix lands
  (`prefixed`, `:274–279`).
* `decoderFor` (`:146–147`) gives a non-key frame only to the decoder whose `next` it is, so an inter frame that overtook
  waits in the queue for its predecessor; a keyframe that overtook goes to any free decoder. The page holds one waiter per
  index (`consumer.js:44`, `:175–181`), settled by the index in the message (`:132`).

*The one place that assumes an order*: the next fill is issued when the run's **last** index lands
(`fillHandlers`, `downloader.js:569`). If, in window 1, the run's last frame `to` completes while an earlier frame `k` of
the run still owes its lost tail: `nextRun` (`:542–546`) starts at the lowest index still wanted, `k`, and runs to the
frame before the first one already landed; `fillFrames` replaces the session's fill with that range (`armFill`,
`frame-session.ts:264–274`) and sends `stream_frames` (`:260`), stopping none of the old run's streams. The server's
planner starts a new fill at `k` and writes `k` again on a new stream ranked below every earlier fill's, the old `k`'s
stream included (`link.rs:203–212`). So the old stream's retransmission is sent first and lands first; its index is in
the new fill's `pending`, so it is delivered and lands. The second copy then finds no waiter and no pending index and is
dropped in `deliver` (`frame-session.ts:149–155`), its stream read to its end (`:211–227`). The cost (*derived*): frame
`k`'s bytes cross the new path twice, and the copy ranks above the run issued after `k` lands, so that run's first frame
waits behind it, by one frame's bytes at the path's rate. The comment at `downloader.js:568` names this case: "A second
fill of the same run would end the first on the server and send its head again."

*Whether the ranking changes what the reader sees first after a move* (*derived*). Yes, by one round trip at most. From
the declaring ACK on, the asked frames come first, as on any path: that is the asks-first design
(`docs/adr/stream-shape.md` §Asks first), not the move's doing. In window 1 an ask begun before the move whose tail was
lost completes after fill frames that went out whole on the new path, about `t₀ + 2R + d` by (a); an ask written after
the move still completes ahead of every fill. A fill frame that overtook is in hand but is not shown before the frames
ahead of it in its group, by `decoderFor`.

*So (b) only delays a frame, or sends one frame again; it breaks nothing.* The first text's "Default `shared`: one
stream" at `ea5173268`, under which nothing overtook and the re-send could not happen, is not the release's shape (the
note at the head of this section).

One interaction is timing, not order (*derived* from `watch`, `downloader.js:595–602`): the downloader re-dials after
`quietMs` with no byte while frames are owed, 3 s (`deadlines.stallMs`, `:29`) until the first stall, doubled at each one
(`:601`) and set back only at `start` (`:786`). A move whose first bytes come back later than that after the last old ones
(a slow client to notice; two lost probes on the new path, 1 024 + 2 048 ms at `k` = 0; one probe at an inherited `k` of
2 or more, (a)) would be thrown away for a reconnect; within the band of (a) it is not. An ask's own timeout is later,
15 s without a byte on the session (`FRAME_TIMEOUT_MS`, `frame-session.ts:9`, `:134–140`).

**(d) The same three for a reconnect.**

(a) *Nothing is found lost or sent again by QUIC*: the old connection's unacknowledged data dies with it (on this server
it lingers until its idle timeout; the old session's last server row came 28.7–29.0 s after the switch,
[`network-change.md`](network-change.md) §5, *measured* there). The client asks again what it is owed: `resume`
(`downloader.js:639–651`) retires the session and dials, `connect` (`:844–858`) puts the fill from the lowest frame still
wanted on the session URL, then `reaskOwed` (`:617`) asks each ask still on the wire whole (`owedAsks`, `:614–615`). The
time is network-change.md's: the dial (2.1–2.5 `R` for a browser); for the fill no more, since it "rides the session URL
and is served behind the accept rather than a round trip later" (`:846–847`); one `R` for each re-asked ask; and the
frame's slow-start rounds from `W₀` on a fresh connection, with no `t₀ + R/2` move and no ACK wait first; the phone's
first frame landed 191–397 ms after the new session was ready (§5 there, *measured*, the same fixtures). A half-received
frame is asked again from its first byte (`request_frame` names no offset, `frame-session.ts:236`).
(b) *Twice*: a frame can be sent twice, once on each connection; it is never delivered twice: `retire` (`:619–623`)
steps the `epoch` (`:44`) and closes the old session, every handler of the old session returns on `ep !== epoch` (`:493`,
`:504`, `:561`, `:573`), and `landed` drops a second copy. *Out of order*: within the new session as in (b) and (c), from
an empty start; the old session's late frames are not delivered at all.
(c) Nothing new: the client's index keys and the epoch gate cover it; the new session's streams start empty, and its
first fill is a fresh range, so the re-send of (c) above cannot cross sessions.

## Fixtures and limits

* **Nothing was run.** Every cell is a reading of documents and source at the tags named, 2026-12-21; no stack was
  built, no device moved a connection. Lines are at those tags; a later tag can move them.
* **Not read**: Google QUICHE beyond Chromium's use of it (its own server's defaults in Google's front ends); HttpEngine's
  source (its defaults are *theory*); Apple's frameworks beneath their documents (*not readable*); the quinn fork noq,
  picoquic, mvfst, lsquic, xquic and tquic (in [`../../native/quic.md`](../../native/quic.md) §2, not in the brief);
  RFC 10069 against draft 21 beyond its code point (the [`../../native/quic-compared.md`](../../native/quic-compared.md)
  §4.7 reading of draft 21 may differ in detail).
* **Searches that found nothing** are greps over each repository at its tag (multipath, OS hooks, WebTransport, preferred
  address use), named in the cell; a feature under another name would be missed.
* **The dual-stack finding** (unpatched quinn resets on a port-only change from an IPv4 client) was *derived* here from
  quinn-proto's `migrate()`, quinn-udp's receive path and ipv6(7), then *measured* and patched
  ([`port-only-change.md`](port-only-change.md)).
* **§5 (data in flight)** reads quinn-proto 0.11.19's sender and receiver, the release's pin, and the client and server
  of `claude/release-v0` at `aa8e4958e` (redone 2026-12-22; the first text's `shared` stream at `ea5173268` is corrected
  at the head of §5). Chromium's receiver is not read. Its times are *derived* from the standards' formulas and the code,
  with one-way delay taken as half the RTT, the window's doubling per round *theory*, and the RTT band borrowed from the
  phone's re-dials of 2026-12-10 (one phone, one carrier, one place, one host, eight rounds); the client's time to notice
  the change is not in them, nor an inherited PTO backoff. Found here: on the release's ranked streams a frame can be
  overtaken only in the round trip before the old tail is declared lost, and the one order assumption, the fill's next
  run issued on its last index, then sends the overtaken frame twice; nothing breaks.
* **The admission rows** read `claude/release-v0` at `0318beb2d`; `claude/migration-official`, this branch's base, has no
  admission bound.

## For the owner, in plain words

### Who starts a migration, and why some clients cannot

*Added 2026-12-30, the owner's text; sources only, nothing run. Two statements are derived, not quoted: that a quinn client
can move when the OS changes route (from 9 to 13 and 17), and that Chromium's WebTransport client has no code to move (a
search of its whole file).*

QUIC supports migration thanks to connection IDs (1). Clients are responsible for initiating it (2), by sending a packet
with non-probing frames from a new local address (3). QUIC v1 defines only one case where the server's address changes, the
preferred address, and the client still performs that move (4).

Migration is not required: the server reacts only "if the recipient permits the migration" (5), and an endpoint can forbid
its peer's active migration with `disable_active_migration` (6). This does not prevent NAT rebinding. In practice, relevant
implementations support migration, and quinn servers allow it by default (7).

QUIC defines the mechanism, including the server's reaction: it sends to the new address and validates the path (5). When to
migrate, and to which address, is left to the client. QUIC does not define how the client learns about the device's networks.

For example, a quinn endpoint uses one active UDP socket (8). It binds the socket but never connects it (9), so each send
carries the remote address (10). quinn does not set a source IP for clients (11), and recommends binding to a wildcard
address such as `0.0.0.0:0` or `[::]:0` (12). The OS therefore chooses the source address (13). If the OS changes route, the
next packet can leave from a new address, which the server sees as a migration. quinn is not told about this, so it keeps the
same connection ID. For a deliberate migration, the application calls `rebind` with a new socket (14).

Chromium is different. Its QUIC library, QUICHE, sends through an interface that receives both addresses (15). Chromium
implements it with its own connected UDP sockets (16). On Linux, connecting a UDP socket fixes its local and remote addresses
(17), so Chromium opens a new socket to send from a new address.

Chromium's HTTP/3 has a pool of sessions using connected sockets (18). Where the platform supports it, it watches for network
changes (19). It migrates by opening a new socket mid-connection (20) and calling QUICHE's `MigratePath` (21). It can also
migrate when a send fails (22). Migration to another network is on by default only on Android (23).

WebTransport also uses a connected socket (24), but its client has no code to watch for network changes or open another socket
mid-connection. When a send fails, it returns the error (25) and QUICHE closes the connection (26). The application must
reconnect.

References (Chromium at `942e1ef6f`, QUICHE at `d221d544b`, both their `main` on 2026-12-28; Linux v7.4):

* **RFC 9000**: 1, 2 [§9](https://www.rfc-editor.org/rfc/rfc9000.html#section-9); 3 [§9.2](https://www.rfc-editor.org/rfc/rfc9000.html#section-9.2); 4 [§9.6](https://www.rfc-editor.org/rfc/rfc9000.html#section-9.6), [§9.6.2](https://www.rfc-editor.org/rfc/rfc9000.html#section-9.6.2); 5 [§9.3](https://www.rfc-editor.org/rfc/rfc9000.html#section-9.3); 6 [§18.2](https://www.rfc-editor.org/rfc/rfc9000.html#section-18.2).
* **quinn**: 7 [`migration`](https://github.com/quinn-rs/quinn/blob/quinn-proto-0.11.18/quinn-proto/src/config/mod.rs#L288-L292);
  8 [one socket](https://github.com/quinn-rs/quinn/blob/quinn-0.11.11/quinn/src/endpoint.rs#L473-L474);
  9 [create and bind](https://github.com/quinn-rs/quinn/blob/quinn-0.11.11/quinn/src/endpoint.rs#L75-L82);
  10 [`sendmsg`](https://github.com/quinn-rs/quinn/blob/quinn-udp-0.5.15/quinn-udp/src/unix.rs#L438-L449);
  11 [`local_ip: None`](https://github.com/quinn-rs/quinn/blob/quinn-proto-0.11.18/quinn-proto/src/endpoint.rs#L380);
  12 [the wildcard advice](https://github.com/quinn-rs/quinn/blob/quinn-0.11.11/quinn/src/endpoint.rs#L59-L61);
  14 [`rebind`](https://github.com/quinn-rs/quinn/blob/quinn-0.11.11/quinn/src/endpoint.rs#L239-L253).
* **The OS**: 13 RFC 1122 §4.1.3.5, <https://www.rfc-editor.org/rfc/rfc1122.txt>, "the networking software will choose an
  appropriate source address"; 17 Linux [`connect()` on a UDP socket](https://github.com/torvalds/linux/blob/v7.4/net/ipv4/datagram.c#L19-L84),
  [what a send starts from](https://github.com/torvalds/linux/blob/v7.4/include/net/ip.h#L100-L112), [the send's route lookup](https://github.com/torvalds/linux/blob/v7.4/net/ipv4/udp.c#L1406-L1481).
* **QUICHE**: 15 [`WritePacket`](https://github.com/google/quiche/blob/d221d544b1f938b5b9c5f58becc1c78d878ed584/quiche/quic/core/quic_packet_writer.h#L116-L120); 26 [the silent close](https://github.com/google/quiche/blob/d221d544b1f938b5b9c5f58becc1c78d878ed584/quiche/quic/core/quic_connection.cc#L4385-L4388).
* **Chromium's sockets**: 16 [`InternalConnect`](https://github.com/chromium/chromium/blob/942e1ef6f1d4398c8acfd53d988cad81dad076d8/net/socket/udp_socket_posix.cc#L620-L655), [`Write`, no
  destination](https://github.com/chromium/chromium/blob/942e1ef6f1d4398c8acfd53d988cad81dad076d8/net/socket/udp_socket_posix.cc#L555-L561).
* **Chromium's HTTP/3**: 18 [the pool connects](https://github.com/chromium/chromium/blob/942e1ef6f1d4398c8acfd53d988cad81dad076d8/net/quic/quic_session_pool.cc#L1304-L1313);
  19 [the observer](https://github.com/chromium/chromium/blob/942e1ef6f1d4398c8acfd53d988cad81dad076d8/net/quic/quic_session_pool.cc#L2982-L2986);
  20 [a new socket](https://github.com/chromium/chromium/blob/942e1ef6f1d4398c8acfd53d988cad81dad076d8/net/quic/quic_chromium_client_session.cc#L4723), [connected](https://github.com/chromium/chromium/blob/942e1ef6f1d4398c8acfd53d988cad81dad076d8/net/quic/quic_chromium_client_session.cc#L4759);
  21 [`MigratePath`](https://github.com/chromium/chromium/blob/942e1ef6f1d4398c8acfd53d988cad81dad076d8/net/quic/quic_chromium_client_session.cc#L4947);
  22 [the write error](https://github.com/chromium/chromium/blob/942e1ef6f1d4398c8acfd53d988cad81dad076d8/net/quic/quic_chromium_client_session.cc#L2618-L2670);
  23 [the default](https://github.com/chromium/chromium/blob/942e1ef6f1d4398c8acfd53d988cad81dad076d8/net/base/features.cc#L488-L499).
* **Chromium's WebTransport**: 24 [`DoConnect`](https://github.com/chromium/chromium/blob/942e1ef6f1d4398c8acfd53d988cad81dad076d8/net/quic/dedicated_web_transport_http3_client.cc#L820-L836);
  25 [the error returned](https://github.com/chromium/chromium/blob/942e1ef6f1d4398c8acfd53d988cad81dad076d8/net/quic/dedicated_web_transport_http3_client.cc#L1216-L1224).

### What a moved connection keeps

A moved QUIC connection keeps everything the old one was doing: a picture half downloaded carries on from where it
was, the requests already sent are not sent again, and the server keeps the session and its place for that reader. A
new connection loses those and pays a few round trips; this product's client already rebuilds the rest. The other three
things on the list are not given by QUIC itself. Keeping full speed when only the port changes is the server's choice,
and our server makes it for readers on IPv4, not for those on IPv6 (*corrected 2026-12-30*: this said for none). Moving to Wi-Fi before the mobile
network drops, and reacting the moment the phone says the network changed, both need a client that listens to the phone
and can send on a network the phone has not switched to yet. No browser does any of this for a WebTransport session.
An Android app could, with a QUIC library of its own that carries WebTransport (three of the eleven clients read do: quinn, this server's own, neqo and quic-go; only the last two can try the new network before moving); Apple's own
networking moves HTTP/3 connections for apps but only after Wi-Fi is lost, and offers no WebTransport. Nothing here was
run.

What happens to the bytes that were on their way when the connection moved: the ones that never arrived are noticed
missing as soon as the reader's first acknowledgment comes back over the new network, and are sent again there; on the
phone's measured round trips that is roughly a tenth to a quarter of a second after the reader starts using the new
network, longer for a whole large picture because the new network starts slowly. A picture is never delivered twice or
scrambled. Our released server sends each picture on its own stream, the ones the reader asked for ahead of the
ones fetched ahead. For about one round trip after the move, until the server learns what was lost, a later picture can
arrive before one that was caught mid-way, even one the reader asked for; after that the asked pictures come first
again. Our client files every picture by its number and throws away a second copy, so a move can only make a picture
late, and at worst makes the server send that one picture twice, which costs one picture's worth of time on the new
network. A new connection instead
throws those bytes away and asks for the pictures again, which our client already does without getting any twice.
