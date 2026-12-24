# Should the viewer's network part be native, with our page kept for everything else?

*Written 2026-12-24 at the owner's word: a basic decision of the product, open until the owner closes it. **Theory from
sources and the repository's evidence; nothing was built or run for this page.** It repeats no evidence: each claim
points to the section that holds it, and only the sources fetched here are quoted here (§Sources). Labels: **source**
(quoted verbatim from the page or file named), **measured** (a run, named with its fixture), **derived** (arithmetic on
those), **theory** (reasoned, not checked), **our reading** (a reason no source states). Base: `claude/release-v0`
`c5089e005` with `claude/app-options` `3c34c7426`. `claude/app-client-cost` (`10d5d65d8`) is **unreviewed**; its numbers
are marked so.*

**The direction under study.** On a phone, a native part holds the connection to the server; the page we ship keeps
the asking, the decoders and the paint, reached across a link inside the phone; WebTransport comes back when Safari
and Chromium move it across a network change; no second transport is kept for a reader who has only a browser;
phones first. **Decides:** whether to build it, and what would change the answer.

## For the owner, in plain words

When a phone leaves Wi-Fi, no browser keeps our connection: every one drops it and our page opens a new one, which on
your phone took 1.6 to 2.7 seconds in the one case measured (a lab page asking one picture at a time, the worst case).
Most of those seconds are the phone switching networks and the page noticing, not the new connection itself. A native
part can be told of the change the moment the phone knows it, can keep a second connection ready on mobile data while
Wi-Fi works, and can choose the network itself; those three are where an app can beat the browser by seconds. Moving
the same connection to the new network ("migration"), the feature that started this line, is worth much less than it
sounds: after a move the server may send only one small packet until the phone proves its new address, which takes
about as long as a new connection, and the server restarts its speed estimate anyway. Its one real gain is a big
picture half downloaded at the switch, which a move does not send again. 0-RTT, the fast reconnect, needs a server
change and saves at most a tenth of a second on a quiet server.

Keeping our page inside the app keeps every line of today's client, and the page goes back to the browser unchanged
the day browsers move connections. Its price: on one Android emulator the app with our page used about twice the memory
and 1.7 times the processor of an app with no page (unreviewed; the same as Chrome itself), and on an iPhone nothing is
measured at all: not its memory, not whether its graphics freeze as Safari's did on test Macs. We also take on two
apps to build, sign, review and update, a language nobody here has written, and readers on computers keep the browser.

**My recommendation, provisional:** build the native part for the network only, start with Android, where every piece
is documented and much was run, and decide iOS after one sitting with a real iPhone: the page's memory and paint there,
and a network change. Do not build migration first: build noticing, the ready second connection and a keep-alive, and
measure migration against them on the phone. Keep the page's WebSocket inside the app for networks that block UDP.

## The table

| step | recommendation | how sure | the cheapest thing that would change it |
| --- | --- | --- | --- |
| 1 Why native | yes, for noticing the change, a connection held ready on the other network, and the choice of network; migration is not the reason | medium: every gain is theory; only the browser's wait is measured, on one phone | the phone sitting of `native-migration.md` §5.3: if the browser with frames held ahead already hides the switch, native buys little |
| 2 What is ours | the part watches the OS, binds its sockets, sends first after a change (a keep-alive or an ask); QUIC does the rest | high on the source, low on the phone | a quinn client on a phone that moves by itself on a lost path |
| 3 0-RTT | not now: worth 0 to one `R` on a quiet server, needs two server changes; migration and a ready connection leave it little | high (source and arithmetic) | a crowded server, where it saves one `R` for every frame size |
| 4 Where native stops | Android: the network only, the page kept; iOS: the same **if** an iPhone runs the page at an acceptable memory and paint, else decide again | Android medium, iOS low | the page in a WKWebView on one iPhone: peak memory, a jetsam, the WebGL2 freeze |
| 5 What we lose | accepted for phones; computers keep the browser; UDP-blocked networks served by the page's WebSocket inside the app | medium | a reviewer's reading of App Store 4.2 or 2.5.2 for our shell |
| 6 The way back | keep the part behind the page's existing carrier, so the browser's WebTransport returns by configuration | medium | a migration symbol in Chromium's WebTransport client or a path handler in WebKit's |

## 1. Why native at all

Each benefit apart; *WA* is [`ways-into-an-app.md`](evidence/ways-into-an-app.md), *NM* [`native-migration.md`](../native/evidence/native-migration.md). The formulas are *WA* §5.0's: a re-dial `S + D + T + 2.1R + R + X(F)`, a move
`S + D + R + X(f)`. The one wait measured is the lab page's 1.6–2.7 s on Wi-Fi lost (*measured*, one Android phone,
[`candidate-discovery.md`](../native/evidence/candidate-discovery.md) §1); `R` on that phone's mobile path 49–111 ms.

