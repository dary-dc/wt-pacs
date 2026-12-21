# The app shell probe

The smallest Android app that answers, on a real phone, the two unknowns
[`docs/native/evidence/app-shell-options.md`](../../../docs/native/evidence/app-shell-options.md) (on `claude/app-shell-options`)
leaves for running the browser client in an app's web view: does the page get cross-origin isolation, and can it reach
a native part of the app on the device, at what cost. A plain Android `WebView`, no framework: every shell that document
weighs uses the system web view on Android. The checks that decide the run, each with its expected result and what
refutes it, are pre-registered in that document's dated section by row APP-SHELL-PROBE-THEORY; this tool takes no verdict.

```text
MainActivity ── WebView ── the test page (page/), from either
                  │          https://appassets.androidplatform.net/coop/  the client's three isolation headers
                  │          https://appassets.androidplatform.net/dip/   those plus Document-Isolation-Policy
                  │          a URL typed at start: page/ served by serve.py over https
                  ├─ Profile#setCrossOriginIsolatedAllowlist(the page's origin), where the WebView offers it
                  ├─ ws://127.0.0.1:<port>/  EchoServer, in the app's process
                  ├─ a WebMessagePort whose app end echoes each ArrayBuffer, where the WebView offers it
                  └─ probeApp.facts() / probeApp.save(row), a JavaScript interface
```

| file | what |
| --- | --- |
| `app/.../MainActivity.kt` | the start screen (three buttons, a URL field), the WebView, the asset loader and its headers, the isolation opt-in, the message port |
| `app/.../EchoServer.kt` | a WebSocket echo (RFC 6455) on the loopback interface, a free port; fragments joined, each message echoed whole |
| `app/src/test/.../EchoServerTest.kt` | the echo against RFC 6455's worked handshake, every length form, sizes to 4 MiB, a fragmented message |
| `page/index.html`, `page/probe.js`, `page/worker.js` | the test page: the capabilities, then the two carriers; the row shown, saved through the app, copyable |
| `serve.py` | `page/` at `/coop/` and `/dip/` with those headers, over https with `--cert`/`--key`; `--echo-port` adds a desktop echo |
| `smoke.mjs` | the page in desktop Chromium through `serve.py`: exits 0 when both pages are isolated and every size comes back exact |

## The row

One JSON object per page load. `app`: the source button, the page URL, the echo's port, `SDK_INT`, the device, the
WebView package and version, its mixed-content mode, each WebView feature the probe uses (`MULTI_PROFILE`,
`CROSS_ORIGIN_ISOLATED_ALLOWLIST`, the four message-channel features), and the allowlist as the profile reports it after
the call, or why the call was not made. `capabilities`: `crossOriginIsolated`, `SharedArrayBuffer`, a shared
WebAssembly memory, WebCodecs (whether `av01.0.08M.08` is supported), OPFS, `OffscreenCanvas` 2D, WebGL2, a module
worker and `Atomics.wait` in it. Then `webSocket` and `messagePort`, each a list over 64 KiB, 256 KiB, 1 MiB and 4 MiB:
whether the first echo is byte-exact, the median of 9 round trips at depth 1 (latency), and a burst of 32 MiB at that
size, all in flight (throughput, MB/s, 10^6 bytes). A carrier that fails records its error in its place.

The app saves each row to `/sdcard/Android/data/net.wtpacs.appshellprobe/files/rows/<UTC>.json`:

```bash
adb pull /sdcard/Android/data/net.wtpacs.appshellprobe/files/rows/
```

## Build

JDK 17 or newer, Gradle 8.14 (AGP 8.13.2 needs 8.13 or newer), the Android SDK's command-line tools.

```bash
export ANDROID_HOME=$HOME/android-sdk
mkdir -p $ANDROID_HOME/cmdline-tools && cd /tmp
curl -LO https://dl.google.com/android/repository/commandlinetools-linux-9862592_latest.zip
unzip -q commandlinetools-linux-9862592_latest.zip && mv cmdline-tools $ANDROID_HOME/cmdline-tools/latest
yes | $ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager --licenses
$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager "platforms;android-36" "build-tools;35.0.0"
cd <this directory>
gradle assembleDebug testDebugUnitTest      # app/build/outputs/apk/debug/app-debug.apk
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Built so in a cloud session on 2026-12-21 (JDK 21, Gradle 8.14.3, Kotlin 2.0.21, androidx.webkit 1.18.0, compileSdk and
targetSdk 36, minSdk 26). There `repo.maven.apache.org` answered 429 to Gradle; Google's mirror of Maven Central, added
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

1. On the phone: *App page, the client's headers*, then relaunch and *App page, + Document-Isolation-Policy*. Each
   ends with `done` and the saved path.
2. The typed URL (a page from the network reaching loopback): serve `page/` over https from a name the phone trusts,
   `python3 serve.py --bind 0.0.0.0 --port 8460 --cert fullchain.pem --key privkey.pem`, then type
   `https://<name>:8460/dip/index.html` and *Page from this URL*. The app adds that origin to the allowlist.
3. `adb pull` the rows. Record the phone's model and its WebView version from the row, nothing else about the phone.

Desktop smoke test, no phone: `node smoke.mjs [OUT.json]` (Playwright with its Chromium).

## Limits

* Android only; the iOS half of the question is not probed here.
* The echo replies from the app's process in Kotlin; a shell's relay would read from QUIC first, so the probe times the
  last hop alone: page ↔ loopback ↔ app.
* The message port's app end runs on its own thread; its echo copies each message once more into a new `WebMessageCompat`.
* One echo connection per page load, one size at a time; no concurrent decode or paint, so a number is the carrier's
  ceiling on that phone, not the client's.
* The desktop smoke test (2026-12-21, HeadlessChrome 158, 4-core cloud host, no GPU, `serve.py`'s Python echo) checks
  the page's function only: both pages isolated, every size exact. Its rates are the Python echo's, not a measurement.
