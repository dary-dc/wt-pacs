# What should a native client's reconnect and its migration each cost on a phone, and how is that measured?

*2026-12-21. **Theory from sources and pinned code; nothing was built or run.** It extends
`claude/network-change-theory:docs/transport/evidence/network-change.md` (cited below as *network-change*; its terms `S`,
`D`, `R`, `X`, `F`, `f`, `a`, `P`, `L` are used unchanged), [`../quic-compared.md`](../quic-compared.md) §4.5 and §8.5, and
[`../quic.md`](../quic.md) §2 *Mobility*, and repeats none of them. It fixes the protocol that the switch client (the
command-line tool built beside it, `lab/switch-client/` on PR 585 at `3687932f5`, not in `claude/release-v0`) is run by. Labels: **source** (an official page, a standard or
pinned code, quoted verbatim, fetched 2026-12-21 unless dated), **derived** (arithmetic on measured or sourced terms),
**measured** (a row timed it, named), **theory** (follows from sources, not checked).*

**The answer in short (theory, scope below).** On a phone that keeps mobile data up, a native client can skip most of
the phone's switch `S`, because Android lets a socket send on a network that is up but not yet the default; that, and not
migration, is where a native client can beat the browser by seconds (§4). Against a native reconnect, for any frame
larger than one datagram a quinn migration **ties at best and costs up to one round trip**; its one gain is the resent
part of a half-received frame, which a move does not send again (§4, derived from quinn-proto 0.11.19). The reason: until
the client proves its new address, the server may send it one datagram only (RFC 9000 §8, quinn's anti-amplification
limit), so the frame waits for the path's validation, which takes as long as a new handshake. That is not the round trip
[`../quic-compared.md`](../quic-compared.md) §8.5 derives. Four facts from the pinned code shape the protocol (§2, §5):
the product's server refuses 0-RTT today, so the 0-RTT reconnect cannot run without a server change; quinn hides every
send error, so "migrate on a write error" needs a wrapped socket; quinn's client socket is unconnected with no source
address set, so a connection that does nothing may move by itself when the route moves; and the server's default
dual-stack socket sees an IPv4 client as an IPv6 address, so every move resets its round-trip estimate and window. Each
is checked first, by an intervention (§5.1).

## 1. How a native client learns of a change

### Android (source: `developer.android.com/reference`, fetched 2026-12-21)

| signal | what the page says | what it gives a client |
| --- | --- | --- |
| `NetworkCallback.onAvailable` | "Called when the framework connects and has declared a new network ready for use. … For callbacks registered with requestNetwork and registerDefaultNetworkCallback, this means the network passed as an argument is the new best network for this request" | the end of `S` for the default network; for a cellular request, the moment mobile can carry packets |
| `NetworkCallback.onLost` | "Called when a network disconnects or otherwise no longer satisfies this request or callback. If the callback was registered with requestNetwork() or registerDefaultNetworkCallback(), it will only be invoked against the last network returned by onAvailable() when that network is lost and no other network satisfies the criteria of the request." | on a Wi-Fi → mobile switch a default-network callback gets `onAvailable(mobile)`, not `onLost(Wi-Fi)`; a callback on Wi-Fi itself gets `onLost` (*theory*, from the two sentences) |
| `NetworkCallback.onLosing` | "Called when the network is about to be lost, typically because there are no outstanding requests left for it. This may be paired with a NetworkCallback.onAvailable call with the new replacement network for graceful handover. This method is not guaranteed to be called before NetworkCallback.onLost is called, for example in case a network is suddenly disconnected." Its `maxMsToLive`: "The time in milliseconds the system intends to keep the network connected for graceful handover; note that the network may still suffer a hard loss at any time." | the alive-old-path case (mobile → Wi-Fi): a deadline `L` known in advance |
| `NetworkCallback.onCapabilitiesChanged` | "Called when the network corresponding to this request changes capabilities but still satisfies the requested criteria. Starting with Build.VERSION_CODES.O this method is guaranteed to be called immediately after onAvailable(Network)." | validation and metering changes; not a switch by itself |
| `ConnectivityManager.requestNetwork` | "As long as this request is outstanding, the platform will try to maintain the best network matching this request … For example, an application could use this method to obtain a connected cellular network even if the device currently has a data connection over Ethernet. This may cause the cellular radio to consume additional power." Needs "the Manifest.permission.CHANGE_NETWORK_STATE permission or the ability to modify system settings" | an app can keep mobile up itself, without the user's setting |
| `Network.bindSocket(DatagramSocket)` | "All data traffic on the socket will be sent on this Network, irrespective of any process-wide network binding set by ConnectivityManager.bindProcessToNetwork." | a socket on mobile while Wi-Fi is the default |
| NDK `android_setsocknetwork(net_handle_t, int fd)` (`ndk/reference/group/networking`) | "Set the network to be used by the given socket file descriptor. … This is the equivalent of: android.net.Network::bindSocket() Available since API level 23." | the same from native code; a `net_handle_t` is `netId << 32 \| 0xcafed00d` (`frameworks/base/native/android/net.c`, `main`, sha256 `82fef095bdd5`, *source*) |
| "Mobile data always active" (developer options) | "Always keep mobile data active, even when Wi‑Fi is active (for fast network switching)." (`SettingsLib/res/values/strings.xml`, `main`, sha256 `6cec8dcf70d8`); the setting `Settings.Global.MOBILE_DATA_ALWAYS_ON`: "Whether the mobile data connection should remain active even when higher priority networks like WiFi are active, to help make network switching faster." (`core/java/android/provider/Settings.java`, `main`, sha256 `6472cf84e910`) | with it on, mobile is up when Wi-Fi drops, so `S` for a client bound to mobile is the OS's notice, not mobile's attach (*theory*); its default on the phone is not sourced: the run records it |

