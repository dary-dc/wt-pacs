# React Native as the app around our page (route A)

**A packing of route A: our page whole in a web view inside a React Native app, our Rust QUIC in the app's own process.**
React Native can also run a part of our page itself, the planner in Hermes
([`which-toolkits-run-our-page.md`](https://github.com/dary-dc/wt-pacs/blob/claude/which-toolkits-run-our-page/docs/app/evidence/which-toolkits-run-our-page.md));
that part is [`react-native-app.md`](../../native/evidence/react-native-app.md)'s question, named here and not built.

*Written 2026-12-26 by the session that took the question, from official documents and source read at the commits
below. Labels as in [`../README.md`](../README.md): **source** (quoted), **read** (code read at a commit), **theory**
(reasoned, not checked), **derived** (arithmetic on sources), **measured** (run in §Trial). §6 was corrected by the build
on 2026-12-26 before its first run; §Trial was written before its first counted run.*

## The question and what it decides

[`react-native-app.md`](../../native/evidence/react-native-app.md) tried React Native as a whole new client: its screens
over our Rust, no web page. This page asks the other thing: **an app made with React Native that keeps our page whole
(route A of [`../README.md`](../README.md): the release's page in a web view, our Rust QUIC in the app, a link between)**.
What does each part do, and what does it give or cost against a plain Swift and Kotlin shell, the one
[`page-whole-android.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-android/docs/app/evidence/page-whole-android.md)
and [`page-whole-iphone.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-iphone/docs/app/evidence/page-whole-iphone.md)
built? It leads to whether A is built in React Native.

| what the sources and the trial show | leads to |
| --- | --- |
| React Native is on no step of a frame's way, and its web view can be ours | A in it is the plain shell plus React Native: built in it only for screens beside the page |
| a frame must pass through React Native's JavaScript, or the web view cannot be ours | A in it is worse than the plain shell on that system: not built there |

**The answer in short (*theory*).** React Native can hold route A on both systems, but it does nothing on a frame's way:
the page asks our Rust over a link that runs between the web view and our code, past React Native. So against the plain
shell it adds a second JavaScript engine, a larger app and a release to follow, and gives one thing: screens beside the
page (sign-in, lists, settings) written once in JavaScript. On the iPhone the community web view takes our *proxy* (a
relay in the app that the web view's connections are sent through) with no change to its source, so it carries the
page's WebSocket over our QUIC; it cannot be given our page's *scheme* (an address such as `app://` that the app itself
answers, by a *scheme handler* it registers) without changing its source, so the iPhone's other links need a web view
component of our own, which React Native's own guide builds. *Corrected 2026-12-26 (review):* this said the iPhone needs
our own component for route A; the library's use of the shared data store, whose proxy reaches every web view on it
(§2), refutes that for the proxy link.

## Sources

Each read 2026-12-26 at the commit or the date given.

* **RN**: React Native's documentation, `facebook/react-native-website` at `ae08c875ac4b`, for version 0.89, the latest
  (*source*, [reactnative.dev/versions](https://reactnative.dev/versions)).
* **RW**: `react-native-webview` 17.2.0, `react-native-webview/react-native-webview` at `d6af9c17273d`: its code under
  `packages/react-native-webview/`, its `docs/` at the repository's root.
* **WK**: WebKit at `3bc7b87e74f9`, `Source/WebKit/UIProcess/API/Cocoa/`.
* **AD**: Android's reference pages (`WebViewClient`, androidx `ProxyController`), read the same day.
* **ST**: Apple's App Review Guidelines, Apple's Developer Program License Agreement and Google Play's Device and Network
  Abuse policy, read the same day.
* *WA* and *FR*: this repository's [`ways-into-an-app.md`](ways-into-an-app.md) and
  [`features-by-route.md`](features-by-route.md), reviewed, cited by their sections.

## 1. How React Native works, and where our page sits

**The words.** A *thread* is one line of work in a program; two threads run at once. The system's *main thread* (Android
and iOS call it the *UI thread*) is the only one allowed to change what is on screen. A *native view* is one of the
system's own screen pieces (a button, a text, a web view), written in Kotlin, Java, Swift or Objective-C. A *JavaScript
engine* runs JavaScript; a browser has one, and a web view has its own. *Loopback* is the phone's address for itself
(`127.0.0.1`): a connection to it never leaves the phone.

**React Native** is a way to write a phone app's screens in JavaScript with React. The JavaScript does not draw: it
describes the screen, and React Native makes native views to match.

* **Its engine is Hermes**: "an open-source JavaScript engine optimized for React Native", "used by default" (*source*,
  RN `docs/hermes.md` at `ae08c875ac4b`). Its JavaScript is compiled ahead of time: "This will compile JavaScript to
  Hermes Bytecode during build time which will improve your app's startup speed on device" (there, of a release build);
  *bytecode* is the program turned at build time into the engine's own compact instructions. So the shipped app carries
  Hermes and our React Native JavaScript as bytecode, beside the native code.
* **Its threads**: "**UI thread** (often called main): The only thread that can manipulate host views" and "**JavaScript
  thread**: This is where React’s render phase, as well as layout, are executed" (*source*, RN
  `website/architecture/threading-model.md`). A *host view* is the native view a React component stands for.
* **How JavaScript and native code call each other.** *JSI*: "A lightweight API to embed a JavaScript engine in a C++
  application" (*source*, RN `architecture-glossary.md`): native code holds JavaScript objects and functions directly,
  without turning each call into a message. A *Turbo Native Module* is our native code offered to JavaScript as an
  object; its methods are declared in a typed JavaScript file, and *Codegen* "converts the specification into native
  language interfaces" (*source*, RN `turbo-native-modules.md`). A *Fabric Native Component* is our native view offered
  to JavaScript as a component (*source*, RN `fabric-native-components.md`); *Fabric* is the part that turns React's
  description into native views. A module "in C++ is the best way to share platform-agnostic code between Android and
  iOS" (*source*, RN `pure-cxx-modules.md`), and our Rust can sit under such a C++ module by its C entry (*theory*).
* **What is built and shipped**: an ordinary Android app and an ordinary iOS app, each with its own native start
  (`public class MainApplication extends Application implements ReactApplication`, *source*, RN
  `turbo-native-modules-android.md` 234; on iOS "New apps should bootstrap from an app-owned `SceneDelegate`", *source*,
  RN `_integration-with-existing-apps-ios.md` 252), Hermes, React Native's native libraries and the bytecode.

**Where our page sits.** A web view is one native view among the others. It brings its own engine and its own
processes: on Android the page runs in the WebView's *render process* ("Multiple WebView instances may be associated
with a single render process", *source*, AD `WebViewClient.onRenderProcessGone`); on iOS in WebKit's web content
process, whose end the app is told of by `webViewWebContentProcessDidTerminate:` (*source*, *WA* O129 in
[`ways-into-an-app.md`](ways-into-an-app.md)). Our page's JavaScript runs in that engine, never in Hermes; Hermes runs
only the React Native screens. Two JavaScript engines, which share nothing but the messages the app passes between them.

```
 the app's process                                           the web view's process (WebKit / Chromium)
 ┌────────────────────────────────────────────────────┐      ┌──────────────────────────────────────┐
 │ main (UI) thread: native views, the web view's      │      │ our page: its main thread, its        │
 │   host side, touches                                │      │ downloader and decoders in workers,   │
 │ JavaScript thread: Hermes, React Native's screens   │      │ its paint (WebGL2)                    │
 │ our Rust relay: its own threads, QUIC to the server │◄────►│ link (§2): loopback WebSocket, scheme │
 └───────────────▲────────────────────────────────────┘      └──────────────────────────────────────┘
                 │ UDP (QUIC), or the WebSocket fallback
              server
```

Nothing in this drawing puts React Native's JavaScript thread between the relay and the page (*theory*: no link in §2
needs it).

## 2. A frame's way, and what React Native is part of

A frame goes: server → our Rust in the app (QUIC, TLS, receive) → the link → the page's downloader → its check, decoder
and paint in the web view. React Native's part depends only on **who made the web view**.

**The community web view, `react-native-webview` (RW).** Its own link is a message: "`data` must be a string" (*source*,
RW `docs/Reference.md` 577 at `d6af9c17273d`). Page to app, on Android it listens with `WebViewCompat.addWebMessageListener(webView,
JAVASCRIPT_INTERFACE, Set.of("*"), …)` and takes `message.getData()`, a string (*read*, RW `RNCWebView.java` 322–337); on
iOS a `WKScriptMessage`'s body becomes an event for JavaScript (*read*, `RNCWebViewImpl.m` 746–760). App to page, on iOS
`postMessage:` writes `window.dispatchEvent(new MessageEvent('message', …))` as script and runs it (*read*, 1081–1089).
So a frame by its message would go as text through the app's main thread, React Native's JavaScript thread and back:
two engines and a string each way. **Not a link for frames**; none of §A's links is this one.

What the library lets us reach of the web view it made, per link of [`../README.md`](../README.md) §A:

| link | Android with `react-native-webview` | iOS with `react-native-webview` |
| --- | --- | --- |
| loopback WebSocket | open: the page loads from the app's loopback page server by its `source` URL; the relay is not the web view's business (*theory*) | closed unless patched: the iPhone's form needs the page on the app's scheme (*measured*, *FR* §4), and the library registers none (*read*: no `setURLSchemeHandler` in `apple/`) |
| the app's scheme, streamed | by *subclassing* (a class of ours that extends the library's and replaces one part): its client does not override `shouldInterceptRequest` (*read*, `RNCWebViewClient.java`); its guide subclasses `RNCWebViewManager`, `RNCWebView`, `RNCWebViewClient` (*source*, RW `docs/Custom-Android.md` at `d6af9c17273d`), and the manager is `open` with `protected open fun createRNCWebViewInstance` (*read*, `RNCWebViewManager.kt` 55, 86) | closed unless patched, as the row above |
| a message port, binary | by subclassing: the library's own listener reads strings; a port needs the `WebView` object, which a subclass holds (*theory*) | not binary on iOS 26 (*source*, *WA* 5.3) |
| shared memory (alpha) | by subclassing, as the port (*theory*) | none found |
| a WebRTC data channel | open as far as the library goes: the page's peer is the web view's own, the app's peer native code beside it (*theory*; the app's peer is not built in the plain shell either) | the same (*theory*) |
| our proxy under the page's socket | open: "Sets ProxyConfig which will be used by all WebViews in the app" (*source*, AD `ProxyController`) | open, the WebSocket only, no patch: the library's configuration takes `[WKWebsiteDataStore defaultDataStore]` unless `incognito`, or `cacheEnabled` set false (*read*, `RNCWebViewImpl.m` 449–453; `cacheEnabled` is `YES` by default, 171, and `true` in `WebView.ios.tsx` 47), and that store's `proxyConfigurations` are "to be used to override networking in all WKWebViews that use this WKWebsiteDataStore", iOS 17 on (*source*, WK `WKWebsiteDataStore.h` 125–132), so the app's own start sets the proxy before the page loads (*theory*: not built); WKWebView's WebTransport goes round the proxy (*measured*, [`page-through-our-proxy.md`](page-through-our-proxy.md)). *Corrected 2026-12-26 (review):* this said "not read for this library" |

**Why iOS is closed.** A scheme handler is set on the `WKWebViewConfiguration` before the web view exists: "The
initializer copies the specified configuration, so mutating the configuration after invoking the initializer has no
effect on the web view" (*source*, WK `WKWebView.h` 128–139). The library builds that configuration inside one method of
its view (`setUpWkWebViewConfig`, *read*, `RNCWebViewImpl.m` 415–491, not in its header) and its React Native component
makes that view itself, `_view = [[RNCWebViewImpl alloc] init]` (*read*, `RNCWebView.mm` 91). Its iOS guide to extending
was "imported from the original WebView documentation" and "has not been adapted to React Native WebView yet"
(*source*, RW `docs/Custom-iOS.md` at `d6af9c17273d`). So our scheme needs a patch kept against each release of the
library (*theory*), or a method swap (an Objective-C category that replaces `setUpWkWebViewConfig` at run time) that
spares a fork of the source but is as fragile, since the method is private (*theory*).

**A native component of our own.** React Native's guide to Fabric Native Components builds exactly a web view: "This
guide will show you how to build Fabric Native Components, by implementing a web view component" (*source*, RN
`fabric-native-components.md`), a `ReactWebView extends WebView` on Android and a class holding `WKWebView * _webView`
made by `[WKWebView new]` on iOS (*source*, `fabric-native-components-android.md`, `-ios.md` 107–119). Made by us, the
web view is created with our configuration, so every link of §A is open on both systems as in the plain shell
(*theory*). React Native then only places the view on the screen; touches go to the web view itself (the library's
Android manager says "let WebView implementation handle touches", *read*, `RNCWebViewManager.kt` 832).

