# Do the page's decoders run in the app shell's web view as they run in Chrome?

*Protocol written 2026-12-24 by the row that builds the commands (it runs nothing on a phone), before any phone run, and
pushed first. Labels as in `CLAUDE.md`: **source**, **theory**, **derived**, **measured**. Behaviour on an emulator only
until a phone's run is added here.*

## The decision

Cell 1's static form decides the phone's decoder count for HTJ2K (R135) and whether the hardware view is worth building
(Q14), read in Chrome. In an app the page would live in the system's web view instead
([`viewer-in-app-shell.md`](viewer-in-app-shell.md)). This loads the same bench in the shell's web view beside Chrome, on
one phone, so those two readings are known where the page would run.

| outcome, on the phone | leads to |
| --- | --- |
| **tie**: per codec, the web view's median effective time at every decoder count within 10 % of the mean of the Chrome loads beside it, and the same saturation count | Chrome's reading of cell 1 stands for the page kept in an app on Android |
| **gap**: any codec more than 10 % slower at its saturation count, or saturating at another count | the app's decoder count and the view's path are set from the web view's reading, and the gap is named as a cost of keeping the page on Android |
| **not isolated**: the bench stops at `crossOriginIsolated` false | a result, not a void: the shell's web view at that version gives the page no shared memory, so its threaded decoders do not run there; the version is reported |

A reading that is neither tie nor gap is **undecided**, and `bench_read.py` prints that word. *Corrected 2026-12-25:* until then
it called a gap at any count past the band, faster or slower, so it printed *gap* for readings this table does not call one.
"Its saturation count" is Chrome's; a codec with none up to the bench's four decoders can be a gap only by saturating.

The 10 % band and the saturation rule are cell 1's own (`lab/devices/README.md` §Cell 1 from static HTTPS, on
`claude/middle-phone-bench` `c73669770`: "the smallest count within 10 % of the next").

## The loads

* **The page**: `lab/devices/static-bench.html?run=1&reps=3` as `lab/devices/make_static_bench.sh` makes it at
  `claude/middle-phone-bench` `c73669770` from `dbts_b1.sbnd` and `dbts_b1-q8-g8.sbnd` (`scripts/demo-series.sh`), run as
  that page is written: both bundles fetched whole, a warm-up, three Williams rows of ten arms, the drift arms.
* **The host**: `lab/viewer-shell/android/bench_host.py` on the laptop serves that tree on `127.0.0.1:8770` with
  COOP same-origin, COEP require-corp, CORP same-origin and `Document-Isolation-Policy: isolate-and-require-corp`; the
  phone reaches it through `adb reverse` (a secure context, the 12-23 sheet §D step 2's proposal).
* **Chrome**: a VIEW intent to that page. **The web view**: the shell (`lab/viewer-shell/android`, the kit's
  `viewer-shell-dbts_a1.apk`) started with `--es url` that page and `--es visit page`, which only loads it; the shell
  allowlists the origin it loads for cross-origin isolation where the WebView offers it (`MainActivity.kt`
  `allowlistOrigin`, as `app-shell-emulator.md`'s I1 did for its own origin).
* **Order**: Chrome, the web view, Chrome (`ORDER` in `bench.sh`), so the web view's load sits between two Chrome
  loads and is compared with their mean; a drift between the two Chrome loads beyond the band is reported beside it.
* **Read**: each load's `globalThis.staticBench` (its rows, reading and device line) with `crossOriginIsolated` and the
  user agent, by DevTools (`bench.py`); the WebView's and Chrome's versions; the battery's status, level and temperature
  before and after each load.

## Predictions (theory)

* Android's web view is Chromium at Chrome's milestone on a phone updated from the store, with the same V8, WebAssembly
  and workers: **HTJ2K ties**. The view decodes through WebCodecs in both: **ties**, held more weakly, since the web
  view's media path is not shown to be Chrome's.
* **Isolated**: the WebView offers the allowlist from 153 ([`viewer-in-app-shell.md`](viewer-in-app-shell.md)
  §Predictions); one S23 ran WebView 159 (`docs/app/decision.md` §4, on `claude/native-transport-decision` at `15ffc0496`).
* Refuted by a gap or by not isolated.

## The commands

```bash
# the laptop, this branch at the cell's commit, the kit downloaded and checked (viewer-in-app-shell.md §On a phone);
# the phone on USB, cool, Wi-Fi on, screen unlocked; Chrome past its first run
git worktree add ../bench c73669770373fe1b8da0f3548af1329e0bd24d06
(cd ../bench && lab/devices/make_static_bench.sh /tmp/bench "$OLDPWD/kit/dbts_b1.sbnd" "$OLDPWD/kit/dbts_b1-q8-g8.sbnd")
CHROME=<the browser under test> APK=kit/viewer-shell-dbts_a1.apk OUT=phone/bench lab/viewer-shell/android/bench.sh /tmp/bench
python3 -I lab/viewer-shell/android/bench_read.py phone/bench
```

About 45 minutes (*theory*: three loads of cell 1's 15). Chrome is not cleared; the run sets the screen to stay on and
Chrome's debug app, and clears both at its end.

## Void

A load is void, reported and not counted, when the page was not in front for the whole load (the phone's screen
turned off, or another app came up), or when a Chrome load beside it is void. A load whose page stops at
`crossOriginIsolated` false is not void (above). With a void Chrome load, the web view's load is set against the
other alone and said so.

## Limits, stated before the runs

One phone, one web view and one Chrome version, one series pair (`dbts_b1` and its Q 8 G 8 view), one load in the
web view: a tie is within the band of three loads, not a distribution. The bench is decode from memory, not the
viewer: its times are decode times, not a reader's wait. On the cable, so charging (the 12-23 sheet's charging rule is
for its §23.2, not cell 1). The emulator's dry run shows the commands work; no time from it is a phone's.

## Dry run on the emulator

*Measured, behaviour only, no time a phone's*: run 51681425642 at `50d3fc189` on one x86_64 Android 16 emulator
(software paint, 4 GB), `REPS=1`; rows in [`decoders-in-app-shell/dry-run-51681425642-50d3fc189/`](decoders-in-app-shell/dry-run-51681425642-50d3fc189/), read by
`bench_read.py`. Chrome 133.0.6943.137, both loads: isolated, 14 arms each, every set decoded. The image's WebView
133.0.6943.137: **not isolated**, the bench stopped before its first arm ("not cross-origin isolated") — this
version offers no allowlist, as predicted for below 153. The Chromium snapshot's WebView 162.0.8232.0, made the
provider, one load alone: isolated through the allowlisted lab origin, 14 arms, every set decoded. So both outcomes
the reader names on a phone (a reading to compare, or not isolated) were reached; the emulator's times decide nothing.
