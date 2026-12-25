# PHONE-CHROME-BY-PACKAGE-REVIEW: findings (2026-12-25)

Blind review of `claude/phone-chrome-by-package` at `a81df4d24` (PR 913), the row's own diff `e5bccf9e4..a81df4d24`.
No blocker. Fixtures: this cloud container only: no emulator, no phone, no adb device; every claim below is read from the code
or run against the row's fake `adb` and stand-in DevTools endpoint. CI did not run.

## Every `adb` call in `lab/` that names a browser's package (at `a81df4d24`)

"Own browser" = a person's own Chrome on a phone plugged in. *Read from the code*, not run on a device.

| file:line | call | package from | a person's own browser could still receive it? |
| --- | --- | --- | --- |
| `lab/phone/devtools.py:164-171` | `pidof`, `forward` to `chrome_devtools_remote[_pid]` | `--package`, else the emulator's Chrome after `ro.boot.qemu`/`ro.kernel.qemu` = 1, else stop | a `GET /json/version` only, while the socket is tried and refused; never attached |
| `lab/phone/devtools.py:196` | `am start -n PKG/...Main` (new tab refused) | `Android-Package` of the socket already checked | no |
| `lab/phone/viewer_cells.py:340-370` | forward, `am start ... PKG`, `dumpsys package`, renderers' `dumpsys meminfo` | `--package` through `browser_package` | no |
| `lab/session-survival/switches.py:127-140` | forward, `am start ... PKG` | `--package` through `browser_package` | no |
| `lab/session-survival/handover.py:85` | forward | `--package` through `browser_package` | no |
| `lab/app-client-cost/run.sh:19,29,70,95,103,124-126` | `dumpsys package`, `set-debug-app --persistent`, VIEW intent, forward, `force-stop`, `pm clear`, `pm grant` | `CHROME=` through `devtools.py package` (stops on a phone) | only if the person names their own |
| `lab/viewer-shell/android/bench.sh:14,26,29,39,44,45,53` | `set-debug-app --persistent`, `dumpsys package`, `force-stop`, VIEW intent, forward | `CHROME=` through `devtools.py package` | only if named |
| `lab/release-on-android/emulator_chrome.sh:10-23` | `dumpsys package`, `force-stop`, `set-debug-app`, `pm grant`, `am start`, forward | fixed `com.android.chrome` | not in practice: `adb root` comes first and `set -e` stops on a production build (*theory*: adbd refuses root there) |
| `lab/session-survival/emulator_switch.sh:14,90-96,105,120` | `dumpsys package`, `force-stop`, `set-debug-app --persistent`, `pm grant`, `am start`, forward, console, handover | `BROWSER=`, **default `com.android.chrome`, no emulator check** (`adb root` only with `SOCKETS=`) | **yes**: run with a phone as the only device and `BROWSER` unset, the phone's own Chrome is force-stopped, made the debug app and granted notifications before the forward's check stops the run (F1) |
| `lab/devices/features-probe/android.sh:26-27,59` | `force-stop`, VIEW intent, `pm path` | **fixed `com.android.chrome`**, `CHROME=1` only switches the route on; no emulator check | **yes**, with a phone attached and `CHROME=1`: force-stopped and sent the probe's URL each round (F1). Its only caller today is `app-features-probe.yml` on an emulator |
| `lab/app-client-cost/run.sh:24,30,120` | `dumpsys webviewupdate`, `dumpsys package $WEBVIEW`, `sample.py` prefixes `$KEPT $WEBVIEW` | the system's WebView provider | a read only: where Chrome is the WebView provider (Android 7 to 9, *theory*), the kept arm's memory prefix `com.android.chrome` also sums the person's Chrome (m3) |
| `lab/viewer-shell/android/webview_handover.py`, `h3_switch.sh`, `lab/devices/slider-probe/run.py`, `app-shell-probe/emulator_run.py` | the shell's or the probe's own package, WebView sockets by the app's pid | the lab's own apps | no |
| `docs/phone-rows/next-round.md:269` (outside `lab/`, a phone cell) | `adb shell am force-stop com.android.chrome` | fixed | **yes**, followed on a phone (F1) |

## Claims rerun

* The four test files pass (`devtools_test.py`, `viewer_cells_test.py`, `switches_test.py`, `bench_read_test.py`);
  `scripts/gate.sh --quick --parts lab` green (`gate.log` here). The full gate not run (no WASM build here). CI did not run.
* The branch merges onto `claude/release-v0` (`9c7399ff8`) with no conflict; every line doc there is within 12 288 bytes.
* (4) Recomputed by hand from the A4 numbers in the test: HTJ2K 59.5 / mean(68.2, 96.0) = 0.72 at 1, no saturation in any
  load: not a gap, not a tie; the view 48.1 / 44.6 = 1.08 at its saturation count 3, 1.39 at 1: undecided. Matches.

## Mutants redone (18)

Killed: devtools 6/6 (no package check; a phone's default Chrome; any `getprop` output as an emulator; no
`forward --remove` on a stop; the plain name never tried; the pid's socket never tried); `switches.py` 2/2 (intent to
stable; plain forward); `bench_read.py` 4/5.
**Survived (5):** `bench_read.py`: faster past the band *at the saturation count* counted as a gap (the "faster" test
uses count 1 only) (m1). `viewer_cells.py` `Phone`: intent, renderers' memory, version and the forward each put back to
`com.android.chrome` / the plain socket: no test drives `Phone` (m2). `handover.py`: its forward given `com.android.chrome`:
no test (m2).

## Findings

* **F1 (not a blocker: not made by this diff, but brief item (3) is not yet true of `lab/`).** Two emulator scripts default
  to `com.android.chrome` without checking they are on an emulator, and act on it before any check: `emulator_switch.sh`
  (force-stop, debug app, grant) and `features-probe/android.sh` (force-stop, intent). One phone doc's command does the same.
  Simplest form: take the package from `devtools.py package` in both scripts (it already returns the emulator's Chrome and
  stops on a phone), remove the fixed default and the fixed name; the doc names the channel under test.
* **m1, m2** test gaps, above. **m3** the WebView-provider read, *theory*, no action unless an Android 7 to 9 device is
  used (none is named in the sitting).
* **m4** (wording) "its saturation count": the code tests every Chrome load's count; when the Chrome loads disagree and the
  web view saturates at one of them, a slowdown at the other also counts. The page's own correction states Chrome's;
  consistent with it.

Action: PHONE-CHROME-BY-PACKAGE-FIX (F1, m1, m2) and its review, appended to the queue file.

ready to merge: claude/phone-chrome-by-package, a81df4d24
