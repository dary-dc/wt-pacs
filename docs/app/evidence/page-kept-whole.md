# The page kept whole over a native transport: the smallest app that is complete

*Read and counted 2026-12-25, by one session, from the reviewed pages and the code at `claude/page-kept-whole`
`b9af2ae54` (`claude/app-docs-gather` with `claude/link-share-or-pass`, `claude/link-ring-lean`, `claude/link-iphone-lean`
and `claude/page-through-our-proxy` merged in). Nothing built, run or timed here. Labels as in `CLAUDE.md`: **source**,
**theory**, **derived**, **measured** (emulators, simulators and runners: behaviour, or ratios between arms on one
machine; never a phone's time).*

## The decision

The route wanted: **our web client kept whole, only the transport native**, so that the app falls away when browsers
carry a better WebTransport and nothing is ported back.

| outcome | leads to |
| --- | --- |
| the app fits in a small native part the page's own maintainers can keep | the route's first version, with its list (§6) |
| it does not | what makes it large, named |

**Answer (derived, provisional on a phone): it fits.** The first version needs no line of the page's transport
changed. Its native part is one Rust library shared by both systems, about 275 lines when finished, of which 220 exist
today as `lab/loopback-relay`. Around it sit about 100 lines of Kotlin and about 70 of Swift, most of them the shell
that serves the page. What would make it large is named in §7. None of it is the link.

## 1. The link on each system, and its fallback

The reviewed ranking by **total** cost (`link-total-cost.md` on `claude/link-total-cost`, PR 908, reviewed; one API 36
emulator and one iOS 26.2 simulator, *measured* ratios):

| | the link chosen | measured against the bar | its alternative, and why it waits |
| --- | --- | --- | --- |
| Android | **the loopback WebSocket**: the page's existing `ws` client to the native part on `127.0.0.1` | 0.96 and 1.02 × the page's own WebTransport in processor a GiB (decode on: 0.94, 1.00): within the 10 % bar, the leanest of three | the **port** (`app-session.ts`): 1.18 × after LINK-CARRIER-OFF-MAIN, ~1.1 s a GiB left on the UI thread by Chromium's own send (*source*: `AppWebMessagePort`, quoted there). **Shared memory**: fewest copies (1 + D, `link-share-or-pass.md`, *derived*), but 1.30 × in total and an alpha library (androidx.webkit 1.19.0-alpha04, `shared-memory-one-copy.md`) |
| iOS | **the loopback WebSocket** as well | the scheme 1.07 and 1.03 × the loopback (simulator): the two alike; the page's own WebTransport not testable there | the **scheme** (one `didReceive` a frame, `leanest-link-on-the-iphone.md`): no socket to reopen at a return, the page's main thread in its path as in every way |

Why the loopback on both, though the scheme and the port carry no socket: it is the only link that **changes no line of
the page**. Its WebSocket client exists, and one native part serves both systems (*WA* §5.13). It ties or beats the
other links in total wherever measured. On iOS no way skips the page's main thread, the page's own WebTransport
included (*measured*, simulators, `leanest-link-on-the-iphone.md`), so the loopback loses nothing there. Its two
costs, from *WA* §5.13:

* **iOS breaks it at every return.** Apple advises a listening socket closed in the background (TN2277, quoted there).
  The page re-dials the loopback as it re-dials any closed session (`downloader.js`, the survival deadlines). And
  "on iOS every way re-dials after a long absence" anyway (`docs/app/README.md`). So this costs one loopback
  round trip, and the native part's own re-dial only where iOS took that socket too (*theory*).
* **A port other apps can dial.** A local app could read frames through it. It could reach the server as well: the
  server authenticates no client (`page-through-our-proxy.md` §4, as corrected). The worse case is the other way
  round: an app already holding a fixed port could serve the page false frames (*theory*). The first version binds
  port 0, so the system assigns a port no one held before. It names that port only in the transport file it serves
  itself, and it puts a secret made at each launch in the `ws_url` (*theory*, design only; §6 step 4).

The scheme and the port stay where they are (lab branches, PRs 899, 910, 923, reviewed). Each is the next link to try
**only if** the phone's kit (`link-total-cost.md` §On a phone, the S23, under 25 minutes) puts the loopback over the
bar.

## 2. A network that drops UDP

*Input, sitting A, A5, one S23, one series:* the page in the app, on its own WebTransport, fell to its own WebSocket
and ended exact 5 of 5. Its first picture came at about 4.4 s, against 0.33 to 0.54 s otherwise: Chromium's 4 s
handshake timeout behind a swallowed dial (`websocket-fallback.md` §B, once a day a host).

**What the native part does today (derived, from code at `b9af2ae54`).** `carrier/src/lib.rs` `run` and
`lab/loopback-relay` call quinn's `connect` with no deadline of their own. quinn-proto 0.11.19 arms the idle timer at
the first ack-eliciting packet sent: `cmp::max(timeout, 3 * self.pto(space))` (`connection/mod.rs:1991`, from
`packet_builder.rs:243-245`). The default is 30 s: `max_idle_timeout: Some(VarInt(30_000))` (`config/transport.rs:376`).
So a swallowed dial ends at 30 s, not 4 s. Nothing in the app falls back:

* `head.js` names a fallback only for `client === "ts"`: `fallback: client === "ts" ? CLIENTS.ws[0] : undefined`.
* `app-session.ts` never marks a dial `unreached`, which `dialEither` needs before it tries the other carrier.

So the route as built in the lab shows **no picture** on such a network. This is a defect of lab code no reader runs.
Its fix is step 3 of the first version (§6), not a row of its own.

**Which is simpler (derived):**

| | the native part tells the page, the page dials its own WebSocket | the native part carries TCP too |
| --- | --- | --- |
| page | `head.js` names a fallback for the link's client; the link's close says "unreached"; the app's CSP names the server's `wss` origin (`MainActivity.headers`: today only when the client is `ts`) | nothing |
| native | its own dial deadline; a close with a reason | its own dial deadline; on a miss, a WebSocket to the server's existing endpoint. Both sides speak `docs/WIRE.md` §The WebSocket mapping, so the relay passes bytes through. About 30 lines of Rust; `tokio-tungstenite` is already the relay's (*theory*) |
| keeps | the page's own noticing only | the native part's noticing and choice of network on the TCP path too |

**With the loopback link, the native part carrying TCP is simpler.** The page stays as it is, and the fallback keeps
everything the native part is for. With the scheme or the port it would be the other way round: those pages already
need a client of their own, and three lines there are less than a TCP path in the app.

**Can the native part know sooner than 4 s?** It cannot *know*: a swallowed dial gives nothing back but silence. It
can **decide** sooner, and remember better than the page:

* **A deadline of its own.** quinn's first Initial is resent at its first PTO, about 1 s from `initial_rtt: 333 ms`
  (`config/transport.rs:384`; the PTO arithmetic is *theory*). A deadline of 1 s gives up a QUIC handshake slower than
  about 475 ms of round trip (`websocket-fallback.md` §B's arithmetic). The variant there dials both at once after
  *D*, the shape of RFC 8305, quoted there.
* **Memory by network, not by host for a day.** The native part knows which network it is on (Android's `Network`,
  iOS's `NWPath`; *theory*, not read here). It can remember "UDP dropped on this network" and dial TCP first there
  alone. The page's memory is per host, which leaves a reader on that host's WebSocket for a day after the network
  has changed.

First version (*theory*): a 1 s deadline, then the WebSocket, remembered by network. The 4 s once a day becomes about
1 s once a network.

## 3. What the native part does at each network change

From `docs/app/decision.md` (§1, §2 and the owner's paragraph there; *theory* except where marked). In order of
building:

1. **Notice.** Android's default-network callback, iOS's path monitor: each is a system callback that calls one Rust
   function. Not in `lab/viewer-shell` today (`grep` for `NetworkCallback` and `NWPathMonitor` finds none).
2. **Re-dial at once, the page untouched.** On a change the relay closes the page's WebSocket, and the page re-dials
   the loopback by its existing survival rule. Its frames are asked again by the downloader's own logic, and the relay
   dials QUIC on the new default network. Make-before-break re-dial was *measured* on the emulator in the React Native
   trial's Rust session (`docs/app/README.md`, the React Native row).
3. **Open early** (later): keep mobile data up with a connection ready on it while Wi-Fi works. This is the gain
   `decision.md` §1 prices highest on Android, and it needs only the native part.
4. **Move** (later): QUIC migration, measured against 2 and 3 on the phone (`decision.md`'s table, step 1).

On iOS, steps 1 and 2 are also the noticing Safari does not give the page: the largest gain the line has found
(`decision.md`, the owner's paragraph).

## 4. What is Rust and shared, what is Kotlin and Swift

*Rule:* lines that are not blank and not comments, Rust cut at `mod tests {`, counted at `b9af2ae54` by
`git show b9af2ae54:<path>` and a reader of that rule (the same rule as `viewer-in-tauri.md` §Count).

| part | today in the lab (counted) | in the first version |
| --- | --- | --- |
| Rust, shared by both systems | `lab/loopback-relay/src/main.rs` 220 (WebSocket on loopback ↔ raw QUIC). The Android carrier `carrier/src/lib.rs` 310 (the port's and shared memory's link, not needed) | the relay as a library: 220 + the TCP path ~30 + the deadline and the network memory ~15 + a start/stop entry ~10: **about 275** (*theory* for the additions) |
| Rust, per system | `carrier/src/android.rs` 133 (JNI for the port and the ring, not needed) | a start/stop and a "network changed" call, JNI on Android and C on iOS: about 20 each (*theory*) |
| Kotlin | `MainActivity.kt` 232, of which about 100 are the lab's visits (drive, poll, notes, console, progress) and about 25 the port's `givePort`; `AssetServer.kt` 36; `Carrier.kt` 39 and `Native.kt` 14 (the port's) | the page server 36 + the activity's shell (web view, allowlist, headers, file types) about 60 + the network callback and the JNI calls about 15: **about 110** |
| Swift | `Shell.swift` 239 and `Channels.swift` 188, mostly the lab's visits; the shell's own part about 50 (`viewer-in-tauri.md` §Count) | the scheme serving the page about 50 + the path monitor and the C calls about 20: **about 70** (*theory*) |
| the page | `app-session.ts` 191, and 58 lines in `downloader.js` for the port and shared memory | **0** in the transport: the `ws` client as shipped. The transport file is the app's, naming the loopback `ws_url` and `"client": "ws"`, which `head.js` honours |

*Checked by:* the trial's counts above recomputed at `b9af2ae54`. The lab share of `MainActivity.kt` comes from
deleting its visit-only lines and counting the rest: 134, comment lines included. The ~100 is that remainder taken
from 232, by hand.

**If the system's own client ties, the native part shrinks.** The control arms of NATIVE-TRANSPORT-ARMS
(`native-transport-arms.md`, PR 900, reviewed, the verdict holding; Linux runners, a 20 Mbit/s relay, no phone and no
change):

* HTTP/3 (hyperium's on quinn) ties our QUIC on the fill and jumps in 0.31–0.60 of its time.
* Our own QUIC without a browser is at least as good as the page's WebTransport.

Neither arm was the system's own client (HttpEngine, URLSession). If NATIVE-TRANSPORT-ARMS-CHANGE (running) shows one
moving or re-dialling as well as quinn at a change, the relay's upstream can be that client in Kotlin and Swift: no
Rust in the app at all, two small native parts, and an HTTP/3 door at the server (*theory*). Until then the first
version keeps the one Rust part.

## 5. The shell, building and updating, the page, the way back

* **Shell: the plain system web views**, provisional. `viewer-in-tauri.md` §Which shell leads: level on behaviour once
  Tauri's page server is replaced, and Tauri needs about half the app code (68 lines against 127, without a link). With
  the loopback link the Rust relay would sit in Tauri's own process, which is Tauri's real gain. But three things stay
  native or ours whichever shell carries the page: the network callbacks of §3 (Tauri has no such API: *not found*,
  not searched beyond that page), Android's isolation allowlist (10 Kotlin lines even under Tauri), and a page server
  to own (about 40 lines of Rust under Tauri). Tauri adds a framework and generated Gradle and Xcode projects on top.
  Capacitor stays third: its Rust core would go through two FFIs, and its remote page is "not intended for use in
  production" (`app-shell-options.md` S9).
* **Building with no Mac.** Both trials build on GitHub's runners already (`ios/run.sh` on `macos-15`; Gradle on
  Linux). Signing needs the stores' accounts: Apple at 99 USD a year, Google Play at 25 USD once
  (`docs/native/README.md` §5, sourced there). It also needs their keys as CI secrets, which this repository's lab
  workflows may not hold (the queue's §CI machines). So a release workflow is the owner's to allow (*theory*: Apple's
  and GitHub's signing pages not read here).
* **Updating.** The page is bundled and updates with the app. On iOS, App Review 2.5.2 and 4.7.2 make the bundled page
  the safe reading (`app-shell-options.md` §6, sourced). The page still updates in the browser on its next load.
* **What the page changes:** nothing in its transport (§4). The app serves the transport file the page already reads,
  answers its metadata fetches, and sends the isolation headers (`app-shell-options.md` §The answer, *What R serves the
  page*). The page's dialling link (`?port=`) is opened without its dialling fields. If the loopback fails on a phone,
  the scheme and port carrier is ready as one file behind `TransportSession` (`app-session.ts`), with 58 lines in the
  downloader for shared memory alone.
* **The way back.** Deleted the day the browser is good enough: the two shells and the relay library. Nothing in
  `client/` changes, because the first version added nothing there. The test that the same page still runs in a plain
  browser exists already: the gate's page check in headless Chromium (`scripts/gate.sh`, "the viewer's page check — a
  complete, exact, drawn page"), and the contract over `transport-ts` and `transport-ws`. The first version adds one
  check: the gate runs the page with the transport file the app serves, against the relay on the runner, to show
  that the app's file selects only the shipped `ws` client.

## 6. The work, in order

Each step says what it depends on and how it is checked. The order gives a usable app soonest.

1. **The server answers raw QUIC in the deployment** with the series named in the first message (`--raw-quic`, off
   today: `decision.md` "a raw connection does not yet say which series it wants"). Depends on nothing. *Checked:* the
   relay on a runner against the deployed image, every frame exact.
2. **The relay as a library**, its `main.rs` becoming a start/stop entry; a CA-signed server verified as the page's
   is, not only a pinned hash. Depends on 1. *Checked:* `lab/loopback-relay`'s own runs unchanged, and the page's
   contract over `transport-ws` through it.
3. **The UDP-dropped path**: a 1 s deadline, then the WebSocket upstream, remembered by network. Depends on 2.
   *Checked:* a runner with UDP dropped (`websocket-fallback.md`'s rig) gives a first picture by about 1 s plus the
   WebSocket's round trips; a mutant without the deadline fails at 30 s.
4. **Android's shell**: the page server on port 0, the allowlist, the headers, the relay through JNI, and the per-launch
   secret. Depends on 2. *Checked:* the `link-ring-lean` workflow's passes on the emulator, `ws` link, every frame exact.
   **First usable version: steps 1–4**, the S23 and its kit next.
5. **Noticing and re-dial on Android** (§3, 1–2). Depends on 4. *Checked:* the emulator's Wi-Fi switches
   (`wifi-loss-on-android.yml`), then the phone's sitting.
6. **iOS's shell**: the scheme serving the page, the relay through C, the path monitor. Depends on 2 and 5's design.
   *Checked:* the `link-iphone-lean` workflow's visits on the simulators; an iPhone owed for any time.
7. **The release workflow** that signs and uploads both, if the owner allows its secrets. Depends on 4 and 6.
8. **Later, each measured against the first version on a phone:** mobile held up with a ready connection, migration,
   the system's HTTP/3 client in place of the relay, and the port or scheme in place of the loopback.

**Can be left out of a first version:** shared memory, the port and the scheme carriers, migration, the ready
connection, 0-RTT, the system HTTP/3 client, Tauri, iOS (until an iPhone is at hand, `decision.md` step 4).
**Cannot:** step 1 (no raw QUIC means no series), the page served from the app's origin with isolation, noticing (it
is the point of the app), the UDP-dropped path (today's route shows nothing there), and the per-launch secret (a medical
image from a squatting app).

## 7. What would make it large

Theory, each with what would show it:

* **The loopback over the bar on a phone.** The port's carrier then comes back: `app-session.ts` 191 lines, Kotlin 53,
  and on Android Chromium's UI-thread send. The kit on the S23 decides it.
* **iOS's page on a device.** Its memory, its decode on one thread for good, the WebKit paint stall: `decision.md`
  step 4. This is not the transport's size, but it may end the route on iOS.
* **Migration's server side**, if a move earns its place on the phone: `quic-part-levers.md`'s steering. This is server
  work, not the app's.

## Fixtures and limits

Every count is at `b9af2ae54`, by the rule in §4. Every ratio quoted is a reviewed page's: one API 36 x86_64 emulator
(WebView 162), one iOS 26.2 simulator, or Linux runners. The one phone input is sitting A's A5 (one S23, one series).
No iPhone and no Mac were used. Tauri's network API and Apple's and GitHub's signing pages were not read. Every
"about" in §4's last column is *theory* until the code exists.

## In plain words, for the owner

Yes: the app that keeps our viewer page whole and makes only the network part native can be small.

Its native part is one piece of Rust that both phones share, about 275 lines, of which 220 already run in the lab. It
takes the server's frames over our QUIC connection and hands them to the page over a WebSocket inside the phone. The
page already speaks that WebSocket, so not one line of the page's network code changes. Around it, Android needs
about 110 lines of Kotlin and the iPhone about 70 of Swift, mostly to show the page.

Of the ways tried, that inside-the-phone socket is the only one that cost no more than the browser's own connection on
the test machines. The leaner-looking ways, Android's shared memory and its message channel, cost more in total, and
shared memory still rests on a test library.

On a network that blocks UDP, the native part should give up on QUIC after about a second and carry the same frames
over an ordinary web connection itself. It should also remember that network. The reader then waits about a second
once on such a network, not 4 seconds once a day per server. As the lab app stands today, it would show nothing there.
Fixing that is the third step of the list.

The way back is simple: delete the two small apps and the Rust piece. The page in the browser is the same file, and
the existing test already checks it in a plain browser.

Nothing here ran on a real phone. The next real step is the 25-minute kit on the S23, which says whether the
inside-the-phone socket holds on a phone. Two things are yours to decide: allowing a release workflow to hold the
stores' signing keys, and whether a first version may leave the iPhone out until one is at hand.
