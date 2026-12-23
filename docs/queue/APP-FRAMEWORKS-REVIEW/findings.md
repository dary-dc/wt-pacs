# APP-FRAMEWORKS-REVIEW: findings

Blind review of `docs/native/evidence/app-frameworks.md` on `claude/app-frameworks` at `1cf44dde3` (draft PR 671 into
`claude/release-v0`), 2026-12-23, by a session that wrote none of it. Read against the brief (queue-measure-2026-12-22
§APP-FRAMEWORKS) and §Reviews, with an advocate per option. Nothing built or run; sources fetched 2026-12-23 00:40 UTC.

## What was checked

* **Quotes.** All 39 verbatim quotes of A1–A24 re-fetched and matched against the page's text: 39 match, A14's "Supported 15.6 and newer" included. Three match
  only once markup is removed (A5's "React Native" is a link; A12's "137+" is a table cell; A12's "true" is code):
  not a finding. The page's "not found" claims hold for the sources named: A2 and A3 name no `Worker`, `WebAssembly`
  or WebGL (0 hits each); A1 names no scheme handler; A7 names no `R16UI` or integer sampler.
* **Derived.** F16 (A21): a half float has 11 significant bits, so integers are exact to 2048 and spaced 2 above it;
  12-bit 2048–4095 loses one bit: holds. `rFloat32` 24 significant bits: holds. `client/native` at `524e57ed0` is
  3 201 lines of Rust: holds. `consumer.js:245` is the isolation guard: holds.
* **Coverage.** Items (1)–(4) for each framework, WebKit apart, one table, one trial: all present.
* **Hygiene.** No queue row, campaign or private name in `docs/`; labels on every claim; design.md moves one line and
  links its evidence; no `design.html` exists for the subject.

## Blocker

**B1. "As a host, the four are one route" is not shown for React Native, nor for Flutter's package.** The page heads
§The answer and §5 with it, labelled *source, derived*, and §6 says the trial "decides, for all four routes at once".
But the shipped route on iOS rests on the page served on the app's own scheme: from `https` the loopback WebSocket is
blocked (measured, `ios-shell.md` i4), and only the scheme page reached the relay (i3). The page itself marks the
scheme handler **not found** for react-native-webview (A1) and **not read** for webview_flutter. Re-read now:
react-native-webview's `docs/Reference.md` (master, 2026-12-23) names "scheme" only for `file` access, no
`WKURLSchemeHandler` (**not found**); flutter_inappwebview, a community package, has `resourceCustomSchemes`, "List of
custom schemes that the WebView must handle", `IOSPlatform(available: "11.0")` (source:
`flutter_inappwebview_platform_interface/lib/src/in_app_webview/in_app_webview_settings.dart`, master). So, derived:
Compose holds the WKWebView object (A23) and is a thin app; Flutter reaches the app scheme through a community package,
not the first-party one; React Native's package does not, so the page loads from `file://`, `https` (i4 blocks the
relay) or a native web-view module of our own. **Fix:** say this in §The answer, §2, §4, §5 (a row "the app's scheme
reachable") and §6 (the trial decides the hosts that reach the scheme; React Native's needs a native module or a
`file://` check first); keep nothing eliminated, since a native module is a cost, not a hard constraint.

## Major

**M1. Expo's DOM components are missing from React Native's host and browser items.** Expo: "Use Expo DOM components
to run web code in a webview on native and as-is on web"; props are "serializable props ( number , string , boolean ,
null , undefined , Array , Object )"; "You cannot add native views to DOM components" (https://docs.expo.dev/guides/dom-components/,
fetched 2026-12-23). It is React Native's own form of items (1) and (3) at once: our page's modules as a DOM component,
in the web view on phones and as-is in a browser. It carries no binary, so frames still go by the loopback (derived).
It is React Native at its best for this question; the page should name it in §2 and §5.

**M2. React Native's 12-bit paint has a JavaScript path the page does not name.** react-native-webgpu: "WebGPU for
React Native, powered by Dawn" (https://github.com/wcandillon/react-native-webgpu README, community). WebGPU has
`r16uint` textures and integer sampling (theory: the WebGPU format table; not checked in the package), so the page's
`R16UI` painter could port to WebGPU inside React Native rather than only to our wgpu on a native view. Whether the
package exposes those formats: **not found**. §2 and §5 should list it as a second path, labelled.

## Minor

* **m1.** Flutter's `Texture` "+1 copy on Apple" (§4, §5) is labelled *derived*; it is theory. `FlutterTexture.h`
  says "Copy the contents of the texture into a `CVPixelBuffer`" and lists only `kCVPixelFormatType_32BGRA` and two
  8-bit 4:2:0 types (flutter master, `shell/platform/darwin/common/framework/Headers/FlutterTexture.h`): the window and
  level is applied before Flutter sees the frame (consistent with the page), and whether the "copy" is a pixel copy or
  a retained IOSurface-backed buffer our wgpu painted into is not stated. Say so, and name the 8-bit format limit.
* **m2.** Compose's Rust binding: the page names only "UniFFI's third-party KMP bindings" (*R4*). Kotlin/Native's own
  C interop is the first-party route, "The C libraries import is in Beta" (https://kotlinlang.org/docs/native-c-interop.html):
  name it beside UniFFI.

## Nits

* **n1.** §0 "`client/viewer`, about 3 000 lines": at `524e57ed0` its product files are 1 453 lines and all its files
  4 460; neither is 3 000. Give the count and what it counts.

## Advocates (one per option, at its best)

* **WebKit in a native app.** The base every route stands on; the page states it fairly, from the measured rows. Nothing
  below its best.
* **React Native.** Below its best on two counts (M1, M2) and over-credited on one (B1). With M1 it is the one route
  whose own tool puts the same page code in the app and in a browser.
* **Compose Multiplatform.** Fair: the thin-app reading (holds the WKWebView) is right; m2 adds its first-party binding.
* **Flutter.** Fair but for m1; B1 gives it the app scheme through a community package the page did not read.

No option is eliminated by the page or by this review; none should be.

## Verdict

One blocker (B1), text only: fix rows APP-FRAMEWORKS-FIX and its review appended to the queue file. Not merged.
