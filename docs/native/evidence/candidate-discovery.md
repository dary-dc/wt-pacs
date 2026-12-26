# Are A–D the ways to weigh, and is "the connection migrates" the right goal?

*2026-12-21, by one session that wrote none of the design, its evidence or its protocol. **A survey: nothing was built
or run.** The design read is `claude/migrating-client-design` at `d8c27147e`: `docs/native/design.md` §Open 1 (the
candidates A–D) and `docs/native/evidence/migrating-client.md` (*MC*), with the files *MC* names (*NC*, *NM* below). The
question: is every family of approach on the list, is any eliminated without a sourced hard constraint, and should the
requirement be the reader's experience rather than the connection's survival. The method is
[`CLAUDE.md`](../../../CLAUDE.md) §Measurement's: survey with sources, eliminate only on a sourced hard constraint. No
candidate is recommended. Corrected in place the same day after a blind review (§7 lists each change).*

**Labels.** **source**: quoted verbatim below from a page or file fetched on 2026-12-21 (§5 lists each); **derived**:
arithmetic or a written-out step on sources or rows; **theory**: follows, not checked; **not found**: looked for in the
sources named and absent; **measured**: a row of the 2026-12-10 phone run, as *NC* §5 reports it (re-read here only for §1's per-round table, from its `handover.jsonl`).
*NC* is `docs/transport/evidence/network-change.md` at `3045b36c5`; *NM* is `docs/native/evidence/native-migration.md`
at `18a08d1a4`; the terms `S` (the phone's switch), `D` (the client's noticing), `R` (a round trip), `X(F)` (a frame's
transfer from the initial window) and `P` (the reading pace) are theirs.

## The answer in short

* **A–D are not the whole list.** Five families the design does not weigh survive the survey with no hard constraint
  against them: **E** frames held ahead deep enough to cover a switch (every platform, the client unchanged in shape);
  **F** the rest of a half-received frame asked again from its offset (every candidate, a wire change); **G** on iOS, the
  existing WebSocket path over Multipath TCP in handover mode (an app shell with Apple's entitlement, the server's
  listener opened as an MPTCP socket); **H** a WebRTC data channel whose ICE is restarted on a change (every browser,
  Safari included, no app; a third transport); **I** a device tunnel that roams, a VPN app whose inner address stays
  fixed while its outer path changes (Android and iOS, the browser client kept whole; one VPN at a time). Inside A and
  C two options join the move-or-re-dial choice: a **backup path** of multipath QUIC (RFC 10069, published November
  2026) and a **0-RTT re-dial** on `wt-pacs/1`. A has more hosts than the one named: Tauri, Capacitor, React Native and
  Flutter WebViews, and a Trusted Web Activity with a native part (§2.1).
* **Eliminated on a sourced constraint:** Multipath TCP on Android (the generic kernel is built without it); 0-RTT for a
  WebTransport session (the protocol forbids it); a WebTransport connection held ready on the other network from a
  browser page (its API has no way to pick a network; H's ICE is the browser's one path that gathers per interface);
  Electron on phones (already in *MC* §1).
* **The requirement.** The evidence favours "the reader does not notice a network change", stated as a bound on the
  wait of the frame the reader asks for next, over "the connection migrates" (§1): migration after a loss still waits
  the phone's switch, which dominates the one measured wait, and a frame already held hides the switch whatever the
  transport. The case for keeping migration as the goal is one state: a frame or fill half-received at the switch,
  which **F** also addresses. The choice is the owner's.

## 1. The premise: what the reader notices

The product's purpose is "a fast first picture, a fast full fill, low latency on every jump" (`README.md` §Purpose, as
the queue's standing rules quote it). A reader notices a network change only when a frame they want is not on the
device when they want it (*theory*, from the client's design: a frame held in memory or in the downloader's cache is
shown without the wire, [`../../client/design.md`](../../client/design.md) §Rules).

**What the one measured switch says** (*measured*, *NC* §5: one S23, Chrome 158, one carrier at one place, one internet
host, `usb_cine`, an ask every 937 ms, 8 rounds). On Wi-Fi lost, switch → the re-dialled session ready took 1 765 – 1 901 –
2 900 ms; the first frame waiting landed 191–397 ms after it; the reader's longest wait was 1 625 – 1 697 – 2 668 ms. The
lab page there asks one frame at a time, so nothing is held ahead: the worst case for a reader.

**Where each goal leads** (*derived* from *NC* §4–§5 and *NM* §4 as *MC* §3 carries them):

| state at the switch | migration's gain over a re-dial | what hides the switch from the reader |
| --- | --- | --- |
| reading forward, `k` frames held ahead at pace `P` | none: both wait `S + D` first | `k · P ≥` the wait of a frame asked at the switch, which is the switch to the first frame landing on the new session (below) |
| the series filled whole (a small series fills whole, *client design* 2026-12-01) | none | nothing needed: every frame is held |
| a jump to a frame not held | none until the switch ends | nothing: the reader waits `S + D +` the new path's cost on every candidate |
| a frame or a fill half-received | the received part, `X(F) − X(f)` (*NM* §4) | **F**: ask the rest from its offset, on any transport |
| a carrier NAT rebinding (no network change on the phone) | the session survives without a re-dial (passive migration, every QUIC candidate; WebTransport already does, 44–49 ms, *measured* at a lab relay, *NC* §4) | already hidden |
| IPv4 ↔ IPv6 | a re-dial, unless the change falls before the client has taken the server's preferred address (§9.6.3) or the network translates (464XLAT, *theory*). RFC 9000 frames the preferred address as one move "shortly after the handshake" and says "Migrating a connection to a new server address mid-connection is not supported by the version of QUIC specified in this document" (§9.6); "Servers MAY communicate a preferred address of each address family (IPv4 and IPv6)" and "Once the handshake is confirmed, the client SHOULD select one of the two addresses provided by the server and initiate path validation" (§9.6.1); §9.6.3 opens "A client might need to perform a connection migration before it has migrated to the server's preferred address", the case its "A client that migrates to a new address SHOULD use a preferred address from the same address family for the server" sits in (*source*). So a move to the other family's preferred address is given only before the client has moved to a preferred address; a family change later in a session is a re-dial by RFC 9000's text (*derived*); whether quinn or Chromium keep the second address is *not read*. On an IPv6-only network with 464XLAT, "providing limited IPv4 connectivity across an IPv6-only network" (RFC 6877, *source*), the server's IPv4 address stays reachable and the move is an ordinary one (*theory*) | as for a jump when it re-dials |

**How deep the window must be** (*derived*). A frame asked `k` ahead is shown `k · P` after its ask, so the reader
does not wait when the frame's own wait is at most `k · P`. The worst ask is one made at the switch: it lands with the
first frame on the new session, so the silence to cover is the switch to that landing (an ask already in flight at the
switch adds its age, at most 166 ms by the longest wait before any switch, and no round had one in flight). Per round of `handover.jsonl` (*NC* §5's rows, Wi-Fi lost,
`P` = 937 ms):

| round | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| switch → first frame landed on the new session, ms | 2 027 | 2 115 | 2 444 | 2 119 | 2 417 | 2 084 | 2 098 | 3 090 |
| `k` to cover it | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 4 |
| the reader's longest wait as the asks fell, ms (*NC* §5's band) | 1 625 | 1 684 | 1 945 | 1 710 | 2 048 | 1 670 | 1 636 | 2 668 |
| `k` to cover it | 2 | 2 | 3 | 2 | 3 | 2 | 2 | 3 |

