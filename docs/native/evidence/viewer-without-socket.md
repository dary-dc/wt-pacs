# Can the viewer in an app shell get its frames with no socket inside the phone?

*Protocol written 2026-12-23 by one session, before any counted run, and pushed first (its commit is cited in §Results).
Labels as in `CLAUDE.md`: **source**, **theory**, **derived**, **measured** (behaviour on a simulator or an emulator only),
**not found**.*

## The decision

[`viewer-in-app-shell.md`](viewer-in-app-shell.md) ran the product's viewer in both systems' web views, its frames over a
loopback WebSocket from a relay standing in for the app's native part. The ways into an app
([`ways-into-an-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-options/docs/app/evidence/ways-into-an-app.md)
§4.1 b–e, on `claude/app-options`) name links between the page and the app that need no socket in the phone. This
runs the same viewer, shells and passes with the WebSocket replaced, one link at a time, and says for each what changes
in the page, what it does in the background and across an emulated network change, and how many times a frame is
copied between the app and the page.

| outcome, per link | leads to |
| --- | --- |
| every pass holds as it did over the WebSocket | the link can replace the loopback socket for that system; its lines and copies are what it costs |
| a pass fails | the cause is named; a cause in the carrier or the shell is ours and fixed here, one in the platform is the link's cost |
| the link cannot be built or offered (an API absent in the web view) | the link is out on that web view, with the API's own words |

## The links (*source* for what each platform offers, the rest this branch's)

| link | system | page → app | app → page |
| --- | --- | --- | --- |
| **scheme** | iOS | a `fetch` of `viewer://app/carrier/up?session=…&m=…`, the FoD message in the query | one streamed `fetch` body from `viewer://app/carrier?ask=…`, `WKURLSchemeHandler` calling `didReceive` per message |
| **messages** | Android | `postMessage` of text on a `MessagePort` the app made (`WebViewCompat.createWebMessageChannel`) | `ArrayBuffer` messages on that port (`WebMessageCompat(byte[])`, WebView 116 and up) |
| **shared memory** | Android | the same port | the bytes written into one `SharedArrayBuffer` the app allocated (`androidx.webkit` 1.19.0-alpha04), a text message naming each write's place, the page's reads returned as credit |
| **HTTP/3 `fetch`** | Android | the web view's own HTTP/3 request to the server, no native part | its body |

The first three keep the WebSocket mapping's bytes as they are (`docs/WIRE.md` §The WebSocket mapping): binary is the
shared media stream, text is one FoD message. One new carrier, `client/transport/ts/app-session.ts`, sits behind
`TransportSession` (`docs/CLIENTS.md` §The seam) and is chosen as the client `app`; the transport file's `ws_url` names
the link (`viewer://app/carrier` or `port:`). On the app's side the native part is still the relay
(`lab/loopback-relay`): the shell's own WebSocket client dials it, so the phone's app talks to the page with no socket and
to its stand-in native part over one (the relay stands in for an in-process QUIC client, as in
[`relayed-page-cost.md`](relayed-page-cost.md)). On Android the port reaches the page's main thread and the page
passes it to the downloader's worker, where the carrier runs.

**HTTP/3 `fetch`** needs a frame door on HTTP/3 at the server, which the product does not have; the lab's
(`server/src/transport/lab_get.rs` on `claude/frames-over-http3-design`) serves a synthetic series, not the viewer's. So
this link is run apart, not in the viewer: the question it answers is [`ways-into-an-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-options/docs/app/evidence/ways-into-an-app.md)
§6's, whether the web view's HTTP/3 connection **moves** with the network (the server sees the same connection from a
new address) or is **re-dialled** (a new handshake), which Chromium's sources leave open for WebView (its O4 against O5).
That lab page's ranged fill (`frames-over-http3.md`, the arm `fetch-fill`) is opened in the Android shell's web view
instead of Chromium, across the same emulated switches.

## The page and the fixture

As [`viewer-in-app-shell.md`](viewer-in-app-shell.md) §The page and §The fixture: the shipped viewer, its start-up guard
relaxed on the branch; `dbts_a1`, 56 frames of 1142 × 1785, 12-bit HTJ2K with digests; the iPhone 16 simulator on
iOS 18.6 and iOS 26.2; one x86_64 Android 16 emulator with its own WebView (*stock*, 133) and the Chromium snapshot's
(162). The Android page is still served by the shell's loopback server (`AssetServer.kt`): that page's setup run 5 found
the page cannot start from `shouldInterceptRequest`, so on Android the page's files still need a socket in the app;
the frames do not.

## The visits and the passes

The visits, the passes and their rules are [`viewer-in-app-shell.md`](viewer-in-app-shell.md) §The visits and the
passes, unchanged, run once per link. On Android each read-back's worst |Δ| is held to that page's WebSocket rows on
the same emulator (1, its paint, not a link's), so *fill* holds there at a worst |Δ| ≤ 1; every other rule is as written.

Two more, the native leg dialled at `10.0.2.2:47100` (the host's loopback through the emulator's network) rather than
`adb reverse`, so a switch reaches it:

| pass | visit | rule |
| --- | --- | --- |
| across a network change | change, Android | after the first frame, Wi-Fi off (`svc wifi disable`, the default network cellular within 30 s), then the slider to slice 20: `20 / 56` painted within 20 s; Wi-Fi on (the default Wi-Fi within 30 s), the slider to slice 40: `40 / 56` painted within 20 s |
| the copies of a frame | first | counted in the carrier and the shell from the code, each crossing named (*derived*, not timed) |

The change is run in 3 rounds per link and WebView; the iOS simulator shares the Mac's network and has no switch to
emulate here (not run).

**HTTP/3 `fetch`, apart.** `frames-over-http3.md`'s server and `fetch-fill` page at that branch's commit `8c7d66454`,
the page in this shell's `WebView` (stock 133, then snapshot 162) instead of Chromium, 10 rounds of one drop and one
return each. Read by its own `handover.py lab-get-summary`: `moved`, `died` (a new connection), `kept`, `fell back`.

## Predictions (theory)

* **Scheme, iOS.** Every pass holds as over the WebSocket, iOS 18.6's cache again failing on its own cause
  (`createWritable`); the body streams (*source*: `WKURLSchemeTask.didReceive(_:)` may be called repeatedly), so the first
  frame does not wait for the fill's end. Refuted by: a worker's `fetch` of the app's scheme refused, or the first frame
  painted only after the whole fill.
* **Messages, Android, both WebViews.** Every pass holds; the port reaches the worker. Refuted by: the port refused in the
  worker's transfer, or binary arriving as text.
* **Shared memory, Android.** Stock 133: the feature absent (`WEB_MESSAGE_SHARED_ARRAY_BUFFER` false), the link not
  offered. Snapshot 162: offered only if the page is isolated (its allowlist): then every pass holds. Not known which.
* **Across a network change** (scheme excluded): the native leg's TCP socket dies with Wi-Fi, the carrier closes, the
  downloader re-dials through the same port, and both asked slices paint; the page's link itself never breaks (it has
  no socket). Refuted by: an asked slice not painted, or the port lost.
* **HTTP/3 `fetch`.** Leaning to `moved` (Chromium's change signal is propagated in WebView, O6) but not known (O5's
  exclusion of WebView): either outcome decides the question for these WebViews.

## Limits, stated before the runs

Behaviour only: no time from a simulator, an emulator or a CI runner is a phone's, and none is quoted as the link's cost.
The native part is a stand-in reached over a socket; a phone's app would hold its QUIC client in process. The emulated
switch is the emulator's two networks on one host's NAT, not a carrier's. One series, one codec, one window; the
background is a few seconds; no low memory, no locked screen. The HTTP/3 arm runs a lab page and a lab server path, not
the viewer.

## Setup runs (before the counted run)

Setup runs fix the carrier, the shells and the harness, never the passes or the rules above; one round each, rows under
[`viewer-without-socket/`](viewer-without-socket/), one folder per run's commit.

1. `cbfafb4b7`, `e8ade2cfa`: the Android shell did not compile (a listener's return type); cancelled.
2. `00ccbde2a` (run 51273984053). **Messages**, both WebViews: every pass, the change included: at Wi-Fi's loss the
   shell's socket to the relay ended ("Software caused connection abort"), the carrier closed, the downloader dialled
   again through the same port and the asked slice painted. **Shared memory**, stock 133: the feature absent
   (`WEB_MESSAGE_SHARED_ARRAY_BUFFER` false); the shell then failed on a null ring, which hid that cause (fixed); snapshot
   162 not run (the last arm's server still held its port: run.sh now waits for it). **Scheme**, iOS: every pass;
   on iOS 18.6 the *again* row was the *first* visit's file, read before the relaunched app removed it (`ios/run.sh`
   now removes the files before each launch; the previous page's counted rows were checked: each *again* row is its own
   visit). **HTTP/3 `fetch`**: the lab page never started in the WebView: its first ranged `GET` failed ("Failed to
   fetch") and no request reached the server.
3. `797c4485c` (run 51280321799). **Shared memory**, snapshot 162: the app crashed at its first write, *measured*:
   `java.lang.UnsupportedOperationException: Posting SharedArrayBuffer over MessagePort is not supported`
   (`AppWebMessagePort`, logcat). The release notes name only two ways, *source*: "this can be used in
   `WebMessageCompat` for `WebViewCompat#postWebMessage` and `JavaScriptReplyProxy#postMessage`" (androidx.webkit
   1.19.0-alpha03, fetched 2026-12-23). So the shell posts the shared memory to the page's window
   (`postWebMessage`), and the page hands it to the downloader's worker beside the port. **HTTP/3**: unchanged.
4. `b0edbd933` (run 51286170886). Every link held every pass it was run for, one round: scheme on both iOS runtimes
   (iOS 18.6's cache aside), messages on both WebViews, shared memory on the snapshot; shared memory on stock 133 not
   offered. **HTTP/3**: the WebView's net log shows the `GET` bound to a QUIC job whose UDP socket opened and never
   connected, ending `net_error -106` (`ERR_INTERNET_DISCONNECTED`). The shell held only `INTERNET`; it now also asks
   for `ACCESS_NETWORK_STATE`. *Theory, not traced*: Chromium on Android binds a QUIC socket to the network the system
   names, which an app without that permission cannot read.
5. `34361095d` (run 51291032385), HTTP/3 alone, 2 rounds per WebView: with the permission, every `GET` reached the
   lab path and each switch's outcome was `moved` (4 of 4 per WebView), no frame lost.

**The counted run** is the first run of `.github/workflows/app-trial-no-socket.yml` started by the push of the commit
that adds this paragraph: 3 rounds per link and system, 10 per WebView for HTTP/3, counted whatever it shows.