The pages read: `ConnectivityManager.NetworkCallback` (sha256 of the fetched HTML `0d909ccfe68a`), `Network`
(`d109ab487391`), `ConnectivityManager` (`74f81ebfb01f`), `ndk/reference/group/networking` (`dbd1dcbf6bcb`). The
AOSP files are `refs/heads/main` on 2026-12-21, not a release tag: the phone's own build may differ.

### Apple (source: `developer.apple.com/documentation/network`, JSON of each page, fetched 2026-12-21)

| API | what the page says |
| --- | --- |
| `NWPathMonitor` | "An observer that you use to monitor and react to network changes." `pathUpdateHandler`: "A handler that receives network path updates." (sha256 `8662a792149e`, `ba431120fe41`) |
| `NWConnection.betterPathUpdateHandler` | "Better path events are an indication that a more preferable network path is available. If you can migrate your work to a new connection, try establishing a new connection. Once that new connection is ready, cancel the original connection." (`252d14003d35`) |
| `NWConnection.viabilityUpdateHandler` | "A handler that receives updates when data can be sent and received." (`8efef9078cc2`) |
| `NWParameters.MultipathServiceType` | "Modes in which a connection can support multipath protocols." `.handover`: "Enable multipath, but only use other interfaces when the primary interface is lost." `.interactive`: "Enable multipath to use other interfaces when the primary interface encounters loss or delay." (`e6a4ec7deda7`, `1bdff11fbb41`, `e4075058ed9a`) |
| `NWProtocolQUIC.Options` | sixteen members: `alpn`, `idleTimeout`, the six initial flow-control limits, `maxDatagramFrameSize`, `maxUDPPayloadSize`, `securityProtocolOptions`, `direction`, `isDatagram` and the initialisers (`683395013fe3`); **none names migration, a path or a network** |

So on Apple's platforms, what a QUIC connection does on a change is not stated by any page read: whether the multipath
service types apply to QUIC, and whether Network.framework's QUIC migrates by itself, stay **unknown**
([`../quic.md`](../quic.md) §2 found the same). Apple's own advice, read literally, is make-before-break by a new
connection (`betterPathUpdateHandler`), which is arm D below with the old connection kept until the new one is ready.
No Apple device is in the lab; nothing below is predicted for iOS.

## 2. How quinn moves a client, at the lab's pin

The lab's `Cargo.lock` pins `quinn` 0.11.11, `quinn-proto` 0.11.19, `quinn-udp` 0.5.16 (sha256 `af66907df186…`, as
locked); `quinn` and `quinn-proto` come through `patched/` shims that apply `patches/quinn-0.11.11-mtu-gso.patch`,
`quinn-proto-0.11.19-probe-every-space.patch` and `-reply-repeated-initial.patch` to the crates.io tarballs, whose
sha256 `scripts/patch_crate.sh` pins (`0c1a41e437b6…`, `0e750cca55fe…`, the tarballs read here match); none of the three touches the lines below (*source*, the patches' hunks read). The
workspace's server pins the same `quinn-proto`. Line numbers are the unpatched tarballs'; the two `quinn-proto` patches
add lines at `connection/mod.rs:222`, `:344`, `:1685`, `:2704`, `:2720` and `:2745` and to `config/transport.rs`, so in the
built file the lines past each are shifted (*corrected 2026-12-22*: it named `:222` and `:1685` only).

**What the client does** (*source*):

* `Endpoint::rebind(socket)` (`quinn/src/endpoint.rs:243`) swaps the socket: "Allows the endpoint's address to be
  updated live, affecting all active connections. Incoming connections and connections to servers unreachable from the
  new address will be lost." It sends each connection `ConnectionEvent::Rebind` (`:263`); the driver takes the new
  socket and calls `local_address_changed()` (`quinn/src/connection.rs:1082–1086`). The endpoint keeps the old socket
  as `prev_socket` (`:256`, still polled at `:500–517`), so for a while it still receives on the old path.
* `local_address_changed()` is two lines: `self.update_rem_cid(); self.ping();` (`quinn-proto/src/connection/mod.rs:3106`).
  The client moves to an unused connection ID of the server's, if it holds one, and queues one ack-eliciting PING. The
  PING is a non-probing frame, so the move is at once (RFC 9000 §9.2, below); **nothing is probed first**.
* The client's own path state is unchanged: its RTT estimate and congestion window toward the server stay (the
  server's address did not change, and only `migrate()` builds a new path, which a client never calls:
  `remote_may_migrate` is `false` for a client, `:3825–3829`).
