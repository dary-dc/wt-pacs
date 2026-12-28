# The page kept whole over a native transport: the smallest app that is complete

*Read and counted 2026-12-25, by one session, from the reviewed pages and the code at `claude/page-kept-whole`
`b9af2ae54` (`claude/app-docs-gather` with `claude/link-share-or-pass`, `claude/link-ring-lean`, `claude/link-iphone-lean`
and `claude/page-through-our-proxy` merged in). Nothing built, run or timed here. Labels as in `CLAUDE.md`: **source**,
**theory**, **derived**, **measured** (emulators, simulators and runners: behaviour, or ratios between arms on one
machine; never a phone's time).*

*Corrected 2026-12-25, after its review:* §1's defence of the loopback did not hold on Android, where the page server is
a loopback socket too, and the port 0 it named would have moved the page's origin at each launch; §4's Kotlin is now
counted from named lines; the first usable version now includes noticing (§6). The answer holds.

*Added 2026-12-26:* §8, the app away and back: what the return costs on each system, read, with one emulator cell.

*Corrected 2026-12-27:* §1 chose the loopback WebSocket on a shared-memory figure taken before its journal; it now
compares the loopback with `app-session.ts` piece by piece, carries the S23's links sitting, and recommends the second,
the loopback kept as the fallback. §2 to §7, and §8's sockets, still describe the loopback's form; §The decision's
counts and §In plain words now say so.

## The decision

The route wanted: **our web client kept whole, only the transport native**, so that the app falls away when browsers
carry a better WebTransport and nothing is ported back.

| outcome | leads to |
| --- | --- |
| the app fits in a small native part the page's own maintainers can keep | the route's first version, with its list (§6) |
| it does not | what makes it large, named |

**Answer (derived, provisional on a phone): it fits.** The first version needs no line of the page's transport
changed. Its native part is one Rust library shared by both systems, about 285 lines when finished, of which 220 exist
today as `lab/loopback-relay`. Around it sit about 120 lines of Kotlin and about 70 of Swift, most of them the shell
that serves the page. What would make it large is named in §7. None of it is the link.

*Corrected 2026-12-27:* these counts are the loopback's form (§4, §6), which §1 now keeps as the fallback. The design
§1 recommends, `app-session.ts`, removes from it the relay's WebSocket server, the port bound at each launch, the
launch's key on the link and iOS's reopening of the listener at each return; it adds the carrier's shared memory and
its journal, or the port's messages, on Android (`lab/viewer-shell/android/carrier`), the shell's isolation for shared
memory (§1, the allowlist and `Document-Isolation-Policy`), and on iOS an in-process call behind the scheme, not built.
Android's page server, a loopback socket in both designs, stays. Those pieces are not counted in lines here.

## 1. The link on each system, and its fallback

*Corrected 2026-12-27* (the owner, 2026-12-27: in this route the page and the native part talk by memory shared or
passed where the platform offers it; a socket is the fallback, not the default). This section chose the loopback
WebSocket on both systems. Its words were: "**Shared memory**: fewest copies (1 + D, `link-share-or-pass.md`,
*derived*), but 1.30 × in total and an alpha library", and "Why the loopback on both, though the scheme and the port
carry no socket: it is the only link that **changes no line of the page**." Both reasons have gone:

* **The 1.30 was shared memory before its journal.** It was one emulator's ratio to the page's own WebTransport, decode
  off, with a notice a write (`link-total-cost.md`, run 51845614987). With the journal (notices written into a second
  shared memory, a wake only to a reader asleep), shared memory costs **0.45** of the loopback's processor a GiB decode
  off and **0.79** decode on, and a frame asked alone is no later than through the loopback once the server runs its
  loss bound: 10.2 ms against 14.2, and 28.1 against 37.3 (*measured*, one API 36 emulator, WebView 162, ratios
  between arms interleaved on one runner, [`../../native/evidence/ring-fewer-notices.md`](../../native/evidence/ring-fewer-notices.md) §Rerun 3).
* **The page needs no new line for either.** `client/transport/ts/app-session.ts` is in the page already
  (`claude/app-docs-gather` `90916d34f`), driven by the same contract clauses as the WebSocket client
  (`client/contract/fake-app.ts`): the transport file's `client: "app"` picks it (`client/viewer/head.js`).
* **On the iPhone the scheme stays.** iOS 27's named buffer, each slot its own buffer, is exact but costs the
  page's main thread more than the scheme: above it in 5 of 6 rounds, geometric mean 1.29 × (*measured*, simulator,
  run 52184899878, [`iphone-named-buffer-link.md`](iphone-named-buffer-link.md); the old table's iOS row, corrected
  12-27, had read 0.89 and 0.92 × from run 52171714477's two rounds).

### On a phone: the S23's links sitting, 2026-12-26 (*measured*)

The run pre-registered in `link-total-cost.md` §The S23 sitting (kit `links-phone-kit`, run 51923069213), its record
`docs/queue/PHONE-LINKS-2026-12-26.md` on `claude/work-ledger`, raw rows `docs/phone-rows/raw/2026-12-26/links-phone/`
there. **Fixtures and limits:** one S23 (SM-S911B, Android 16, WebView 159.0.8154.107) on its cable, one day; client
and server both on the phone over loopback, so no time here is a network's; one series, `dbts_a1`; two rounds, so every
range is of two; the server on `bbr-bound`; 20 of 20 visits ran. × `wt` is the ratio to the page's own WebTransport.

| decode | arm | rounds | processor s a GiB | × `wt` (range) | UI thread s a GiB | renderer main s a GiB | peak PSS MiB | asked frame ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| off | `journal` | 2 | 6.245 | 0.367 (0.365–0.37) | 0.797 | 0.648 | 266.25 | 9.675 |
| off | `shared` | 2 | 7.778 | 0.457 (0.411–0.503) | 1.207 | 0.683 | 276.25 | 11.35 |
| off | `port` | 2 | 8.447 | 0.497 (0.479–0.515) | 1.227 | 0.663 | 271.6 | 14.5 |
| off | `ws` | 2 | 16.457 | 0.968 (0.945–0.99) | 0.069 | 0.569 | 254.5 | 22.575 |
| off | `wt` | 2 | 17.002 | 1.0 | 0.104 | 0.544 | 249.55 | 19.775 |
| on | `journal` | 2 | 30.916 | 0.771 (0.711–0.83) | 0.98 | 1.192 | 369.95 | 40.875 |
| on | `shared` | 1 (1 miss) | 31.084 | 0.716 | 1.188 | 1.148 | 367.4 | 41.05 |
| on | `port` | 2 | 33.716 | 0.841 (0.768–0.915) | 1.549 | 1.192 | 421.9 | 40.85 |
| on | `ws` | 2 | 43.335 | 1.079 (1.013–1.144) | 0.089 | 1.247 | 329.45 | 49.375 |
| on | `wt` | 2 | 40.352 | 1.0 | 0.134 | 1.212 | 314.6 | 50.3 |