So `k = 3` covers the worst-placed ask in 7 of 8 rounds and `k = 4` in all; the earlier `k ≥ ⌈3.30 / 0.937⌉ = 4`
added the two bands' maxima, which fall in different rounds, and is an upper bound, not a round. The gap between
arrivals (the last frame before the switch to the first after) is 2.47–3.53 s; it is not the silence a window covers,
since the reader is still showing what arrived before it. One phone, one carrier, eight rounds; the product's window
("three ahead") would fetch several frames at once after the switch, whose later ones landed 239–441 ms after the
session was ready (*NC* §5): whether that delays the one the reader wants next is *theory* until a switch is run under it.

**The evidence either way.** *For "the reader does not notice"*: (1) the measured wait is the phone's switch and the
browser's noticing, not the reconnect (*NC* §5); a migration that happens after the loss waits the same `S + D_os`
(*MC* §3, *theory*); (2) a frame held ahead hides the switch on every platform and transport (*theory*, above), and the
product already keeps a window ahead of the reader ("the memory window runs three ahead of the reader for each one
behind", client design, decided 2026-12-18); (3) "migrates" excludes the current browser client by definition, since no
browser moves a WebTransport session (*MC* §1, its sources), while the browser's measured wait might already be hidden
by frames held ahead (*theory*: no row has a switch under the product's window); (4) the requirement can be timed with
what exists: the reader's longest wait across a switch, against the client design's "100 ms where a response stops
feeling instant". *For "the connection migrates"*: it is checkable without a reader model; it saves a half-received
frame's resend, the one state where migration beats a re-dial by more than its cost (*MC* §3); and it keeps a fill's
congestion window on a port-only rebinding (*NC* §2; *corrected 2026-12-24*: so does every QUIC client by passive
migration, the browser's WebTransport included, and the server keeps an IPv4 client's window there since 2026-12-21,
[`../../transport/evidence/port-only-change.md`](../../transport/evidence/port-only-change.md): not migration's own gain). Neither needs server state: "Nothing in either client needs its
connection to survive a network change" (the design's §Rules).

**What would decide it** (*theory*): the reader's longest wait across a Wi-Fi-lost switch with the product's viewer,
not the lab page, at the reading pace and at cine pace, the window as shipped. If it is under the 100 ms line at
reading pace, the switch is hidden there already and the candidates differ only on the first picture, a jump and a
fill in flight. The head-to-head of *MC* §5 holds a request that "carries no picture, so no picture is fetched ahead":
it times the worst case, which is the right test of the transports and not a measure of what a reader sees.

## 2. The survey, by family

Each row: what the phone and the server need, the platforms reached, the cost (*theory* unless labelled), what of the
current client it keeps, and its verdict. *Survives* means no sourced hard constraint against it was found.

### 2.1 The page in an app with a native transport (A's hosts)

| host | its native transport | reaches | keeps | verdict |
| --- | --- | --- | --- | --- |
| a plain Android WebView host (Kotlin) | quinn over JNI (A as designed), or the platform's HTTP stack (B) | Android | the page; a local link | survives (*MC* §2 A) |
| a plain WKWebView host (Swift) | Network.framework QUIC (B), quinn (A), or URLSession / Network.framework TCP with Multipath TCP (**G**) | iOS, macOS | the page on the app's scheme; a local link | survives |
| **Tauri 2** | the Rust code in-process: "Tauri is a framework for building tiny, fast binaries for all major desktop and mobile platforms … leveraging languages such as Rust, Swift, and Kotlin for backend logic" and "Smaller bundle size by using the system's native webview" (*source*) | Android, iOS, desktop | the page; the QUIC part is the client's own Rust, no JNI or FFI written by hand; the local link is Tauri's IPC, whose `invoke` "is similar to the browser's fetch API" (*source*), or the loopback WebSocket | survives, **new**: one host for every platform A names, the Rust part in the same process (*theory*: the WebView questions of *AS* §9.4 are unchanged, the same system WebViews) |
| **Capacitor** | a plugin in Swift and Kotlin, the Rust part beneath: "a cross-platform native runtime that makes it easy to build performant mobile applications that run natively on iOS, Android, and more using modern web tooling" (*source*) | Android, iOS, web | the page; a plugin per platform | survives as an A host; no transport of its own (*theory*: two native languages again, where Tauri has one) |
| React Native WebView, Flutter `webview_flutter` | none of their own: "On iOS the WebView widget is backed by a WKWebView" (Flutter, *source*); React Native WebView: "compatible with **iOS**, **Android**, **Windows** and **macOS**" (*source*) | Android, iOS (+ desktop for React Native) | the page; a JavaScript or Dart runtime added around the same WebViews | survives, dominated (*theory*: more parts for the same WebView and the same native part) |
| **a Trusted Web Activity with a native part** (Android) | the page runs in the user's browser: "rendered by the user's browser, in exactly the same way as a user would see it in their browser except they are run fullscreen"; "The host app doesn't have direct access to web content"; "From Chrome 115 Trusted Web Activities (TWA) can send messages using postMessage" (*source*) | Android | the page in Chrome itself (isolation, WebCodecs as in the browser); the app's QUIC part reached by that message channel | survives, **new**: removes A's open question whether the WebView gives the page isolation (*AS* §9.4 I0), since the page is in Chrome (*theory*); the message channel's rate and copies are not read |
| Electron | — | desktop only | — | eliminated on phones (*MC* §1, its source) |

### 2.2 Multipath

| way | phone | server | reaches | verdict |
| --- | --- | --- | --- | --- |
| **multipath QUIC**, RFC 10069 (Standards Track, November 2026) | a stack with the extension: "If either of the endpoints does not advertise the initial_max_path_id transport parameter, then both endpoints MUST NOT use any frame or mechanism defined in this document" (*source*). A second path can be kept as a backup: "PATH_STATUS_BACKUP suggests that a path should only be used as backup, i.e., that no traffic should be sent on that path if another path is available and usable" (*source*) | the same extension (not in quinn; *MC* §1 names one fork) | A, C (native); no browser exposes it (*not found* in the WebTransport API, §2.3) | survives as an option inside A and C, **new as a published standard**: a backup path on mobile, validated before the loss, could take the traffic without the new path's validation (*theory*); it still waits the loss's detection, and on Android a mobile path needs mobile kept up (the design's Open 3) |
| **Multipath TCP**, RFC 8684 | iOS: "Set the … property in … to a mode other than `none`. For most cases, the handover mode is the best option" (the property is `multipathServiceType`); Network.framework's handover: "Enable multipath, but only use other interfaces when the primary interface is lost" (*source*) | "Multipath TCP requires the destination server to have Multipath TCP enabled" (Apple, *source*); Linux: "It allows a device to make use of multiple interfaces at once … It also allows a fail-over if one path is down, and the traffic is seamlessly reinjected on other paths" (kernel docs, *source*) | iOS and macOS apps, a Linux server | survives on iOS as **G**: the client's existing WebSocket path (`"ws"`) over Multipath TCP from a Swift part. Costs: TCP's head-of-line blocking on a lossy link, against the client design's "no TCP for the fill unless proven" (2026-11-11); whether `URLSessionWebSocketTask` honours the service type is *not found*, so the WebSocket would ride Network.framework's TCP (*theory*). Apple's limits, the same page (*source*): "Enable the Multipath Entitlement in the Xcode Capabilities pane for your app target." (the link's text; its key is `com.apple.developer.networking.multipath`); with Wi-Fi Assist on, "Wi-Fi Assist prevents flows from using cellular data when your app is in the background" and "Wi-Fi Assist limits the amount of data that your app can send over cellular networks. When the limit is reached, Multipath TCP is disabled" (a fill over cellular can reach it; the limit's size is *not found*). The server: "MPTCP can be used by selecting MPTCP instead of TCP when creating the socket" (`socket(AF_INET(6), SOCK_STREAM, IPPROTO_MPTCP)`, docs.kernel.org, *source*), so the WebSocket listener's socket changes, in code or by a wrapper, not only a kernel option |
| Multipath TCP on Android | **eliminated**: `CONFIG_MPTCP` is absent from the generic kernel image's `gki_defconfig` at `android15-6.6`, `android16-6.12`, `android17-6.18` and `android18-7.3`, and the option is a `bool` with no default (`net/mptcp/Kconfig`: `config MPTCP` / `bool "MPTCP: Multipath TCP"`), so it cannot be loaded as a module (*source*, *derived*) | — | — | an app cannot open a Multipath TCP socket on a GKI kernel (*derived*; a vendor kernel off GKI is not covered) |

### 2.3 A reconnect that resumes at once

| way | verdict and constraint |
| --- | --- |
| 0-RTT for the browser's WebTransport session | **eliminated**: "Clients cannot initiate WebTransport sessions in 0-RTT packets, as the CONNECT method is not considered safe" (draft-ietf-webtrans-http3-17, *source*). A resumed handshake still saves the certificate's bytes (*theory*) |
| 0-RTT on `wt-pacs/1` (A, C) | survives as an option: quinn's `Connecting::into_0rtt` "Convert into a 0-RTT or 0.5-RTT connection at the cost of weakened security" (quinn 0.11.12 docs, *source*); RFC 9001: 0-RTT data "can be replayed by an attacker, so 0-RTT is not suitable for carrying instructions that might initiate any action that could cause unwanted effects if replayed" (*source*). A frame ask reads; a replayed ask costs the server bytes, nothing else (*theory*). Saves about one `R` of the re-dial's `2.1R + R + X(F)` (*derived* from *NC* §4's term) |
| a connection held ready on the other network, native | survives (it is *MC*'s Open 3): Android's `requestNetwork` will "bring up one that does if none currently satisfies the criteria" and `Network.bindSocket(DatagramSocket)` "Binds the specified DatagramSocket to this Network" (*source*). Cost: the mobile radio kept up, battery and data (*theory*) |
| the same, over WebTransport from a browser page | **eliminated**: `WebTransportOptions` has `allowPooling`, `requireUnreliable`, `headers`, `serverCertificateHashes`, `congestionControl`, the two anticipated stream counts, `protocols` and `datagramsReadableType`, none choosing a network (W3C Candidate Recommendation Snapshot, 30 July 2026, the IDL, *source*). Scoped to WebTransport: `fetch` and WebSocket were not read; WebRTC's ICE gathers candidates per interface and is **H** (§2.6) |
| **F** the rest of a half-received frame asked from its offset | survives, **new**: today, of a fill an ask replaces, "There is no saved position: the fill does not resume" ([`../../WIRE.md`](../../WIRE.md)), and a frame cut by a re-dial is asked whole (*NM* §4). An ask carrying the bytes already held, served from that offset, removes migration's one gain for every re-dialling candidate, D included (*theory*). Needs a field in the ask and a server read from an offset; the frame's check is on the whole frame, so the client joins the parts before it (*theory*). HTTP has the same rule for B's `fetch` path: "When a client has stored a partial representation, it is desirable to request the remainder of that representation in a subsequent request rather than transfer the entire representation" (RFC 9110 §14, *source*) |
| make-before-break and dialling on `change` | in D already (*MC* §2 D) |

### 2.4 A relay or edge near the reader

A server or relay close to the reader shortens `R` in every re-dial's cost; it does not touch `S` or `D`, and the
reader-to-edge connection breaks on a change like any other (*theory*). Bound: at *NC*'s `R` = 60 ms the round-trip
terms `2.1R + R` are 0.19 s (*derived*), the most an edge could save on a re-dial before `X(F)`'s rounds. A UDP relay
("a protocol that allows an HTTP client to create a tunnel for UDP communications through an HTTP server that acts as
a proxy", RFC 9298, *source*) adds a hop and cannot be chosen by a page (*not found* in the WebTransport IDL above);
a tunnel the device chooses, not the page, is **I** (§2.7).
**Survives** as a lever on every candidate, not a candidate: it shortens the jump and the first picture after a switch,
not the switch.

### 2.5 The OS's own handover services

| service | what it does, *source* | verdict |
| --- | --- | --- |
| iOS Connectivity Assist (Apple's page published 14 September 2026; it "replaces and supersedes Wi-Fi Assist") | "uses cellular data to improve your connection when Wi-Fi is slow or unusable"; "isn't used when your iPhone is international roaming, in cellular Low Data Mode, or with some third-party apps that stream audio and video" | a fixture, not a candidate: a device-wide setting the reader owns. What it does to a page's QUIC connection is *not found*. Of its predecessor Apple wrote: "After the URL session task begins, Wi-Fi Assist doesn't change from Wi-Fi to cellular or from cellular to Wi-Fi" — the OS picks a network at a connection's start; continuity needs the app's multipath (*source*; whether Connectivity Assist differs is *not found*) |
| Android "Switch to mobile data automatically" | "Use mobile data when Wi‑Fi has no internet access" (AOSP Settings) | a fixture: it shapes `S` |
| Android "Mobile data always active" (a developer option) | "Always keep mobile data active, even when Wi‑Fi is active (for fast network switching)" (AOSP SettingsLib) | a fixture: it decides `S_b` for every candidate that binds early; a reader does not set developer options (*theory*); an app gets the same through `requestNetwork` (§2.3) |
| the operator's multi-access session, 5G ATSSS (3GPP TS 23.501 §5.32.1) | "The ATSSS feature is an optional feature that may be supported by the UE and the 5GC network." and "The ATSSS feature enables a multi-access PDU Connectivity Service, which can exchange PDUs between the UE and a data network by simultaneously using one 3GPP access network and one non-3GPP access network"; steering by MPTCP or MPQUIC proxies in the core (§4.2.10) | outside the product's reach: the phone's session and its address are anchored in the operator's core across Wi-Fi and mobile, so the browser client would see no change (*theory*); not the product's to deploy; its reach among readers' phones and carriers is *not found* |

The head-to-head should record all three per phone (*theory*: each moves `S`).

### 2.6 Anything else found

| way | needs | reaches | keeps | verdict |
| --- | --- | --- | --- | --- |
| **E** frames held ahead deep enough to cover a switch | the window's depth ahead as a rule: `k · P ≥` the switch's silence (§1, *derived* at reading pace on one phone: `k = 3` covered 7 of 8 rounds, `k = 4` all; at cine pace the silence is many frames, so a cine is covered only once filled) | every platform, every client | all of it, no app | survives, **new as a candidate**: hides the switch while reading forward on every candidate; nothing for the first picture, a jump, or a cine not yet filled. Cost: bytes and memory ahead, bounded by the client's 256 MiB budget (*theory*) |
| **H** a WebRTC data channel with ICE restart | the page: `RTCPeerConnection` and its data channel, `restartIce()` on a change ("tells the RTCPeerConnection that ICE should be restarted", W3C WebRTC Recommendation, *source*); the server: an ICE agent, DTLS and SCTP, beside QUIC ("Lite agents only use host candidates and do not generate connectivity checks", RFC 8445, *source*) | every browser with WebRTC, iOS Safari included, and app WebViews | the page; a third transport module in the client and the server | survives, **new**: the one family found that keeps a browser's association across a change on iOS without an app (*theory*: ICE restart keeps DTLS and SCTP; the restart's signalling needs a request on the new network, about one dial's `R` again). Not read: whether mobile browsers gather candidates on the network that is not the default; SCTP's rate on a phone |

### 2.7 A device tunnel that roams

| | **I** a VPN app whose tunnel survives the change |
| --- | --- |
| the idea | the browser's traffic to the server goes through a tunnel on the phone; the inner address the browser's QUIC sees stays fixed while the tunnel's outer path moves, so the browser has no address change to notice (*theory*) |
| the tunnel | WireGuard: "Both client and server send encrypted data to the most recent IP endpoint for which they authentically decrypted data. Thus, there is full IP roaming on both ends." (wireguard.com, *source*); or IP over HTTP/3, "This document describes how to proxy IP packets in HTTP." (RFC 9484, *source*), whose QUIC connection can itself migrate |
| the phone | Android: a `VpnService`, which "creates a virtual network interface, configures addresses and routing rules, and returns a file descriptor to the application" (*source*); iOS: an `NEPacketTunnelProvider` extension, "The `com.apple.developer.networking.networkextension` entitlement is required" (*source*). Both can route only the server's addresses through the tunnel: iOS's settings name "IP destination networks to be routed through the tunnel"; Android's `VpnService.Builder.addRoute`: "Add a network route to the VPN interface." (*source*) |
| the server | a tunnel endpoint (WireGuard or an RFC 9484 proxy) in front of the PACS server, reaching it on the inner network |
| reaches | Android and iOS, any browser on them, desktop VPN clients alike (*theory*) |
| keeps | the whole browser client, WebTransport included: no change to the page or the server's transport |
| costs | Android: "User action is required the first time an application creates a VPN connection. There can be only one VPN connection running at the same time. The existing interface is deactivated when a new one is created." (`VpnService`, *source*): a reader already on another VPN (a hospital's) cannot run both; iOS's equivalent rule is *not read*. A hop and an app to install and keep. MTU: the browser's QUIC needs room inside the tunnel, "QUIC MUST NOT be used if the network path cannot support a maximum datagram size of at least 1200 bytes" (RFC 9000 §14, *source*), and an RFC 9484 tunnel over QUIC "can be limited by the MTU of the QUIC connection that IP proxying is operating over" (§7.2, in §7 IP Packet Handling, *source*); WireGuard's own overhead is *not read*. The tunnel still waits `S` and its own noticing; the inner session must outlive that silence (its idle timeout, the client's stall rule) (*theory*) |
| not read | whether Chrome or Safari close a session when the network beneath a VPN changes (*theory*: the default network is the VPN's and does not change) |
| verdict | survives, **new**: the one family found that keeps the browser client whole on both phones; it moves the work from the client to a device-wide app the reader must accept |

## 3. The list the design should weigh

| | way | platforms | new here | why it survives |
| --- | --- | --- | --- | --- |
| A | the page in an app over a native QUIC part; hosts: plain, **Tauri**, Capacitor, React Native, Flutter, **a TWA with a native part** | Android, iOS, desktop (TWA: Android) | the hosts | no constraint; Tauri puts the Rust part in-process on every platform; the TWA keeps the page in Chrome |
| B | an app shell over the OS's own stack | Android, iOS | — | *MC* §1 |
| C | the native core under its own UI | all | — | *MC* §1 |
| D | the browser re-dialling faster | all browsers | — | *MC* §1 |
| **E** | frames held ahead deep enough to cover a switch | all | yes | hides the switch while reading on every candidate, no app |
| **F** | the rest of a half-received frame from its offset | all | yes | migration's one gain, on any transport |
| **G** | the WebSocket path over Multipath TCP in handover mode | iOS, macOS apps | yes | the OS's own continuity, documented and shipped; costs an entitlement, Wi-Fi Assist's background and cellular-data limits, an MPTCP socket on the server; Android eliminated |
| **H** | a WebRTC data channel with ICE restart | every browser, iOS Safari included | yes | continuity in the browser on iOS, where nothing else in the list reaches without an app |
| **I** | a device tunnel that roams (WireGuard, RFC 9484) | Android, iOS | yes | keeps the whole browser client on both phones; costs a VPN app, consent, one VPN at a time on Android |
| in A, C | a multipath QUIC backup path; a 0-RTT re-dial; a connection held ready | native | the first two | RFC 10069 published; quinn has 0-RTT |
| lever | a relay or edge near the reader | all | yes | shortens `R`, at most 0.19 s of a re-dial at 60 ms (*derived*) |

E and F combine with any of A–D and G–I; they are listed apart because each changes the client, not the transport.

## 4. What this survey does not settle

The owner's: whether the requirement is the reader's wait or the connection's survival (§1). Not read: Chromium's
candidate gathering on a non-default network (H), a TWA message channel's rate (A), `URLSessionWebSocketTask` and
multipath (G) and the size of Wi-Fi Assist's cellular limit, Connectivity Assist's effect on a page, vendor kernels off
GKI, Windows Multipath TCP, desktop OS signals, whether a browser keeps its session when the network beneath a VPN
changes and iOS's rule on concurrent VPNs (I), `fetch` and WebSocket for a held-ready connection, which readers' phones
and carriers offer the operator's multi-access session (ATSSS, §2.5), whether iCloud Private Relay carries a page's
WebTransport and survives a change. No family's cost is
measured.

## 5. Sources (each fetched 2026-12-21 UTC)

RFC 10069 §2, §3.3; RFC 8684 Abstract; RFC 9000 §9; RFC 9001 §2.1; RFC 8445 §2.4–§2.5; RFC 9298 Abstract (all
`https://www.rfc-editor.org/rfc/`); draft-ietf-webtrans-http3-17 (`https://www.ietf.org/archive/id/`); W3C WebTransport,
CR Snapshot 30 July 2026, and W3C WebRTC, Recommendation 13 March 2025 (`https://www.w3.org/TR/`); Apple's
"Improving network reliability using Multipath TCP", `URLSessionConfiguration.MultipathServiceType.handover`,
`NWParameters.MultipathServiceType.handover` (`developer.apple.com/documentation`), "About Connectivity Assist" (Apple
Support 102228, published 14 September 2026); Android `ConnectivityManager.requestNetwork`, `Network.bindSocket`
(`developer.android.com/reference`); AOSP `kernel/common` `gki_defconfig` at `android15-6.6`, `android16-6.12` and
`net/mptcp/Kconfig`, `packages/apps/Settings` and SettingsLib `strings.xml` at `main` (`android.googlesource.com`); the
Linux kernel's `networking/mptcp` (`docs.kernel.org`); quinn 0.11.12 `Connecting` (`docs.rs`); Tauri 2 "What is Tauri?"
and "Inter-Process Communication" (`v2.tauri.app`); Capacitor docs; Chrome's "Trusted Web Activity" overview and
"PostMessage for TWA" (`developer.chrome.com/docs/android`); `webview_flutter` (`pub.dev`); react-native-webview's README.

Added by the correction, each fetched 2026-12-21 UTC: RFC 9000 §9.6.1, §9.6.3, §14; RFC 9484 Abstract, §7.2; RFC 9110
§14; RFC 6877 Abstract (all `https://www.rfc-editor.org/rfc/`); `https://www.wireguard.com/` ("Built-in Roaming");
`https://developer.android.com/reference/android/net/VpnService`;
`https://developer.apple.com/documentation/networkextension/nepackettunnelprovider`; Apple's
`https://developer.apple.com/documentation/foundation/improving-network-reliability-using-multipath-tcp` (the
entitlement and the Wi-Fi Assist limits); `https://docs.kernel.org/networking/mptcp.html` ("Creating MPTCP sockets");
`gki_defconfig` at `android17-6.18` (`android.googlesource.com/kernel/common`, no `MPTCP` line).
Added after the correction's review, each fetched 2026-12-21 UTC: RFC 9000 §9.6; RFC 9484 §7.2; `gki_defconfig` and
`net/mptcp/Kconfig` at `android18-7.3` (tip `7ef39a59f098`; no `MPTCP` line, `bool`); Android `VpnService.Builder`
(`addRoute`); Apple's Multipath Entitlement (the rendered link text); 3GPP TS 23.501 V18.12.0 (`23501-ic0`, `www.3gpp.org/ftp/Specs/archive`)
§5.32.1, §4.2.10. The per-round table:
`claude/work-ledger:docs/phone-rows/raw/2026-12-10/sitting-cellular/e-migration/handover.jsonl`.

## 6. Fixtures and limits

Documents only. Every band is *NC* §5's one phone (an S23, Chrome 158, one carrier at one place, one internet host,
`usb_cine`, an ask every 937 ms, Wi-Fi lost and back, 8 rounds), the lab page with nothing held ahead, carried here by
arithmetic, and its eight Wi-Fi-lost rounds re-read for §1's per-round `k`; none holds for another phone, carrier, pace
or the product's viewer. No family was built or timed.
Sources are as fetched on the date above; a vendor page can change without a version.

## 7. Corrections, 2026-12-21 (after the blind review)

* Added **I**, a device tunnel that roams (§2.7, §3, §4): the survey had missed it.
* §1's IPv4 ↔ IPv6 row said every client re-dials; RFC 9000 §9.6.3 lets a QUIC client move to the server's preferred
  address of the new family, and 464XLAT can keep the old family reachable.
* §1's `k ≥ 4` was called "the S23's worst round"; it summed two bands' maxima from different rounds. Now the silence
  is named and `k` given per round: 3 in 7 of 8, 4 in one.
* G's costs gained Apple's entitlement and Wi-Fi Assist limits, and the server's MPTCP socket (it said "a server kernel
  option"); the Android elimination names `android17-6.18`; the browser elimination is scoped to WebTransport; F names
  RFC 9110 §14.

After the correction's review, the same day:

* §1's IPv4 ↔ IPv6 row overstated the move the other way: RFC 9000 gives the other family's preferred address only
  before the client has moved to a preferred address (§9.6, §9.6.3); later in a session a family change is a re-dial.
* RFC 9484's MTU sentence is cited at §7.2, not §10.1; G's entitlement quote is the page's rendered text; the Android
  elimination names `android18-7.3` and drops "the newest"; I's routing is sourced for Android too.
* The operator's multi-access session (ATSSS) is named in §2.5, outside the product's reach, and in §4 with iCloud
  Private Relay; "Fixtures and limits" is numbered §6.

## For the owner, in plain words

The design weighs four ways to keep pictures coming when a phone changes network, all about keeping or quickly
replacing the connection. Looking wider, five more ways survive, and two of them change the question. The first: when
Wi-Fi was lost on our one test phone, the wait was about two to three seconds, and almost all of it was the phone
switching networks, which no connection trick avoids. A reader who already has the next three pictures on the phone
(four in the slowest of eight tries), at a reading pace of about one a second, would not see that wait at all; our
viewer already keeps pictures ahead, but no test has switched networks under it. The second: the one thing moving a connection saves over reconnecting is the
half of a picture already downloaded; asking for just the rest after a reconnect saves the same, in any client. The
other three are narrower: on iPhones, Apple's own multipath TCP can carry our WebSocket path seamlessly from an app,
with limits Apple names on background use and cellular data (Android's kernel does not include it); WebRTC, which
every browser including Safari has, can keep its link across a change; and a VPN-like app on the phone whose tunnel
survives a network change would keep today's browser viewer untouched on both Android and iPhone, at the price of the
reader installing and accepting it, and on Android of giving up any other VPN they use (whether browsers keep their
connection under it is not yet read). For the app-based way, Tauri would let our Rust networking code sit inside the app on every platform, and on
Android a Trusted Web Activity would keep the page in Chrome itself. So the requirement may be better stated as "the
reader does not wait noticeably longer across a network change" than "the connection migrates": then migration is one
tool among several, and the first test to run is the switch under our real viewer. Which goal to adopt is your call.
