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
session gets any of the five, because none migrates it; a native client on its own QUIC stack can get all five where
the stack exposes a probe and the app binds to the new network (Android) or opts in to handover (Apple, HTTP/3 and QUIC
only, no WebTransport) — §4.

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
client's ACK bytes (*derived* from the quoted limit); quinn's figure is §3's.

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

TABLE

## 4. Which benefits each platform delivers today

PLATFORMS

## Fixtures and limits

LIMITS

## For the owner, in plain words

OWNER
