# WEBF-RUNS-THE-PAGE-TRIAL-REVIEW: findings

Blind review (session PWLiUxrJ, wrote none of the page, its fixes or the trial) of PR 1013, `claude/webf-runs-the-page` at
`2a74475502`, against the brief (`docs/queue-measure-2026-12-22.md` §WEBF-RUNS-THE-PAGE-TRIAL), §Reviews and §Rules of this file.

## Checked and holding

* **No web view.** `lab/shells/webf-page/pubspec.yaml` names `flutter`, `webf 0.24.27`, `path_provider`; both runs' `pubspec.lock`
  (identical) name no `webview_flutter`, `flutter_inappwebview` or other web view package; `lib/main.dart` draws `WebF.fromControllerName`
  only; the Android and iOS projects are `flutter create`'s template, the workflow adding only `INTERNET` and cleartext to the manifest.
* **Rows are the artifacts.** The six artifacts of runs 52047931555, 52049234462, 52050445792 (downloaded by `gh api`) equal the
  committed `runs/` files byte for byte; only `done`, `emulator.log`, `flutter-build.log`, `logcat.txt`, `console.txt` (and run 2's
  `pubspec.lock`) are left out, by the folder's `.gitignore`.
* **Protocol before the runs.** §5 is unchanged from `7efcfd091b` (2026-12-27 02:21) to the tip; the first run's commit `6d153b71d8`
  is 02:57.
* **Cases against log lines** (run 3, both phones, recomputed; every console line is logged twice, once quoted, and counted once):
  `ReferenceError: 'Worker' is not defined at boot (view/view.js:25:24) at viewer.js:59:25` on `viewer-http` and `viewer-dial-http`,
  runs 1 to 3 (and 4), both phones; from `assets:///` the `/assets:/client/view/clock.js` resolution failure and the transport file's
  scheme refusal, wording per phone as quoted; `URL.canParse` `"undefined"`, `replaceChildren` `false`, `HTMLTableRowElement` not
  defined; Worker, WebAssembly, OffscreenCanvas, WebTransport, VideoDecoder, crypto `"undefined"`; PointerEvent, TouchEvent
  `"function"`; webgl2 `null`, 2d a context; the list's body "error: not a function" (`list.js:90` `URL.canParse` is its first
  call to fail; the message does not name it); 15 imports, 12 load from the app's files, `controller.js`, `view.js`, `pair.js` fail
  on nested absolute imports; WebSocket `ArrayBuffer [1,2,3,250]` with and without `binaryType`; `padding-top` `auto`, the bar
  18 high; the widget at `[20,520,120,60]`, run 1's rects all 0; inside `<webf-toucharea>` on the iPhone 1 / 12 / 1
  touchstart / touchmove / touchend from Dart's 12 moves, at the element and at `document`; Android from the app's files 2 / 48 / 2
  (Dart's and the swipe's); no pointer, mouse or click event anywhere; no `slider input` or `slider change` line in any run.
* **WebF source.** `dom/element_widget_adapter.dart:424` reads `enableTouchEvent: webFElement is WebFTouchAreaElement,` and
  `html/touch_area.dart:10` `const String TOUCH_AREA = 'WEBF-TOUCHAREA';` in the pub.dev archive, sha256 `783b528a…4618`, the one in
  the lockfile.
* **§CI machines.** A new file, push to the row's branch only, `permissions: contents: read`, no secret, `actions/checkout` and
  `actions/upload-artifact` pinned by commit, no existing workflow changed. No time is quoted.

## Blockers

**B1. The Android-over-HTTP miss is explained by a cause its rows refute, and that cell is not as the page says.** §6 *Misses*:
"the page's load ended after Dart's and the swipe's drags, so its listeners were not yet there". The probe attaches every touch,
pointer and mouse listener synchronously at its module's top level, right after its first `CASE location` line
(`probe/probe.js:12-48`). On Android over HTTP that line arrived at 1417 ms (run 2), 1185 ms (run 3) and 1689 ms (run 4) after
the page opened; Dart's drags came at 4.0 to 6.9 s and WebF's `onLoad` at 12.8, 10.3 and 12.3 s. So the listeners were there, and
**no event reached even `<webf-toucharea>`** (run 3: `CASE pad events {}`), where the same probe from the app's files got Dart's and
the swipe's. What is common to the three is a drag before `onLoad`; that WebF dispatches no touch before its load ends is a
hypothesis, not tested. Hence also false: "Android and the iPhone agree in every case below" (the toucharea cell differs on Android
over HTTP), and the toucharea finding's scope (it holds where the drag followed `onLoad`: the iPhone's runs 3 and 4 and Android
from the app's files). *Measured*, from the committed `log.jsonl` (`ms` of the `open`, `CASE location`, `drag`, `load` rows).

**B2. A fourth counted-looking run is not reported.** Run 52051755533 (`webf-page`, success, 2026-12-27 03:38) ran at `fa549bc6c4`,
the rows commit, whose probe and app are run 3's. Its artifacts agree with run 3 in every case (Android from files 2 / 47 / 2;
Android over HTTP again `{}` and layout not done at 3 s, as in run 2). The page says three runs; its rows are not committed.

## Minors (wording; gathered, no fix row of their own)

* m1. §6 says §5 was "written 2026-12-26"; case 1 was last corrected 2026-12-27 02:21 (`7efcfd091b`), still before the first run;
  cite that commit (§Rules: "the commit is cited in the result").
* m2. The slider's predicted form ("a text field") and the inset's mechanism ("resolves to its fallback, `0px`") both missed in
  form (a blank box; `auto`, the declaration dropped) while their reversal clause did not fire; say "form missed, not reversed".

## Verdict

Not ready to merge: B1 and B2 append WEBF-RUNS-THE-PAGE-TRIAL-FIX and its review. Neither moves the page's rank (below route B
in the web view) nor any product code.