* The client socket is unconnected and the client sets no source address: `local_ip: None` at `connect`
  (`quinn-proto/src/endpoint.rs:384`), passed as `src_ip` on every transmit (`connection/mod.rs:1015`). So the kernel
  picks the source address per datagram from the route in force (*theory*, Linux routing; on Android the route also
  depends on netd's rules, §3).
* **Send errors are hidden.** quinn's runtimes call `UdpSocketState::send` (`quinn/src/runtime/tokio.rs:67`), which
  returns `Ok(())` for every error but `WouldBlock` (`EMSGSIZE` too, unlogged, `:209–212`): "UDP transmission errors are
  considered non-fatal … Thus, logging is most likely the only thing you can do with these errors."
  (`quinn-udp/src/unix.rs:200–219`). An
  application that wants to act on a write error must wrap the socket it hands to `Endpoint::rebind_abstract`
  (`endpoint.rs:253`, an `Arc<dyn AsyncUdpSocket>`) and see the errors there.

**What the server does** when the client's first non-probing packet arrives from a new address (*source*):

* The server allows it: the product sets `quic.migration(true)` (`server/src/transport/server.rs:293`), quinn's default
  too ("Enabled by default", `quinn-proto/src/config/mod.rs:288–294`).
* `migrate()` (`connection/mod.rs:3063`) builds a new path. If the new address is IPv4 with the same IP, it keeps the
  RTT and the congestion controller (`PathData::from_previous`, `:3069`); **otherwise, IPv6 port-only changes
  included, it starts from the initial RTT (333 ms) and the initial window**, as RFC 9000 §9.4 asks for an address
  change and allows for a port-only one. The reset happens at the move, not on validation.
* **On the product's server as run by default, every move resets.** It binds `[::]` dual-stack unless `--bind` is given
  (`server/src/transport/server.rs:279–283`), so an IPv4 client's address arrives as an IPv4-mapped IPv6 address:
  quinn-udp decodes an `AF_INET6` source as `SocketAddr::V6` (`quinn-udp/src/unix.rs:781–785`), and no `to_canonical`
  appears in the three crates. `remote.is_ipv4()` is then false, so **a port-only NAT rebinding resets the RTT and the
  window too** (*source* for each line; the consequence *theory*, checked by I2).
* **Before validation the server sends one datagram.** The new path starts with nothing sent or received
  (`paths.rs:84–85`, `:127–128`); the server may send only while "`self.total_recvd * 3 < self.total_sent +
  bytes_to_send`" is false (`anti_amplification_blocked`, `paths.rs:160`), with one full-MTU datagram allowed on any
  budget left (`connection/mod.rs:590–599`, quoted below). The client's packets before its PATH_RESPONSE are its PING
  and whatever else it sends from the new address, tens to hundreds of bytes, so the server's first answer on the new
  path is **one datagram**, about 1.2 kB, until the PATH_RESPONSE validates it (`:2832–2841`) (*derived* from the lines).
* It queues a PATH_CHALLENGE on the new path (padded, `requires_padding`, `:3236–3249`), challenges the previous path
  too (`send_path_challenge`, `:1020`), and arms a validation timer of `3 × max(PTO_new, PTO_old)` (`:3099–3102`); on
  expiry it returns to the previous path ("path validation failed", `:1223–1229`).
* Until validated it sends at most three times what it received from the new address (`anti_amplification_blocked`,
  `paths.rs:159–161`), but "If there is any anti-amplification budget left, we always allow a full MTU to be sent"
  (`connection/mod.rs:590–599`).
* While the challenge is open, acknowledgements do not grow the window: "Only pass ACKs to the congestion controller if
  we are not validating the current path" (`:1614–1617`). The PATH_RESPONSE ends it (`:2832–2841`).
* Its probe-timeout backoff is not reset by the move: `pto_count` is cleared only by a new acknowledgement
  (`:1559`), so a server that backed off during the outage waits on its backed-off timer unless an ACK on the new path
  exposes the loss first (*source* for the line; the consequence *theory*).

**What quinn does not do** (*source*, [`../quic-compared.md`](../quic-compared.md) §4.5, §4.7, re-read here): no probe
before the move (no `probe_path` or `PATH_CHALLENGE` from the client side before its first non-probing packet), one
path at a time (no multipath; the fork `noq` carries it, [`../quic.md`](../quic.md) §2), no OS watching (the application
calls `rebind`), and no client-side reset of its own congestion state.

The RFC lines this rests on (RFC 9000, rfc-editor.org text, sha256 `f88aae47f8b1`, *source*): "An endpoint can
migrate a connection to a new local address by sending packets containing non-probing frames from that address."
(§9.2); "Receiving a packet from a new peer address containing a non-probing frame indicates that the peer has migrated
to that address. If the recipient permits the migration, it MUST send subsequent packets to the new peer address and
MUST initiate path validation" (§9.3); "an endpoint MUST limit the amount of data it sends to the unvalidated address
to three times the amount of data received from that address." (§8); "On confirming a peer's ownership of its new
address, an endpoint MUST immediately reset the congestion controller and round-trip time estimator for the new path to
initial values … unless the only change in the peer's address is its port number." (§9.4).

**0-RTT on the product's server today** (*source*): the server's TLS configuration is wtransport 0.7.2's
`build_default_tls_config` (`tls.rs:635–657`, crates.io sha256 `b4273ce3157a`), which sets no early-data size, so
rustls 0.23.46's default holds, `max_early_data_size: 0` (`server/builder.rs:121`; tickets are sent,
`send_tls13_tickets: 2`, `:123`). quinn: "If `max_early_data_size` is not set to `u32::MAX`, the server will not be able
to accept incoming 0-RTT data." (`quinn-proto/src/crypto/rustls.rs:435`). And the workspace's `quinn-proto` is built
without `bloom` (no `fastbloom` in `Cargo.lock`), so the server sends no `NEW_TOKEN`: "If the `bloom` feature is enabled
(which it is by default), defaults to 2. Otherwise, defaults to 0." (`config/mod.rs:516–517`). **A 0-RTT reconnect
cannot run against today's server**: the client's `into_0rtt` falls back to a full handshake (*theory*: the ticket
carries no early-data allowance). Arm D0 below therefore needs a lab-only server option, which the switch client's
brief rules out; it is predicted, not runnable, until the owner allows one.

## 3. What a command-line program over `adb shell` can and cannot reproduce of an app

| | a CLI under `adb shell` (uid `shell`) | an app | label |
| --- | --- | --- | --- |
| hear a change | rtnetlink: address and route events (`RTM_NEWADDR`/`RTM_DELADDR`, `RTM_NEWROUTE`/`RTM_DELROUTE`) and policy-rule events (`RTM_NEWRULE`/`RTM_DELRULE`) | `NetworkCallback` (§1) | Android's restriction is on apps: "Apps cannot use the bind() function on NETLINK_ROUTE sockets." (`training/articles/user-data-ids`, Android 11 and higher, *source*); whether the `shell` domain may is **not sourced**: intervention I5 |
| which event is the switch | Android routes each network in its own table and picks the default by a policy rule (`RULE_PRIORITY_DEFAULT_NETWORK = 31000`, beside `EXPLICIT_NETWORK = 16000`, `system/netd/server/RouteController.h`, `main`, sha256 `98cad8dbb9c0`, *source*): so a default-network change should appear as a rule change, not as a change of a main-table default route | `onAvailable` on a default-network callback | the rule-change reading is *theory*; I5 checks it |
| when the event fires against the OS's decision | the rule change is the OS's decision already made: at least as late as the app's callback (*theory*) | the callback, plus `onLosing` with `maxMsToLive` ahead of the loss | *theory* |
| send on mobile while Wi-Fi is the default | `android_setsocknetwork(handle, fd)` with `handle = netId << 32 \| 0xcafed00d`, the `netId` read from `dumpsys connectivity` (*theory*); netd checks the uid's permission bits against the network's: "Check whether the UID's permission bits are sufficient to use the network. Because the permission of the system default network is PERMISSION_NONE(0x0), apps can always pass the check here when using the system default network." (`NetworkController.cpp:956–958`, `checkUserNetworkAccessLocked`, `main`, sha256 `bc906a5f18d8`, *source*). Mobile kept up beside Wi-Fi is not the default: `ConnectivityService.getNetworkPermission` returns `INetd.PERMISSION_NETWORK` for a network without `NET_CAPABILITY_FOREGROUND` (`:10351–10359`, `packages/modules/Connectivity`, `main`, sha256 `2cca74235bee`, *source*), which such a background network is (*theory*: its request bookkeeping not read). The Shell package declares `android.permission.CHANGE_NETWORK_STATE` (`frameworks/base/packages/Shell/AndroidManifest.xml:113`, `main`, sha256 `9779778e85fb`), and `PermissionMonitor` gives `PERMISSION_NETWORK` to a package holding it (`:339–340`, `hasNetworkPermission` at `:565–566`, sha256 `8167493e3122`) (*source*) | `Network.bindSocket`, with `CHANGE_NETWORK_STATE` (a normal permission) for the same chain | that the `shell` uid passes for mobile is *theory*: I6 |
| keep mobile up | only the user's setting `mobile_data_always_on` (`adb shell settings put global mobile_data_always_on 1`) | `requestNetwork` for cellular, its own | *source* §1; the `settings` command is *theory* (the key is `@hide`) |
| bind to an interface by name | `SO_BINDTODEVICE` needs `CAP_NET_RAW`, which `shell` lacks (*theory*) | not offered | |
| background, Doze, app standby | not subject: a shell process is not an app (*theory*) | subject: the network can be cut outside maintenance windows ([`../quic.md`](../quic.md) §2 *Mobility*, Cronet's row) | *theory* |
| what the app would do better | — | hear `onLosing` before the loss (make-before-break with a deadline); hold its own cellular request; be told without polling | *theory* |

So the CLI reproduces an app's sockets (the same quinn, the same binding) and approximates its signal by rtnetlink; it
cannot reproduce `onLosing`'s warning, Doze, or the app's permission to request mobile itself. Where the protocol's
verdict depends on the signal's timing, it says so (§5.3).

## 4. The predicted wait, per arm and switch

**Arms** (the switch client's modes; §5 fixes how each runs). **The socket before the switch is fixed per arm**, so that
the arms differ by what they do on the change and by nothing else: C0's socket is unbound (it follows the default
network); D1's, E-os's and E-err's are bound to the network in use before the switch, on the phone by
`android_setsocknetwork` to its `netId`, in the emulator by binding the address that network gave. Bound, they cannot
be moved passively by the route; each moves only by its own action.

**What a bound socket's send returns once its network is gone** (*theory* from the sources below; I8 checks it): an
error, `ENETUNREACH`, at the first send after the network's teardown. On the phone, the socket's mark names a `netId`
whose rules netd removes with the network; the default-network rule matches only unmarked packets ("`fwmark.netId =
NETID_UNSET`", `RouteController.cpp:1143`, sha256 `b0f702dd6976`), so the packet reaches netd's last rule,
`RULE_PRIORITY_UNREACHABLE = 32000` (`RouteController.h:85`), an `FR_ACT_UNREACHABLE` rule (`RouteController.cpp:825`),
which the kernel answers with "`return -ENETUNREACH;`" (`net/ipv4/fib_rules.c:121–122`, Linux v6.12, sha256
`86e0992de433`). In the emulator, a send from a source address no longer on the host fails the same way: "`rth =
ERR_PTR(-ENETUNREACH);`" then, when "`!__ip_dev_find(net, fl4->saddr, false)`", "`goto out`" (`net/ipv4/route.c:2649`,
`:2686–2689`, v6.12, sha256 `51936639a42e`). Not ruled out by anything read: netd closing the socket at the teardown,
which would show as an error on receive instead.

* **C0, do nothing**: the connection is left alone; the socket stays unconnected and unbound. *Added to the brief's arms*
  as the control §2 makes necessary: if the route moves under it, the kernel sends from the new address and the server
  migrates it passively.
* **D1, native reconnect, full handshake**: on the signal, a new endpoint on a socket bound to the new network, a new
  connection, the owed asks re-asked; the old connection closed.
* **D0, native reconnect with 0-RTT**: D1 with resumption; **not runnable on today's server** (§2).
* **E-os, native migrate on the OS's signal**: on the signal, `rebind` to a socket bound to the new network.
* **E-err, native migrate on a write error or silence**: `rebind` when the wrapped socket reports a send error, or when
  nothing has arrived for a set silence while an ask is owed.

**Terms** beyond network-change §4: `S_b`, the part of `S` a client bound to the new network still waits (0 when mobile
is already up, *theory*; the phone's attach time when it is not); `D_rt`, the CLI's rtnetlink notice, which stands
where an app has `D_os` (§3: the rule change is the OS's decision already made); `D_err`, from the old route's end to
the first failed send on the bound socket (the next ask, an ACK, or a probe timeout); `D_sil`, the set silence;
`ΔX = X(F) − X(f)`, the resend of a half-received frame. Formulas below are written for an app (`D_os`); for the switch
client read `D_rt` in its place.

**The move's own cost, from the client's action at t = 0** (*derived* from §2, the one-way trip `R/2`):

* D1: the client's Initial; the server's handshake flight back at `R`; the Finished and the ask leave then, reach the
  server at `1.5R`; the frame's first byte at `2R`. **`2R + X(F)`** ([`../quic-compared.md`](../quic-compared.md) §8.1, H = 1).
* D0 with a token: **`R + X(F)`**; without one (today's quinn without `bloom`), the server's first flight is capped at
  three times the client's first datagrams, so `R + X(F)` only for a frame inside that cap and up to `2R + X(F)` above it.
* E (either trigger), the ask or the frame lost on the old path: the PING reaches the server at `0.5R`, which migrates
  and, under its amplification limit, sends **one datagram** (the challenge, and data only if it already declared data
  lost, §2); the client answers at `R` with the PATH_RESPONSE; the server validates at `1.5R` and sends the rest from the
  reset window. Lost data is sent again only once an acknowledgement exposes it: the server's, from the ACK of its
  challenge (at `1.5R`); the client's lost ask, from the server's ACK of the PING, which rides the server's first
  datagram only when quinn bundles it there (an immediate ACK, or `next_bundled_ack_time` passed,
  `connection/mod.rs:3194`, `:3414–3423`: not fixed by reading), else one round later. **For a frame over one datagram,
  `[2R, 3R] + X(f)`**: its last byte leaves after validation at the earliest, `2R` for the server's lost data or a
  bundled ACK, `3R` for a lost ask whose ACK was not bundled. `R + X(f)` only for a frame that fits the one datagram
  (about 1.2 kB), which no fixture's frame does. For an ask lost on the old path, `f = F`.
* C0: as E, once a datagram leaves from the new address; that is the next ask, ACK or probe after the route moved:
  **E's cost plus `min(the next ask, the next probe)`**, the probe on its backed-off timer (§2).

So **E − D1 lies between `−ΔX` and `+R − ΔX`** (*derived*): for a frame over one datagram a quinn migration ties a
reconnect at best and costs up to one round trip, and gains only where a half-received frame is not sent again (`ΔX` > 0).
At the reading pace, an ask lost on the old path (`ΔX = 0`), it ties or loses. [`../quic-compared.md`](../quic-compared.md)
§8.5's "Migration saves one RTT over a plain re-dial" is not reached at this pin for a multi-datagram frame: the saving it
counts is spent waiting for validation under the amplification limit. This file does not correct §8.5 before a row
measures it.

**Per kept switch** (network-change §3's *measure* and *derive* rows; the waiting reader as there: an ask `a` after
the switch, at the reading pace). C0 follows the default network, so it waits all of `S`; D and E bind to a network they
chose, so they wait `S_b`.

| switch | C0 | D1 | E-os | E-err |
| --- | --- | --- | --- | --- |
| Wi-Fi lost (to mobile) | `S + next send − a + [2R, 3R] + X(F)` | `S_b + D_os − a + 2R + X(F)` | `S_b + D_os − a + [2R, 3R] + X(f)` | `max(S_b, D_err or D_sil) − a + [2R, 3R] + X(f)` |
| mobile to Wi-Fi (old path alive for `L`) | nothing until the default moves; then as Wi-Fi lost with `S` → 0, the in-flight answers restarted from a reset window | make-before-break: in-flight answers finish on the old connection; new asks `2R_w + X(F)` on Wi-Fi once dialled, before `L` ends: **no wait beyond the new path's `R_w + X(F)`** | in-flight answers move to Wi-Fi at a reset window: `[2R_w, 3R_w] + X(f)` for them | the old path does not fail before `L`: E-err does nothing until then, then as Wi-Fi lost with `S` → 0 |
| Wi-Fi fading | the OS's move, then as Wi-Fi lost; losses before | as Wi-Fi lost, `D_os` the OS's decision | as D1 | `D_sil` decides: the only arm that can act before the OS |
| a carrier NAT rebinding | passive migration, **all arms alike**: `[2R, 3R] + X(f)`, the window kept only for IPv4 with the same IP on a server bound to an IPv4 address; reset on the default dual-stack bind (§2) | the same (no OS signal: D1 does nothing) | the same | the same |
| the device's address renewed by the carrier | as C0 for Wi-Fi lost with `S` → 0 | `D_rt` (an address event; no Android callback sourced) `+ 2R + X(F)` | `D_rt + [2R, 3R] + X(f)` | `D_err + [2R, 3R] + X(f)` |
| IPv4 ↔ IPv6 | dies unless the OS translates (464XLAT, *theory*) | dials the server's other family, if it has one | **impossible**: the server's address cannot change (RFC 9000 §9) | impossible |
| VPN on | as mobile to Wi-Fi, + the tunnel's UDP (network-change §2) | as mobile to Wi-Fi | as mobile to Wi-Fi | as mobile to Wi-Fi |
| VPN off | as Wi-Fi lost, `S` the tunnel's teardown | as Wi-Fi lost | as Wi-Fi lost | as Wi-Fi lost |

**Bands, Wi-Fi lost at the reading pace** (*derived* from network-change §5's measured terms on one phone, one carrier,
one evening: `R` 49–111 ms on mobile; `R + X(F)` 0.19–0.40 s, the first waiting frame's own time; `S + D_wt` 1.5–2.8 s
for Chromium; `f = F`, an ask lost on the old path). Each band is the formula's value at `a = 0`, so an upper bound on
the reader's wait; an ask made later than the switch waits `a` less:

| arm | wait | the open term |
| --- | --- | --- |
| D1 | `S_b + D_os` + 0.24–0.51 s | `S_b + D_os`: at most `S + D_os`; with mobile always active, `D_os` alone (*theory*); **no row has either** |
| E-os | D1 to D1 plus 0.05–0.11 s (at most one `R` more) | the same |
| E-err | `max(S_b, D_err)` + 0.24–0.62 s | `D_err`: at the reading pace the next ask fails at once if the old route is gone (*theory*), so `D_err ≤ P` = 0.94 s |
| C0 | `S` + the next send + 0.24–0.62 s | `S`: no row splits it from Chromium's `D` |
| D0 (not runnable) | D1 less one `R`, 0.05–0.11 s, a token needed for the whole saving | — |

**Bands, mobile to Wi-Fi** (*derived*: `R_w + X(F)` on Wi-Fi 131–303 ms, the measured return's first waiting frame):
D1 with make-before-break 0.13–0.30 s for a new ask, nothing extra for one in flight; E-os the same for a new ask, and
for one in flight `[2R_w, 3R_w] + X(f)` from the reset window, so **D1 ≤ E-os on this switch** (*theory*).

No other switch has a band: their `S`, `D` or `L` have no row (network-change §4, same reasons).

## 5. The pre-registered protocol

Pre-registered 2026-12-21 by the session that wrote this file and builds nothing; the switch client is built by another
row and its review, and the run by a session that wrote neither (the queue's rule for measurements). Every cell is
reported against its prediction, misses included.

### 5.1 The interventions first

Each checks a difference theory makes firm for the setup; each must pass, or its consequence applied, before any timed
round counts.

| | intervention | predicted | if not |
| --- | --- | --- | --- |
| I1 | C0 on the emulated switch: a connection left alone across a default-route move, the next ask sent | survives; the server's path row shows the new address and its window at the initial value | if it dies, C0 is a dead arm and §4's C0 column is struck |
| I2 | E-os, IPv4, new IP, against the server with its default dual-stack bind, then with `--bind` an IPv4 address; and a port-only change (the client rebinds the same address, a new port) on each: the server's path rows around the move | new IP: one new remote address, the window back to the initial value, the first RTT sample from 333 ms, on both binds; port-only: on the dual-stack bind the remote printed as `::ffff:…` and the window reset, on the IPv4 bind the window kept (§2) | if the window is kept on a new IP, §4's `X(f)` terms use the old window: recompute before the run; if kept on the dual-stack port-only change, §2's dual-stack reading is wrong and the NAT-rebinding row's reset note is struck |
| I3 | D0 against the server as built | `into_0rtt` fails; the fallback is a 1-RTT resumption by ticket (rustls's std server keeps a 256-entry session cache, `server/builder.rs:113`, and sends two tickets, `:123`): no certificate in the server's flight, the same `2R` as D1 | if 0-RTT succeeds, §2's reading is wrong: D0 runs as an arm |
| I4 | E-err in the emulator, its socket bound to `wifi`'s address, that address deleted, an ask owed | the wrapped socket records `ENETUNREACH` at the first send after the deletion (§4); quinn's own API reports nothing | if no error is seen, E-err runs on silence only |
| I5 | on the phone, the CLI's rtnetlink listener under `adb shell` across Wi-Fi off and on | the bind succeeds; Wi-Fi off shows the Wi-Fi address removed and a rule change at priority 31000 | if the bind is refused, the CLI's signal is `ip monitor`'s output read by the CLI, or E-os and D1 run on a polled `dumpsys connectivity`, its poll period added to `D` |
| I6 | on the phone, with `mobile_data_always_on` 1 and Wi-Fi the default: a socket bound to mobile's `netId` sends to the server | the server sees the carrier's address | if refused, `S_b = S` for every arm: the protocol still runs, and §4's "skip `S`" claim is untested on this phone |
| I7 | C0 on the phone across Wi-Fi off | survives as in I1 (*theory*: an unconnected, unmarked socket follows netd's default rule) | if it dies, C0 is a dead arm on the phone, which is itself a result |
| I8 | on the phone, a socket bound by `android_setsocknetwork` to Wi-Fi's `netId`, sending to the server every 100 ms across `svc wifi disable`; the same bound to mobile's across `svc wifi enable` | Wi-Fi off: the server sees no datagram of it from the carrier's address, and the first send after the teardown returns `ENETUNREACH` (§4), its time after the command logged; Wi-Fi on: the mobile-bound socket keeps sending from the carrier's address | if its datagrams arrive from the carrier's address, a bound arm is moved passively: the binding is not what §4 assumes and no timed round runs until it is; if the socket is closed instead (an error on receive), E-err acts on that error and the rows say so |

Each bound arm's rows are also checked in every timed round: no datagram from the new address before the arm's own
action.

### 5.2 The emulated run (the cloud host, network namespaces)

* **Topology**: a client namespace with two veth links, `wifi` and `cell`, to a router namespace, and the server (the
  product, `--raw-quic`, its defaults, the dual-stack bind included, as on the phone) in a third. `cell` is always up (mobile always active). netem on the router's
  side of each link: `wifi` 20 ms each way, `cell` 40 ms each way (`R` 40 and 80 ms, inside the phone's measured
  33–48 and 49–111 ms); loss 0 and 1 % on `cell`; rate 50 Mbit/s on both.
* **The switch, scripted**: Wi-Fi lost = remove `wifi`'s address and routes, then after `S_emul` add the default via
  `cell` (`S_emul` 0 and 500 ms); Wi-Fi appears = add `wifi` and move the default to it, keep `cell` for `L` = 5 s (the phone's, measured
  2026-12-22 at `mobile_data_always_on` 0: 1.70–2.08 s, [`network-change.md`](../../transport/evidence/network-change.md) §8),
  then remove `cell`'s default.
* **Load**: asks one at a time every 937 ms (the phone's pace); and a fill, for the "a download running" state. Frames:
  `dbts_a1`'s, fixed order; the client logs each frame's bytes.
* **Arms, rounds, order**: C0, D1, E-os, E-err (D0 only if I3 fails), bound as §4 fixes (C0 unbound, the others to
  the old link's address); 20 rounds per cell; in each round every arm runs
  once, a fresh connection per arm warmed by 8 frames, the arms in a fresh permutation from a seeded generator (seed in
  the rows).
* **Claims**: I1–I4 and "each arm moves or reconnects and its rows show it". The emulated waits are printed against §4's
  formulas with the emulated `S_emul`, `R` and `D` as a consistency check only; **no timed claim** past the emulator
  (the switch client's brief). The host saturates where netem or the server's process holds a core: the run records
  `/proc/stat` per second and claims nothing from a second above 80 % on any core.

### 5.3 The phone run

* **Fixtures**: the S23 of 2026-12-10 over USB `adb`, the switch client's aarch64 build in `/data/local/tmp`, the
  server as built with `--raw-quic` (its dual-stack bind) on the one internet host, `dbts_a1`'s frames.
* **The build** (*stated* from the code, 2026-12-24): D1 is the first version's reconnect (`first-version.md` §1),
  the switch client's `reconnect` mode on the OS's signal, its flags those of the emulated trial's make-before-break
  (`lab/switch-client/phone_test.py` holds them equal), plus the phone's binding (`--network`, `--standby`, Android's
  `set_network`), which the emulation never ran: on Wi-Fi appearing, while the old address stays, the old
  connection finishes what it owes (since `f5433b1d7`) and the reader keeps asking on it while the new one dials
  (since `8dc203456`). The build of `8cf66ed85` (CI run 51086969229) predates the second and pauses the reader for the
  dial, so it is not the first version; `09deceb9c`'s (CI run 51666172183) is, but has no keep-alive. The run uses
  `a8dd1c378`'s, CI run 51673069305, SHA-256 `7a3616ad74da107d6079c2ddd3e538c69e41a665222fdfd48886b8dada027ea9`
  (ELF aarch64, `/system/bin/linker64`, NDK 27.3.13750724, Rust 1.97.0), whose D1 and E-os are `09deceb9c`'s. The
  rule below is unchanged.
* **The keep-alive arm** (added 2026-12-24 for the native decision's "against migration with a keep-alive"): `E-os-ka`
  is E-os with `--keep-alive-ms 1500` (quinn's `keep_alive_interval`, `quic-part-levers.md` §1.6), bound as E-os,
  reported beside E-os, no rule of its own; the end row's `pings=` counts the PINGs sent. *The interval, theory:* quinn
  sends the PING once nothing has been received for the interval, and it is effective only under both peers' idle
  timeout (30 s each: quinn's default, which the server keeps without `--max-idle-timeout-ms`). 1 500 ms is above the 937 ms pace plus a round trip, so a healthy pace
  round's gaps send none and the arm differs from E-os only where the path goes quiet. *Corrected 2026-12-24, after
  the arm's review:* it bounds nothing on the new path. quinn-proto 0.11.19 arms the timer only on a packet received
  (`on_packet_authenticated` → "`self.reset_keep_alive(now);`", `connection/mod.rs:1946`, the only caller, `:2003`) and
  its firing sends one PING (`Timer::KeepAlive`, `:1205`) without re-arming it: one PING 1.5 s after the last packet
  received, from whatever socket is bound then. For E-os that is the old one if the OS's signal comes later, and the
  rebind's own PING has already left on the new one if it comes sooner. *Was:* "it bounds the quiet after a change, a
  fill's above all, where nothing is asked, to about 1.5 s before a packet leaves on the new path."
  *Prediction, stated from source and theory:* E-os-ka ties E-os. quinn's rebind already sends a PING on the new
  socket (`quinn` 0.11.11 `connection.rs` `ConnectionEvent::Rebind` → quinn-proto 0.11.19 `local_address_changed`:
  "`self.update_rem_cid(); self.ping();`"), and E-os rebinds at the OS's signal, so the keep-alive adds a packet on
  the new path only where the move's PING and its probes are lost. Refuted if E-os-ka's fill wait at Wi-Fi lost is
  below E-os's by more than 0.15 s in at least 9 of 12 rounds. *Corrected 2026-12-24:* the run does not
  run it. Its own case, C0 with the keep-alive on a fill at Wi-Fi lost, was emulated
  ([`client-keep-alive.md`](client-keep-alive.md)): C0 died in only 4 of 20, so by that page's pre-registered table no
  keep-alive arm is chosen and the command is `--arms D1,E-os` (*was* `--arms D1,E-os,E-os-ka`). Rerun on the netem emulation
  where C0 had died ([`client-keep-alive-netem.md`](client-keep-alive-netem.md), 2026-12-25): C0 moved by itself in 20
  of 20 there on today's build, as in 16 of 20 in the first cell (*was* "20 of 20 there too"), so again no arm is chosen and the command stands. *Corrected
  2026-12-25* ([`c0-fill-moves.md`](c0-fill-moves.md)): C0's fill lives by the server's BBR patch `ad291e2c1` and dies
  without it, so on a server that carries it the fill rounds run C0 as well: `--fill-arms D1,E-os,C0`; N's sitting 3
  serves B5 (`0e3174c89`), which lacks it, so N keeps no C0 fill round until its server carries it (*corrected 2026-12-25*;
  *was* the fill rounds run C0, and before that no C0 fill round).
* **Bindings** (§4): C0 unbound; D1, E-os and E-err bound by `android_setsocknetwork` to the `netId` of the network in
  use before the switch, read from `dumpsys connectivity` before each cycle and logged.
* **Switches**: Wi-Fi lost (`svc wifi disable` at 8 s) and Wi-Fi appears (`svc wifi enable` at 20 s), the 2026-12-10
  schedule, so its rows are comparable.
* **States**: *pace*, asks one at a time every 937 ms; *fill*, Wi-Fi lost only: the series asked as a fill, the switch
  timed against it, `svc wifi disable` sent by the harness when the client's rows show the first byte of the series'
  middle frame, so frames are part-received at the switch. A fill round counts only when its rows show at least one frame
  with its first byte before the switch and its last after; one that does not is reported and run again once.
* **The setting, interleaved**: `mobile_data_always_on` 1 or 0. Four conditions (pace or fill, the setting 1 or 0), 12
  rounds each, 48 rounds, run in blocks of four that hold each condition once, in an order drawn from a seeded generator
  (the seed in the rows). After each change of the setting the harness waits until `dumpsys connectivity` shows the
  cellular network present (1) or absent (0) while Wi-Fi is the default, at most 60 s, then 10 s more; the settle time
  and the cellular network's presence at the switch are logged per round, and each rule below groups rounds by that
  presence, not by the setting. A cell with fewer than 6 rounds is reported and its rule not applied.
* **Rounds and order**: each round runs C0, D1, E-os, E-err once, in a fresh seeded permutation, one arm per Wi-Fi off/on
  cycle: 192 cycles, about three hours with the settles (*theory*).
* **Rows**: the client's, per event on its monotonic clock (the brief of the switch client: the signal seen, the move or
  dial started, the first packet answered on the new path, each frame's first and last byte, bytes received twice, each
  send error); the rtnetlink events with their kernel order; `adb logcat -b events` connectivity lines; the server's path
  rows. Waits are computed on the phone's clock only (network-change §5: the two clocks agree to no better than about
  0.7 s).
* **The statistic**: *pace*, per switch and arm, the reader's longest wait across the switch (ask to last byte of the
  first frame asked before and landed after the move); *fill*, from the switch to the last byte of the last frame in
  flight at it. Per round, the paired differences D1 − E-os, D1 − C0, E-os − E-err. On the fill, per round, `ΔX̂` = D1's
  bytes received twice divided by D1's receive rate after the move (its bytes from the first new-path byte to its last,
  over that interval).
* **Predictions** (§4, mobile up): *pace*, D1 − E-os in `[−R, 0]`; *fill*, D1 − E-os in `[ΔX̂ − R, ΔX̂]`, E-os's bytes
  received twice only the data lost in flight. No band for `ΔX` on the phone: no row has a fill crossing a switch there.
* **The decision rule, fixed now.** Wi-Fi lost, mobile up at the switch:
  * *pace* decides only between *migration ties or loses* (the median D1 − E-os in `[−R − 0.1 s, +0.1 s]`, §4 holds) and
    *§4 refuted* (outside it). It cannot choose migration, and is not asked to.
  * *fill*: *migration is worth building into a native client* if the median of D1 − E-os on the fill exceeds 0.15 s, is
    positive in at least 9 of 12 rounds, and the pace median D1 − E-os is above −0.15 s (what it costs the reader does
    not undo what it gains the download); otherwise *a native reconnect suffices*.

  Wi-Fi appears: *make-before-break reconnect is preferred* if E-os − D1 is ≥ 0 in at least 9 of 12 pace rounds.
  *Binding to mobile early pays* if the pace rounds' median D1 with mobile up at the switch is below the median with it
  down by more than 0.5 s.
* **What refutes §4**: on Wi-Fi lost, a pace median D1 − E-os outside `[−R − 0.1 s, +0.1 s]` (a larger difference would
  mean something other than the move, the signal or the probe timer differs); a fill median of (D1 − E-os) − `ΔX̂`
  outside the same interval; a D1 wait above `S + D_rt + 3R + X(F)` in more than 2 of 12 rounds; on Wi-Fi appears, E-os
  below D1 in more than 3 of 12 rounds. C0 dying in a timed round after surviving I7 refutes I7's theory, not §4, and is
  reported; a bound arm moved passively refutes I8's.
* **Where the hosts saturate**: the phone, not at one ask per 937 ms nor at one fill (*theory*); the run records the
  CLI's CPU time per second and claims nothing from a second above 50 % of one core. The internet host: the run records
  the server process's CPU time per second and each core's (`/proc/stat`), and claims nothing from a second above 80 %
  of any core.

## Fixtures and limits

Sources: Android reference pages and AOSP `main` files (fetched 2026-12-21, sha256 prefixes above; `main`, not the phone's
build); Apple's Network framework pages (2026-12-21); RFC 9000 (rfc-editor.org text, sha256 `f88aae47f8b1`); crates.io
tarballs of `quinn` 0.11.11, `quinn-proto` 0.11.19, `quinn-udp` 0.5.16, `rustls` 0.23.46, `wtransport` 0.7.2: `quinn`,
`quinn-proto` and `wtransport` match `scripts/patch_crate.sh`'s checksums, `quinn-udp` the lab's `Cargo.lock`, `rustls` the workspace's; the server read at
`claude/release-v0` `0318beb2d`. The measured terms in §4's bands are network-change §5's: one phone (an S23), Chrome 158,
one carrier at one place, one host, `usb_cine` frames (lossy-sourced, so their sizes enter only as a function check),
reading pace only, 8 rounds; carrying them to a native client is the assumption network-change §4 states. Nothing here
was run; every band is derived or theory. Not covered: iOS (no device, and Apple's pages are silent on QUIC
migration), Doze and background, Safari and Firefox; a fill crossing a switch on the phone has no row yet (§5.3's fill
state is the first), so `ΔX` there has no band. The netd and ConnectivityService lines and the Linux lines of §4 are `main`
and v6.12, not the phone's build or kernel: I8 checks their consequence on the phone.

## For the owner, in plain words

When a phone leaves Wi-Fi, a native app has two ways to keep a picture coming: open a new connection, or move the old
one to mobile data. Reading the library the server already uses, moving does not beat a new connection for any normal
picture: after a move, the server may send the phone only one small packet until the phone proves it really is at its
new address, and that proof takes as long as opening a new connection. Moving can even cost one more round trip (about
a tenth of a second on your mobile data). Its one clear gain is a large picture that was half downloaded, which a move
does not send again; so the test now also runs a download that is cut by the switch, and that run is the one that can
say "build migration". The bigger difference is elsewhere: on your phone the browser waited 1.6 to 2.7 seconds, mostly
for the phone to switch networks and for the browser to notice. A native app can be told of the change at once and,
with mobile data kept on, can send on mobile before the phone has finished switching; if that works, it removes most of
those seconds whichever way the connection is kept. Four things the code showed shape the test: the server today
refuses the fastest kind of reconnect (0-RTT), so that option is predicted but not tested; a connection that does
nothing may move by itself, so "do nothing" is tested too, and the other ways are pinned to their network so they cannot;
the server as it runs by default forgets its speed estimate on every move; and the "keep mobile data on" setting is
switched back and forth between rounds rather than tested in one block after the other. The test runs each way twelve
times per condition on the same phone, in shuffled order, and the rules for what counts as a win are written above
before any run.
