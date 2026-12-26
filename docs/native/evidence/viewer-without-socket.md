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
shared media stream, text is one FoD message. One new carrier, `client/transport/ts/app-session.ts` (on `claude/app-trial-no-socket` at `63d2333c8`, not in the release), sits behind
`TransportSession` (`docs/CLIENTS.md` §The seam) and is chosen as the client `app`; the transport file's `ws_url` names
the link (`viewer://app/carrier` or `port:`). On the app's side the native part is still the relay
(`lab/loopback-relay`): the shell's own WebSocket client dials it, so the phone's app talks to the page with no socket and
to its stand-in native part over one (the relay stands in for an in-process QUIC client, as in
[`relayed-page-cost.md`](relayed-page-cost.md)). On Android the port reaches the page's main thread and the page
passes it to the downloader's worker, where the carrier runs.

**HTTP/3 `fetch`** needs a frame door on HTTP/3 at the server, which the product does not have; the lab's
([`server/src/transport/lab_get.rs`](https://github.com/dary-dc/wt-pacs/blob/8c7d66454f47753f6b98e52a09ba1814a71f3c4a/server/src/transport/lab_get.rs) at `8c7d66454` on `claude/frames-over-http3-design`) serves a synthetic series, not the viewer's. So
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
   (`postWebMessage`), and the page hands it to the downloader's worker beside the port. **HTTP/3**: unchanged
   (`h3-stock-driver.log` keeps the error; its traceback, which named the runner's paths, is cut from the copy).
4. `b0edbd933` (run 51286170886). Every link held every pass it was run for, one round: scheme on both iOS runtimes
   (iOS 18.6's cache aside), messages on both WebViews, shared memory on the snapshot; shared memory on stock 133 not
   offered. **HTTP/3**: the WebView's net log shows the `GET` bound to a QUIC job whose UDP socket opened and never
   connected, ending `net_error -106` (`ERR_INTERNET_DISCONNECTED`). The shell held only `INTERNET`; it now also asks
   for `ACCESS_NETWORK_STATE`. *Theory, not traced*: Chromium on Android binds a QUIC socket to the network the system
   names, which an app without that permission cannot read.
5. `34361095d` (run 51291032385), HTTP/3 alone, 2 rounds per WebView: with the permission, every `GET` reached the
   lab path and each switch's outcome was `moved` (4 of 4 per WebView), no frame lost. The run was then cancelled
   (gh api: `cancelled`): its `h3` job had finished (`success`), the Android job was cancelled and the iOS job skipped.

**The counted run** is the first run of `.github/workflows/app-trial-no-socket.yml` started by the push of the commit
that adds this paragraph: 3 rounds per link and system, 10 per WebView for HTTP/3, counted whatever it shows.

## Results, 2026-12-23 (measured, behaviour only)

The protocol was pushed at `80ffabd29` before any run; the counted run was named at `12065d4d1` before it started.
**Counted run**: 51294237620 at `12065d4d1`, rows
[`viewer-without-socket/run-51294237620-12065d4d1/`](viewer-without-socket/run-51294237620-12065d4d1/);
`python3 lab/viewer-shell/verdict.py --android-delta 1` on its two row files gives the table. Every visit wrote its row;
none timed out, no content or render process was lost. Fixtures as §The page and the fixture: Xcode on `macos-15`, the
iPhone 16 simulator on iOS 18.6 and 26.2; Android 16 `BE2A.250530.026.F3` on one x86_64 emulator, WebViews
133.0.6943.137 (*stock*) and 162.0.8232.0 (*snapshot*).

| pass | iOS 18.6, scheme | iOS 26.2, scheme | stock 133, messages | snapshot 162, messages | stock 133, shared memory | snapshot 162, shared memory |
| --- | --- | --- | --- | --- | --- | --- |
| first frame | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 0 of 3: **not offered** | 3 of 3 |
| fill, painted = decoded | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 0 of 3 | 3 of 3 |
| jump | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 0 of 3 | 3 of 3 |
| scroll | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 0 of 3 | 3 of 3 |
| second visit from the cache | **0 of 3**: none read from the cache | 3 of 3 | 3 of 3 | 3 of 3 | 0 of 3 | 3 of 3 |
| back from the background, a frame asked | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 0 of 3 | 3 of 3 |
| across a network change | not run (no switch on the simulator) | not run | **2 of 3** | 3 of 3 | 0 of 3 | 3 of 3 |

Beside the passes (*measured*): every frame of every visit passed its digest; the read-backs' worst \|Δ\| was 0 on iOS
and 1 on the emulator, as over the WebSocket ([`viewer-in-app-shell.md`](viewer-in-app-shell.md)); the page was
isolated on 162 (its allowlist) and on neither iOS nor 133. iOS 18.6's cache fails on its own cause, as over the
WebSocket (`createWritable` undefined there).

* **Shared memory on stock 133 is not offered**: `WEB_MESSAGE_SHARED_ARRAY_BUFFER` is false there, so the shell closes
  each dial with that reason (every row: "the app's link closed (1011 shared memory not offered by this WebView)").
  On 162 it is offered, but only to the window: a `SharedArrayBuffer` posted on a `MessagePort` throws (setup run 3).
* **Across a network change**: at each Wi-Fi loss the shell's socket to the relay ended ("Software caused connection
  abort", every row), the carrier closed, and the downloader dialled again through the same port; the asked slice
  painted, then again after Wi-Fi's return (8 of 9 on messages and shared memory together). The page's link to the app
  never broke: it has no socket. **The one miss** (stock 133, messages, round 3): Wi-Fi went 0.6 s after the dial,
  right after the first frame painted; the page then showed "error: connect: the downloader failed to start: the app's
  link closed (1006 …)" and dialled no more. *Derived from the code*: a session lost before the downloader reports
  `started` fails the start (`client/transport/consumer.js`, "A failure before `started` is the start itself failing"),
  and no carrier is named in that path, so a WebSocket or WebTransport session lost in that window would end the page
  the same way (*theory*, not run). Its fix row is appended (§Owed).

**HTTP/3 `fetch`, apart** (rows `h3-stock/`, `h3-snapshot/`, `handover.py lab-get-summary`): every round began on
Wi-Fi with no cellular network (`rounds.jsonl`); the fill's one ranged `GET` **moved** at 10 of 10 drops and 10 of 10
returns in each WebView, 133 and 162, a `GET` in flight at each, no frame failed or bad, none retried. *Measured*, as an
order on this runner and never a phone's time: the longest gap between frames across a switch (`longest_silence_ms` in
each `summary-fetch.txt`) was 1003–1186 ms at the drops and 1005–2107 ms at the returns on 133, 1003–1112 and
1002–1688 ms on 162, against the server's pace of about 1 s a frame (corrected 2026-12-23 from "1.50–2.11 s", which no
reading of the rows gives); Chromium's own run (`frames-over-http3.md`) gave 1.00–1.18 s on another run, not
interleaved, so the two are not compared. **The move is the WebView's own** (*measured*, the last of the 10 rounds in
each WebView: the net log the workflow keeps spans that round alone, `netlog.json.gz`, read by
`lab/viewer-shell/netlog_migration.py`): at Wi-Fi's loss `QUIC_CONNECTION_MIGRATION_WAITING_FOR_NEW_NETWORK`, then
`…_SUCCESS_WAITING_FOR_NETWORK` and `…_SUCCESS` when the cellular network connected; at Wi-Fi's return
`…_ON_MIGRATE_BACK` and `…_SUCCESS_AFTER_PROBING`; on 162 also one `…_ON_PATH_DEGRADING` answered by `…_FAILURE`
("Migration on path degrading not enabled"). So in that round the session was moved by Chromium's connection migration,
not by the kernel re-routing an unbound socket; the other nine rounds' logs were not kept. Only after the shell held `ACCESS_NETWORK_STATE` did the WebView's QUIC socket
connect at all (setup run 4).

## Rerun 2026-12-26: the page's own choice of client (measured, behaviour only)

*Question.* Without `WebTransport`, does the page take the app's client when the shell's transport file names `"app"`
and no link names one? Before (CI run 51915220881 at `aaa2e37f0`, rows on `claude/page-whole-android`) it took `ws`,
handed `viewer://app/carrier` to `new WebSocket` and drew nothing, 6 of 6 visits. `viewer/head.js` now obeys a file's
`"app"`; `crafted.mjs` holds it (fails on the parent and on two mutants).

**Run**: 51921662678 at `7dfce4bb3`, workflow `app-client-without-webtransport` on `claude/app-client-without-webtransport`,
`LINK=scheme ROUNDS=1 lab/viewer-shell/ios/run.sh` with no `client=` in any link; rows
[`viewer-without-socket/ios-51921662678-7dfce4bb3/`](viewer-without-socket/ios-51921662678-7dfce4bb3/). Fixtures: Xcode
16.4 on `macos-15`, the iPhone 16 simulator on iOS 18.6 and 26.2, the demo's set `dbts_a1` (56 frames, HTJ2K), one round.

| visit | iOS 18.6 | iOS 26.2 |
| --- | --- | --- |
| first (check) | client `app`, 56 of 56 exact | client `app`, 0 received: the session was lost and could not be re-dialled |
| again (check) | client `app`, 56 of 56 exact | as first |
| return | client `app`, 0 received, as above | as first |

*Verdict, scope: one round, simulators.* The choice is fixed: every visit names client `app` and dials the relay over
the scheme link (the relay's log opens a session for each). The frames are not: from 18.6's return on, the relay's dial
to the series' server gets no QUIC answer in 1 s and then `Connection refused` on TCP (1 260 sessions so, relay log
line 231 on), so nothing arrives. The server's stderr is empty and its stdout was not kept; why it stopped answering is
not known. *Corrected 2026-12-26 (§The server lost, below): the server did not stop; one QUIC miss sent every later
session to a TCP door the fixture's server did not open.* The 12-23 counted run above had 3 of 3 on both runtimes on the same script's form, so this is new since, or
a flake.

**Second run**: 51926435707 at `c2fe91544` (docs and a workflow line only since `7dfce4bb3`), same fixtures, rows
[`viewer-without-socket/ios-51926435707-c2fe91544/`](viewer-without-socket/ios-51926435707-c2fe91544/). Client `app` on
every visit again; iOS 18.6 again 56 of 56 exact; 18.6 first 45 of 56 exact and 11 never arrived, the scheme link's
session ending every 13–17 s and the page re-dialling five times (relay log, sessions 1 to 6); from 18.6's return on the
same loss of the server, no QUIC answer then `Connection refused` (1 259 sessions). So the loss repeats, at the same
visit: not a flake. A row of its own finds why. The parent's own iOS run at `b8a3152c9` (run 51919220334, `client=app` in its links)
drew nothing for a third reason: its workflow built the transports with `--product`, which leaves out
`dist/app-session.js` ("Importing a module script failed", 6 of 6); `page-whole-android.yml` now builds them all.

## The server lost, 2026-12-26 (measured, behaviour only)

*Question.* In the two runs above, from the third visit on, does the series' server exit, or live and stop answering?
*Protocol* (the row's plan, 2026-12-26): `run.sh` logs each served process after every visit and after each install
(`host/served.log`: alive with its RSS and sockets, or its exit status), the server's stdout (its log) kept, macOS's
log of the process kept; the workflow `ios-shell-server-lost` on `claude/ios-shell-server-lost`. Fixtures as above:
Xcode 16.4 on `macos-15`, the iPhone 16 simulator on iOS 18.6 and 26.2, `dbts_a1` (56 frames), `LINK=scheme`.

| run | commit | rounds | server | relay's QUIC misses | check visits exact |
| --- | --- | --- | --- | --- | --- |
| 51945886097 | `2ca409ece` | 1 | alive, UDP 4433 bound, after every visit | 0 | 4 of 4 |
| 51949416540 | `edb10b233` | 3 | alive, UDP 4433 bound, after every visit; no exit, no signal until the run's end | 1 | 4 of 12 |
| 51957011027 | `82a5268fb` (the fix) | 3 | alive, UDP 4433 bound, after every visit | 1 | 12 of 12 |

Rows: [`ios-51945886097-2ca409ece/`](viewer-without-socket/ios-51945886097-2ca409ece/),
[`ios-51949416540-edb10b233/`](viewer-without-socket/ios-51949416540-edb10b233/). In the second, during iOS 26.2's
first return, relay session 8's handshake took over 1 s (session 4 had ended with `rtt_us=4075210` in the
server's log, the host loaded, two simulators booted; session 7, just before it, with 658 µs); the server logged that handshake as aborted by the peer. The
relay then marked network 0 as dropping UDP (`lab/loopback-relay/src/lib.rs`, `udp_dropped`), which nothing clears
while the network stays 0, as it does in a simulator's shell. Sessions 9 to 4 860 went straight to TCP, never QUIC, and
met `Connection refused`: `serve.sh` started the server's WebSocket only for `LINK=fallback`. The server logged no
session after the miss. So the "server lost" of the two runs above was the relay's memory meeting a fixture with no TCP
door; what slowed the handshake past 1 s is not shown (*theory*: the loaded runner).

*Fix* (`claude/ios-shell-server-lost`): `serve.sh` starts the server with its WebSocket on every link, as
`lab/page-whole/relay_checks.sh` and the product's server do; the `fallback` link keeps only its origin. It removes the
link-specific flag set. Android's `run.sh` and `lean.sh`, which source `serve.sh`, get the WebSocket too, not rerun
(*theory*: the same relay path). `lab/viewer-shell/serve_checks.sh` (root, Linux) drops the server's UDP and fills 8 frames through
`serve.sh`'s relay: on the parent 0 frames and exit 1, on the fix 8 of 8 over TCP; with the drop removed it fails too
(no `over TCP` line); the same check green in the run's Linux job. **Checked** (run 51957011027, rows
[`ios-51957011027-82a5268fb/`](viewer-without-socket/ios-51957011027-82a5268fb/)): the miss came again (relay session 4,
iOS 26.2's first visit of round 1) and the 16 sessions after it went over the server's WebSocket: every check visit 56
of 56 exact on both runtimes, every return a frame asked and drawn, 3 of 3 each; iOS 18.6's second visit read nothing
from the cache, as on 12-23. *Scope*: one run of three rounds, simulators, behaviour only. The relay's rule, one miss remembered for the network's life where the browser's client remembers a
host's for a day and probes back, is a question queued of its own.

## What changes, what it costs

**In the page** (*measured* from the diff against `claude/viewer-in-app-shell`): the carrier
`client/transport/ts/app-session.ts`, 195 lines, a new file behind `TransportSession`; outside it 16 lines added and 4
removed in five files: the client `app` named (`viewer/head.js`, `ts/build.sh`), the app's port and shared memory
passed from the window to the downloader's worker (`viewer/viewer.js`, `view/view.js`, `transport/downloader.js`).
The scheme link needs none of the five but the client's name. The transport file's `ws_url` names the link: a product
form would give it its own key. **In the app**: iOS 87 lines of Swift (the scheme's `/carrier` and its relay
client); Android 135 (`Carrier.kt`) and the port and shared memory in the activity. The page's close on the scheme is
the `fetch`'s abort, which stops the handler's task and closes the relay (`Shell.swift`, `stop`; that WebKit stops the
task on an abort is *theory*, not run since the `/close` request was dropped, 2026-12-23). Each page→app message is a
`fetch` of its own (`/up`): nothing binds WebKit to start the handler's tasks in the page's order (*theory*, not seen in
these rows); a product form would carry an order in the query. The contract's clauses run on each
link over a JavaScript model of the shells' side (`client/contract/fake-app.ts`, at `63d2333c8`): 73 of 73 checks per link, one clause
given a tick for the close to cross to the app (a dial the page abandons is closed one message later). The fake's
scheme body is cut at seeded boundaries, each record's header included, as WebKit may cut it; a media payload stays one
piece after its header, since the clauses count a read per media chunk, so a payload split across pieces is not driven.

**Mutants** (2026-12-23, `app-session.ts` changed, rebuilt, the contract run on the named link; the WASM client not
built, so its clauses not run): the scheme's `if (have < 5) break;` removed: 21 checks fail and the run ends on an
uncaught error (it survived the fake's earlier whole headers); the scheme's `abort.abort()` removed from `close`: 1
fails, "the dial it abandoned is closed, not left open"; the record's length read big-endian: 13 fail; the shared
memory's credit never returned: 3 fail; `ring.slice` made a view: 1 fails, "frames larger than the ring arrive exact";
the app's `close` ignored on the port: 9 fail; the 4000 offset of a close code dropped: 2 fail. None survives.

**The copies of a frame** between the app's memory and the session's own buffer (*derived* from the code; the web
views' insides *theory*), the session's copy into its wire buffer counted once for every link:

| link | in the app | crossing into the page | in the page | total |
| --- | --- | --- | --- | --- |
| scheme, iOS | 1 (the record's header joined to the payload, `head + payload`; two `didReceive` calls would drop it) | ≥ 1, WebKit's IPC to the web content process (*theory*) | 0 (a view of the chunk) + 1 | ≥ 3 |
| messages, Android | 1 (`ByteString.toByteArray`) | ≥ 1, the WebView's message to the renderer (*theory*) | 0 + 1 | ≥ 3 |
| shared memory, Android | 1 (into the ring) | 0 (a short text notice per write) | 1 (`ring.slice`, before the credit returns) + 1 | 3 |

**In the background and on return**: every link held the pass on every system where it was offered (15 s away; whether
the asked frame came on the same session or a new dial is not told apart by these rows).

**The phone's times for each link, quoted, not remeasured** ([`local-link-cost.md`](https://github.com/dary-dc/wt-pacs/blob/claude/phone-sitting-1-read/docs/native/evidence/local-link-cost.md)
§6 on `claude/phone-sitting-1-read`, *measured* on one S23, Android 16, WebView 159.0.8154.107, 2026-12-22, read
2026-12-23): "app scheme | 10.98 (11.94)" ms a frame, "299.5 (305.6)" ms a 34 MB fill; "message port | 3.52 (3.91)",
"59.0 (61.2)"; "shared buffer | 1.30 (1.41)", "27.8 (31.8)"; the loopback WebSocket "not measured"; and "Against the
network's 53–65 ms a frame and 6.9–8.4 s a fill (§1, another evening): **no link binds**". No iPhone was timed.

## Verdict

**Scope**: two iOS simulator runtimes on one Mac runner, one x86_64 Android 16 emulator with two WebViews, CI, one HTJ2K
series; the native part a stand-in relay over a socket; behaviour only.

* **The page needs no socket to the app on either system.** The product's viewer, its client given one new carrier,
  opened, filled exact, jumped, scrolled, came back from the background and asked a frame over the app's own scheme
  on iOS (18.6 and 26.2) and over a message port on Android (133 and 162), as it did over the loopback WebSocket; on
  Android it came through an emulated network change by dialling again (8 of 9 counting shared memory).
* **Android's shared memory** works only where the WebView offers it (162 here, not 133), only once the page is
  isolated, and only posted to the window; it is an alpha library's (androidx.webkit 1.19.0-alpha04).
* **Android's HTTP/3 `fetch` in the WebView moves with the network** on this emulator, 133 and 162 alike, 20 of 20
  switches each, by Chromium's own connection migration in the one round whose net log was kept per WebView, so the
  exclusion of WebView read in Chromium's source (*O5*) does not show here; the app must hold
  `ACCESS_NETWORK_STATE` for the socket to open at all.
* **One defect, not the links'**: a session lost in the second after a page's first dial ends the page instead of
  dialling again (1 of 9 changes); fix row appended.

## Owed

* The start-up loss (above): **START-LOSS-REDIAL** and its review, appended to the queue on 2026-12-23: reproduce in the
  downloader's rig on the WebSocket and the `app` carrier, then dial again where a session is lost after its open.
* Not shown here: a phone (any time), an iPhone's scheme timed, a QUIC client in the app in place of the relay, a move
  on iOS, the page's files served without a socket on Android (they still come from the shell's loopback server,
  `viewer-in-app-shell.md` setup run 5).

## In plain words, for the owner

We took the real viewer page inside the two small test apps and replaced the hidden local network connection between
the page and the app with ways that use no network at all: on iPhone the app answers the page's requests itself,
streaming the pictures as an ordinary download; on Android the app hands the page a private message channel, and in
one variant writes the pictures straight into memory both can read. On every system where each way exists, the viewer
behaved exactly as before: all 56 pictures intact, jumping, scrolling, leaving the app and coming back. On Android we
also switched the emulated phone from Wi-Fi to mobile data and back; the app's connection to the server dropped, the
page reconnected through the same channel and showed the asked pictures, 8 times out of 9. The one failure was ours
and not the channel's: if the network changes in the very first second after the viewer opens, the viewer gives up
instead of reconnecting; a fix is queued. The shared-memory way only exists on the newest Android web view and comes
from a test release of Google's library. Separately, we checked whether Android's built-in web view, downloading over
HTTP/3 by itself with no app code, keeps its connection when the network changes: it did, every time, on both web view
versions, provided the app declares that it may read the network's state. Nothing here is a phone's speed; the phone's
earlier timings said none of these channels is slow enough to matter. **Owner's choices**: which link a product app
would use (iOS has only the scheme; on Android messages work everywhere from WebView 116, shared memory only on the
newest and from an alpha library), and whether Android's own HTTP/3, which moves without any app code, is preferred
over any app-side part there.

The iPhone runs of 12-26 that seemed to lose the server did not: the server kept running the whole time. The small
stand-in for the app's network part gives QUIC one second to answer; once, on a busy test machine, it took longer, and
from then on the stand-in sent everything over the ordinary web connection, which our test setup had not switched on.
The setup now switches it on, as the real server does, and the rerun drew every picture on every visit. The stand-in
never trying QUIC again after one slow second is a waste a real app would pay for; deciding how it should come back to
QUIC is queued as its own question.