* **By the page's own rule `journal` leads**, the lower processor a GiB decode on of the arms on the bar; **`ws` is off
  the bar**, its asked frame decode off 22.6 ms against the bar's 21.75. By round: `ws` 21.5 against `wt` 21.0 in round
  1, `wt` with no stall, inside the bar; 23.6 against 18.6 in round 2, `wt` with 6 redials, outside.
* **The reference stalled.** `wt` stalled in three of its four counted visits: 7 or 8 connections a visit, 5 to 7 fills
  of 3.9 s or more of 16, 29 303 to 58 561 datagrams dropped on a full receive buffer, on the app's uid; every other arm
  165 to 2 734. The bar divides by `wt`, stalls and redials included, so every × `wt` above carries them. Why the web
  view's connection stops delivering is not known; about 4 s is the client's own stall deadline and redial wait
  (*theory*, not tested).
* **Where the loopback is lower** (`ws` against `journal`): the app's UI thread (0.069 against 0.797 s a GiB decode off,
  0.089 against 0.98 on), peak memory both ways (254.5 against 266.25 MiB decode off, 329.45 against 369.95 on) and the
  renderer's main thread decode off (0.569 against 0.648 s a GiB). (Corrected 2026-12-27: it read "the app's UI thread
  … and peak memory decode on (`ws` 329 MiB, `journal` 370)".)
