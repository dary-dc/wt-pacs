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
The phone's own switch is at most about 0.2 seconds of those (if mobile data carries packets the moment the phone
moves, which was not recorded); the rest is the browser noticing and opening anew. A native part can be told of the
change the moment the phone knows it, can keep mobile data up with a connection ready on it while Wi-Fi works (which
saves the phone's switch and the handshake), and can choose the network itself. How much that is worth depends on the
phone. On Android our page is told of a change, and since PR 873 it ends its re-dial's wait when a network arrives:
on one emulator the wait it adds at a Wi-Fi loss fell from about 1.1 seconds to 0.2–0.3 (behaviour only, *corrected
2026-12-25*: this said the dial was never timed). Against that page our own transport gained about 0.05–0.12 seconds
on the same emulator, and 0.7–2.8 seconds only when the web view kept a dead session, which the page's own dial on a
change takes back (PR 921, unreviewed). What is left to an Android app is the 0.2-second switch and a handshake of 0.20
to 0.57 seconds if mobile is held up with a ready connection, the choice of network, and migration's kept state, none
of it measured on a phone. Safari tells the page nothing, so on an iPhone an app gains the browser's noticing too: the whole wait less what
the app's own reconnect still takes (one round trip and the picture in flight sent again). Moving
the same connection to the new network ("migration"), the feature that started this line, keeps everything at the
switch: the server's list of asks, what it has half sent, the reader's place on a crowded server, and a picture half
downloaded (what it read ahead stays in the server's memory for a new connection too). A new connection loses the rest
and rebuilds it: a round trip to ask again, the half picture sent again whole, and a second place on the server, since
the old one keeps its place for 30 seconds; a crowded server makes it prove its address first, one more round trip
every time, and a full one refuses it, which a move can
never meet. A move's price: until the phone proves its new address the server sends one small packet, so a picture
waits two to three round trips, not one, which ties a native reconnect at best and is beaten by a connection held
ready unless a half picture is large; and on a new network the server restarts its speed estimate, as it does for a
new connection. When only the phone's port changes (its carrier's doing, not a move), QUIC clients survive already
(Chrome's measured on a lab relay, the others by the protocol), the browser included, and
since 2026-12-21 our server keeps an IPv4 phone's speed across it; native adds nothing there. A reconnect also
serves whatever file now has the series' name, refused by nothing; the page drops such pictures only where it has their
checksums. What rebuilding costs on a phone, and how often a full server would refuse it, is not measured (§1's table). 0-RTT, the fast reconnect, needs a server
change and saves at most a tenth of a second on a quiet server.

On Android, keeping our page inside the app keeps every line of today's client, and the page goes back to the
browser unchanged the day browsers move connections. On an iPhone it is the same page with one limit: served by the app
it cannot share memory with helper threads, so its decoders stay on one thread for good. Today's decoders are
single-threaded everywhere and today's client no longer refuses such a page, so nothing is lost today; a faster,
threaded decoder later would reach Safari and Android but not the iPhone app. Its price: on one Android emulator the
app with our page used about twice the memory and 1.7 times the processor of an app with no page (unreviewed; the same
as Chrome itself; *corrected 2026-12-26*: that app's network ran on the test computer, not in the app, so it is the
page's price without ours, and ours would add to it; *since 2026-12-27*: with ours in the app, on one S23, 1.33 × the memory and 1.83 × the processor of a small Compose trial, about Chrome's own, [`README.md`](README.md) §Results; the app a debug build beside the browser's release, so no verdict: *corrected 2026-12-28*, [`links-on-a-phone.md`](evidence/links-on-a-phone.md)), and on an iPhone nothing is measured at all: not its memory, not its decode time, not whether its
graphics freeze as Safari's did on test Macs; and no iPhone is at hand to measure it. We also take on two apps to
build, sign, review and update, and a language nobody here has written. Computers get no browser product either: how
they are served is a question of its own.

What native removes by itself is little: what the browser needs is also the way back to it, so it stays; what no
client uses today can go now, before native (§7). The native part needs one thing first: a raw connection does not
yet say which series it wants, so it cannot serve the deployment.

**The order, a recommendation (rewritten 2026-12-25 at the owner's word, [`README.md`](README.md)):** our own
transport is the point of an app, and the page that dials for itself is the baseline, not a route. The route wanted
first is our page kept whole over a native transport (this page's direction), its link weighed by its total; the
routes with no web page and the page keeping only its controls follow. On Android the page's own dial is now fast on
an emulator (above), so Android's own gain is under 0.8 seconds and the choice of network, and an Android part is
built mostly as the place to build and try the network part's Rust, shared with the iPhone, with a phone in hand: the
gain it is built for is the iPhone's. The owner has not decided to build it. Decide iOS only
once an iPhone is at hand: the page's memory, decode time and paint there, and a network change; until then iOS is
undecided. Build noticing, mobile held up with a ready connection, and a keep-alive first, and measure migration against them on
the phone: a move keeps the state a reconnect rebuilds, but no cost of rebuilding is priced on a phone yet (§1). Check once that the page's WebSocket still serves a network that blocks
UDP from inside the app.

## The table

| step | recommendation | how sure | the cheapest thing that would change it |
| --- | --- | --- | --- |
| 1 Why native | yes, for mobile held up with a connection ready on it, the choice of network, and noticing where the browser has no signal (iOS); on Android noticing gains only the page's dial's delay, tens of milliseconds since PR 873 on an emulator (*measured*, §1), so Android's whole gain is under about 0.8 s (*derived*, §1) and the choice of network; migration not first: it keeps what a reconnect rebuilds (the asks, one `R`; the half frame; a second admission place, which a full server refuses), at `[2R, 3R] + X(f)` until validated, a tie with a native re-dial at best, and a restarted window on a new network, none of it priced on a phone (§1, *corrected 2026-12-24*: said "migration is not the reason", then "one datagram" for the wait) | medium: every gain is theory; only the browser's wait is measured, on one phone | Android: the page's dial on `change` timed on the phone (fast on an emulator since PR 873): slow there, Android is built for its own gain; fast, as where the shared part is tried, for the iPhone's gain; both: the phone sitting of `native-migration.md` §5.3, where the browser with frames held ahead may already hide the switch |
| 2 What is ours | the part watches the OS, binds its sockets, sends first after a change (a keep-alive or an ask); QUIC does the rest | high on the source, low on the phone | a quinn client on a phone that moves by itself on a lost path |
| 3 0-RTT | not now, *provisional* at the open: at a reconnect worth 0 to one `R` on a quiet server, and migration and a ready connection leave it little; at the open on an address used before, one `R` for any frame, unweighed; needs three server changes and a client that keeps its ticket and token (*corrected 2026-12-24*: said "two server changes" and left the open out) | high at a reconnect (source and arithmetic); low at the open, whose wait on a phone and how often its address repeats are not measured | the open's wait on a phone split into handshake and transfer, on a network it used before; a crowded server, where it saves one `R` for every frame size |
| 4 Where native stops | Android: the network only, the page kept; iOS: the same, the page on one thread for good, **if** an iPhone runs it at an acceptable memory, decode time and paint, else decide again; undecided until an iPhone is at hand | Android medium, iOS low | the page in a WKWebView on one iPhone: peak memory, a jetsam, the single-threaded decode time against Safari's, the WebGL2 freeze |
| 5 What we lose | accept for phones; no browser product on computers either (their answer is its own question); a network that blocks UDP is no loss, one check | medium | a reviewer's reading of App Store 4.2 or 2.5.2 for our shell |
| 6 The way back | keep the part behind the page's existing carrier, so the browser's WebTransport returns by configuration | medium | a migration symbol in Chromium's WebTransport client or a path handler in WebKit's |
| 7 What native removes | little by itself: the browser's pieces are the way back; what is dead everywhere goes now (`--opening-ask`, `frame:N`, the recycle's byte trigger and its lab switch; `recycle()` stays for the network change's `"recycle"` arm and `end_stream` for the wake before *Lossless*, each asked by a run still owed: corrected 2026-12-24), the ask's address text defined once in `common/fod` and carried on raw QUIC as the first message | high on the code read, a list with no build | the owner closing the way back, which frees the HTTP/3 layer |

## 1. Why native at all

Each benefit apart; *WA* is [`ways-into-an-app.md`](evidence/ways-into-an-app.md), *NM* [`native-migration.md`](../native/evidence/native-migration.md). The formulas are *WA* §5.0's (for a frame over one datagram *NM* §4 puts a move at `[2R, 3R] + X(f)`, the table below): a re-dial `S + D + T + 2.1R + R + X(F)`, a move
`S + D + R + X(f)`. The one wait measured is the lab page's 1.6–2.7 s on Wi-Fi lost (*measured*, one Android phone,
[`candidate-discovery.md`](../native/evidence/candidate-discovery.md) §1); `R` on that phone's mobile path 49–111 ms.

| benefit | how it works | the platform, a library, or us | size in code | the browser today |
| --- | --- | --- | --- | --- |
| **noticing the change** | the OS tells the app: Android `NetworkCallback.onAvailable/onLost/onLosing` (*source*, [`native-migration.md`](../native/evidence/native-migration.md) §1); iOS `NWPathMonitor`, `betterPathUpdateHandler` (*source*, same §) | the platform | tens of lines a system (*theory*; the lab's Linux equivalent, `lab/switch-client/src/netlink.rs`, 102 lines, *counted*) | Chromium's page has `navigator.connection`'s `change` (Chrome 61, Chrome Android 38, WebView 50); Safari, Safari on iOS and Firefox: `"version_added": false` (*source*, MDN BCD 8.1.14); WebKit lists the "Network Information API" among "features we have decided to not yet implement due to fingerprinting, security, and other concerns, and where we do not yet see a path to resolving those concerns" (*source*, webkit.org/tracking-prevention; its bug 185697 open since 2018-05-16); the page otherwise learns when its bytes stop |
| **migration** | the same QUIC connection continues from the new address (RFC 9000 §9) | quinn moves on `Endpoint::rebind` (*source*, *NM* §2); `Network.framework` with `.handover` (*source*, WWDC22, *WA* §5.12; untried) | the lab's switch client holds the three modes in 1 560 lines of Rust (*counted*, `lab/switch-client/src` at `d567d6a38`, Linux) | no browser moves a WebTransport session ([`connection-migration.md`](../transport/evidence/connection-migration.md) §6.4) |
| **opening the new connection before the old dies** | on Wi-Fi back, dial on Wi-Fi, cancel mobile when ready (Apple's own advice, *WA* O25); on Wi-Fi lost, a connection already up on mobile | the platform keeps mobile up: `requestNetwork` for cellular, `Network.bindSocket` (*source*, *NM* §1); iOS: a second `NWConnection` with a required interface (*theory*: not read) | a second session object in the part (*theory*) | a page cannot choose a network for its WebTransport (*source*, candidate-discovery §The answer in short) |
| **0-RTT** | the first ask rides the reconnect's first flight | quinn has it; our server refuses it today | two server changes ([`reconnect-0rtt`](https://github.com/dary-dc/wt-pacs/blob/claude/reconnect-0rtt/docs/transport/evidence/reconnect-0rtt.md) §(d), PR 588) | forbidden for a WebTransport session (draft-17 §3.2, *source*, candidate-discovery §2) |
| **a keep-alive** | a PING every interval of silence; after a loss it leaves from the new address and moves the connection | quinn, one setting (*source*, [`quic-part-levers.md`](../native/evidence/quic-part-levers.md) §1.6) | one line | the WebTransport API has none (*source*, there) |
| **our own receive window** | the client sets how much the server may send ahead | quinn, one setting | one line | Chromium's grows to 16 MiB, binding only above 447 Mbit/s at 300 ms ([`quic-compared.md`](../native/quic-compared.md) §3.1, *derived*): nothing to gain on a phone's links (*theory*) |
| **the choice of network** | the part sends on mobile while Wi-Fi is the default, or refuses metered mobile for a fill | Android `bindSocket` (*source*); iOS `requiredInterfaceType` (*theory*: not read) | tens of lines (*theory*) | none |
| **both networks at once** | multipath QUIC's backup path (RFC 10069); Multipath TCP on iOS for the WebSocket leg | quinn: no, its fork `noq` (*NM* §2); iOS MPTCP with the server's support (*source*, *WA* §5.12); Android's kernel built without MPTCP (*source*, candidate-discovery) | a fork, or MPTCP on the server's socket | none |
| **memory signals** | the room left and a warning before a kill | iOS `os_proc_available_memory`, Android `onTrimMemory` (*source*, [`memory-that-follows-the-device.md`](https://github.com/dary-dc/wt-pacs/blob/claude/memory-budget-from-device/docs/native/evidence/memory-that-follows-the-device.md) §1) | the native client's rule, a design | none: a tab is killed with nothing seen (*measured*, 33 of 33 in one container, there) |

**What each way across a change keeps** (*corrected 2026-12-24*: this paragraph said the only thing migration adds is
a half-received frame, and that a port-only change resets the window on our server. The second was wrong since
2026-12-21, and the first left out the state on the server and on the wire.) The columns: (a) a **port-only change**, a
carrier's NAT rebinding, the phone not moving; (b) a **move** to another network (migration, native only); (c) a
**reconnect**, a new connection after the old one dies, as the browser does today; (d) a connection **opened early** on
the new network, the old still alive (Wi-Fi back); (e) one **held ready** on mobile before the change. *Kept*: the same
state goes on; *lost*: gone, rebuilt as the last column says; *restarted*: kept, from its initial value. *Theory* from
the line or the RFC sentence named, unless labelled.

| what exists at the change | (a) port only | (b) move | (c) reconnect | (d) opened early | (e) held ready | rebuilding it: round trips, bytes, code; what fails only then |
| --- | --- | --- | --- | --- | --- | --- |
| **server:** the session's asks held, up to `ASKS_AHEAD` 8 (`planner.rs`) | kept | kept | lost | lost | lost | the client asks again, one `R` once the new session is ready (`downloader.js`, [*NC*](../transport/evidence/network-change.md) §2); the code exists in the shipped client |
| **server:** frames read ahead, one for a fill, up to `TILE_SLOTS` 4 for tiles (`pipeline.rs`, `read_path.rs`) | kept | kept | the bytes kept in the host's page cache, the session's buffers and reads in flight lost | the same | the same | a fill's read-ahead is a hint, `posix_fadvise(…, POSIX_FADV_WILLNEED)` (`frame_store.rs` `advise_ahead`), and tile slots read through the page cache (no direct I/O in `server/src`), so the new session's reads find the bytes unless evicted; only the buffers are refilled, from memory; not priced (*corrected 2026-12-24*: said "read again from the store") |
| **server:** the bytes in the send buffer (quinn's `send_window`, 8 × 1 250 000 B by default, quinn-proto 0.11.19 `TransportConfig::default`) and the streams half sent | kept; what the old path lost QUIC sends again on the new one (RFC 9000 §13.3) | kept, the same | lost | lost, unless the old path finishes the frame in flight (17–25 ms, *measured*, behaviour only, [`migration-arms-emulated.md`](../native/evidence/migration-arms-emulated.md)) | lost | the frame sent again whole, `X(F)` against `X(f)`: the half already received crosses the link twice (*derived*); no row has a frame crossing a switch on a phone: not priced |
| **server:** the admission place, keyed by the address it came from (`admission.rs`; 256 in all, 16 an address, both guesses, [`WIRE.md`](../WIRE.md) §How many sessions a server admits) | kept | kept, counted under the old address | a second place: the old session's close cannot reach the server, so it holds its place to the idle timeout, "the minimum of the two advertised values" (RFC 9000 §10.1): 30 s, quinn's `max_idle_timeout` default and Chromium's measured advertisement alike ([`transport-idle-sessions.md`](../adr/transport-idle-sessions.md)); a native client sets its own, so a shorter one there shortens the double place (*corrected 2026-12-24*: gave quinn's default alone) | a second place, taken before the change | a second place for each reader at all times: at the 256 bound, half the readers (*derived*) | crowded (half a bound taken), the new dial is answered with a Retry, one more `R`, every time: an address token from an earlier connection would skip it, and this build sends none (quinn-proto 0.11.19 `config/mod.rs:533` `sent: if cfg!(feature = "bloom") { 2 } else { 0 }`, no `fastbloom` in `Cargo.lock`); at a bound it is refused (`CONNECTION_REFUSED`): **a full server refuses a reader it was serving**, the one failure a move cannot have |
| **server:** the sign-in | none: no session carries a credential (`server/src`) | — | — | — | — | if one is added, a single-use or short-lived credential in the URL would refuse the re-dial ([*NC*](../transport/evidence/network-change.md) §2); not built, not priced |
| **server:** the series the session opened, the file it holds open | kept: the file it opened | kept: the file it opened | re-found by name: the file now at the name | the file at the name at its own open | the file at the name at its own open, perhaps long before | a lookup, not priced. No changed series is refused today: any `?digest=` is refused, "A v1 bundle carries no digest, so any digest is a mismatch" (`series_tree.rs` `find`), and no client sends one; a replaced file is opened by its new identity (`file_id`), the asks made against the old metadata answered from it. The page notices only where the metadata carries digests: each frame's samples are hashed against the old metadata's XXH3-64 (`decoder.js`, from `cfg.digests`, `downloader.js:851`), a mismatch is decoded once more and, still wrong, marked "NOT EXACT … not shown" (`screen.js` `markOf`); an AV1 view has no digests and shows the new file's frames unchecked. **A changed file reaches the reader only through a new connection, unrefused** (*corrected 2026-12-24*: said such a series is refused `series changed`) |
| **server:** the congestion window, the RTT estimate, the path's MTU | **kept** for an IPv4 client (since 2026-12-21, patched `migrate()`, *measured* 5 of 5 on loopback and on a real `[::]` socket, [`port-only-change.md`](../transport/evidence/port-only-change.md)); restarted for an IPv6 client, quinn's choice, which RFC 9000 §9.4 allows | restarted: "MUST immediately reset the congestion controller and round-trip time estimator" (RFC 9000 §9.4); quinn's `PathData::new` also starts MTU discovery again (`PathData::from_previous`, used only for an IPv4 port-only change, keeps it) | restarted | restarted; warm only by what it carries before the change | restarted; idle, warmed by nothing but its keep-alive (*theory*) | slow start from the initial window (12 000 B under Cubic, *measured* there) and the initial RTT, 333 ms; on a phone's link: not priced |
| **wire:** packets sent and not received | sent again by QUIC on the new path | the same | lost | lost, unless the old path delivers them | lost | as the half-sent row |
| **wire:** asks sent and not answered | stay on their streams; the answers come on the new path | the same | lost | lost | lost | as the first row, one `R` |
| **client:** streams half received | kept | kept | lost | lost, unless the old path finishes | lost | as the half-sent row |
| **client:** tickets (a TLS ticket, an address token) | unused | unused | a TLS ticket resumes the handshake, saving the certificate's bytes and no round trip, and would carry 0-RTT, which our server refuses (§3); no address token: this build sends none (the admission row) | the same | the same | §3: at a reconnect 0-RTT is worth 0 to one `R`; with no token, a crowded server's Retry is paid at every reconnect (*corrected 2026-12-24*: said "used only for 0-RTT") |
| **client:** what it is owed, the frames it asked | kept | kept | kept: the downloader holds the list | kept | kept | the list every re-ask is made from |
| **the wait before data flows again** | for a frame over one datagram, `[2R, 3R] + X(f)` (*derived*, [*NM*](../native/evidence/native-migration.md) §4): until the new address is validated the server sends one datagram (§2), so the frame's last byte leaves after validation, `2R` for the server's lost data, `3R` for a lost ask whose ACK was not bundled; `R + X(f)` only for a frame inside one datagram (about 1.2 kB), which no fixture's is; a port-only change *measured* 44–49 ms on a lab relay, not a phone | `S_b + [2R, 3R] + X(f)`, the same rule (*NM* §4) | the browser's `T + 2.1R`, then the asks' round trip `R` before `X(F)`, and `2R`–`3R` for the transport file fetched before every re-dial (*NC* §2), plus one `R` for a Retry when crowded | `R + X(F)` for an ask, as on any connection; the handshake was paid before | `S` and the handshake saved: `R + X(F)` for the asks | (*corrected 2026-12-24*: (a) and (b) said about one `R`) |
| **code** | none: passive, every QUIC client (*measured* for Chromium on a lab relay, *theory* for the rest) | the native part's move (the lab's switch client holds three modes in 1 560 lines of Rust, *counted*) | none new: the shipped downloader re-dials and re-asks | a second session object, the OS's network binding (*theory*) | the same, and the keep-alive | |

**How often a port-only change comes, and whose gain it is.** No rate is sourced or measured: a NAT binding "can expire
after just thirty seconds of inactivity" (*source*, RFC 9308 §3.2, quoted in
[`network-change-ranking.md`](../transport/evidence/network-change-ranking.md) §2), and with the product's session open
Chromium pings every 15 s (*measured*, headless Chromium 141 on loopback,
[`transport-idle-sessions.md`](../adr/transport-idle-sessions.md) §What a real Chromium does), which keeps such a binding (*theory*); a phone's public
address changing within minutes (S8 there) is not split into port-only and new-address changes. Every QUIC client,
the browser's WebTransport included, already survives a port-only change by passive migration (*measured* for
Chromium on a lab relay, [`connection-migration.md`](../transport/evidence/connection-migration.md) §5; *theory* for the
rest: the rebinding is invisible to the client and handled by the server, RFC 9000 §9), and our server now keeps an
IPv4 client's window across it: **none of column (a) is native's gain.**

**So, in balance** (*theory*). A move keeps everything on the server, the wire and the client, and needs nothing
rebuilt: no second admission place, no refusal by a full server, no re-ask, no frame sent twice, and it keeps serving
the file it opened. Its price is one datagram until the new path is validated, so `[2R, 3R] + X(f)` for a frame over one
datagram (*NM* §4; a path probed before the move, RFC 9000 §9.1, would remove the wait, but quinn 0.11 probes nothing
first, *source*, *NM* §2) and, on a new network, a window, RTT and MTU that restart as a reconnect's do. *NM* §4 puts a
move against a bound native re-dial (`2R + X(F)`) at a tie at best and up to one `R` worse, gaining only the half frame
not sent again (*derived*); against a connection held ready (`R + X(F)`), it gains only where that half frame is worth
more than one to two `R` (*derived*). A reconnect, opened early or held ready or not, rebuilds the asks in one
`R` and the half frame in `X(F) − X(f)`, and it can fail where a move cannot: on a full server, on a credential if one
is ever added; it serves whatever file is now at the series' name, unrefused, which the page catches only where the
metadata carries digests. A connection held ready skips `S`'s attach and the handshake both, and costs every
reader a second admission place all the time. None of the rebuilding's costs or failures is priced on a phone.

* **Noticing, per platform, net of the browser's.** On Android the page already hears `change`. Since PR 873 it ends
  its re-dial's wait when a network arrives: the wait added at a Wi-Fi loss fell from 1121–1134 ms to 208–290 ms as
  built (0–249 and 188–253 ms in the two dialling arms; *measured*, one emulator, WebView 162, 8 rounds, behaviour only,
  [`redial-after-a-drop.md`](../transport/evidence/redial-after-a-drop.md) §5); PR 921 (unreviewed) dials on every
  change of type and removes `cfg.networkChange`. Against it our own transport gained about 0.05 s (a reconnect, a tie)
  and 0.08–0.12 s (reconnect and migrate, n = 8), and 0.7–2.8 s in the 3 of 16 losses where the web view kept a dead
  session, which the page's dial takes back (*measured*, emulator,
  [`native-gain-android.md`](evidence/native-gain-android.md)). On the S23 (Chrome Beta 161) the page heard the change
  37 ms (27–50) after the app did (*measured*, one evening, read from its rows). So native noticing on Android gains tens of milliseconds; on iOS it
  gains all of `D`, against nothing (*theory*; *corrected 2026-12-25*: said "that dial's delay at most, unmeasured").
* **Where the seconds are.** The OS's part of Wi-Fi lost, `S`, is "at most about 0.2 s of §5's 1.6–2.7 s, and the rest
  is the browser's noticing and re-dial" (*derived*, network-change §8, one S23, two evenings, "if mobile carries
  packets at the OS's move; that is not in the rows"). What removes `S` is
  **mobile held up**: *NM* §4 gives `S_b` (0 when mobile is already up, *theory*) to a bound re-dial and a bound move
  alike; a connection ready on it also skips the handshake (`T + 2.1R`).
* **Android's gain past noticing.** With the page's dial fast, as it now is on an emulator, what is left to a native part on Android is `S` and
  `T + 2.1R`: at most about 0.2 s (on the condition above) and 0.20–0.57 s (*WA* §5.0, one phone's `R` of 49–111 ms),
  so under about 0.8 s (*derived*), plus the choice of network, unpriced. With the dial slow, add its delay over `D_os`.
  On iOS the gain is the browser's wait less a ready native connection's `D_os + R + X(F)` (*theory*, *WA* §5.0's terms).
* **Pros.** Noticing removes `D`, the page's wait for its bytes to stop, on iOS; mobile held up removes `S`; both work
  whether the connection moves or not (*theory*, *NM* §4).
* **Cons.** Each is new code on two systems; keeping mobile up "may cause the cellular radio to consume additional
  power" (*source*, *NM* §1); none is measured on a phone.
* **Known.** Measured: the browser's 1.6–2.7 s on one phone; the emulated arms' behaviour. Source: each platform signal
  above. Theory: every gain.
* **Refuted if** the phone sitting finds a native re-dial on the OS's word no faster than the browser's re-dial, or the
  browser's viewer with frames held ahead (candidate-discovery's family E) hides the switch at a reading pace; for
  Android's noticing alone, if the page's dial on `change` fires within a round trip of the OS's move.
* **Android first** rests on what Android has, not on noticing: every piece documented (§1's sources), the link and the
  browser's wait measured on a phone at hand, the shell run on an emulator; iOS has a simulator's trials and no device.
  The dial's timing decided why it is built: it is fast on an emulator (above), so Android is where the network part's
  Rust, shared with iOS (§4), is built and tried with a phone in hand, the gain it is built for being the iPhone's (*our
  reading*); a phone's timing of the page's dial can still turn it.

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
* **Cons.** The first packet is easy to forget (the 78 of 80); a move to a new network resets the server's window, RTT and MTU; a port-only change keeps an IPv4 client's (§1, *corrected 2026-12-24*: said every move resets it).
* **Refuted if** a quinn client on a phone moves by itself on a lost path with no ask or keep-alive (the route alone
  carrying it), which the emulated run did not show: its client with no keep-alive moved at its next ask only, and in a fill never
  (78 of 80, there).

## 3. 0-RTT

All from [`reconnect-0rtt`](https://github.com/dary-dc/wt-pacs/blob/claude/reconnect-0rtt/docs/transport/evidence/reconnect-0rtt.md)
(PR 588, reviewed, at `d90d0e217`), not repeated.

* **What it saves.** At the open with no token valid for its address: one `R` when the first answer fits the unvalidated
  budget (≈ 3.3 KB), otherwise nearly nothing, because our frames are larger. **At the open on an address the app used
  before** (*corrected 2026-12-24*: this said "At the open: one `R` when the first answer fits …, otherwise nearly
  nothing", leaving this case out): with a token valid for that IP, one `R` whatever the frame's size, 33–111 ms on the
  12-10 rows' paths (*derived*; there §(a), "0-RTT request with a token valid for this IP | 1, no cap", *theory*). At a
  reconnect on a quiet server, ≈ 0 for the phone's frames, 49–111 ms with an address token for the new network; on a
  crowded server (past half its admission bound) one `R` for any frame, two with a token (*derived*, there §(e)). One
  `R` is 2–7 % of the measured re-dial's wait at Wi-Fi lost (*derived*: 49 / 2 668, 111 / 1 625); back to Wi-Fi the
  reader's 251–647 ms is not a re-dial's wait, the old session serving until about 1 s before the new was ready, so no
  share is given there (`network-change.md` §5's table).
* **What decides it at the open.** How often a reader opens on an address it used before with its ticket and token still
  held, and what share of the open's wait one `R` is on a phone. Neither is measured: no native open has been timed on a
  phone (the cold open measured, `docs/ingest/metadata-draft.md`, is headless Chromium's). In theory the open's first byte
  waits `2R` (`docs/native/quic-compared.md` §8.1: `T_first = H × RTT + RTT + T_xfer`), so one `R` is at most half the
  wait to the first byte and less of the wait to the whole frame. "Not now" stands at the open, *provisional* on both.
* **What the server must change.** Three things: early data in its tickets (`max_early_data_size = u32::MAX`),
  `into_0rtt()` on the native ALPN only, and the `bloom` feature for address tokens (there §(d)), the last the one the
  open on a used address needs, for without a token the answer is capped at the budget; today it refuses 0-RTT
  (*source*, *NM* §2). **The client's half:** one `quinn::ClientConfig` kept across dials. Its ticket (stateful, valid
  24 h, there §(d)) and its tokens (two per server name, each used once, valid two weeks and only from the IP they were
  issued to: quinn-proto 0.11.19 `token.rs:166–180`, `config/mod.rs:531`, `token_memory_cache.rs:42`) are held in memory,
  so an app whose process ended holds neither unless it persists both (`ClientConfig::token_store` and rustls's
  `ClientSessionStore`; *theory*, not built), and the server's stateful tickets end with its process.
* **Replay.** Every ask is a read: a replay costs up to the send window of frames read from disk and held (10 MB by
  quinn's default, `8 * STREAM_RWND`, `config/transport.rs:379`; writes are taken to `write_limit`,
  `connection/streams/state.rs:841–845`) until the handshake times out (30 s), no more than any dial on the native ALPN,
  which serves a client with no credential, can cause (*corrected 2026-12-24*: this said "a disk read and at most three
  times its bytes, then dies with the handshake"); a WebTransport CONNECT or anything with a credential must wait for the handshake (there §(c), *theory*
  on the RFCs' rules).
* **What is left once the connection migrates.** None: a moved connection is not a new one. With a ready connection
  on the other network, none either: the dial ended before the ask (there §(e), *theory*). A re-dial on the OS's word
  with a frame owed is the case 0-RTT addresses, and there it is ≈ 0: the frame waiting is over 12 000 B against a
  budget of ≈ 3.3 KB, the sitting's server is quiet, and the tokens kept were issued on the path just lost, valid for no
  address of the new network (there §(a), §(e), *theory*).
* **Refuted if** the phone's reconnects run past half the admission bound often enough to matter, or if opens on an
  address used before are common and one `R` is a large share of their wait on a phone.

## 4. Where native stops, Android and iOS apart

The ways, their links and their trials: *WA* §5, [`routes-compared.md`](evidence/routes-compared.md) §1–§3; every route by every channel, and what that moves in the order: [`routes-by-channel.md`](evidence/routes-by-channel.md) (*theory*).

| | the network only, the page kept | the decoders too | no page at all |
| --- | --- | --- | --- |
| **Android** | a part and a link (*WA* §5.1–5.4); the message port: 3.52 ms a paced frame, 59.0 ms a 34 MB fill, the scheme 10.98 and 299.5 ms, against the network's 53–65 ms and 6.9–8.4 s (*measured*, one S23, WebView 159, *WA* §5.13): the link does not bind | the decoders' bytes cross the link twice, compressed out and decoded back: more copies of larger bytes (*theory*); the page's WebAssembly decoders already run in the web view | a second client: Compose ~1 200 lines written, every screen (*WA*); the paint again on wgpu |
| **iOS** | the scheme handler streams to the page (from iOS 11, run on the simulator); the page on the app's scheme is never cross-origin isolated, and the https page that is cannot reach the app: "either the relay or shared memory, not both" (*measured*, simulator, [`ios-shell.md`](../native/evidence/ios-shell.md)), so the page kept runs its decoders on one thread for good; today's client starts without isolation (`ad333f40f`, [`isolation-need.md`](../client/evidence/isolation-need.md)) and opens its decoder with one thread, so nothing changes today; the decoders ran exact single-threaded on iOS 18.6 and 26.2 simulators (*WA*) | as Android; Swift to Rust adds a binding | as Android; every screen in Swift or a shared toolkit (*WA* §5.7–5.11) |

* **The page's cost in memory and processor** (*measured*, **unreviewed**, `claude/app-client-cost`, run 51510052099,
  one Android 16 emulator, software paint, one 56-frame series): the page kept ÷ Compose 1.98 × peak memory, 1.56 ×
  after (1.90 × and 1.49 × recomputed 2026-12-25 with other apps' processes out, [`client-cost-emulated.md`](evidence/client-cost-emulated.md) §Recomputed), 1.73 × processor; Chrome ÷ the page kept 1.01–1.05 ×. *Corrected 2026-12-26*: that arm held no QUIC client (a relay
  on the runner did its QUIC, `client-cost-emulated.md` §The arms), so these are the page's cost, not this column's;
  with our QUIC in the app they would be at or above them (*theory*). *Since 2026-12-27*, with it in the app on one S23: 1.33 × Compose's peak memory and 1.83 × its processor, Chrome's 1.11 × and 0.95 × the app's at the fill's end (*measured*, one S23, WebView 159, [`README.md`](README.md) §Results, A's cost on an Android phone). On an iPhone **nothing is measured**; what is known is
  against it: iOS reports the app's own memory limit, not the web content process's, which Apple does not document
  (*source*, memory-that-follows-the-device §1) and WebKit's code ends at 2 GB on an iPhone (*read*, `route-a-downsides.md` §1,
  *corrected 2026-12-27*); Safari 27.2 on macOS runners received every frame exact, yet 31 of 72 reader points waited
  13.1–16.9 s and its check stopped at "the WebGL2 context was lost" (*measured*, virtual GPUs,
  [`safari-draws-the-release.md`](https://github.com/dary-dc/wt-pacs/blob/claude/safari-draws-release/docs/client/evidence/safari-draws-the-release.md), PR 787). Both are WebKit's, so they
  bind the page kept on iOS whatever carries its bytes (*theory*); the second is mended by PR 796's bitmap hand-off,
  which never held on those runners and does not make the call that held (*measured*, *read*, *corrected 2026-12-26*:
  [`page-paint-on-iphone.md`](evidence/page-paint-on-iphone.md)). Those are runners' behaviour only, no reader's
  time. The decode time on one thread on an iPhone is not measured either; Safari on the same phone could isolate an
  https page and run a threaded decoder the app's page cannot, the day one ships (*theory*). **No iPhone is at hand**,
  so iOS stays undecided until one is.
* **The copy across the local link.** Measured on Android only (above); on iOS the scheme's copies are counted, not
  timed (*WA* §5.2).
* **What each choice leaves to rewrite on the way back.** The network only: nothing in the page on Android; on iOS
  nothing today, but a threaded decoder built meanwhile is the browser's only; the part is dropped.
  The decoders too: the page's WebAssembly path must be kept beside it anyway for the browser, so two decoders to keep.
  No page: the browser's client is a second client, and the way back is to it (routes-compared §2).
* **Pros** of the network only: one client; the smallest native code (the part, a link, a shell per system).
* **Cons:** the page's memory and processor (above); web views updated outside our release (routes-compared §7).
* **Refuted if** an iPhone kills or freezes the page kept at a study's peak, decodes too slowly on one thread for a
  reading pace, or the phone's memory ratio is far above the emulator's (on one S23 it is below it: 1.33 × against 1.90 ×, *measured*, above); then iOS goes to no page, or waits for WebKit.

## 5. What we lose

* **Installing and updating.** A reader installs an app; every fix ships through two stores' reviews. On iOS a page
  served from our server is "code which introduces or changes features" against App Store 2.5.2, and served from the
  bundle it is not (*source* and *theory*, routes-compared §5); 4.2 asks more than "a repackaged website", and 1.4.1
  gives medical apps "greater scrutiny" (*source*, there). Google Play: target API 36 from 2026-08-31 (*source*, there).
* **Computers.** In the direction under study there is no product for a browser alone, on a computer either; how a
  reader on a computer is served is its own question (open, not answered here).
* **Two platforms** to build, sign and test; Kotlin and Swift, which nobody here has written; each web view's release
  retested (Android's every 6 weeks, routes-compared §7).
* **Refuted if** a store refuses the shell, or the readers are mostly on computers (the readers' devices: not yet counted).

**Not a loss: networks that block UDP.** "4.4% of clients are unable to use QUIC, meaning that QUIC or UDP is blocked or
the path’s MTU is too small. Manual inspection showed that these users are commonly found in corporate networks"
(*source*, Langley et al., SIGCOMM 2017 §7.2, video clients, November 2016: one count, old, not ours). The page falls
back to its WebSocket today (`client/transport/downloader.js`, `docs/transport/evidence/websocket-fallback.md`) and is
the same page inside the app, where that path runs from the web view to the server over TCP (*theory*: not run in an
app). One check, owed item 6.

## 6. The way back

* **What must hold.** The part speaks to the page through the page's existing carrier (the WebSocket client, or a
  scheme with the same bytes), so the page's transport is chosen by its transport file as today; the part keeps no
  state the page needs (the page's asks and cache stay the page's); the wire stays `docs/WIRE.md`'s, the native ALPN
  carrying the same streams. Then going back is a transport file naming WebTransport again, and the part's removal
  (*theory*). On iOS the page kept is the app-served page with its decoders on one thread (§4); going back to Safari
  lifts that limit, it does not add one.
* **The vendor signals that would start it:** a migration or network-change symbol in Chromium's
  `dedicated_web_transport_http3_client.cc`; in WebKit, a path, viability or better-path handler in its WebTransport
  session, or `multipathServiceType` set (connection-migration §6.4's list). Apple asks an app to opt in: "To opt in,
  set the multipathServiceType property to .handover on your URLSession configuration, or on your NWParameters"
  (*source*, WWDC22 10078). No official sentence was found that Safari itself does not: that is read from WebKit's
  source and the runs on macOS (*our reading*). A Chromium flag alone does not reach iOS.
* **Refuted if** the part grows a feature the page lacks (its own asks, its own cache): then the way back is a
  rewrite. That is the rule to keep while building it.

## 7. What native removes, and when

*Added 2026-12-24 at the owner's word: what is removed when, so that native makes the product smaller and not a second
product beside the first. A list, no code; every line count is **read** at `a241c0f99` (code lines, tests apart), every
"when" is **theory** on the code read.* Three things can still use a piece once the part exists: **the app's page**,
which reaches the part across the local link with the page's WebSocket session or a scheme with its bytes (§6), as
`lab/loopback-relay` does today, "each one relayed onto its own raw QUIC session"; **the page's WebSocket fallback
inside the app**, which dials the server itself over TCP (§5); and **the released web viewer**, WebTransport in a
browser, until it is retired. The way back (§6) is the web viewer returning when browsers move a session.

**What native lacks first, found reading.** A raw QUIC session names no series: `serve_raw` reads `store_for("")`
(`server.rs:417–419`), so under `--root`, which the deployment runs (its transport file's `wt_url` ends `/id/…`,
`deploy/README.md` §The checks from outside), every raw session is refused `bad series name`. And `client/native` trusts only a pinned
hash (`cert_hash`, `transport.rs:43–51`), while the deployment's certificate is a real one with `"cert_sha256": ""`
(there). So before the part serves a reader it needs the session's **address** and the system's trust store; the
address is where the opening ask's one definition belongs.

**The opening ask: one definition.** Today the ask has one message, `stream_frames {from, to}` (`common/fod`, its
TypeScript copy `wire.ts`), and a second, private text for the address, `fill:A-B`, read in two places and written in
two (corrected 2026-12-24: it said three; the lab writes it twice more, `lab/window-harness`'s `cold_fill.rs:110` and
`first_ask.rs:162`, and the TypeScript test stub reads it, `client/transport/ts/test/stub.ts:40`): the server's `parse_opening_ask` (`server.rs:479–493`, 15 lines), the relay's `opening_ask`
(`main.rs:158–175`, 18 lines), the TypeScript `openingAskUrl` (`frame-session.ts:444–446`) and the WASM
`opening_ask_url` (`session.rs:443–446`). The two readers **have already drifted**: the server retired `frame:N` on
2026-12-22 (§The opening ask in `docs/WIRE.md`), and the relay still turns `ask=frame:7` into a `request_frame`, its
test asserting it. **The form proposed:** the address is one string, the path with its `digest=` and `ask=`, read by
one server function on every carrier: in the CONNECT's path (WebTransport), on the upgrade's URL (WebSocket), and on
raw QUIC as the first message, one new FoD message holding that string as the page wrote it. The address's `fill:A-B`
is defined once in `common/fod`, beside `StreamFrames`, as that message's text (one parse, one print, a round-trip test;
`wire.ts` its TypeScript copy as for the JSON). The part copies the page's address and parses nothing; the relay's
reader goes. A `stream_frames` after the address is an ordinary ask that replaces the opening one, as today on
WebTransport, so no carrier has a second way to open. Why the address at all: in a browser the opening ask is worth −1.13 round trips to a fill's first frame (*measured*,
headless Chromium at 40, 80 and 160 ms, `docs/ARCHITECTURE.md` §The opening ask); on raw QUIC the first message rides the first 1-RTT flight, and a cold fill's
first frame tied (+0.6 and +1.1 ms, inside the A/A, *measured*, loopback, [`native-client-wire-parity.md`](../client/evidence/native-client-wire-parity.md)).
**Ruled out:** an address with no ask on raw QUIC and `stream_frames` as its opening (two readers of the open, by
carrier); and the ask's JSON in the URL (a third text of one message).

| piece | lines (read) | still used, once the part exists, by | lets it go | the way back wants it | when |
| --- | --- | --- | --- | --- | --- |
| `?ask=` read from the address | server 15, relay 18, two builders 3–4 each | all three carriers, raw QUIC by the address message | — | yes | **kept** as the one definition; the relay's reader and `frame:N` go **now**; `--opening-ask` (default on; no script passes `false`, read) goes **now**, its bare callers edited with it (named 2026-12-24): `lab/page-open/run.mjs:209`, `lab/scripts/first_ask_cells.sh` (lines 211, 226, 255, 256, 292, 293), the doc line `lab/window-harness/src/bin/first_ask.rs:33`, and the server's tests, whose fixtures set `opening_ask: false` (`server.rs:626`, `844`) and whose parse test passes `--opening-ask false` (`main.rs:98–99`); the gate runs none of the lab's |
| `ControlStream::Coming`, the control stream awaited behind an opening ask | `link.rs` 5, the opening arm of `handle_incoming` 11 | WebTransport only: on raw QUIC the address arrives on the control stream itself, and a WebSocket has one socket | the web viewer retired and the way back given up | yes | with the HTTP/3 layer |
| the transport file's certificate hash, minted every start and followed after a restart | `cert_sha256_hex` 13, `followTransportFile` 10 and 3 more in `openSession`, `server-start.sh`'s mint and timed restart | the lab and every dev server (self-signed, pinned through `serverCertificateHashes`, ≤ 14 days); not the deployment, whose hash is `""` | — | yes, for any self-signed server | **kept**, one rule for every client: a hash pins, an empty one trusts the system's store; the part gets that rule, not a second one |
| the HTTP/3 session layer | the patched `wtransport` (140 patch lines), `handle_incoming`'s CONNECT path 49, the `WebTransport` arms of `QuicSession` and `QuicSend` about 8, the `Origin` rule's 64 (`origin.rs`, which stays for the WebSocket); the TypeScript `session.ts` 124 | the web viewer only: the app's page reaches the part, the part raw QUIC | the web viewer retired **and** the way back given up | **yes, all of it**: §6's way back is a transport file naming WebTransport again | **not** at native; at the web viewer's retirement only if the owner closes the way back |
| `--raw-quic`, the native ALPN off by default | the flag and its branch, about 5 | — | the part shipped | — | at native: on always, the flag gone |
| the lab's switches for a browser | `--stall-after-bytes` (WebKit bug 319818's shape) and `--hold-sessions` (a CONNECT never answered); `lab/session-survival`'s phone switch rig | `--stall-after-bytes`: `lab/session-survival/recycle_cells.sh:71`, its `reactive`, `proactive` and `late` cells (`reactive` is the page's stall watch against a server that stops sending), and the evidence they made (`docs/ARCHITECTURE.md` §Recycling before the stall); the server's test (`server.rs:2315–2325`), its parse tests (`main.rs:135`, `162`, `170`), the absence check (`server/scripts/check_telemetry_absent.sh:42–44`) and the context line of `lab/disk-access-bench/arms/*.patch`. `--hold-sessions`: the server's test (`server.rs:2288–2295`). Not the contract suite, which fakes the server (corrected 2026-12-24). The rig: the browser arm still owed on a phone (Owed item 1) | the byte trigger gone (next row) for the first, `recycle_cells.sh` and its cells retired with it; the browser's phone arms run for the rig | the rig, yes | `--stall-after-bytes` **now** with the recycle; `--hold-sessions` and the rig kept: the page dials on every carrier |
| the page's recycle before a stall (`recycleAtBytes`) | its trigger 1 (`downloader.js:280`), its key in `consumer.js` 1, the lab page's `recycle=N` 3; `recycle`, `startRecycle` 13 are **kept** (corrected 2026-12-24) | the trigger: nothing in the product, no page sets it (read: `client/viewer`, `client/view`); the clauses `aSessionNearItsBudgetIsReplaced` and `aRecycledSessionTakesTheOwedAsk` (`dispatch-rig.ts:1653`, `1917`); `recycle()` itself: the network change's `"recycle"` arm (`downloader.js:708`, `lab/session-survival/page.js:29–30`), which the smallest trial of [`frames-over-http3.md`](../transport/evidence/frames-over-http3.md) runs as `built&change=recycle` and [`network-change.md`](../transport/evidence/network-change.md) §6's measurement 3 asks for, both owed, so that arm does not go with the trigger. The stall it answers is no longer "not reproduced": Safari 27.2 stalled on two macOS runners, on macOS 15 after 7 frames a session "whatever their size", which "no `recycleAtBytes` prevents" (*measured*, loopback, [`safari-session.md`](../transport/evidence/safari-session.md) §Rerun); on macOS 26 once, byte-bound, "not established"; an iPhone's is open | — | a recycle by frames, if the owner wants one for WebKit (that page's open question), reuses the kept `recycle()`; a byte trigger only if an iPhone stalls by bytes | the trigger, its key, the lab page's `recycle=N`, both clauses and `--stall-after-bytes` **now**; the clauses' claims on `recycle()` that `downloader.test.mjs`'s change tests lack (the owed ask re-asked on the new session, nothing that arrived asked twice) move there, on a `change`; `recycle()` with the change arm |
| `end_stream` | `FodMsg::EndStream`, `Command::EndStream` and its planner arm, `endStream()` in both browser clients (4, and 7 + 4 in the WASM one), `wire.ts` 1; its receivers and asserts (named 2026-12-24): `client/telemetry/parse.ts:35–36` parses it, `lab/htj2k-transports/fetch-session.ts:63` answers it, the server's test `end_stream_stops_a_fill_on_the_wire` (`server.rs:2920–2950`) and the planner's, the contract's clauses (`client/contract/clauses.ts:25`, `126–158`, `372–377`; the check at `135`), and stubs in `client/transport/downloader.test.mjs` (16 lines), `client/view/window.test.mjs:44` and `lab/proposals/r3_arm.test.mjs:26` | **no product client sends it**: the downloader never calls `endStream()` (read), nor does `client/native`; a fill ends at any other message. **One lab arm sends it** (found 2026-12-24): the wake before *Lossless*, `lab/proposals/r3_arm.sh:24`, which patches the downloader to call `session?.endStream()` as a radio wake; its phone run is owed ([`wake-before-lossless.md`](../client/evidence/wake-before-lossless.md) §Verdict, `docs/client/design.md` Open), and `docs/surface-census.md` holds `end_stream` until "that wake is run or dropped" | that wake's phone run, or the owner dropping it | no | **not now** (corrected 2026-12-24: it said now): at that run, refused by name as `end_session` was on 2026-12-22, unless the wake is adopted, which keeps it as the wake's message |
| `end_session` | 0 on the wire since 2026-12-22; `Command::EndSession` is the peer's goodbye on every carrier | every carrier | — | — | nothing left to remove |
| the second session for the exact series (`connectExact`) | its own downloader and session, one per pair | every carrier: a session names one series in its address, which native does not change; in the app it is a second raw connection for the part to keep alive and move (*theory*) | a session that names a series per ask, a wire change [`one-downloader.md`](../client/evidence/one-downloader.md) (b) judged worth a trial only if the two-session levers leave the press slow | yes | **kept** |
| the page's re-dial and its timers (`deadlines`: `stallMs` 3 s, `redialMs` 1 s, `tries` 6, `dialMs` 5 s; `watch`, `lost`, `resume` 46) | as listed | the web viewer; the page's WebSocket fallback in the app; and the local link, below | — | yes | **kept, as the one re-dialer** |
| the page's WebSocket fallback and its memory of failed hosts | `dialEither`, `probe` and the IndexedDB store 53 | the web viewer; inside the app, a network that blocks UDP (§5) | the part carrying TCP itself, which would be a second fallback beside the page's | yes | **kept in the page**; the part has none |
| the page's dial on `change` (`cfg.networkChange`) | `networkChanged` 10 and two flags, `"redial"` and `"recycle"` (the second is `recycle()`, above) | the lab: Owed item 4 times `"redial"` on Android; `"recycle"`, the trial and measurement named in the recycle's row | Owed item 4 run and those two run or dropped; in the app the part notices instead | no | after Owed item 4 and those runs (corrected 2026-12-24) |
| the WASM browser client | `client/transport/wasm` 869 lines of Rust and its adapter | the web viewer, when the transport file names `wasm`; the default is `ts` (`client/viewer/head.js`) | — | no: one browser client is enough | not native's question; a second client of one wire, so a candidate on its own, the owner's |

**One re-dialer, the page's.** If the part also re-dialled on its own, the page's stall watch would fire at 3 s of
the part's silence and re-dial the part on top of it: two re-dialers, each re-asking (*theory*). The simplest part has
no re-dial of its own and keeps no state the page needs (§6's rule): it notices, binds, holds mobile ready and keeps
alive; when it cannot move a connection it closes the page's local session, and the page's `resume` re-dials it at
once and re-asks exactly what is owed, which the part carries on a fresh connection (or the one held ready). So the
page's timers stay as they are, and the part gets none but its keep-alive.

**The order.** *Now*, before native and whatever the owner decides about it: the recycle's byte trigger with
`--stall-after-bytes`, `recycle_cells.sh` and both clauses, `recycle()` kept for the change arm; `--opening-ask` and its bare callers; `frame:N` in the server's reader and the relay's; the ask's
address text moved into `common/fod`. Each is a removal, so each waits for the owner's yes. *At native:* the address
message on raw QUIC, `--raw-quic` on always, the trust-store rule in the part, and the app's page origin listed with
`--allow-origin` for its WebSocket fallback, since a page the app serves is not on the host it dials and the default
rule refuses it (*theory* from `docs/WIRE.md` §Which pages may dial; not run). *At the wake before* Lossless *run or dropped:* `end_stream`.
*After Owed item 4 and the change arm's runs:* the page's dial on `change`, and `recycle()` with it unless a WebKit recycle by frames keeps it. *At the web viewer's retirement:* nothing, unless the owner closes the way back; then the HTTP/3 layer,
`ControlStream::Coming`, the TypeScript WebTransport client, about 190 lines, and the patched crate.
**What this says plainly:** native removes little by itself. The browser pieces are dead inside the app but are the
way back, so the product gets smaller only by what is dead everywhere today (the *now* list) or by giving the way back up.

## The skeptic's case

**For staying in the browser.** The only wait measured is a lab page asking one frame at a time; a reader reads
forward, and frames held ahead may hide the whole switch with no app (candidate-discovery's family E, *WA* §6 trial 3,
not run). The browser can already re-dial on `change` in Chromium and could add a liveness ask for Safari
([`migrating-client.md`](../native/evidence/migrating-client.md) §D, *theory*). An app costs two stores, two languages,
a second release clock and, on one emulator, twice the memory (the page's alone: that arm's QUIC ran off the device,
*corrected 2026-12-26*; on one S23 with ours in the app, 1.33 ×, *since 2026-12-27*, §4), for a gain no phone has shown. **Answer:** this is the
strongest case, and it is why the recommendation is provisional: the phone sitting must run the browser with frames
held ahead as an arm. If it hides the switch at a reading pace, the app's case shrinks to jumps and the open.

**For a complete native app.** If we pay for two apps anyway, pay once: no web view means no WebKit memory limit to
guess, no WebGL2 freeze, half the memory and less processor (unreviewed, above; on one S23, 0.75 × the memory and 0.55 × the processor of the app with our page and our QUIC, *since 2026-12-27*, §4), TLS and decoders in our process,
`client/native`'s Rust already holding a session, the plan, the decoders and the painter. **Answer:** every screen is
written again and a second client is kept beside the page, which is still the way back to the browser; the way back
becomes a rewrite. It is the right answer on iOS if the iPhone sitting refutes §4.

## Owed on a phone (to the native phone plan's list)

1. The browser's viewer, frames held ahead, across Wi-Fi lost and back at a reading pace (the stay-in-the-browser arm).
2. A native part that notices, holds a ready connection on mobile, and re-dials on the OS's word, against migration with
   a keep-alive, on Wi-Fi lost with a frame half received (*NM* §5.3, with the keep-alive arm added).
3. The page kept in a WKWebView on one iPhone: peak memory and any kill at a study's fill, the single-threaded decode
   time a frame against Safari's on the same phone, the WebGL2 paint at steps and jumps, a return after 30 s away. No
   iPhone is at hand: iOS waits on one. A borrowed iPhone or Mac is not a way open to us (the owner, 2026-12-25; *corrected*: said one meets every need at $0); no let phone was found to read the web
   process's memory or to return the app's own files; a used iPhone 11 is about $170; AWS Device Farm's free trial may give part, once its console lists an iPhone on iOS 26 or 27 and the kit logs to the device log (corrected 2026-12-25) ([`iphone-by-the-minute.md`](evidence/iphone-by-the-minute.md), *source*, nothing tried).
4. The page's dial on `change` (PR 873, and PR 921's dial on every change of type) on the Android phone: the wait it
   gives on Wi-Fi lost and at Wi-Fi's return. Fast on one emulator (§1); a phone's timing confirms or turns why the
   Android part is built.
5. The same three-way cost run (page kept, no page, Chrome) on one Android phone.
6. The page's WebSocket inside the app on a network that drops UDP (one check).
7. The open's wait on a phone split into handshake and transfer, on a Wi-Fi it used before, and how often readers open
   again on such an address with the app's stores alive: whether 0-RTT with address tokens is built for the open (§3).

## Sources fetched here (2026-12-24 UTC)

| source | where | sha256 (first 12) |
| --- | --- | --- |
| Chromium `159.0.8154.59` `net/quic/quic_chromium_client_session.cc`, `net/quic/quic_context.h` | chromium.googlesource.com, `?format=TEXT` | `829f8af76ce4`, `a6efb8f6292c` (the same files PR 577 and PR 588 read) |
| MDN browser-compat-data 8.1.14 (2026-12-17), `api.NetworkInformation.change_event` | unpkg.com `@mdn/browser-compat-data@8.1.14/data.json` | `d5cfd1af411c` |
| Langley et al., "The QUIC Transport Protocol: Design and Internet-Scale Deployment", SIGCOMM 2017 | static.googleusercontent.com, research.google.com `pubs/archive/46403.pdf` | `e0e622044a20` |
| WebKit, "Tracking Prevention in WebKit" | `https://webkit.org/tracking-prevention/`, and its bug 185697 ("Implement Network Information API", status NEW, reported 2018-05-16) | `bf1b8606feb2` |
| Apple, WWDC22 session 10078 "Reduce networking delays for a more responsive app": "To opt in, set the multipathServiceType property to .handover on your URLSession configuration, or on your NWParameters." | `https://developer.apple.com/videos/play/wwdc2022/10078/` | `6fddcaa76327` |
| quinn-proto 0.11.19 (unpatched), `src/config/transport.rs` `TransportConfig::default` (`max_idle_timeout: Some(VarInt(30_000))`, `send_window: (8 * STREAM_RWND).into()`, `STREAM_RWND` 1 250 000 B), `src/connection/mod.rs` `migrate()`, `src/connection/paths.rs` `PathData::from_previous` (`mtud: prev.mtud.clone()`) | `static.crates.io/crates/quinn-proto/quinn-proto-0.11.19.crate` | `0e750cca55fe` |

## Fixtures and limits

No device, emulator or server was run for this page. Every measured number is another page's, with its fixture there:
one Android phone (S23) for the browser's wait and the link's times; one Android 16 emulator on a CI runner for the
page's cost (unreviewed), behaviour and ratios only; network namespaces in one container for the arms; iOS simulators
and macOS runners for iOS and Safari, which no iPhone has confirmed. The UDP count is Google's video clients in 2016.
`.handover` for QUIC on iOS, `requiredInterfaceType` and a second `NWConnection` on iOS are untried.
