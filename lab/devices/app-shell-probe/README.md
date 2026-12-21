# The app shell probe

The smallest Android app that answers, on a real phone, the two unknowns the app shell study (PR 575, its evidence
page `app-shell-options.md` on branch `claude/app-shell-options`) leaves for running the browser client in an app's web view: does the page get cross-origin isolation, and can it reach
a native part of the app on the device, at what cost. A plain Android `WebView`, no framework: every shell that document
weighs uses the system web view on Android. The checks that decide the run, each with its expected result and what
refutes it, are pre-registered in a dated section of that page, written apart from this tool; the tool takes no verdict.

```text
MainActivity ── WebView ── the test page (page/), from either
                  │          https://appassets.androidplatform.net/coop/  the client's three isolation headers
                  │          https://appassets.androidplatform.net/dip/   those plus Document-Isolation-Policy
                  │          a URL typed at start: page/ served by serve.py over https
                  ├─ Profile#setCrossOriginIsolatedAllowlist(the page's origin, or empty), where the WebView offers it
                  ├─ https://appassets.androidplatform.net/stream/  16 chunks of 64 KiB, 100 ms apart, from a thread
                  ├─ ws://127.0.0.1:<port>/  EchoServer, in the app's process
                  ├─ a WebMessagePort whose app end echoes each ArrayBuffer, where the WebView offers it
                  ├─ probeEcho, a WebMessageListener answering each ArrayBuffer by JavaScriptReplyProxy.postMessage(byte[])
                  └─ probeApp.facts() / probeApp.save(row), a JavaScript interface
```

| file | what |
| --- | --- |
| `app/.../MainActivity.kt` | the start screen (four buttons, a URL field), the WebView, the asset loader and its headers, the streamed body, the isolation opt-in, the message port, the reply proxy |
| `app/.../EchoServer.kt` | a WebSocket echo (RFC 6455) on the loopback interface, a free port; fragments joined, each message echoed whole; a peer gone without a close frame ends its connection, not the app |
| `app/src/cleartextAllowed/AndroidManifest.xml` | `usesCleartextTraffic="true"`, in the `cleartextAllowed` build only |
| `app/src/test/.../EchoServerTest.kt` | the echo against RFC 6455's worked handshake, every length form, sizes to 4 MiB, a fragmented message, ping, close, a peer gone mid-message |
| `page/index.html`, `page/probe.js`, `page/worker.js` | the test page: the capabilities, the stream, then the three carriers; the row shown, saved through the app, copyable |
| `serve.py` | `page/` at `/coop/` and `/dip/` with those headers and the same stream at `/stream/`, over https with `--cert`/`--key`; `--echo-port` adds a desktop echo |
| `smoke.mjs` | the page in desktop Chromium through `serve.py`, the two message carriers answered by page-side echoes: see Run |

## Two builds

| build | package | the manifest | for |
| --- | --- | --- | --- |
| `cleartextAllowed` | `net.wtpacs.appshellprobe` | `android:usesCleartextTraffic="true"` | the WebSocket with cleartext allowed by config |
| `cleartextDefault` | `net.wtpacs.appshellprobe.cleartextdefault` | no cleartext attribute, no network security config | the same, at the platform's default for the target API level |

Both install side by side; each row names its build and what the platform reports for cleartext to `127.0.0.1`.

## The row

One JSON object per page load. `app`: the source button, the page URL, the build (its package), whether
`NetworkSecurityPolicy` permits cleartext to `127.0.0.1`, the echo's port, `SDK_INT` and the app's `targetSdkVersion`, the device, the WebView package
and version, its mixed-content mode, each WebView feature the probe uses (`MULTI_PROFILE`,
`CROSS_ORIGIN_ISOLATED_ALLOWLIST`, the four message-channel features, `WEB_MESSAGE_LISTENER`), whether the message port
and the reply proxy are supported, and the allowlist as the profile reports it after the call (empty for the
empty-allowlist load), or why the call was not made. `WEB_MESSAGE_SHARED_ARRAY_BUFFER`, which the app shell study's checks ask each row for,
is not recorded: androidx.webkit 1.18.0 has no such constant (its `WebViewFeature.java`), and asking it needs the 1.19.0
alpha this probe does not pin (§Limits). `capabilities`: `crossOriginIsolated`, `SharedArrayBuffer`, a shared
WebAssembly memory, WebCodecs (whether `av01.0.08M.08` is supported), OPFS, `OffscreenCanvas` 2D, WebGL2, a module
worker and `Atomics.wait` in it. `stream`: each chunk of the app's `/stream/` body as the page's `fetch` reader gets it
(ms from the request, bytes), and the body's end. Then `webSocket`, `messagePort` and `replyProxy`, each a list over
64 KiB, 256 KiB, 1 MiB and 4 MiB:
whether the first echo is byte-exact, the median of 9 round trips at depth 1 (latency), and a burst of 32 MiB at that
size, all in flight (throughput, MB/s, 10^6 bytes). A carrier that fails records its error in its place; one the
WebView lacks a feature for records `not supported`; a port not posted within 3 s of the page asking for it (after the
WebSocket run) records `not offered`.

The app saves each row to `/sdcard/Android/data/<package>/files/rows/<UTC>.json`:

```bash
adb pull /sdcard/Android/data/net.wtpacs.appshellprobe/files/rows/ rows-cleartext-allowed/
adb pull /sdcard/Android/data/net.wtpacs.appshellprobe.cleartextdefault/files/rows/ rows-cleartext-default/
```