**So, by link: React Native is on no step of a frame's way** in either web view, as long as the link is one of §A's
(*theory*). The copies per link are those of [`link-share-or-pass.md`](link-share-or-pass.md), unchanged.

## 3. Our Rust inside a React Native app

* **Linked** as in the plain shell: a shared library loaded by `System.loadLibrary` on Android (*read*,
  `lab/page-whole/android/app/src/main/kotlin/net/wtpacs/pagewhole/Relay.kt` at `956fa267d`), a static library behind
  its C entry on iOS (*read*, `lab/page-whole/ios/run.sh` and `relay.h` at `956fa267d`, [`page-whole-iphone.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-iphone/docs/app/evidence/page-whole-iphone.md)). React Native's
  build is Gradle and Xcode underneath; the library goes in as for any app (*theory*).
* **Started** by the app's native start, not by JavaScript. A Turbo Module would not do: "The Native Module
  infrastructure lazily creates a Native Module the first time it is accessed" (*source*, RN
  `native-modules-lifecycle.md`), so a relay behind a module would wait for the screens' JavaScript. In
  `MainApplication.onCreate` and the iOS app's own start the plain shell's lines run unchanged (*theory*).
* **Told of a network change** by the plain shell's own code: Android's default-network callback, iOS's path monitor,
  each calling the relay (*read*, `Relay.networkChanged`; `NWPathMonitor` and `relay_network_changed` in
  `lab/page-whole/ios/App.swift` at `956fa267d`). React Native has no part in it.
* **Kept when the app sleeps** under the same system rules as any app: React Native adds no background mode. Its
  `AppState` tells the screens' JavaScript (*source*, RN `appstate.md`); the relay does not need it.
* **A module only for what the screens must say**: the server and the sign-in, if those screens exist; small calls,
  never a frame. A pure C++ module over the relay's C entry serves both systems in one file (*source*, RN
  `pure-cxx-modules.md`; *theory* for our Rust under it).

## 4. Route A's features, React Native against the plain shell

Each *theory*, from §1 to §3.

| feature | in React Native | why |
| --- | --- | --- |
| frames exact, every link of §A | the same | the same web view and relay, our component |
| the page's decoders, workers, isolation | the same | the page is in the web view's engine, not Hermes |
| a network change, the fallback, the door's key (the launch's secret that the app's loopback page server and relay ask of every caller, so no other app is answered) | the same | native code, started natively |
| gestures on the image | the same | touches go to the web view |
| the way back to the browser | the same | the page is unchanged |
| the first picture after a *cold start* (the app opened when it was not running) | **worse, by how much not known** | Hermes and React Native start before the screen that holds the web view; the relay can start first |
| memory | **worse, not known** | a second JavaScript engine and React Native's libraries in the app's process |
| app size | **worse**: 21.99 against 6.09 MB on Android, 18.8 against 3.3 MB on iOS (*measured*, §Results, simulator and emulator builds) | Hermes and React Native's native libraries |
| screens beside the page | **better** | written once in JavaScript for both systems |
| with `react-native-webview` on iOS | **the same by the proxy link, worse by the others** | the proxy with no patch, the WebSocket only; our scheme only by a patch (§2). *Corrected 2026-12-26 (review):* this said worse, with no link |

## 5. What it brings and what it costs

**Brings.** Screens beside the page in one language for both systems, with React's libraries. Today the page holds the
list and the viewer, so A has no such screens (*read*, [`../README.md`](../README.md)). Updates without the store: Google
Play's rule exempts "code that runs in a virtual machine or an interpreter where either provides indirect access to
Android APIs (such as JavaScript in a webview or browser)" (*source*, ST); Apple's 2.5.2 says apps may not "download,
install, or execute code which introduces or changes features or functionality of the app" (*source*, ST), and its
Developer Program License Agreement §3.3.1 B allows it within limits: "Interpreted code may be downloaded to an
Application but only so long as such code: (a) does not change the primary purpose of the Application by providing
features or functionality that are inconsistent with the intended and advertised purpose of the Application (b) does
not bypass signing, sandbox, or other security features of the OS; and (c) for Applications distributed on the App
Store, does not create a store or storefront for other Applications" (*source*, ST). *Corrected 2026-12-26 (review):*
this said Apple's guidelines name no exception for an app's own JavaScript. Our page already updates from our server like any
web page, in any shell, so over-the-air updates would only reach React Native's screens (*theory*).

**Costs.**
* A second JavaScript engine beside the page's (§1), its memory and its start (§4; not measured).
* Its release pace: a minor version every two months, 0.84 to 0.89 released 2026-02-09 to 2026-12-09 (*derived*, the
  schedule at [reactnative.dev/releases](https://reactnative.dev/releases/overview)), and "we’re committed to maintain
  the latest 3 minor series" (*source*, there): about six months a version, then an upgrade (*derived*).
* `react-native-webview` "is a community-maintained WebView component" kept in its maintainers' "free time" (*source*,
  RW `README.md`); with our own component we do not depend on it.
* A third toolchain beside Gradle and Xcode: Node and its packages ("The Codegen scripts live inside the `react-native`
  NPM package", *source*, RN `what-is-codegen.mdx` 11); *Metro*, the tool that packs the screens' JavaScript into one
  file, "similar to bundlers such as Vite and webpack" (*source*, RN `get-started-without-a-framework.md` 74); Codegen.

## 6. The simplest A in React Native, as the trial builds it

Built 2026-12-26 in [`lab/shells/react-native`](../../../lab/shells/react-native), corrected from the plan in three places
(each *read* in the build):

1. React Native 0.81.6's template app, Hermes, the New Architecture, no other framework: the versions
   [`react-native-app.md`](../../native/evidence/react-native-app.md) built on both systems' CI, not 0.89.
2. One screen: our component `OurPage`, a web view of our own on each system (§2). *Corrected:* a view manager of the
   older kind, reached through the New Architecture's interop layer, not a component declared in TypeScript for Codegen:
   a view with no property needs no spec, and the interop layer drew `react-native-app.md`'s view on both systems. On
   Android a `WebView` set up as the plain shell's activity sets its own, the page from the plain shell's loopback page
   server, its cookie (the door's key, §4) set; on iOS a `WKWebView` made with a configuration carrying the plain shell's scheme handler.
3. The relay and the page's server started in `MainApplication.onCreate` and in the iOS app delegate before React Native
   starts, with the plain shell's network callbacks; no Turbo Module. The plain shell's relay, page server and visits are
   compiled into the app unchanged.
4. *Corrected:* `react-native-webview` is not built on either system: only the simpler of the two is built (the question
   below), and its obstacles are shown in its source (§2, and §Trial's answer). On iOS it could be built by the proxy
   link with no patch, the proxy set on the default data store at the app's start, the WebSocket only (§2, *theory*).
   *Corrected 2026-12-26 (review):* the plan said the library on iOS needed a patch for every link.

**Refuted** if: the component cannot carry our configuration on iOS; a frame or a paint differs from the plain shell's;
touches do not reach the page; the relay does not run before the screens' JavaScript; the page does not come back after
the app was away; on Android, the network change ends differently from the plain shell's.

**Its own question:** does a native web view component of ours take less than reaching into `react-native-webview`?

## Trial

*Protocol, written 2026-12-26 before the first counted run.* **Decision:** whether route A can be packed in React Native
on both systems with our page and transport unchanged (viability only; no time from an emulator or a simulator is a
phone's). **Outcomes:** every check equal to the plain shell's on both systems → viable, and the app's added parts are
the cost (§5); a check that fails in React Native and passes in the plain shell → not viable on that system as built,
the cause named; a check that fails in both → the plain shell's defect, not React Native's.

* **Arms**, interleaved in a seeded order (each visit's two arms back to back, seeds `20261226 + round`), two rounds:
  the plain shell of [`page-whole-android.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-android/docs/app/evidence/page-whole-android.md)
  and [`page-whole-iphone.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-iphone/docs/app/evidence/page-whole-iphone.md)
  at `956fa267d`, and the React Native app built on that same tree. One visit is added to both: `cine`, the viewer
  check's `?check=cine` (the plain shell's `fill` with a cine played).
* **Visits:** `fill` (the 56-frame series; every frame's hash against the server's, the paint read back against the
  decode, the viewer check's own verdict); `cine`; `return` (first frame, a jump, five steps by the wheel, then 60 s
  away from the app and a step on return); on Android `change` (Wi-Fi off and on, a slice asked after each).
* **The QUIC client in the app (a row of its own):** during `return`, the UDP sockets of the app's process: on Android
  each socket's inode among the app's open files (`/proc/<pid>/fd`, read as the app), on iOS `lsof` on the app's own
  process (a simulator's app is a process of the Mac). The control: the same read after the app is stopped, expected
  empty. No relay runs on the host: the host runs the series' server alone.
* **Predictions** (*theory*, §2 to §4): every check passes in both arms; the React Native app's sockets are in its own
  process; its size is larger by React Native's and Hermes' libraries. **Refuted** as §6 says.
* **Fixtures and limits:** the demo's first set (`dbts_a1`, 56 frames, `scripts/demo-series.sh`); the Android emulator
  (API 36, x86_64, Google APIs image) and the iOS simulator (iOS 18.6, Xcode 16.4) on GitHub's standard runners;
  behaviour and order only. Raw rows from the workflow `shell-react-native.yml`'s artifacts, under
  [`shell-react-native/`](shell-react-native/).

### Results

*Measured* on GitHub's runners, behaviour and order only; no time here is a phone's. Raw rows:
[`run-51987803708-646328f10`](shell-react-native/run-51987803708-646328f10/) (both systems, two rounds) and
[`run-51991751345-b83920a3f`](shell-react-native/run-51991751345-b83920a3f/) (the same, with a touch visit on Android),
[`run-51997414594-16d37cba2`](shell-react-native/run-51997414594-16d37cba2/) (Android alone, the touch visit's finger turned down),
[`run-52015336373-545780eb1`](shell-react-native/run-52015336373-545780eb1/) (iOS alone, the layout check below: `fill` and `cine`, six
rounds, 24 visits, seeds as above), [`run-52020024786-15e792c82`](shell-react-native/run-52020024786-15e792c82/) (iOS, the
branch's tip; its first attempt could not launch the plain app just installed, at its third visit; re-run once
2026-12-27, green: 12 visits, `fill` and `cine` 56 of 56 exact, every read-back `worst` 0); fixtures and limits as above. The first run's iOS `return` rows carry a second `[]` after `udp_owner_stopped`, a defect of the script fixed at
`b83920a3f`, and are read with it removed.

| check | Android (emulator) | iOS (simulator) |
| --- | --- | --- |
| `fill`: 56 frames, every hash the server's, the paint read back against the decode | 56 of 56 exact, 0 errors, in each of 12 visits, both arms; the four read-backs' SHA-256 the same in both arms. **Corrected 2026-12-27: the paint is not equal to the decode, in either arm** (this was read as passing): every Android read-back, 96 of 96 (`fill` and `cine`, both arms, three runs), is one level from the CPU reference at its worst (`worst` 1), which the viewer's own check fails (`client/viewer/check.mjs` 557); renderer the emulator's SwiftShader. Failing in both arms, it is the plain shell's, not React Native's; its cause is queued | 56 of 56 exact, read-backs equal to the decode, 8 visits; one React Native visit (second run, round 2) painted at 1179×2277 against 1179×1998 in the other seven. **Corrected by the layout check (fourth run): both arms paint at either size**, 1179×2277 in 3 of 12 plain visits and 5 of 12 React Native visits; at each size the four read-backs' SHA-256 are the same in both arms, every one exact |
| `cine` played by the viewer check | 56 of 56 exact, 15 frames shown in cine, both arms, 12 visits; read-backs one level from the decode in both arms, as `fill` (*corrected 2026-12-27*) | the same, 8 visits, every size 1179×1998 (the fourth run: either size in both arms, as `fill`) |
| `return`: first frame, a jump, five wheel steps, 60 s away, a step on return | every step painted, both arms, 12 visits | the same, 8 visits |
| `change` (Wi-Fi off, then on), a slice asked after each | painted after each, both arms, 12 visits | not run (the brief: Android only) |
| touches by the system's input | one finger down the picture from slice 1: 10 to 13 frames received before the next ask, against 1 with no finger, and the slider's slice 28 already on screen, both arms, 4 visits (third run; the second run's finger went up from slice 1, where the page rightly stays, in both arms) | not run: the simulator takes no scripted touch without a tool we do not install |
| the QUIC client's process | during `return` one UDP socket among the app's own open files, in each arm; none of the app's after it stopped (12 of 12) | one UDP socket held by the app's own process (`Shell`, `PageWhole`), none after it stopped (8 of 8) |
| the relay before the screens' JavaScript | by the code's order in `MainApplication.onCreate` (*read*) | the app's notes: "relay started" before "react native started", every visit |
| the app's size, x86_64 or arm64 simulator builds, the page's files included on Android and left out on iOS | 6.09 MB plain, 21.99 MB React Native (its APK adds 11 native libraries, Hermes' among them) | 3.3 MB plain, 18.8 MB React Native |

**Each part written for React Native, and what it is for** (in [`lab/shells/react-native`](../../../lab/shells/react-native)):
* `index.js`: the one screen, `OurPage` filling it.
* Android `MainApplication.kt`: starts the plain shell's relay, page server and network callback before React Native,
  and adds our view to React Native's packages. `MainActivity.kt`: React Native's activity, passing the lab's steps on.
  `OurPage.kt`: the view manager, a `WebView` set up as the plain shell's activity sets its own (its cookie, the
  isolation allowlist, the page's address). `app/build.gradle`: the plain shell's Kotlin compiled in.
* iOS `AppDelegate.swift`: the relay started on the first network path, then React Native; `OurPage`, a view holding a
  `WKWebView` made with the plain shell's scheme handler; `OurPageManager`, registered at start. The project: the
  plain shell's C header as the bridging header, the relay's library linked, the plain shell's scheme handler and visits
  compiled in.
* The rest is React Native's template unchanged: `package.json`, Babel, Metro, Gradle settings, the Podfile.

**Worked around** (*read*, in the build): the view manager is Swift, so it is registered with `RCTRegisterModule` at
start rather than by `RCT_EXPORT_MODULE`, an Objective-C macro; the plain shell's `App.swift` holds its own `@main`, so
its scheme handler is cut out of it at build time rather than shared as a module; on Android the relay's log reaches
its file only from the screen's creation, where the visits' code moves standard error, so its first lines are not in
the React Native rows. **The toolkit's defects met:** none; 219 compiler warnings, all inside React Native's own
sources (deprecations), none in ours. **Ours met:** the iOS visits painted taller (the table). The 279 pixels are the simulator's two safe-area insets
(59 + 34 pt at 3×, *derived*). *Theory, withdrawn:* that `OurPage` made its `WKWebView` when it joined the window, before
React Native had set its frame, so the page's first layout saw no safe area. Its check, pre-registered in the queue's
brief, had the app note the bounds the web view is made with, the old creation kept (the mutant), six rounds: the bounds
were 393×852 pt, never empty, in 12 of 12 React Native visits, the insets 0 + 0 pt at that moment in each whichever size
followed, and the plain shell, which makes its web view with the window's bounds, painted taller in 3 of 12 (*measured*,
the fourth run). So the fix was not built; the cause is **not found**, and it is not React Native's: the page's
`index.html` takes the insets as `env(safe-area-inset-*)` under `viewport-fit=cover`, so which size it paints is decided
in the page or WebKit, in both shells alike; its cause row is queued.

**Its own question, answered.** The component of our own is the simpler, and it is the one built. `react-native-webview`
needs, to carry what `OurPage` carries: on Android, "a subclass of `RNCWebViewManager`, `RNCWebView`, and
`RNCWebViewClient`" (*source*, RW `docs/Custom-Android.md` at `d6af9c17273d`) and a JavaScript component passing it as `nativeConfig`,
since the visits and our set-up need the web view's own clients; its `source.headers` are "Additional HTTP headers to
send with the request" (*source*, RW `docs/Reference.md` 130 at `d6af9c17273d`), the page's, not its files', so our page server's cookie is
set natively in either case. On iOS its configuration is made inside its view (§2), and its guide for a custom view "has
not been adapted to React Native WebView yet" (*source*, RW `docs/Custom-iOS.md` at `d6af9c17273d`): our scheme only by a patch. Ours is
one view manager a system, the same lines the plain shell's view takes.

**Verdict (viability only, scope: the emulator and the simulator above, one series, the release's viewer).** Route A
packs in React Native on both systems with our page and transport unchanged: every check equal to the plain shell's
(*corrected 2026-12-27*: equal, not all passing; on Android the paint is one level from the decode in both arms, a
failure of the viewer's check that is the plain shell's, not React Native's, its cause queued),
the QUIC client in the app's own process, the relay started before React Native's screens, the iOS page painting
at one of two heights in both shells alike, exact at each (its cause queued). Not shown here: any time,
memory or first picture on a phone, and on iOS a touch by the system; touches on Android counted by the frames they
fetched, not by the slice each finger reached.

## In plain words

React Native is a way to write an app's screens in JavaScript; it runs that JavaScript in its own engine and turns it
into the phone's own screen pieces. Our page would be one of those pieces, a web view, and it keeps running in the web
view's own engine exactly as in the browser. Our Rust connection lives in the app and hands frames to the page over the
same links as in the plain Swift and Kotlin app, and none of those links passes through React Native. So React Native
does not make frames faster or slower; it adds an engine, size and a release to follow every two months, and in return
lets us write screens beside the page once for both phones. The page has no such screens today. On the iPhone, the
ready-made web view people use with React Native already sends the page's WebSocket through our connection with no
change to its code, but cannot serve our page from the app without changing it; for that we would write our own small
web view component, which React Native's own guide shows how to do. Apple allows an app to download script for its own
screens within limits, so React Native's screens could be updated without the store; our page updates from our server
in any app. Built on an Android emulator and an iOS simulator beside the plain app, our page in React Native received every
frame exact, played, stepped and came back after the app was away exactly as in the plain app, and our connection ran
inside the app; the app is about three and a half to six times the plain one's size. On the Android emulator the picture
on screen differed from the decoded one by one level of 256 in places, which our own check counts as a failure, in the
plain app exactly as in React Native: not React Native's doing, and its cause is queued. On the iPhone simulator the page sometimes laid itself
out taller, by the screen's notch and home bar, in the plain app as often as in React Native: that is decided by our page
or the phone's web engine, not by React Native, and its cause is queued. React Native works for this; what
it adds is weight and upgrades, and what it gives is only screens beside the page, which we do not have yet.