| benefit | how it works | the platform, a library, or us | size in code | the browser today |
| --- | --- | --- | --- | --- |
| **noticing the change** | the OS tells the app: Android `NetworkCallback.onAvailable/onLost/onLosing` (*source*, [`native-migration.md`](../native/evidence/native-migration.md) §1); iOS `NWPathMonitor`, `betterPathUpdateHandler` (*source*, same §) | the platform | tens of lines a system (*theory*; the lab's Linux equivalent, `lab/switch-client/src/netlink.rs`, 102 lines, *counted*) | Chromium's page has `navigator.connection`'s `change` (Chrome 61, Chrome Android 38, WebView 50); Safari, Safari on iOS and Firefox: `"version_added": false` (*source*, MDN BCD 8.1.14); the page otherwise learns when its bytes stop |
| **migration** | the same QUIC connection continues from the new address (RFC 9000 §9) | quinn moves on `Endpoint::rebind` (*source*, *NM* §2); `Network.framework` with `.handover` (*source*, WWDC22, *WA* §5.12; untried) | the lab's switch client holds the three modes in 1 560 lines of Rust (*counted*, `lab/switch-client/src` at `d567d6a38`, Linux) | no browser moves a WebTransport session ([`connection-migration.md`](../transport/evidence/connection-migration.md) §6.4) |
| **opening the new connection before the old dies** | on Wi-Fi back, dial on Wi-Fi, cancel mobile when ready (Apple's own advice, *WA* O25); on Wi-Fi lost, a connection already up on mobile | the platform keeps mobile up: `requestNetwork` for cellular, `Network.bindSocket` (*source*, *NM* §1); iOS: a second `NWConnection` with a required interface (*theory*: not read) | a second session object in the part (*theory*) | a page cannot choose a network for its WebTransport (*source*, candidate-discovery §The answer in short) |
| **0-RTT** | the first ask rides the reconnect's first flight | quinn has it; our server refuses it today | two server changes ([`reconnect-0rtt`](https://github.com/dary-dc/wt-pacs/blob/claude/reconnect-0rtt/docs/transport/evidence/reconnect-0rtt.md) §(d), PR 588) | forbidden for a WebTransport session (draft-17 §3.2, *source*, candidate-discovery §2) |
| **a keep-alive** | a PING every interval of silence; after a loss it leaves from the new address and moves the connection | quinn, one setting (*source*, [`quic-part-levers.md`](../native/evidence/quic-part-levers.md) §1.6) | one line | the WebTransport API has none (*source*, there) |
| **our own receive window** | the client sets how much the server may send ahead | quinn, one setting | one line | Chromium's grows to 16 MiB, binding only above 447 Mbit/s at 300 ms ([`quic-compared.md`](../native/quic-compared.md) §3.1, *derived*): nothing to gain on a phone's links (*theory*) |
| **the choice of network** | the part sends on mobile while Wi-Fi is the default, or refuses metered mobile for a fill | Android `bindSocket` (*source*); iOS `requiredInterfaceType` (*theory*: not read) | tens of lines (*theory*) | none |
| **both networks at once** | multipath QUIC's backup path (RFC 10069); Multipath TCP on iOS for the WebSocket leg | quinn: no, its fork `noq` (*NM* §2); iOS MPTCP with the server's support (*source*, *WA* §5.12); Android's kernel built without MPTCP (*source*, candidate-discovery) | a fork, or MPTCP on the server's socket | none |
| **memory signals** | the room left and a warning before a kill | iOS `os_proc_available_memory`, Android `onTrimMemory` (*source*, [`memory-that-follows-the-device.md`](https://github.com/dary-dc/wt-pacs/blob/claude/memory-budget-from-device/docs/native/evidence/memory-that-follows-the-device.md) §1) | the native client's rule, a design | none: a tab is killed with nothing seen (*measured*, 33 of 33 in one container, there) |

**What migration gives that a connection opened early does not** (*theory*, from *NM* §2 and §4): only `X(F) − X(f)`,
the part of a half-received frame already landed. The rest is shared or lost: the asks still owed are re-sent by a
re-dial in one `R` that a move also spends on its first ask; the server's place (its queue for the session) is kept by
a move but rebuilt by one ask list; **the congestion window is not kept**: a new client address resets it on our
server (RFC 9000 §9.4; every move on the default dual-stack bind, port-only included, *source*, *NM* §2); **no new
handshake** is true, but before the new path validates the server sends one datagram, so a frame waits about as long
as a handshake (*NM* §1, *derived* from quinn-proto 0.11.19). A connection held ready on mobile skips `S`'s attach and
the handshake both (*theory*). On Wi-Fi back, make-before-break paid 17–25 ms for the frame in flight on the emulated
link (*measured*, behaviour only, [`migration-arms-emulated.md`](../native/evidence/migration-arms-emulated.md)).

* **Pros.** Noticing removes `D`, the page's wait for its bytes to stop; a ready connection removes most of `S`
  (*theory*, *NM* §4); both work whether the connection moves or not.
* **Cons.** Each is new code on two systems; keeping mobile up "may cause the cellular radio to consume additional
  power" (*source*, *NM* §1); none is measured on a phone.
* **Known.** Measured: the browser's 1.6–2.7 s on one phone; the emulated arms' behaviour. Source: each platform signal
  above. Theory: every gain.
* **Refuted if** the phone sitting finds a native re-dial on the OS's word no faster than the browser's re-dial, or the
  browser's viewer with frames held ahead (candidate-discovery's family E) hides the switch at a reading pace.

## 2. What QUIC does by itself, and what is ours

* **How it works.** A server allows a client's move: on the first non-probing packet from a new address it validates
  and answers there (RFC 9000 §9.3, *source*, *NM* §2). Our server allows it (`quic.migration(true)`). A client that
  only receives sends nothing after the loss, so nothing reaches the server from the new address: in the emulated fill
  on Wi-Fi lost, the client with no keep-alive **never finished 78 of 80 fills**, closed at the 30 s idle timeout
  (*measured*, behaviour only, migration-arms-emulated §The rounds).
* **What is ours, then:** noticing (§1), choosing the network and binding the socket to it (quinn's client socket has
  no source address set, *NM* §2), and **sending the first packet**: an ask, a PING on the OS's word, or a keep-alive
  under the idle timeout (*theory*: not run, quic-part-levers §1.6). quinn hides every send error, so "migrate on a
  write error" needs a wrapped socket (*source*, *NM* §2).
* **Why Chromium moves an HTTP/3 request in flight and closes an idle connection.** The code (*source*, Chromium
  `159.0.8154.59`, `net/quic/quic_chromium_client_session.cc`, sha256 `829f8af76ce4`): at each migration point
  `if (!migrate_idle_session_ && !HasActiveRequestStreams())` the session closes with `ERR_NETWORK_CHANGED` and
  `QUIC_CONNECTION_MIGRATION_NO_MIGRATABLE_STREAMS` (`:2724–2731`, `:3097–3105`). `net/quic/quic_context.h`
  (`a6efb8f6292c`): "If true, an idle session will be migrated within the idle migration period." `bool
  migrate_idle_sessions = false;` and "Sessions can migrate if they have been idle for less than this period."
  `kDefaultIdleSessionMigrationPeriod = base::Seconds(30)`. No reason for the default is stated in these files or on
  `chromium.org/quic/`; Chromium's design documents for migration were not read (not found at a fetchable address).
  **Our reading:** an idle connection costs a browser nothing to reopen at its next request, and moving it would keep
  radio and server state on a network nobody asked to use; a request in flight is what a user would see break.
  WebTransport is not in this path at all: its client builds its socket once (connection-migration §2).
* **Pros.** The move itself is the stack's, already in quinn and our server; ours is small.
* **Cons.** The first packet is easy to forget (the 78 of 80); every move resets the server's window (§1).
* **Refuted if** a quinn client on a phone moves by itself on a lost path with no ask or keep-alive (the route alone
  carrying it), which the emulated run did not show: its client with no keep-alive moved at its next ask only, and in a fill never
  (78 of 80, there).

## 3. 0-RTT

All from [`reconnect-0rtt`](https://github.com/dary-dc/wt-pacs/blob/claude/reconnect-0rtt/docs/transport/evidence/reconnect-0rtt.md)
(PR 588, reviewed, at `d90d0e217`), not repeated.

* **What it saves.** At the open: one `R` when the first answer fits the unvalidated budget (≈ 3.3 KB), otherwise
  nearly nothing, because our frames are larger; at a reconnect on a quiet server, ≈ 0 for the phone's frames, 49–111
  ms with an address token for the new network; on a crowded server (past half its admission bound) one `R` for any
  frame, two with a token (*derived*, there §(e)). One `R` is 2–8 % of the measured re-dial's wait.
* **What the server must change.** Early data in its tickets (`max_early_data_size = u32::MAX`), `into_0rtt()` on the
  native ALPN only, and the `bloom` feature for address tokens (there §(d)); today it refuses 0-RTT (*source*, *NM* §2).
* **Replay.** Every ask is a read: a replay costs a disk read and at most three times its bytes, then dies with the
  handshake; a WebTransport CONNECT or anything with a credential must wait for the handshake (there §(c), *theory*
  on the RFCs' rules).
* **What is left once the connection migrates.** None: a moved connection is not a new one. With a ready connection
  on the other network, none either: the dial ended before the ask (there §(e), *theory*).
* **Refuted if** the phone's reconnects run past half the admission bound often enough to matter.

## 4. Where native stops, Android and iOS apart

The ways, their links and their trials: *WA* §5, [`routes-compared.md`](evidence/routes-compared.md) §1–§3.

| | the network only, the page kept | the decoders too | no page at all |
| --- | --- | --- | --- |
| **Android** | a part and a link (*WA* §5.1–5.4); the message port: 3.52 ms a paced frame, 59.0 ms a 34 MB fill, the scheme 10.98 and 299.5 ms, against the network's 53–65 ms and 6.9–8.4 s (*measured*, one S23, WebView 159, *WA* §5.13): the link does not bind | the decoders' bytes cross the link twice, compressed out and decoded back: more copies of larger bytes (*theory*); the page's WebAssembly decoders already run in the web view | a second client: Compose ~1 200 lines written, every screen (*WA*); the paint again on wgpu |
| **iOS** | the scheme handler streams to the page (from iOS 11, run on the simulator); the page on the app's scheme is never cross-origin isolated, so threaded decoders are out there (*measured*, simulator, [`ios-shell.md`](../native/evidence/ios-shell.md)); the decoders ran exact single-threaded on iOS 18.6 and 26.2 simulators (*WA*) | as Android; Swift to Rust adds a binding | as Android; every screen in Swift or a shared toolkit (*WA* §5.7–5.11) |

* **The page's cost in memory and processor** (*measured*, **unreviewed**, `claude/app-client-cost`, run 51510052099,
  one Android 16 emulator, software paint, one 56-frame series): the page kept ÷ Compose 1.98 × peak memory, 1.56 ×
  after, 1.73 × processor; Chrome ÷ the page kept 1.01–1.05 ×. On an iPhone **nothing is measured**; what is known is
  against it: iOS reports the app's own memory limit, not the web content process's, which Apple does not document
  (*source*, memory-that-follows-the-device §1); Safari 27.2 on macOS runners received every frame exact, yet 31 of 72 reader points waited
  13.1–16.9 s and its check stopped at "the WebGL2 context was lost" (*measured*, virtual GPUs,
  [`safari-draws-the-release.md`](https://github.com/dary-dc/wt-pacs/blob/claude/safari-draws-release/docs/client/evidence/safari-draws-the-release.md), PR 787). Both are WebKit's, so they
  bind the page kept on iOS whatever carries its bytes (*theory*).
* **The copy across the local link.** Measured on Android only (above); on iOS the scheme's copies are counted, not
  timed (*WA* §5.2).
* **What each choice leaves to rewrite on the way back.** The network only: nothing in the page; the part is dropped.
  The decoders too: the page's WebAssembly path must be kept beside it anyway for the browser, so two decoders to keep.
  No page: the browser's client is a second client, and the way back is to it (routes-compared §2).
* **Pros** of the network only: one client; the smallest native code (the part, a link, a shell per system).
* **Cons:** the page's memory and processor (above); web views updated outside our release (routes-compared §7).
* **Refuted if** an iPhone kills or freezes the page kept at a study's peak, or the phone's memory ratio is far above the
  emulator's; then iOS goes to no page, or waits for WebKit.

## 5. What we lose

* **Installing and updating.** A reader installs an app; every fix ships through two stores' reviews. On iOS a page
  served from our server is "code which introduces or changes features" against App Store 2.5.2, and served from the
  bundle it is not (*source* and *theory*, routes-compared §5); 4.2 asks more than "a repackaged website", and 1.4.1
  gives medical apps "greater scrutiny" (*source*, there). Google Play: target API 36 from 2026-08-31 (*source*, there).
* **Computers.** Not asked: computers keep the browser and its re-dial (the app's goal, `README.md`).
* **Networks that block UDP.** "4.4% of clients are unable to use QUIC, meaning that QUIC or UDP is blocked or the
  path’s MTU is too small. Manual inspection showed that these users are commonly found in corporate networks" (*source*,
  Langley et al., SIGCOMM 2017 §7.2, video clients, November 2016: one count, old, not ours). The shipped page already
  falls back to its WebSocket (`client/transport/downloader.js`, `docs/transport/evidence/websocket-fallback.md`);
  inside the app that path still runs from the web view to the server over TCP (*theory*: not run in an app), so
  those readers are served with no native code. It is a second transport kept inside the app, not for a browser-only
  reader.
* **Two platforms** to build, sign and test; Kotlin and Swift, which nobody here has written; each web view's release
  retested (Android's every 6 weeks, routes-compared §7).
* **Refuted if** a store refuses the shell, or the readers are mostly on computers (the readers' devices: not yet counted).

## 6. The way back

* **What must hold.** The part speaks to the page through the page's existing carrier (the WebSocket client, or a
  scheme with the same bytes), so the page's transport is chosen by its transport file as today; the part keeps no
  state the page needs (the page's asks and cache stay the page's); the wire stays `docs/WIRE.md`'s, the native ALPN
  carrying the same streams. Then going back is a transport file naming WebTransport again, and the part's removal
  (*theory*).
* **The vendor signals that would start it:** a migration or network-change symbol in Chromium's
  `dedicated_web_transport_http3_client.cc`; in WebKit, a path, viability or better-path handler in its WebTransport
  session, or `multipathServiceType` set (connection-migration §6.4's list). A Chromium flag alone does not reach iOS.
* **Refuted if** the part grows a feature the page lacks (its own asks, its own cache): then the way back is a
  rewrite. That is the rule to keep while building it.

## The skeptic's case

**For staying in the browser.** The only wait measured is a lab page asking one frame at a time; a reader reads
forward, and frames held ahead may hide the whole switch with no app (candidate-discovery's family E, *WA* §6 trial 3,
not run). The browser can already re-dial on `change` in Chromium and could add a liveness ask for Safari
([`migrating-client.md`](../native/evidence/migrating-client.md) §D, *theory*). An app costs two stores, two languages,
a second release clock and, on one emulator, twice the memory, for a gain no phone has shown. **Answer:** this is the
strongest case, and it is why the recommendation is provisional: the phone sitting must run the browser with frames
held ahead as an arm. If it hides the switch at a reading pace, the app's case shrinks to jumps and the open.

**For a complete native app.** If we pay for two apps anyway, pay once: no web view means no WebKit memory limit to
guess, no WebGL2 freeze, half the memory and less processor (unreviewed, above), TLS and decoders in our process,
`client/native`'s Rust already holding a session, the plan, the decoders and the painter. **Answer:** every screen is
written again and a second client is kept beside the browser's, the browser still needed on computers; the way back
becomes a rewrite. It is the right answer on iOS if the iPhone sitting refutes §4.

## Owed on a phone (to the native phone plan's list)

1. The browser's viewer, frames held ahead, across Wi-Fi lost and back at a reading pace (the stay-in-the-browser arm).
2. A native part that notices, holds a ready connection on mobile, and re-dials on the OS's word, against migration with
   a keep-alive, on Wi-Fi lost with a frame half received (*NM* §5.3, with the keep-alive arm added).
3. The page kept in a WKWebView on one iPhone: peak memory and any kill at a study's fill, the WebGL2 paint at steps and
   jumps, a return after 30 s away.
4. The same three-way cost run (page kept, no page, Chrome) on one Android phone.
5. The page's WebSocket inside the app on a network that drops UDP.

## Sources fetched here (2026-12-24 UTC)

| source | where | sha256 (first 12) |
| --- | --- | --- |
| Chromium `159.0.8154.59` `net/quic/quic_chromium_client_session.cc`, `net/quic/quic_context.h` | chromium.googlesource.com, `?format=TEXT` | `829f8af76ce4`, `a6efb8f6292c` (the same files PR 577 and PR 588 read) |
| MDN browser-compat-data 8.1.14 (2026-12-17), `api.NetworkInformation.change_event` | unpkg.com `@mdn/browser-compat-data@8.1.14/data.json` | `d5cfd1af411c` |
| Langley et al., "The QUIC Transport Protocol: Design and Internet-Scale Deployment", SIGCOMM 2017 | static.googleusercontent.com, research.google.com `pubs/archive/46403.pdf` | `e0e622044a20` |

## Fixtures and limits

No device, emulator or server was run for this page. Every measured number is another page's, with its fixture there:
one Android phone (S23) for the browser's wait and the link's times; one Android 16 emulator on a CI runner for the
page's cost (unreviewed), behaviour and ratios only; network namespaces in one container for the arms; iOS simulators
and macOS runners for iOS and Safari, which no iPhone has confirmed. The UDP count is Google's video clients in 2016.
`.handover` for QUIC on iOS, `requiredInterfaceType` and a second `NWConnection` on iOS are untried.
