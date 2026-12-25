# Does a page inside an Android app run the client's needs, and which local links work, on an emulator?

Pre-registered 2026-12-22 02:10 UTC (`83950d003`), before the first counted run, by the session that built the driver (a measuring
row; the checks are the probe's, written apart from this tool). Behaviour only: no time from an emulator is a phone's.

## The decision

*Decides:* whether a page in a plain Android `WebView` can run the current client (cross-origin isolation, a shared
memory, threads) and which of the three links from the app's native part to the page work: the loopback WebSocket, a
scheme the app answers, a message channel (the reply proxy and the message port).

| outcome | what it leads to |
| --- | --- |
| isolation (I1) holds on a WebView that offers the allowlist | the app shell keeps the client as is; the phone's run checks the same on its WebView and times the links |
| I1 fails where I0 is true | the client runs without isolation by the guard's one line (`app-shell-options.md` §9.4); the phone's run says whether it is the emulator |
| a link fails a functional check on both WebViews | that link leaves the phone's run unless the phone's WebView differs; the others carry the frames |
| every link works | the phone's run decides between them on time alone (`claude/work-ledger:docs/queue/LOCAL-LINK-PROBE.md` §Protocol restated) |

## Predictions

The isolation and carrier checks, quoted from `app-shell-options.md` §9.4 (`claude/lab-tools`), with **E** expected and
**R** refuting:

| check | setup | E | R |
| --- | --- | --- | --- |
| I0 | `isFeatureSupported(CROSS_ORIGIN_ISOLATED_ALLOWLIST)` | true on WebView ≥ 153 (derived; behind a flag on by default) | false on ≥ 153 with the flag at its default, or true below 153 |
| I1 | allowlist `https://appassets.androidplatform.net`, page with `Document-Isolation-Policy: isolate-and-require-corp` | `crossOriginIsolated` true, `typeof SharedArrayBuffer` `"function"`, `Atomics.wait` works in a worker (derived) | any false |
| I3 | as I1 without the allowlist | `crossOriginIsolated` false (logical isolation only; derived) | true |
| I4 | COOP + COEP, no DIP, allowlist set | `crossOriginIsolated` false (theory: no SiteInstance switching in WebView, §9.1) | true |
| W1 | `new WebSocket("ws://127.0.0.1:<port>/<secret>")` from the asset page, cleartext to 127.0.0.1 allowed by config | opens; binary 64 KiB–4 MiB echo | refused or no `open` |
| W2 | as W1, no cleartext config, app targeting the current API level | opens on Android 17+, refused below (theory) | the reverse on either |
| W3 | as W1 from a page at a typed https URL on the network | opens (not mixed content, LNA off) | refused |
| S1 | a streamed response from the app's scheme, a chunk per 64 KiB written with a pause between | the page's reader sees chunks before the response ends | the body only at the end |
| M1 | `JavaScriptReplyProxy.postMessage(byte[])` of 64 KiB–4 MiB | arrives as `ArrayBuffer`, sizes exact | refused, or arrives as a string |

I2 has no load (the probe sends the header on every `/dip/` page) and M2 is not probed: the shared-buffer link signals
each frame by a message, so it shows the buffer offered and written, not a write seen without a message. Here the image
is Android 16 (API 36), so W2's E is *refused* (*corrected in setup, before any counted run*: this said Android 17,
*opens*; the Android 17 image restarted its system server every 15 to 35 s on this runner, setup run 50957892609). Where a WebView lacks the allowlist (I0 false), I1's E becomes
`crossOriginIsolated` false: a WebView below 153 has no route to isolation (derived from I0's row).

The local links, functional only (`claude/work-ledger:docs/queue/LOCAL-LINK-PROBE.md` §Protocol, `links.html` under `/dip/`, five rounds,
the rotation, 40 paced frames of 262 144 B and one fill of 130 per visit, all unchanged). Per link, E: every visit
answers its 40 frames and its fill with no error, and counts 170 stamps (the app marks every frame of every link, the
scheme's included: `Stamps.mark` in `EchoServer.kt` and `MainActivity.kt`); R: a visit's error, or a count other than 170. The shared buffer is E *offered*
only where the page is isolated and `WEB_MESSAGE_SHARED_ARRAY_BUFFER` is true, *not offered* otherwise. S1t: the first
64 KiB before the 2 s pause, the rest only at the end; all 100 KiB before the end refutes. Times are recorded and not read.

## Protocol

Fixture: GitHub's `ubuntu-24.04` runner (workflow `.github/workflows/android-emulator-app-shell.yml` at `4818f8abb`, not carried into the release), KVM, the emulator from the SDK, `system-images;android-36;google_apis;x86_64` (the emulator pilot's),
a Pixel 6 profile, 4 GiB, an 8 GiB data partition, software GPU (`swiftshader_indirect`). Both probe builds at this branch (`349dd3fed` and the smoke's
fix; one app change, made in setup before the counted run: the echo binds `127.0.0.1`, as the setup run's `/proc/net` record
showed it listening on `::1` only), built on the runner with JDK 17 and Gradle 8.14.3, the unit tests run once.

Two arms, in this order, on one booted emulator:

1. **stock**: the image's own WebView, its version read from `dumpsys webviewupdate` and the row.
2. **snapshot**: Chromium's own build at revision 1779747, `SystemWebView.apk` from
   `chromium-browser-snapshots/AndroidDesktop_x64/1779747/chrome-android-desktop.zip` (its `REVISIONS` and the APK's
   sha256 kept), installed and made the provider by `cmd webviewupdate set-webview-implementation com.android.webview`.
   If the image refuses it as provider, the arm is *not run*, with the refusal kept.

Each arm: `emulator_run.py` taps the README's Run loads in order, one launch each (force-stop first): the client's
headers (I4), `+ Document-Isolation-Policy` (I0, I1, W1, S1, M1), the empty allowlist (I3), the cleartext-default build
(W2), the typed URL `https://10.0.2.2:8460/dip/index.html` from `serve.py` on the runner (W3), then the timed local
links. A load that writes no row in 10 minutes (60 for the links) is a miss, kept with a screenshot, not rerun.

**The typed URL's certificate route.** `serve.py`'s certificate is self-signed for `10.0.2.2`; the WebView is given
`--ignore-certificate-errors` through `/data/local/tmp/webview-command-line` for that load only (read on a debuggable
image; `ro.debuggable` kept). The page's server is the runner through the emulator's NAT, a private address: W3 here is a
private-to-loopback request, not the phone's public-to-loopback one.

**Counted run.** Runs before this page's commit, and runs with `LINKS: '--no-links'`, are setup runs, listed below with
what each changed. The first run after it with the timed links on, which reaches the last load of the stock arm, is the
counted one; a later run is not substituted for it. No check's rule above changes after this commit.

## Limits

* One emulator image, x86_64, its own WebView and one Chromium build; no Google Play services' WebView updates.
* Software GPU: WebGL2 and WebCodecs answers are the emulator's, not a phone's.
* No time: the links' medians, the stream's chunk times and the carriers' rates are recorded and not quoted.

## Setup runs

| run | head | what it showed, what changed |
| --- | --- | --- |
| 50951250440 | `0d6a44552` | without the timed links; both APKs built and the unit tests passed; the first install met `Can't find service: package` after `sys.boot_completed` (boot 82 s): the boot wait also waits for the package service |
| 50953118124 | `bfe319943` | Maven Central answered 429 to Gradle (as README's Build met in a cloud session): the build takes README's mirror init script |
| 50954681063 | `e8cbd5833` | built; the install refused, `Requested internal only, but not enough space`: the emulator boots with an 8 GiB data partition |
| 50956252876 | `aaef67d1b` | installed; the image's WebView is `com.google.android.webview` 149.0.7827.5; the first `am start` found no activity service and the keyboard died on `Failed to initialize display event receiver`, no row: 4 GiB of guest memory, the driver waits for the activity service before each load, the crash and full logs kept |
| 50957892609 | `d61a7673f` | the snapshot's WebView 162.0.8232.0 became the provider; on both arms every `am start` failed: the Android 17 image's system server restarted six times in 130 s from boot, each after the launcher's `Couldn't removeRegionSamplingListener`: the image is the pilot's Android 16 |
| 50959532793 | `addd19838` | Android 16, the image's WebView 133.0.6943.137, the snapshot's 162.0.8232.0 made the provider; two loads of five wrote a row in each arm: from targetSdk 35 the app is laid out edge to edge and the action bar covers the first two buttons, so the driver's taps missed them (a phone's user meets the same): the driver presses each button by keyboard focus; every WebSocket closed before `open` (1006) with cleartext permitted: the driver records the echo's listening socket from `/proc/net/tcp` and `tcp6` |
| 50970365854 | `060ca50fd` | every load wrote a row in both arms; the echo listened on `::1` only (`/proc/net/tcp6`, local address `…01000000`, state `0A`, four of four loads), so the page's `ws://127.0.0.1` could not reach it: Android's `InetAddress.getLoopbackAddress()` is IPv6, the JVM's (where the unit tests pass) IPv4. The probe's build, not the platform: the echo binds `127.0.0.1` (the one app change, below) |

Counted: run 50971992653 at `eeb73a6e3` (this page's protocol at `83950d003`, pushed before it), 2026-12-22 04:26-05:08 UTC.

## Results (2026-12-22, measured, behaviour only)

Run 50971992653 at `eeb73a6e3`; rows in [`app-shell-emulator/2026-12-22/`](app-shell-emulator/2026-12-22/) (`run.txt`
names the artifact; its full logcat and emulator log stay there, and the artifact expires 2027-03-22). Fixture as §Protocol: Android 16
(`sdk_gphone64_x86_64`, `BE2A.250530.026.F3`, userdebug), the image's WebView `com.google.android.webview`
133.0.6943.137 (*stock*), then Chromium's `com.android.webview` 162.0.8232.0 made the provider (*snapshot*). Every load
of both arms wrote its row; no miss.

| check | E | stock (133) | snapshot (162) |
| --- | --- | --- | --- |
| I0 | false below 153, true from 153 | false: holds | true: holds |
| I1 (`/dip/`, allowlisted) | true on ≥ 153; false without the allowlist | `crossOriginIsolated` false, no `SharedArrayBuffer`: holds | true, `"function"`, shared Wasm memory, `Atomics.wait` returns `timed-out` in a module worker: holds |
| I3 (empty allowlist) | false | false (no allowlist API): holds | false, the profile's list `[]`: holds |
| I4 (COOP + COEP, allowlisted) | false | false: holds | false: holds |
| W1 | opens, 64 KiB–4 MiB echo | opens, 4 of 4 sizes byte-exact: holds | the same: holds |
| W2 (API 36) | refused | 1006 before `open`, `cleartextToLoopbackPermitted` false: holds | the same: holds |
| W3 (private address, certificate errors ignored) | opens | opens, 4 of 4 exact: holds | the same, page isolated through its allowlisted origin: holds |
| S1 | chunks before the end | 1 MiB in 28-31 reads (the typed URL's 62), the first long before the end, every load: holds | the same: holds |
| M1 | arrives, sizes exact | 4 of 4 byte-exact, every load: holds | the same: holds |
| local links | every visit answers 40 frames and a fill; 170 stamps | 25 of 25 visits, no error, 170 stamps each; the shared buffer not offered (not isolated): holds | 30 of 30, 170 each, the shared buffer offered and answered: holds |
| S1t (`/held/`) | 64 KiB before the 2 s pause, the rest only at the end | all 102 400 B read within 10.13 ms in 5 of 5 rounds, the end at 2.0 s: **refuted** | the same, 5 of 5: **refuted** |

Before the counted run the probe's own build failed two things the phone's run would also have met (setup runs above):
the echo listened on `::1` only, so every WebSocket died with 1006 (fixed, then `::ffff:127.0.0.1`, 12 of 12 loads), and the first two
buttons sit under the action bar from targetSdk 35 (not fixed in the app at this run; the driver pressed by focus). Corrected
2026-12-23: the app has no action bar and its views sit inside the system bars, and the driver taps each button at its place,
so a bar drawn over a button fails the load (`lab/devices/app-shell-probe/README.md` §Emulator).

**Verdict, scope: one x86_64 Android 16 emulator, two WebViews, CI.** A page in a plain `WebView` runs the client's
needs once the WebView offers the allowlist: on 162 the `/dip/` page is isolated with shared memory and workers that
wait, and on 133 it is not, as §9.4 predicts; COOP and COEP alone isolate nothing. All three local links work: the
loopback WebSocket (when cleartext to loopback is allowed by config on Android 16; the platform default refuses it),
the app's scheme, and both message channels, byte-exact to 4 MiB, and every timed-link visit completes. The one
refutation is the scheme's holdback: the app's response reaches the page's reader as written, with no 64 KiB held back
until the end. Not shown here: Android 17's cleartext default (the image would not run), a phone's WebView from the
store, any time.

**For the owner, in plain words.** We ran the phone test app inside an Android emulator on GitHub's machines, twice:
with the emulator's old built-in web view, and with a current one from Chromium. With the current one, the app's own
page gets the shared memory and threads our viewer can use, exactly as the paper study said; the old one cannot. All
three ways for the app's native part to hand pictures to the page work, and every size arrived intact. One prediction
was wrong in a harmless direction: data the app sends arrives at the page at once, not held back. Before it could run,
the test app had two faults that would also have spoiled the phone session: its local server listened on the wrong
loopback address (fixed), and on new Android versions the top two buttons hide under the title bar (fixed 2026-12-23:
see the rerun below). No speeds are claimed; the phone still measures those.

## Rerun on the release's tree (2026-12-23, measured, behaviour only)

The probe's second fix (#717: the echo hands the page its URL, no action bar, a tap at each button's place) composed
onto the release's first (#618) on `claude/release-probe-loopback` at `e1a5651de`; predictions in that commit, pushed
before the run. Fixture: run 51365349956, GitHub's `ubuntu-24.04`, the Android 16 (API 36) x86_64 image above, its own
WebView only, two arms in parallel on two runners (no times compared). Rows: [`app-shell-emulator/2026-12-23-release/`](app-shell-emulator/2026-12-23-release/).

| arm | predicted | measured |
| --- | --- | --- |
| fixed build | every load writes a row, the timed links in both builds; the listener test fails on a `::1` listener | 7 of 7 loads wrote a row; the echo on `::ffff:127.0.0.1`; the allowed build's WebSocket opened, 25 visits, no error; the platform default's did not open (1006), named on the page, its other four links 20 visits; the `::1` mutant failed `listensWhereThePageDials` (connection refused): holds |
| title-bar mutant (the theme and layout before the fix) | the first two buttons take no tap, the third does | `coop` and `dip` timed out, `dip-empty-allowlist` wrote a row; the default build's first button timed out too: holds |

Verdict, scope: one emulator image, CI, behaviour only. On the release's tree the tests catch both faults: a listener off
the page's address fails a unit test, and a bar over a button fails its load. Not run here: a phone, any WebView but the image's.