## Build

JDK 17 or newer, Gradle 8.14 (AGP 8.13.2 needs 8.13 or newer), the Android SDK's command-line tools.

```bash
export ANDROID_HOME=$HOME/android-sdk
mkdir -p $ANDROID_HOME/cmdline-tools && cd /tmp
curl -LO https://dl.google.com/android/repository/commandlinetools-linux-9862592_latest.zip
unzip -q commandlinetools-linux-9862592_latest.zip && mv cmdline-tools $ANDROID_HOME/cmdline-tools/latest
yes | $ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager --licenses
$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager "platforms;android-37.0" "build-tools;35.0.0"
cd <this directory>
gradle assembleDebug testCleartextAllowedDebugUnitTest   # both builds, the unit tests once
adb install -r app/build/outputs/apk/cleartextAllowed/debug/app-cleartextAllowed-debug.apk
adb install -r app/build/outputs/apk/cleartextDefault/debug/app-cleartextDefault-debug.apk
```

Built so in a cloud session on 2026-12-21 (JDK 21, Gradle 8.14.3, Kotlin 2.0.21, androidx.webkit 1.18.0, `platforms;android-37.0`,
compileSdk and targetSdk 37, minSdk 26). The platform package is `android-37.0`, so `compileSdk` names its minor level
(`release(37) { minorApiLevel = 0 }`); a plain `compileSdk = 37` fails with "Failed to find target with hash string
'android-37'". Both builds target 37, the current level, which the cleartext default is judged at. There `repo.maven.apache.org` answered 429 to Gradle; Google's mirror of Maven Central, added
by an init script, served the same artifacts:

```groovy
// mirror.gradle, passed as gradle --init-script mirror.gradle ...
def mirror = { it.maven { url = "https://maven-central.storage-download.googleapis.com/maven2/" } }
beforeSettings { s ->
    s.pluginManagement.repositories { mirror(delegate) }
    s.dependencyResolutionManagement.repositories { mirror(delegate) }
}
```

The APK is a debug build signed with the building machine's debug key, so it is not published; build it where `adb`
reaches the phone.

## Run

1. On the phone, in *App shell probe*, one load per launch (the allowlist belongs to the WebView's profile; a relaunch
   keeps one load's setting from another's renderer, theory): *App page, the client's headers*; *App page, +
   Document-Isolation-Policy*; *App page, + Document-Isolation-Policy, empty allowlist*. Each ends with `done` and the
   saved path. Then *App page, + Document-Isolation-Policy* in *App shell probe, cleartext default*.
   Against the app shell study's pre-registered checks: *the client's headers* answers I4, *+ Document-Isolation-Policy*
   I1, *empty allowlist* I3, the cleartext default build W2, the typed URL (step 2) W3; every app load in *App shell
   probe* also answers W1 (the WebSocket), S1 (the stream) and M1 (the reply proxy). No load answers I2 (no isolation
   header); M2 is not probed (§Limits).
2. The typed URL (a page from the network reaching loopback): serve `page/` over https from a name the phone trusts,
   `python3 serve.py --bind 0.0.0.0 --port 8460 --cert fullchain.pem --key privkey.pem`, then type
   `https://<name>:8460/dip/index.html` and *Page from this URL*. The app adds that origin to the allowlist.
3. `adb pull` the rows. Record the phone's model and its WebView version from the row, nothing else about the phone.
 Desktop smoke test, no phone: `node smoke.mjs [OUT.json]` (Playwright with its Chromium). Three loads: `/coop/` and
`/dip/` with `serve.py`'s echo, then `/dip/` with no WebSocket whose page-side echoes change one byte. The page-side
echoes answer only an `ArrayBuffer`, as the app's two carriers do. It exits 0 when every load is isolated, the
stream's first chunk reaches the reader before half its end time, every size of every carrier comes back exact in the
first two loads, and none does in the third. It binds ports 8461 and 8462: rerun within a minute in a cloud container
and the echo's bind fails on the last run's `TIME_WAIT` (seen 2026-12-21).

## Limits

* Android only; the iOS half of the question is not probed here.
* The echo replies from the app's process in Kotlin; a shell's relay would read from QUIC first, so the probe times the
  last hop alone: page ↔ loopback ↔ app.
* The message port's app end runs on its own thread; its echo copies each message once more into a new `WebMessageCompat`.
  The page posts each buffer without a transfer list: one structured clone, as `WebSocket.send` copies once.
* The reply proxy's app end answers inside the listener's callback, on whatever thread the WebView calls it.
* The shared-buffer message (the app writing into a `SharedArrayBuffer` the page holds) is not probed: it needs
  androidx.webkit 1.19.0-alpha (source S34 of the app shell study); the app pins 1.18.0.
* The stream's chunk size, count and pause are fixed (64 KiB, 16, 100 ms); the row shows when the reader saw each chunk,
  not why.
* One echo connection per page load, one size at a time; no concurrent decode or paint, so a number is the carrier's
  ceiling on that phone, not the client's.
* The desktop smoke test (2026-12-21, HeadlessChrome 158, 4-core cloud host, no GPU, `serve.py`'s Python echo,
  page-side stand-ins for the port and the reply proxy) checks the page's function only. Its rates are the stand-ins',
  not a measurement, and it exercises none of the app's Kotlin.