* `shared` decode on has one counted round of two (the phone's battery read 40.1 °C at its start); `journal` and
  `shared` are not told apart there. An Android dialog lay over the app in every visit, the same for every arm, its
  cost not measured (the carrier's library not aligned to 16 KB pages).

### The two designs, piece by piece

The loopback WebSocket against `app-session.ts`, at `90916d34f` (*derived* from the code and the sources named;
*theory* where marked). Platform words from their official pages, opened 2026-12-27 (§Sources of this section, at its end).

| piece | the loopback WebSocket | `app-session.ts`: Android a message port, with shared memory where the web view offers it; iPhone the app's scheme |
| --- | --- | --- |
| the page's client | `ws-session.ts`, the browser's own fallback | `app-session.ts`, one client for both systems: `port:` on Android, the `viewer:` scheme on iOS |
| what the browser's page loads | nothing more than today | nothing: `head.js` fetches `app-session.js` only when the transport file names `client: "app"`; `downloader.js` keeps an `app` left `null` and one message branch that never fires |
| a listener in the app | the Rust relay's WebSocket server (`lab/loopback-relay`) | none: on Android the port is posted to the page's window; on iOS the scheme's handler, which serves the page already |
| a port | one, bound at each launch and named in the transport file | none for the frames |
| the launch's key | a token in the relay's query; on Android the page server's cookie as well | none for the link (*theory*: a port the app posted is the page's alone, the scheme answers only its own web view); Android's page server keeps its cookie, being a loopback socket in both designs |
| iOS at a return | the listener closed in the background and reopened: "your app should close the listening socket when it goes into the background and reopen it when it comes back into the foreground" (TN2277) | no socket of ours to reopen; only the network's own re-dial |
| what Android asks | nothing | for shared memory, the page cross-origin isolated (below); without it, the port |
| the app's UI thread | not crossed | the port: Chromium's send at every message (`link-total-cost.md`, `AppWebMessagePort`); the journal: the port's control and a wake to a reader asleep only |
| the Rust part | the relay: a WebSocket server and one raw QUIC session per page WebSocket | the carrier (`lab/viewer-shell/android/carrier`): QUIC, then the shared memory and its journal, or the port's messages. On iOS the lab's scheme still reads the loopback relay behind it (`lab/viewer-shell/ios/Shell.swift`, `Carrier`): the in-process call is not built |
| standing of what it calls | the web's `WebSocket`; on iOS a loopback from the page **not documented** (README §A) | the message channel stable since androidx.webkit 1.1.0, `ArrayBuffer` on it from 1.8.0 and WebView 116; `SharedArrayBuffer` **alpha**, "Added in 1.19.0-alpha04", the library's stable 1.18.0; `WKURLSchemeTask` stable, iOS 11.0 |

**Recommendation (this row's, following the owner's preference; not the owner's verdict):** the first version takes
`app-session.ts`: on Android shared memory with its journal where the web view offers it and the page is isolated,
else the message port; on the iPhone the app's scheme. The loopback WebSocket stays as the fallback on both. Its
measured leads over `journal` are the app's UI thread, peak memory both ways and the renderer's main thread decode off
(the bullet above; corrected 2026-12-27, it read "Its one measured lead is the app's UI thread and, decode on, peak
memory"); its costs are a listener, a port and a key per launch, and a reopening at every iOS return. The other sections' line counts (§4, §6) were written for the loopback's form, and
are its counts.

### What isolation asks of the Android shell, and what falls back to what

* **Isolation (*source*).** "Web content that is not cross-origin isolated cannot use a `SharedArrayBuffer`; see
  `setCrossOriginIsolatedAllowlist`" (`androidx.webkit.SharedArrayBuffer`). The allowlist "allows you to set an
  allowlist of origins where potentially risky APIs will be enabled, provided the loaded page has the correct
  `Document-Isolation-Policy` response header", and "WebView does not enable this feature by default because WebView
  does not support renderer process isolation" (`Profile#setCrossOriginIsolatedAllowlist`, added in 1.18.0,
  `@UiThread`, `@RequiresFeature CROSS_ORIGIN_ISOLATED_ALLOWLIST`). So the shell puts the page's one origin on the
  allowlist, never `"*"`, and the page server sends `Document-Isolation-Policy: isolate-and-require-corp` beside the
  host's own isolation headers, as the lab shell does (`MainActivity.kt`, `allowlistOrigin` and `headers`).
* **The memory itself (*source*).** It "is allocated as an `android.os.SharedMemory` region in the application's
  process, and is accounted against the application"; "Shared memory provides no notification when its contents
  change", which is why a port stays beside it; and "Any web content that holds this buffer can write arbitrary data
  into it at any time. Treat the contents as untrusted input": the page's give-backs come over the port and the app
  checks each (`Native.giveBack`); what the app reads from the memory itself, the journal's read and asleep words, is
  **not read** here.
* **The order of fallbacks.** `WEB_MESSAGE_SHARED_ARRAY_BUFFER` offered and the page isolated: shared memory and its
  journal. Not offered: the port, through the same Rust part, the page unchanged (*measured*, stock WebView 133 on an
  emulator: the flag false, the messages link in all 12 visits, `../../native/evidence/shared-memory-one-copy.md`).
  No binary port (WebView before 116): the loopback WebSocket. On iOS: the scheme, else the loopback WebSocket from a
  page on the app's scheme.
* **A gap in the lab shell.** It picks shared memory on the feature flag alone (`givePort`), not on the allowlist's
  answer nor the page's `crossOriginIsolated`. *Corrected 2026-12-27*: this line, *derived* from the code, said a web
  view with the flag but not the allowlist "would leave the page's ring `null` … while the app writes the ring". On
  WebView 162 the app dies instead: posting shared memory to a page that is not isolated throws on the UI thread,
  `IllegalStateException: Cannot send SharedArrayBuffer to a frame that is not cross-origin isolated` (*measured*, an
  emulator, the whole app with its isolation check removed, run 52169332201). The first version's shell chooses shared
  memory only when both features are offered and the page reports itself isolated. Every web view measured so far
  offered both (WebView 159 on the S23, 162 on the emulator).
  *Built 2026-12-27* in the whole app (`lab/page-whole/android`): the three conditions, the port whenever one is false
  (the allowlist's visit also ran not isolated, so it shows no more than the isolation's), every arm exact on an
  emulator (*measured*, behaviour only, [`app-links-in-the-whole-app.md`](app-links-in-the-whole-app.md)).

### The loopback WebSocket, the fallback: its two costs

The page server's door below (its fixed port and its cookie) holds in both designs, since on Android the page is
served from a loopback socket either way; the relay's token is the loopback's alone. From *WA* §5.13:
* **iOS breaks it at every return.** Apple advises a listening socket closed in the background (TN2277, quoted there).
  The page re-dials the loopback as it re-dials any closed session (`downloader.js`, the survival deadlines). And
  "on iOS every way re-dials after a long absence" anyway (`docs/app/README.md`). So this costs one loopback
  round trip, and the native part's own re-dial only where iOS took that socket too (*theory*).
* **Ports other apps can dial** (*corrected 2026-12-25*). A local app could read frames through the relay, and reach
  the server as well: the server authenticates no client (`page-through-our-proxy.md` §4, as corrected). On Android
  the page server is a loopback socket too: `AssetServer.kt` on `127.0.0.1:47200` answers any `GET`, the series
  metadata (`/series/`) and the transport file included. So a secret named only in that file protects nothing there,
  and an app already holding 47200 would serve the whole page (*derived*, from the code). On iOS the page is served
  in-process (`WKURLSchemeHandler`); only the relay is a socket. The first version (*theory*, design only; §6 step 4):
  * **The page server keeps its fixed port, and the app ends with a message if the bind fails.** The page's origin
    is `http://127.0.0.1:47200`; a port that moved would empty its origin's storage at each launch: the frame cache
    (OPFS, `client/transport/cache.js`), IndexedDB (`downloader.js`) and `localStorage` (presets, usage choices).
    Once bound, no other app can share the port. *Source*, socket(7), `SO_REUSEPORT`: "To prevent port hijacking, all
    of the processes binding to the same address must have the same effective UID", and each Android app has its own.
    A squat before launch shows the reader an error, never a false page.
    An activity made again just after `onDestroy` closed the port may meet it still held and end with no squatter;
    whether Android's `ServerSocket` binds with `SO_REUSEADDR` is not read (*theory*). Step 4's check adds an immediate relaunch.
  * **One token made at each launch, required at both doors.** The relay binds port 0 and refuses an upgrade whose
    query lacks the token; the transport file names that port and the token in its `ws_url`, on both systems alike.
    On Android the app also gives the token to the web view as a cookie (`CookieManager.setCookie`, `HttpOnly`,
    before `loadUrl`), and `AssetServer` refuses a request without it. The transport file and the metadata are then
    the web view's alone, and a browser on the phone dialling 47200 is refused too: its cookies are not the app's.

  Why the cookie reaches every request of the page (*source*, read 2026-12-25; *theory* for the WebView until step 4's
  check). RFC 6265 §8.5: "Cookies do not provide isolation by port. If a cookie is readable by a service running on
  one port, the cookie is also readable by a service running on another port of the same server." Fetch: a request's
  credentials mode "Unless stated otherwise, it is "same-origin"", and then "Append a request `Cookie` header for
  httpRequest". HTML's `WorkerOptions`: "RequestCredentials credentials = "same-origin"", so a module worker's graph
  carries it, the nested decoder workers whose imports `shouldInterceptRequest` missed included
  (`viewer-in-app-shell.md` setup run 5). `CookieManager.setCookie`: "The value parameter must follow the format of the
  Set-Cookie HTTP response header", and "If specifying a value containing the "Secure" attribute, url must use the
  "https://" scheme": the cookie is set without `Secure` on the `http` origin.

  | form, simplest first | ruled out or kept |
  | --- | --- |
  | (1) the fixed page port, its bind checked; the cookie at the page server; the token in the relay's query | **kept**: one check at each door, the relay's the same on both systems |
  | (1′) the cookie at the relay as well | works by the standard (the WebSocket request's "credentials mode is "include"", WHATWG WebSockets; RFC 6455 §4.1, "cookies [RFC6265]"), but iOS would then need the cookie in its own store too; the query needs nothing per system |
  | (2) the transport file and metadata through `shouldInterceptRequest`, the page still over loopback | two ways of serving in one app, and the page server must then hold no secret by rule rather than by a check; interception stops at nested workers (setup run 5, *derived*). The fallback if step 4's check fails |
  | (3) no page server: the whole page through `shouldInterceptRequest` | ruled out by setup run 5: the nested worker's imports bypass it, the reason `AssetServer` exists |

The scheme and the port were built on lab branches (PRs 899, 910, 923, reviewed). *Corrected 2026-12-27:* this read
that each was "the next link to try **only if** the phone's kit (`link-total-cost.md` §On a phone, the S23, under 25
minutes) puts the loopback over the bar". The kit ran (above): the loopback was off its bar, and the journal leads.

#### Sources of this section (opened 2026-12-27)

* androidx `webkit` releases, <https://developer.android.com/jetpack/androidx/releases/webkit>: "December 16, 2026 |
  1.18.0 | - | - | 1.19.0-alpha04"; 1.19.0-alpha03: "Adds `SharedArrayBuffer` which supplies a `ByteBuffer` for the
  shared memory, this can be used in `WebMessageCompat` for `WebViewCompat#postWebMessage` and
  `JavaScriptReplyProxy#postMessage`"; 1.8.0: "Add support for passing `ArrayBuffer` over
  `WebMessagePortCompat#postMessage` …", from "`WebView` version 116".
* `androidx.webkit.SharedArrayBuffer`, <https://developer.android.com/reference/androidx/webkit/SharedArrayBuffer>,
  quoted above; "Added in 1.19.0-alpha04".
* `androidx.webkit.Profile`, <https://developer.android.com/reference/androidx/webkit/Profile>, quoted above.
* `androidx.webkit.WebViewCompat`, <https://developer.android.com/reference/androidx/webkit/WebViewCompat>:
  `createWebMessageChannel` "Added in 1.1.0", `@UiThread`, "Creates a message channel to communicate with JS"; the
  same for `postWebMessage`.
* `WKURLSchemeTask`, <https://developer.apple.com/documentation/webkit/wkurlschemetask>: iOS 11.0; its
  `didReceive(_:)` for data: "If you load the data incrementally, you may call this method multiple times to deliver
  each new portion of the data."
* TN2277, <https://developer.apple.com/library/archive/technotes/tn2277/_index.html>, §Listening Socket, quoted above.

## 2. A network that drops UDP

*Input, sitting A, A5, one S23, one series:* the page in the app, on its own WebTransport, fell to its own WebSocket
and ended exact 5 of 5. Its first picture came at about 4.4 s, against 0.33 to 0.54 s otherwise: Chromium's 4 s
handshake timeout behind a swallowed dial (`websocket-fallback.md` §B, once a day a host).

**What the native part does today (derived, from code at `b9af2ae54`).** `lab/viewer-shell/android/carrier/src/lib.rs` `run`
(the port's carrier, which the first version drops) and `lab/loopback-relay` call quinn's `connect` with no deadline of
their own. quinn-proto 0.11.19 arms the idle timer at
the first ack-eliciting packet sent: `cmp::max(timeout, 3 * self.pto(space))` (`connection/mod.rs:1991`, from
`packet_builder.rs:243-245`). The default is 30 s: `max_idle_timeout: Some(VarInt(30_000))` (`config/transport.rs:376`).
So a swallowed dial ends at 30 s, not 4 s. The relay accepts the page's WebSocket (`lab/loopback-relay/src/main.rs:96`)
before it dials QUIC (`:109-112`), so on such a network the page sees an open session that stays silent. Its stall
watch (`stallMs: 3000`, `downloader.js:31` on `claude/release-v0`) condemns it and re-dials, up to `tries: 6`, each
re-dial a new handshake left running to quinn's 30 s: the page ends on its own tries, not at one 30 s timeout
(*derived*). Nothing in the app falls back:

* `head.js` names a fallback only for `client === "ts"`: `fallback: client === "ts" ? CLIENTS.ws[0] : undefined`.
* `app-session.ts` never marks a dial `unreached`, which `dialEither` needs before it tries the other carrier.

So the route as built in the lab shows **no picture** on such a network. This is a defect of lab code no reader runs.
Its fix is step 3 of the first version (§6), not a row of its own.

**Which is simpler (derived):**

| | the native part tells the page, the page dials its own WebSocket | the native part carries TCP too |
| --- | --- | --- |
| page | `head.js` names a fallback for the link's client; the link's close says "unreached"; the app's CSP names the server's `wss` origin (`MainActivity.headers`: today only when the client is `ts`) | nothing |
| native | its own dial deadline; a close with a reason | its own dial deadline; on a miss, a WebSocket to the server's existing endpoint. Both sides speak `docs/WIRE.md` §The WebSocket mapping, so the relay passes bytes through. About 30 lines of Rust and one dependency change: the relay's `tokio-tungstenite` is `default-features = false, features = ["handshake"]` (`lab/loopback-relay/Cargo.toml`), with no client and no TLS, so a `wss` upstream adds `connect` and a rustls feature (`rustls-tls-native-roots` or `rustls-tls-webpki-roots`, the crate's 0.28 features) and step 2's CA verification (*theory*, still small) |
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

*Rule:* lines that are not blank and not comments, Rust cut at the `#[cfg(test)]` above `mod tests {` (neither
counted), counted at `b9af2ae54` by `git show b9af2ae54:<path>` and a reader of that rule (the same rule as
`viewer-in-tauri.md` §Count). For Rust: `sed '/^#\[cfg(test)\]$/,$d' | grep -vcE '^\s*$|^\s*//'`; for Kotlin:
`grep -vcE '^\s*$|^\s*(//|/\*|\*)'`.

| part | today in the lab (counted) | in the first version |
| --- | --- | --- |
| Rust, shared by both systems | `lab/loopback-relay/src/main.rs` 220 (WebSocket on loopback ↔ raw QUIC). The Android carrier `lab/viewer-shell/android/carrier/src/lib.rs` 310 (the port's and shared memory's link, not needed) | the relay as a library: 220 + the TCP path ~30 + the deadline and the network memory ~15 + a start/stop entry ~10 + the token's check in the upgrade's callback (`main.rs:97-100` already reads the query) ~8: **about 285** (*theory* for the additions) |
| Rust, per system | `lab/viewer-shell/android/carrier/src/android.rs` 133 (JNI for the port and the ring, not needed) | a start/stop and a "network changed" call, JNI on Android and C on iOS: about 20 each (*theory*) |
| Kotlin | `MainActivity.kt` 232: 128 the lab's visits (drive, poll, notes, console, progress, channels, the lab's certificate), 42 the port's (`givePort`, its script, its imports), 62 the shell (web view, allowlist, headers, file types); `AssetServer.kt` 36; `Carrier.kt` 39 and `Native.kt` 14 (the port's); `Channels.kt` 108 (the lab's `channels` visit) | the page server 36 + its cookie check ~3 + the shell 62 + the token, its cookie and the checked bind ~5 + the network callback and the JNI calls about 15: **about 120** |
| Swift | `Shell.swift` 239 and `Channels.swift` 188, mostly the lab's visits; the shell's own part about 50 (`viewer-in-tauri.md` §Count) | the scheme serving the page about 50 + the path monitor and the C calls about 20: **about 70** (*theory*) |
| the page | `app-session.ts` 191, and 58 lines in `downloader.js` for the port and shared memory | **0** in the transport: the `ws` client as shipped. The transport file is the app's, naming the loopback `ws_url` and `"client": "ws"`, which `head.js` honours |

*Checked by:* the trial's counts above recomputed at `b9af2ae54`. `MainActivity.kt`'s split, by its line numbers there
(*corrected 2026-12-25*, replacing a count by hand): the lab's are `4;6;8-14;19;24;33;35;37-41;43;47-49;54;56-58;60;65-75;77;79;82-88;101-110;151-155;163-175;177-244`,
the port's `16-18;36;61-64;112-149;158;248-249;252-254`; the 62 left are counted by `sed` deleting both lists and the
Kotlin rule above. Four of them change or go in the first version (50, `headers(serverOrigins())`, whose helper is
101–106; 55, the page's path alone; 59, the allowlist called alone; 66, `webView.webViewClient = Client()`, whose
class is 200–244, both on the lab's list) and none is added by the split: the count moves by at most 2, so about 120
holds (*corrected 2026-12-26*).

**If the system's own client ties, the native part shrinks.** The control arms of `native-transport-arms.md`
(PR 900, reviewed, the verdict holding; Linux runners, a 20 Mbit/s relay, no phone and no
change):

* HTTP/3 (hyperium's on quinn) ties our QUIC on the fill and jumps in 0.31–0.60 of its time.
* Our own QUIC without a browser is at least as good as the page's WebTransport.

Neither arm was the system's own client (HttpEngine, URLSession). If the comparison of those clients at a change (running) shows one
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
  workflows may not hold (the queue's §CI machines). So a release workflow is the owner's to allow. GitHub documents
  signing on its macOS runners (*source*, "Sign Xcode applications", read 2026-12-25): "The signing process involves
  storing certificates and provisioning profiles, transferring them to the runner, importing them to the runner's
  keychain, and using them in your build." Its `.p12` is exported "from Xcode", so making the certificate itself with
  no Mac is not sourced here (*theory*; Apple's pages not read).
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
4. **Android's shell**: the page server on its fixed port, the app ending if the bind fails; the allowlist, the headers;
   the relay through JNI on port 0; the per-launch token in the relay's query and as the cookie the page server
   requires (§1). Depends on 2. *Checked:* the `link-ring-lean` workflow's passes on the emulator, `ws` link, every
   frame exact; while the page fills, a `curl` from `adb shell` to the page server and to the relay is refused; a run
   with the cookie not set fails at the first load (the web view sends the cookie, or the check is not there); an
   immediate relaunch binds the page server again.
5. **Noticing and re-dial on Android** (§3, 1–2). Depends on 4. *Checked:* the emulator's Wi-Fi switches
   (`wifi-loss-on-android.yml`), then the phone's sitting.
   **First usable version: steps 1–5** (*corrected 2026-12-25*: noticing cannot be left out, below; without it the
   reader at a network change gets the browser's recovery, the page's 3 s stall watch and its re-dial), the S23 and its
   kit next.
6. **iOS's shell**: the scheme serving the page, the relay through C, the path monitor. Depends on 2 and 5's design.
   *Checked:* the `link-iphone-lean` workflow's visits on the simulators; an iPhone owed for any time.
7. **The release workflow** that signs and uploads both, if the owner allows its secrets. Depends on 4 and 6.
8. **Later, each measured against the first version on a phone:** mobile held up with a ready connection, migration,
   the system's HTTP/3 client in place of the relay, and the port or scheme in place of the loopback.

*Added 2026-12-26:* the return's lines (§8) go into step 2 (an endpoint for each session, the page's WebSocket closed
with its session), step 4 (a new web view when the renderer is gone) and step 6 (the listener bound again at the
return, the page reloaded when its web content process ended).

**Can be left out of a first version:** shared memory, the port and the scheme carriers, migration, the ready
connection, 0-RTT, the system HTTP/3 client, Tauri, iOS (until an iPhone is at hand, `decision.md` step 4).
**Cannot:** step 1 (no raw QUIC means no series), the page served from the app's origin with isolation, noticing (it
is the point of the app), the UDP-dropped path (today's route shows nothing there), and the per-launch token at both doors with the page server's
fixed port, its bind checked (§1: a medical image read by another app, or a false page).

**What iOS costs the reader** (`viewer-in-app-shell.md`'s verdict, *measured* on two simulator runtimes): the
app-scheme page is never cross-origin isolated (the product starts without it, `client/transport/consumer.test.mjs`
`aPageNotIsolatedStarts`), and below iOS 26 the frame cache lasts only the visit (`createWritable`, Safari 26, MDN's
data quoted there), so each series fills again from the wire. A first iOS version names iOS 26 as its floor or that
loss.

## 7. What would make it large

Theory, each with what would show it:

* **The loopback over the bar on a phone.** The port's carrier then comes back: `app-session.ts` 191 lines, Kotlin 53,
  and on Android Chromium's UI-thread send. The kit on the S23 decides it.
* **iOS's page on a device.** Its memory, its decode on one thread for good, the paint by the bitmap hand-off (the stall's call not made,
  [`page-paint-on-iphone.md`](page-paint-on-iphone.md); *corrected 2026-12-26*: it read "the WebKit paint stall"): `decision.md`
  step 4. Below iOS 26, no cache between visits; and never cross-origin isolated (§6). This is not the transport's size, but it may end the route on iOS.
* **Migration's server side**, if a move earns its place on the phone: `quic-part-levers.md`'s steering. This is server
  work, not the app's.

## 8. The app away and back

*Read 2026-12-26 by one session; sources quoted at the tag or date named; the emulator cell pre-registered below
before its counted run. Labels as above.* §1 said iOS breaks the loopback at every return and the page re-dials. This
section asks it of both systems, of every socket the first version holds, and of the page.

| outcome | leads to |
| --- | --- |
| the local sockets and the page's session survive a short absence on both systems | nothing to add |
| they do not | what the smallest app must do at the return, in lines, on each system |

**Answer (source and derived, one emulator cell *measured*, nothing on a phone): they do not, on either system.
The return costs about 12 lines of shared Rust (14 with a foreground keep-alive), 8 of Kotlin and 9 of Swift.** On
Android a cached app is frozen 10 s later (A2). On the emulator an app sent home stayed the previous app, not cached,
for at least 60 s, and was frozen by 600 s (*measured*, below). The system then closes the app's live TCP sockets but
exempts loopback ones: the app's end of the page's loopback WebSocket survives, frozen or not (*measured*, 12 of 12), and
so does the listener by Android's code (A3: `LISTEN` is never closed; *source*: the emulator's listener was adbd's, not the
app's). That the loopback exemption is why rests on A3 (*source*): no non-loopback socket of the app was there to be
closed. (Corrected 2026-12-26: it read "the listener and the page's WebSocket survive ... (*measured*)".) The
QUIC session to the server is gone after 30 s of silence, as it is for the page in a browser. On iOS the app is
suspended about 5 s after it leaves, and the system may take its sockets, the listener and the relay's UDP socket
included. In the lab relay a lost UDP socket ends every later dial.

### What the systems say

**Android** (*source*, read 2026-12-26):

* A1, process lifecycle (developer.android.com, "Processes and app lifecycle"): "Cached processes often hold one or
  more Activity instances that are not currently visible to the user (their onStop() method has been called and has
  returned)."; "Since cached processes can be killed by the system at any time, apps should cease all work while in
  the cached state."; "Starting in Android 13, an app process may receive limited or no execution time until it
  enters one of the above active lifecycle states."
* A2, cached apps freezer (source.android.com, "Cached apps freezer"): "In Android 14 (API level 34) and higher, the
  cached apps freezer includes the following robust behaviors: App processes in the cached state are frozen 10
  seconds after entering the cached state. The system immediately unfreezes a frozen app process during a lifecycle
  event."; "When an app process is frozen, all of its threads are suspended and can't perform CPU work until
  unfrozen."; "If all processes for a particular app are frozen, the system terminates any active TCP sockets
  maintained by the app."
* A3, which sockets (AOSP `packages/modules/Connectivity` `main` at `2519a7873152`, read 2026-12-26).
  `ConnectivityService.java` `handleDestroyFrozenSockets` → `destroyPendingSockets` →
  `mDeps.destroyLiveTcpSocketsByOwnerUids(uids)`, on from Android 15 (`mDestroyFrozenSockets = mDeps.isAtLeastV() ||
  (mDeps.isAtLeastU() && ...)`). `staticlibs/.../netlink/InetDiagMessage.java`, that function's own comment: "Close tcp
  sockets that match the following condition 1. TCP status is one of TCP_ESTABLISHED, TCP_SYN_SENT, and TCP_SYN_RECV
  2. Owner uid of socket is in the targetUids 3. Socket is not loopback 4. Socket is not adb socket". `isLoopback`
  holds when either end is a loopback address, or when the two ends are equal. So a listener (`LISTEN`), every UDP
  socket and every loopback connection are left alone.
* A4, Doze (developer.android.com, "Optimize for Doze and App Standby"): "If a user leaves a device unplugged and
  stationary for a period of time, with the screen off, the device enters Doze mode."; among its restrictions,
  "Suspends network access."
* A5, the web view (Chromium `153.0.8010.0`, `android_webview/.../AwContents.java`): a window hidden reaches
  `setWindowVisibilityInternal(false)` and then `updateWebContentsVisibility()`, which sets the page
  `Visibility.HIDDEN`; `onPause()` does the same ("Geolocation is paused/resumed via the page visibility mechanism.").
  `WebView.onPause` "does not pause JavaScript" (*WA* O2).
* A6, the renderer (developer.android.com, "Manage WebView objects"): "By default, the renderer has the priority
  RENDERER_PRIORITY_IMPORTANT regardless of whether the WebView object is visible. At this priority, the renderer has
  the same priority as your app's main process."; on `onRenderProcessGone`: "The instance can't be reused after its
  renderer process goes away. Create a new instance of WebView to continue rendering web pages. Return true . If the
  method returns false , the app crashes if the renderer process crashed, or the system stops the app if the system
  stopped the renderer process."

**iOS** (*source*, read 2026-12-26):

* I1, UIKit, "Extending your app's background execution time": "When your app moves to the background, the system
  calls your app delegate's applicationDidEnterBackground(_:) method. That method has five seconds to perform any
  tasks and return. Shortly after that method returns, the system puts your app into the suspended state."
* I2, UIKit, "Managing your app's life cycle": "UIKit can disconnect a background or suspended scene at any time to
  reclaim its resources".
* I3, TN2277 *Networking and Multitasking* (2011, archived; the newest Apple page on sockets at suspension found):
  "your app should close the listening socket when it goes into the background and reopen it when it comes back into
  the foreground."; "If the system suspends your app and then, later on, reclaims the resources from underneath your
  listening socket, your app will no longer be listening for connections, even after it has been resumed. The app may
  or may not be notified of this"; of data sockets, which "give you access to a UDP port" as well: "if your app gets
  suspended, the socket's resources might get reclaimed by the kernel, after which all networking operations on the
  socket will fail. The only thing you can do with the socket at this point is to close it."; "The exact
  circumstances under which the system might reclaim a socket's resources are purposely not documented"; on iOS 4.0
  to 4.3, by "putting your app in the background", "ensuring that the app is suspended", "locking the screen".
* I4, WebKit `WebKit-7625.2.8.18.3`. `UIProcess/ProcessThrottler.cpp`: "processSuspensionTimeout { 20_s }", with
  "Schedule a timeout so it can't stay running in the background for too long."
  `UIProcess/Cocoa/ProcessAssertionCocoa.mm`: while a web process holds an assertion, the app itself is held by a
  RunningBoard assertion named "WebKit UIProcess background task" (`FinishTaskInterruptable`), so the app (and a
  relay inside it) may run past I1's five seconds, for a time the system sets. `NetworkProcess.cpp`
  `prepareToSuspend` flushes cookies and suspends storage; no line in it closes a connection (*not found*: a page's
  WebSocket is left to the kernel's I3).
* I5, `WKNavigationDelegate.webViewWebContentProcessDidTerminate(_:)`: "WebKit calls this method when the process for
  the specified web view terminates for any reason."

**The lab's code** (*derived*, `claude/page-kept-whole` `e97022228`; quinn 0.11.11 from its tag):

* The relay makes one `quinn::Endpoint` at start (`lab/loopback-relay/src/main.rs:46`) shared by every page session.
  quinn: "`EndpointDriver` futures terminate when all clones of the `Endpoint` have been dropped, or when an I/O error
  occurs." (`quinn/src/endpoint.rs:360-361`, at `quinn-0.11.11`); after that, `connect` returns `ConnectError::EndpointStopping`
  (`:215-216`). So one reclaimed UDP socket (I3) ends every later dial of the relay, until the app is started again.
* `listener.accept().await?` (`main.rs:50`): a listener whose resources were reclaimed (I3) ends the relay's `main`
  when it says so, and listens no more when it does not.
* When the QUIC session ends, the relay does not close the page's WebSocket: the loop at `main.rs:136-145` waits for
  the page alone. The page learns at its next ask, which the relay fails to write and then drops (`:140`), or by its
  stall watch, `stallMs: 3000` (`downloader.js:34`), when frames were owed.
* No keep-alive is set on either side: both use quinn's 30 s idle timeout (`config/transport.rs:376`, §2; the server's
  `TransportTuning` sets none). A session silent for 30 s ends whether or not the app was away, in the foreground too.

### What happens, state by state

Each cell: **QUIC** (the native part's session to the server), **listener** (the relay's), **WS** (the page's
WebSocket to it), **page** (the web view's page and its memory), **cache** (OPFS, IndexedDB). Android rests on A1–A6
(*source*) and the code (*derived*); iOS on I1–I5 (*source*, with "may" where Apple leaves it open). Time spans come
from A2's 10 s, I1's 5 s, and the 30 s idle.

| state | Android app | iOS app | the page in a browser (Chrome on Android, Safari on iOS) |
| --- | --- | --- | --- |
| screen off | on the emulator the app stayed at adj 0, never cached or frozen, up to 600 s (*measured*, 6 of 6); QUIC dead at 30 s as below; with the device still and unplugged, Doze later suspends the network (A4) | suspended (I1); on iOS 4 the app sent to the background, suspended and the screen locked, together, reclaimed sockets (I3), so the likeliest reclaim (*derived*) | the browser is an app under the same rules |
| another app, 5 s | not cached, not frozen; everything kept (*measured*: adj 700, the previous app); the page hidden (A5), its timers run | running or just suspended (I1, I4's assertion); sockets likely kept; QUIC kept (under 30 s) | everything kept; QUIC kept |
| 60 s | frozen once cached (A2), which the emulator had not done by 60 s (adj 700); the app's end of the loopback WS kept (*measured*), the listener by A3 (loopback and `LISTEN` exempt; *source*); QUIC dead at about 30 s, since neither side sends (*measured*: "timed out" at the return, 4 of 4); page and cache kept | suspended; listener, WS and the UDP socket may be reclaimed (I3); QUIC dead at about 30 s; page kept unless its process ended (I5) | Android: frozen, the page's WebTransport dead at about 30 s, a WebSocket to the server closed by A3 (not loopback); iOS: as the app |
| 10 min | frozen (*measured*: both processes `isFrozen=true`, adj 900 and 910, 2 of 2 by Home), the loopback WS still established; more likely killed (A1); Doze if the screen is off and the device still | as 60 s, more likely ended (I2) | as 60 s |
| process ended | relaunched: the page loads again from the fixed page port, its cache kept (§1's fixed origin); a renderer killed alone ends the app by default (A6) | relaunched: the page loads again from the scheme, its cache kept from iOS 26 (§6); the web content process can end alone (I5): a blank view until reloaded | the browser reloads the tab; cache kept |

**At the return, as the lab code stands** (*derived*): after 5 s nothing happens on either system. After 60 s or more
on Android the page asks, the relay finds its QUIC dead and drops the page's WebSocket, the page re-dials the loopback,
and the relay dials QUIC again: one handshake to the server, as the browser's page pays. With a fill owed, the page
waits up to its 3 s stall watch first. On iOS the same happens if the sockets were kept. If the listener was reclaimed
the page's re-dials are refused, its `tries: 6` run out and it shows an error. If the UDP socket was reclaimed every
dial fails with `EndpointStopping`. If the web content process ended the view stays blank.

### What the first version does at the return

Simplest form first; each line counted is *theory* until the code exists.

| what | why | lines | system |
| --- | --- | --- | --- |
| a `quinn::Endpoint` made for each page session, not one at start | a reclaimed UDP socket then costs one session, not every later one; it removes the shared endpoint | 0 (one line moved into `relay`) | both |
| the relay closes the page's WebSocket when its QUIC session ends | the page re-dials at once instead of at its next ask or 3 s stall; also covers the 30 s idle in the foreground | ~2 | both |
| at `willEnterForeground`, the relay drops its listener and binds the same port again; if that port is taken, a new one and the page reloaded with the new `ws_url` | I3: the listener may be gone "even after it has been resumed" and the app "may or may not be notified"; the same port keeps the transport file the page already read | Rust ~10, Swift ~6 (the observer, the reload) | iOS |
| `webViewWebContentProcessDidTerminate` reloads the page | I5: otherwise a blank view | Swift ~3 | iOS |
| `onRenderProcessGone` makes a new web view and loads the page | A6: the instance cannot be reused; the lab's handler returns `true` and loads nothing, a blank view | Kotlin ~8 | Android |

**Not needed** (*derived*): closing the listener on leaving, which TN2277 advises so that incoming connections are
refused while suspended. The only client is the app's own web view, suspended with it, and the per-launch token
refuses any other (§1). On Android nothing local needs reopening (A3). Keeping QUIC alive in the background would
need a background mode and buys at most one handshake at the return, so it is left out.

So §4's counts become about 297 lines of Rust (299 with the keep-alive of the result below), 128 of Kotlin and 79 of
Swift. The page changes in nothing.

### The emulator cell (pre-registered 2026-12-26, before its counted run)

Only one thing in the Android column rests on reading alone and can be run without a phone: that a frozen app's
loopback WebSocket and listener survive, and that the page then gets its next frame. iOS's open cell, the reclaim,
cannot be run on a simulator, which runs on the Mac's kernel. It is owed to an iPhone and is not inferred.

* **Fixture:** `.github/workflows/page-whole-background.yml`, one API 36 x86_64 emulator with its own WebView (133.0.6943.137, `stock-webview.txt`), the lab
  shell (`lab/viewer-shell/android`), `LINK=ws`. The relay runs on the runner behind `adb reverse`, so the WebView's
  socket is a device loopback one, but the relay's own UDP socket is not frozen (A3 says UDP is never closed). The
  return visit of `run.sh` (`preset=on-demand`; at the return slice 28 is asked and must be painted within 20 s). Cells
  are away for {5, 60, 600} s × {home, screen}, two of each, in the order `random.Random(20261226)` gives. At 12 s and
  at the end, the app's `dumpsys activity processes` and the device's TCP lines on the relay's port are recorded.
* **Predictions:** P1, from 60 s up the process shows frozen at 12 s, if `use_freezer` is not off. P2, the
  WebView's loopback connection to the relay's port is `01` (established) at the end of every cell. P3, slice 28 is
  painted at the return in 12 of 12. P4, in 60 s and 600 s cells the relay's log ends the old session at the return
  and opens a new one; in 5 s cells it opens none.
* **Refuted by:** P2 failing in a frozen cell (the loopback is not exempt, and Android needs iOS's re-listen); P3
  under 12 (a return that fails); P4 failing either way (the idle arithmetic is wrong).
* **Decides:** | P1–P4 hold | the Android lines stand as above, the iOS lines rest on source, owed to an iPhone | ; | P2
  or P3 fails | Android needs the re-listen and its lines as well, counted again |.

**Result** (*measured*, behaviour only; run 51904392537 at `ff017f008`, raw rows in
[`page-kept-whole/background-51904392537/`](page-kept-whole/background-51904392537/); run 51903007511 stopped after its
first cell, because `adb` read the order list from stdin, and its one cell, the same as cell 1 here, is kept beside
it):

| cells | P1 frozen | P2 loopback WS at the end | P3 slice 28 painted | P4 new session at the return |
| --- | --- | --- | --- | --- |
| home, 5 s (2) | no (adj 700) | 2 of 2 | 2 of 2, 202 and 220 ms | none, 2 of 2 |
| home, 60 s (2) | no (adj 700 at 12 s and 60 s) | 2 of 2 | 2 of 2, 473 and 513 ms | 2 of 2, "timed out" |
| home, 600 s (2) | **yes** at the end (both processes, adj 900/910), not at 12 s | 2 of 2, the app's uid `01` while frozen | 2 of 2, 160 and 719 ms | 2 of 2, "timed out" |
| screen, 5 s (2) | no (adj 0) | 2 of 2 | 2 of 2, 101 and 108 ms | none, 2 of 2 |
| screen, 60 s (2) | no (adj 0) | 2 of 2 | 2 of 2, 153 and 156 ms | 2 of 2, "timed out" |
| screen, 600 s (2) | no (adj 0) | 2 of 2 | 2 of 2, 151 and 155 ms | 2 of 2, "timed out" |

The milliseconds are drive.js's from the ask to the paint, on an emulator: they order nothing and are no phone's.
`use_freezer` read `null` (the device default), and the freezer worked (cells 8 and 11).

**Verdict, scoped to one API 36 emulator with its own WebView and the relay on the runner.** P2, P3 and P4 hold. P1 is
refuted as worded: the app is not cached when it leaves, so it is not frozen 12 s in. Sent home it stays the previous
app (adj 700) through 60 s and is frozen by 600 s; with the screen off it stays at adj 0. This does not move the
decision. In the two frozen cells the loopback WebSocket stayed established and the return painted, as A3 reads. *Scope stated
2026-12-26*: with the relay on the runner, the device's end of that socket was `adb reverse`'s, so the frozen app held
neither the relay's listener nor its UDP socket; this shows the web view's socket kept, not the relay inside the app
kept (`lab/viewer-shell/android/run.sh` l. 24 at `ff017f008`; *corrected 2026-12-26*: cited l. 23, the `serve` call).
**The Android lines stand.** The iOS lines rest on source and are owed to an iPhone. One more line is owed in the
shared part: in every 60 s and 600 s cell the relay learnt that its session was dead only at the page's ask ("ended:
connection lost: timed out" in the same millisecond). The relay's close of the page's WebSocket (above) is counted at
~2. Its keep-alive is left out: a QUIC keep-alive below 30 s would keep the session through a foreground pause, but it
cannot run in a frozen or suspended app, so it is a foreground choice. Counted at ~2 more (*theory*), it brings the
shared Rust to about 299.

## Fixtures and limits

Every count is at `b9af2ae54`, by the rule in §4. Every ratio quoted is a reviewed page's: one API 36 x86_64 emulator
(WebView 162; §8's cell, its stock WebView 133), one iOS 26.2 simulator, or Linux runners. The phone inputs are sitting A's A5 and the links sitting of 2026-12-26 (§1), each one S23, one series.
No iPhone and no Mac were used. Tauri's network API and Apple's signing pages were not read. §1's sources (RFC 6265,
Fetch, HTML, WHATWG WebSockets, `CookieManager`, socket(7)) were read 2026-12-25; whether this WebView follows them is
step 4's check, not read in Chromium's source. Every
"about" in §4's last column is *theory* until the code exists.
§8's sources were read 2026-12-26: Android's and Apple's pages on that date, AOSP Connectivity `main` at
`2519a7873152`, WebKit `WebKit-7625.2.8.18.3`, Chromium `153.0.8010.0`, quinn `quinn-0.11.11`. TN2277 dates from 2011
(iOS 4). No newer Apple page on socket reclaim was found, and when iOS reclaims is undocumented by Apple's own word.
§8's emulator cell is one API 36 emulator with the relay on the runner. Its 600 s cells say nothing of Doze, which
needs a still, unplugged device, nor of a kill under memory pressure.

## In plain words, for the owner

Yes: the app that keeps our viewer page whole and makes only the network part native can be small.

Its native part is one piece of Rust that both phones share. It takes the server's frames over our QUIC connection and
hands them to the page inside the phone. The page already has a client for each way of handing them over, so not one
line of the page's network code changes.

*Corrected 2026-12-27.* This paragraph read: "It takes the server's frames over our QUIC connection and hands them to
the page over a WebSocket inside the phone. The page already speaks that WebSocket", with "about 285 lines, of which
220 already run in the lab", "about 120 lines of Kotlin and the iPhone about 70 of Swift, mostly to show the page".
Those counts are of that socket's form, now the fallback; the form recommended below is not counted in lines.

The review caught one thing wrong on Android, now corrected: there the app serves the page from a small server inside
the phone, which other apps can reach too. So the app makes a fresh secret at each start, gives it only to its own web
view, and both inside servers refuse anyone without it. The page server keeps one fixed port, so the viewer
keeps its cache and settings between starts; if another app already holds that port, the app stops with a message
rather than show anything. The first usable version now includes noticing a network change, which the page calls the
point of the app.

*Corrected 2026-12-27.* This paragraph read: "Of the ways tried, that inside-the-phone socket is the only one that cost
no more than the browser's own connection on the test machines. The leaner-looking ways, Android's shared memory and
its message channel, cost more in total, and shared memory still rests on a test library." That rested on a figure
taken before shared memory had its journal. Measured since, on one Samsung S23 (one day, both ends on the phone, so no
network's time) and on one emulator: shared memory with its journal costs about a third of the processor the browser's
own connection costs with decoding off and about three quarters with it on (that connection stalled in three of its
four counted visits, so both ratios carry its stalls), and on the emulator about half and four fifths of the
inside-the-phone socket's. The message channel sits between them. The socket is the leaner on the app's own screen
thread, in peak memory with decoding off and on (254.5 against 266.25 MiB, 329.45 against 369.95) and on the page's own
main thread with decoding off (0.569 against 0.648 s a GiB). Shared memory still rests on a test (alpha) library.
(Corrected 2026-12-27: the socket's lead read "only on the app's own screen thread and, with decoding on, in peak
memory".)

This page's recommendation, following your stated preference and not a verdict of yours: on Android, shared memory
where the web view offers it, else the message channel; on the iPhone, the app's own page address; the socket inside
the phone kept as the fallback on both. That drops the socket's listener, its port and its key at each start, and the
iPhone's reopening of it at each return.

On a network that blocks UDP, the native part should give up on QUIC after about a second and carry the same frames
over an ordinary web connection itself. It should also remember that network. The reader then waits about a second
once on such a network, not 4 seconds once a day per server. As the lab app stands today, it would show nothing there.
Fixing that is the third step of the list.

The way back is simple: delete the two small apps and the Rust piece. The page in the browser is the same file, and
the existing test already checks it in a plain browser.

*Added 2026-12-26, the app away and back (§8).* When the reader leaves the app and comes back, the little socket
inside the phone is not the problem on Android. The system closes an idle app's internet connections, but it leaves
those inside the phone alone, and the test machine showed that, even with the app fully frozen for ten minutes. What
does go is the connection to our server: after 30 silent seconds both ends give up, exactly as they do for the viewer
in a browser. At the return the app dials once more, and the slice asked was on screen each of the 12 times tried.
On the iPhone, Apple says plainly that it may take a sleeping app's sockets, the one inside the phone included, without
saying when. With the form recommended above there is no socket of ours inside the iPhone to open again: at the return
only the connection to our server is dialled again, and the page started again if iOS threw it away. Only the socket
kept as the fallback has to be opened again each time. The iPhone part could not be tried without an iPhone.
(Corrected 2026-12-27: this read "So the iPhone app must open its inside socket again each time it comes back, and
start the page again if iOS threw the page away. In all, coming back costs about 30 more lines across the Rust piece
and the two small apps, and none in the page." That is the fallback's return, and its count; the recommended form's
return is not counted in lines.)

On a real phone, one Samsung S23 ran the links on 12-26 (§1), the figures above; leaving the app and coming back has
run only on the emulator, and on no phone. (Corrected 2026-12-27: this read "Nothing here ran on a real phone. The next
real step is the 25-minute kit on the S23, which says whether the inside-the-phone socket holds on a phone".) Two things are yours to decide: allowing a release workflow to hold the
stores' signing keys, and whether a first version may leave the iPhone out until one is at hand.
