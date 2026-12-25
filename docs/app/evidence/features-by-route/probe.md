# The features probe: the page's not-known cells, used on emulators and simulators

*Protocol pre-registered 2026-12-24 23:18 UTC (`ef73e4623`) by the session that built the probe, before any counted run, from
[`../features-by-route.md`](../features-by-route.md) §3 and §6. The probe is `lab/devices/features-probe/`; the workflow
`.github/workflows/app-features-probe.yml`. Behaviour only: no speed, no memory limit and no hardware decoder is
concluded from it; §6's items 2 (n7), 5 (n15) and 7 (n22) stay owed on a device whatever it shows.*

## Protocol

**The page** (`features.html`) uses each need and reports what happened, one JSON row a load, posted to the run's
server and handed to the app where the app listens (iOS's `result` handler, Android's `probeApp.save`):

| case | need, §6 item | what the page does |
| --- | --- | --- |
| `av1` | n6, item 1 | in a module worker, the client's own `av1-webcodecs.js` `probe` of each layout (`g8`, `g10`: a 16×16 unit and its FNV-1a), and `VideoDecoder.isConfigSupported` of each layout's codec string, `prefer-software` (as the client configures) and `no-preference` |
| `webTransport` | n12, n14, item 3 | one session, one bidirectional stream asking 32 MiB (past 23 MiB) from `wt_server.py`; exact when every byte i is i mod 251 (sampled every 4093 bytes and each read's last); first with `serverCertificateHashes`, then, if that is not ready, by the system's trust; `getStats` where it exists |
| `storage` | n9, item 4 | `estimate`, `persisted`, `persist` |
| `kept` | n20, n31, n8, item 6 | writes a token to `localStorage`, IndexedDB, a cookie and the origin's private file system; the app or browser is ended and launched again on the same URL with `phase=read`, which reads each back |
| `fullscreen` | n25, item 8 | `fullscreenEnabled`, the two request methods, and one request without a gesture |
| `beacon` | n27, item 9 | `sendBeacon` of a 65 535-byte text body to the server, then a `keepalive` `fetch` of the same; the server says how many bytes arrived |
| header | n5, n33, item 10 | `isSecureContext`, `crossOriginIsolated`, `typeof SharedArrayBuffer` |

**Routes.** Android 16 emulator (`android-36;google_apis;x86_64`), the app shell probe opened on the page by its `url`
extra: **A-app** (`https://appassets.androidplatform.net/coop/`, the client's isolation headers) and **A-net** (the
page from the runner over https, the same headers), each on the image's own WebView and on the Chromium snapshot's
(1779747, `viewer-in-app-shell.md`'s fixture), WebView started with `--ignore-certificate-errors`; Chrome for Android
where the image has it, else the runner's own Chrome as the control (desktop, named so). iOS simulators, the newest
iOS 26 and iOS 27 runtimes the runner has: the iOS shell probe as **I-app** (`probe://app/`), **I-app-fullscreen**
(the same with `isElementFullscreenEnabled` set), **I-net** (https, the run's CA trusted), **Safari** (the control);
and the header alone on `probe://`, `tauri://`, `capacitor://` and https, each under `/iso/` with COOP and COEP sent
(Tauri's and Capacitor's iOS schemes served by the probe's own handler: their scheme names, not their frameworks).

**Rounds.** Three, routes in a seeded order a round (seed 20261224 + round). A cell is answered when its three rounds
agree; otherwise it is reported as unsettled, with each round's answer.

**What each cell is expected to show** (*theory* from §3; each line says what refutes it):

| need | Android WebView, A-app and A-net | iOS, I-app and I-net | controls |
| --- | --- | --- | --- |
| n6 | both layouts supported (`prefer-software` too) and exact, both WebViews (Chromium's dav1d) | not supported: AV1 only where hardware exists, and the runner's chip has none (*theory*); a "supported" refutes it | Chrome as Android; Safari as iOS |
| n12 | ready with hashes, 32 MiB exact, both WebViews | iOS ≥ 26.4: ready (MDN 26.4) and exact; whether hashes are taken **not known**; I-app as I-net (**not known**); below 26.4: no `WebTransport` | Chrome as Android; Safari as I-net |
| n14 | `getStats` absent at 133, present at the snapshot (MDN 160) | present from 26.4 | as their engines |
| n9 | `estimate` gives a quota above 0; `persist` a boolean | `estimate` above 0 at I-net; I-app **not known** | as their engines |
| n20, n31, n8 after relaunch | every store kept, both routes | I-net every store kept; I-app **not known** (a cookie on a custom scheme expected not kept, *theory*, weak) | Chrome every store; Safari every store |
| n25 | `fullscreenEnabled` true, both methods present; the request without a gesture refused | I-app and I-net: no element API (MDN `webview_ios: false`); I-app-fullscreen **not known**, the question | Safari on an iPhone: none ("Only available on iPad") |
| n27 | 65 535 bytes arrive by each | I-net arrives; I-app to our https server **not known**, *theory* yes | arrive |
| n5 on schemes | — | `probe://`, `tauri://`, `capacitor://` not isolated (as `ios-shell.md` i1 measured for `probe://`); https isolated (i1b) | — |

A cell answers its §6 item only for the engine version the row names; the emulator's and simulator's processor, GPU
and memory are the runner's, so nothing about a phone's hardware is concluded.

## Protocol, amended 2026-12-24 23:31 UTC after the setup run, before any counted run

Run 51685145620 (`c994f18cd`) is a **setup run**: its Android rows are kept raw in
[`probe/setup-51685145620/`](probe/setup-51685145620/) and count for nothing; its iOS job never started (below). It
found three faults of the tools, not of the engines, each fixed before the counted run:

1. The app shell probe never enabled DOM storage, so WebView gave `localStorage` as `null` (*measured*, both WebViews,
   every round) and the page's store case threw before reaching the other stores. The shell now sets
   `domStorageEnabled`, as any shell that keeps the page must (*derived*: the preset and the usage choices are in
   `localStorage`, n20); the page settles each store apart.
2. The relaunch followed the write within about 2 s, and Chrome then lost `localStorage` and the cookie (*measured*,
   Chrome 133 on the emulator, 3 of 3; the runner's Chrome lost the cookie once in 3): what a store holds after a kill
   seconds after a write is a different question. Each driver now waits **30 s** between the write's row and the stop.
3. The `keepalive` fetch from `appassets.androidplatform.net` arrived whole but its promise was refused, the reply
   lacking `Cross-Origin-Resource-Policy` under the page's COEP; `serve.py` now sends `cross-origin` on its replies.

Added: **A-app-fullscreen**, the A-app page in a shell whose `WebChromeClient` shows the view a page puts full screen
(the setup run's WebView gave `fullscreenEnabled` false and "Fullscreen is not supported" with no such client);
expected: `fullscreenEnabled` true (*theory*, from the platform's `onShowCustomView` contract).

**iOS 27 is not run.** The `macos-26` runner holds Xcode 26.0 to 26.6 and the iOS 26.2, 26.4 and 26.5 simulator
runtimes, no iOS 27 (*measured*, its `simctl list runtimes`); the counted run takes iOS **26.2** (below WebTransport's
26.4 in MDN) and **26.5**. iOS 27's cells stay owed. The image's Chrome for Android is 133; no newer Chrome is
installed, so the Android control is Chrome 133 and the runner's own desktop Chrome (named in each row).

## Results, Android: run 51687240464 (`4e80c0aac`), 2026-12-24

*Measured*, raw rows and the verdict lines in [`probe/51687240464/android/`](probe/51687240464/android/). Fixture: the
Android 16 emulator (`BE2A.250530.026.F3`, x86_64, `swiftshader_indirect`, 4 GiB) on a GitHub `ubuntu-24.04` runner;
WebView **133.0.6943.137** (the image's) and **162.0.8232.0** (the snapshot); the image's Chrome **133** and the
runner's desktop Chrome **158.0.8127.88** (headless) as controls; `serve.py` and `wt_server.py` (aioquic 1.2.0) on the
runner, reached at `10.0.2.2`. Every cell below agrees in **3 of 3** rounds, every route.

| need, §6 item | A-app and A-net, WebView 133 | the same, WebView 162 | Chrome 133 (Android), 158 (desktop) | against the protocol |
| --- | --- | --- | --- | --- |
| n6, 1 | `g8` and `g10` supported (`prefer-software` and `no-preference`) and **exact** by the client's probe | the same | the same | holds |
| n12, 3 | ready with hashes, **32 MiB exact**, from `appassets.androidplatform.net` as from the runner's https | the same | the same | holds |
| n14 | `getStats` absent | present (5 keys) | absent at 133 and 158 | holds (MDN 160) |
| n9, 4 | `estimate` quota above 0; `persist` **false** | the same | the same | holds (a boolean) |
| n20, n31, n8, 6 | `localStorage`, IndexedDB, the cookie and the file all **kept** across a relaunch 30 s after the write | the same | the same | holds |
| n25 | `fullscreenEnabled` **false**, a request refused "Fullscreen is not supported"; with the shell's `WebChromeClient` (A-app-fullscreen) true, a request without a gesture refused "Permissions check failed" | the same | true; the same refusal | **refuted** as written: WebView offers the element API only to an app that shows the view it hands over |
| n27, 9 | 65 535 B arrive by `sendBeacon` and by `keepalive`, cross-origin from the app's origin too | the same | the same | holds |

Seen, not asked: `crossOriginIsolated` false in every WebView load at `/coop/` (the client's three headers, the shell's
allowlist call as for its other loads), true in both Chromes; not reconciled here with `viewer-in-app-shell.md`'s
isolated 162 rows, whose load differs. The setup run (above) measured the two shell faults: no `domStorageEnabled`
gives `localStorage` as `null`; a kill about 2 s after a write lost Chrome 133's `localStorage` and cookie.
**Replicated** in run 51690580765 (`5b981bd10`, the same fixture; [`probe/51690580765/android/`](probe/51690580765/android/)): every
cell the same but one, A-app on WebView 162, whose `keepalive` fetch failed once in 3 ("Failed to fetch", nothing
arrived); `sendBeacon`, the product's (`telemetry.js`), arrived in 6 of 6 there. **Not run:** §6 item 3's loopback origin (the shell serves no page on the loopback); items 11 to 13, added to §6 after
this protocol was fixed. Scope: behaviour on an x86_64 emulator; nothing about a phone's decoder, memory or speed.
