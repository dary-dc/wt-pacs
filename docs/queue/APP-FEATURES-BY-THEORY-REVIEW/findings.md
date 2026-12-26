# APP-FEATURES-BY-THEORY-REVIEW: findings

Blind review (this session wrote none of the work) of PR 1007, `claude/app-features-by-theory` at `f3249bc90`, page
`docs/app/evidence/features-by-theory.md`, against its brief in `docs/queue-measure-2026-12-22.md`. Reading only, 2026-12-26 17:40 to 18:30 UTC.

## What was checked, and how

* **Every MDN cell** read in `@mdn/browser-compat-data` 8.1.14 (the npm tarball, `data.json`): `ScreenOrientation.lock`,
  `Navigator.connection`, `Document.fullscreenEnabled` (and its note "Only available on iPad, not on iPhone."),
  `OffscreenCanvas.getContext.webgl2_context`, `webassembly.fixed-width-SIMD`, `SharedArrayBuffer`, `createWritable`,
  `StorageManager.getDirectory`, `localStorage`, `sendBeacon`, `WebTransport`, `VideoDecoder`, `PointerEvent`, `RTCDataChannel`.
  All sixteen versions are as the page quotes them.
* **Every "no"** opened at its source, fetched 2026-12-26:
  * orientation lock, network change on iOS: BCD as above, both `false`. Holds.
  * AV1 through WebCodecs on iOS, and Lockdown Mode: WebKit `UnifiedWebPreferences.yaml` (main): `WebCodecsAV1Enabled`
    `status: preview`, `"USE(GSTREAMER)": true`, `default: false`; `disableInLockdownMode: true` on `WebGLEnabled`,
    `WebTransportEnabled`, `WebCodecsVideoEnabled`, `FileSystemEnabled`. Holds.
  * binary frames by script messages, iOS: `WKScriptMessage.body`, "Allowed types are NSNumber, NSString, NSDate, NSArray,
    NSDictionary, and NSNull." Holds as quoted, but see m1.
  * QUIC and WebSocket from the platform alone, Android: `HttpEngine` offers `newUrlRequestBuilder` and
    `newBidirectionalStreamBuilder`; `HttpEngine.Builder` "Sets whether QUIC protocol is enabled."; no WebSocket. Holds.
  * HTJ2K from the platform, Android: the supported-formats page lists no JPEG 2000. Holds.
  * a memory warning, RN on Android: AppState "memoryWarning iOS ... Fires when the app receives a memory warning". Holds.
  * the slider, RN: "Deprecated. Use react-native-community/react-native-slider instead."; Valdi: "you might be able to
    implement a view class as a Valdi component itself. For example a `SliderView`." Holds.
  * the device's rotation, RN "no core API [t7]", and full screen, MAUI "no built in": see m2.
  * the theory "no" cells of the page alone (choosing, moving, a second network, 0-RTT, memory): labelled *th* with what
    refutes them. Hold as theory.
* **Twenty cells drawn** by `random.seed(20261226)`, `random.sample` over the 251 cells of the three tables that are not
  "as ..." (script in this review's session, reproducible from the page at `f3249bc90`): proxy Android [w24]; jump FL;
  network change CM [p3, p4]; second network A [p7]; computers VA [t14]; memory X [p9, p10]; background 0 [w7b];
  step 0 [w14]; rotation MA [t7]; zoom MA [t3]; hardware decoder 0 [w12]; exact picture CM [t2]; WebRTC iPhone [w23];
  network change SK; picture rotation VA and B (*th*); list X (*th*); cine 0 (*th*); scroll MA "no fling velocity" [t3];
  status CM [t12]. Each quote found verbatim on its page (`ProxyController`, `ConnectivityManager`, Valdi `VERSIONING.md`,
  `ComponentCallbacks2`, `os_proc_available_memory`, `WebView.onPause`, MAUI pinch and pan (`PanUpdatedEventArgs`
  holds no velocity), `UIKitView`, `AndroidExternalSurface`, "Android, iOS, and desktop are Stable"). One fails its
  source: rotation MA, m2.
* Spot checks beyond the draw: Android 16 orientation, `supportedInterfaceOrientations`, quinn "tested on Linux, macOS
  and Windows", Slint 1.12 "iOS tech-preview", Slint `wgpu_30` (m3).
* **No cell rests on our code or a trial**: every ✓ and ✗ is a mark beside a cell with its own source or *th*; one cell
  leans on our own page, m4.
* **Every feature of the release's viewer has its row**: the controls and boxes of `client/viewer/index.html` and
  `list.html` at `2c2fc1849` (list, cine, lossless, full screen, the finger's mode, the slider, the number and *NOT EXACT*
  mark, quality, the telemetry ask and box, the data-usage choice, the credit link) and `client/transport` all map to a row;
  the lab-only strip and overlay are left out as the page says. See m5.
* The in-place corrections to `features-native-routes.md`: seven marks, each matching the page's sources.
* The merged tree (`claude/app-docs-gather` + this branch, scratch): line docs within 12 288 bytes; `check_links.py`
  4 unresolved, the same 4 as on `claude/app-docs-gather` alone.

## Blockers

None. No cell found wrong changes a route's verdict.

## Minors (for the gathering row; no fix row for them alone)

* **m1** The iOS message-port "no" cites `WKScriptMessage.body`, which is the page-to-app direction; A needs app to page,
  which the page calls "not read here". It is documented and agrees: `callAsyncJavaScript(_:arguments:in:in:completionHandler:)`,
  "Supported value types are NSNumber, NSString, NSDate, NSArray, NSDictionary, or NSNull." Cite it, drop "not read here".
* **m2** Rotation RN "no core API [t7]" and rotation MA "n.d.; platform code [t7]": [t7] holds Flutter's and Android's
  pages only. Full screen MA "no built in" cites only the Community Toolkit's status-bar behaviour. An absence is
  "n.d." with the pages read named, not "no".
* **m3** Slint `wgpu_30` is quoted as "may change in future minor releases"; the page reads "may be removed or changed in
  future minor releases".
* **m4** Computers, A: "Tauri (*th*, `channels-desktop.md`)" rests on our own page; cite Tauri's documents or keep *th* alone.
* **m5** Noticing a network change and dialling again after it are already in the release (`client/transport/downloader.js`
  `networkChanged`, `navigator.connection` `change`; `viewer.js` reads `connection.type` for telemetry); the page files them
  under *What an app could add*. Their rows exist; a word that the page does it today on Android, and on iOS cannot
  (and its telemetry's link type is then empty), places them.
* **m6** Apple lists `isElementFullscreenEnabled` for "iOS 15.4" apart from "iPadOS 15.4"; MDN's "Only available on iPad"
  is Safari's. "Not documented on an iPhone" is fair but should name both readings.
* **m7** The Result says "seven cells corrected"; §Where this page corrects lists six (the threaded decoder is corrected in
  two places). Wording.

## Verdict

ready to merge: claude/app-features-by-theory, f3249bc90

## Fixtures and limits

Reading only: the sources as served 2026-12-26 through this container's proxy; Apple's pages read through their JSON
(`/tutorials/data/documentation/...json`), the rest as HTML stripped to text; BCD 8.1.14 from npm. Twenty of 251 cells
drawn, so a wrong "yes" outside the draw is not excluded. No device, emulator or simulator run. The gate was not run
(the page changes docs only; the two repo steps it touches were run on the merged tree); CI did not run.
