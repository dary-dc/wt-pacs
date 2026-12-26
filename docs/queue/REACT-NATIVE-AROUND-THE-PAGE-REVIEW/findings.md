# REACT-NATIVE-AROUND-THE-PAGE-REVIEW: findings

Blind review (session `DtXFcpCF`; the work's `by:` is `waekgzCS`), 2026-12-26 18:00–18:20 UTC, of
`docs/app/evidence/shell-react-native.md`, its `docs/app/README.md` line and `docs/lines/app.md` on
`claude/shell-react-native` at `0a71b65ed` (PR 1006, into `claude/app-docs-gather` at `863b412e6`, which it contains).

Sources opened: React Native's website at `ae08c875ac4b67f602f567205060fdfff919d3a1` (the work's commit, 2026-12-26);
`react-native-webview` at `d6af9c17273d9fa95ef1cefcbd65edd542284a12` (17.2.0); WebKit `WKWebView.h` and
`WKWebsiteDataStore.h` at `3bc7b87e74f9`; Android's `WebViewClient` and androidx `ProxyController` pages, Apple's App Review
Guidelines, Apple's Developer Program License Agreement and Google Play's Device and Network Abuse page, fetched 12-26 18:00.

## What holds (each opened)

Every quote of React Native's documents is in them at the commit: `hermes.md` 12, 13, 91; `threading-model.md` 18–19;
`architecture-glossary.md` 25; `turbo-native-modules.md` 20; `pure-cxx-modules.md` 9; `turbo-native-modules-android.md` 234;
`_integration-with-existing-apps-ios.md` 252; `native-modules-lifecycle.md` 5; `fabric-native-components.md` 15; `-ios.md`
107–119 (`WKWebView * _webView`, `[WKWebView new]`); `releases/overview.md` 18. 0.89 is the newest in `versions.json`; the
releases table gives 0.84 to 0.89 stable 2026-02-09 to 2026-12-09, six minors in ten months (recomputed: two months each;
three maintained, about six months each). `react-native-webview`: `Reference.md` 577, `RNCWebView.java` 322–337,
`RNCWebViewImpl.m` 746–760 and 1081–1089, `RNCWebView.mm` 91, no `shouldInterceptRequest` in its Android client, no
`setURLSchemeHandler` in `apple/`, `RNCWebViewManager.kt` 55, 86, 832, `Custom-Android.md` 7, `Custom-iOS.md` 1, `README.md`
8, 13. WebKit `WKWebView.h` 128–139 as quoted. The Android, Google Play and Apple 2.5.2 quotes are on their pages. The
frame's way (§2) matches `docs/app/README.md` §A step by step; no link of §A passes through Hermes in either web view
(*theory*, agreed). The brief's six plan items are each on the page; nothing outside the page, the README line and the line
doc changed. The line doc is 12 282 bytes on the merged tree (limit 12 288).

## Blockers

**B1. iOS: the proxy link is open with `react-native-webview` unpatched, and the page says the iPhone needs our own
component.** The page's iOS cell for "our proxy" says "not read for this library", and its short answer, §4's last row,
§6 item 4 and the README line conclude that on iOS the library can carry route A only by a patch. Read: the library's
configuration takes `[WKWebsiteDataStore defaultDataStore]` unless `incognito` or `cacheEnabled` is false
(`RNCWebViewImpl.m` 449–453; `cacheEnabled` defaults to `YES`, line 171, and `true` in `WebView.ios.tsx` 47). Source:
`proxyConfigurations` is the data store's, "to be used to override networking in all WKWebViews that use this
WKWebsiteDataStore", iOS 17 (`WKWebsiteDataStore.h` 125–132). So the app's own start can set the proxy on the default
store before the page loads, with no change to the library (*theory*: not built). The README's iPhone proxy row then
carries the page's WebSocket only (*measured*, `page-through-our-proxy.md`). Fix: the iOS proxy cell, the short answer,
§4, §6 item 4 (the trial can build the library on iOS by this link) and the README line corrected in place.

**B2. Apple's rule on downloaded code is cited without the agreement that permits it.** §5 quotes Guideline 2.5.2 and
says the guidelines "name no exception for an app's own JavaScript", leaving the reader with over-the-air updates
looking barred on iOS. The Apple Developer Program License Agreement §3.3.1 B, fetched 12-26: "Interpreted code may be
downloaded to an Application but only so long as such code: (a) does not change the primary purpose of the Application
by providing features or functionality that are inconsistent with the intended and advertised purpose of the
Application (b) does not bypass signing, sandbox, or other security features of the OS; and (c) for Applications
distributed on the App Store, does not create a store or storefront for other Applications." The brief asks "what the
stores allow", and the owner's decision weighs what React Native brings. Fix: §5's Apple sentence corrected in place
with this source; the conclusion (updates reach only React Native's screens; our page updates from our server anyway)
stands.

**B3. The gate's link step: five new unresolved backticked paths.** `scripts/check_links.py` on the merged tree: 9
unresolved against 4 on `claude/app-docs-gather`; the five are the page's `docs/hermes.md` (55), `docs/Reference.md`
(102), `docs/Custom-Android.md` (114), `docs/Custom-iOS.md` (125) and `lab/page-whole/android/.../Relay.kt` (141),
outside sources written as repository paths. Fix: each named beside its repository or commit as the checker accepts, or
unticked. (The base's 4 and the personal-path step's red are the base's, not this change.)

## Minors

* m1. Terms used before they are said in plain words (the brief's "every term said in plain words the first time"): the
  app's *scheme* and a *scheme handler* (first at line 27, never explained), *loopback* (87), *proxy* (the §2 table),
  *subclass* (114), *the door's key* (163), *cold start* (166), *Metro* (189), the *cookie* (195), *bytecode* (55).
* m2. §2's table covers five of §A's six links: the WebRTC data channel is missing.
* m3. §2's "needs a patch kept against each release": an Objective-C category or method swap on `setUpWkWebViewConfig`
  (`RNCWebViewImpl.m` 415) reaches the configuration without forking the source, as fragile as a patch since the method
  is private; worth one clause. Its line range is 415–491, not 415–471.
* m4. "A third toolchain … Node, Metro, Codegen (*source*, RN `what-is-codegen.mdx`)": that page names Codegen and the
  `react-native` NPM package; Metro is in `get-started-without-a-framework.md` 74.
* m5. Quotes normalise the source's curly apostrophes (`React’s`, `we’re`); `RW docs/…` paths are at the repository's
  root, not under `packages/react-native-webview/` as §Sources says.
* m6. §3's iOS halves (the static library, the path monitor) cite only the Android `Relay.kt`; `page-whole-iphone.md`
  is their source.

## Verdict

Not ready to merge: B1–B3 append REACT-NATIVE-AROUND-THE-PAGE-FIX and its review. The page's main finding (React Native
on no step of a frame's way) holds. REACT-NATIVE-SHELL-TRIAL builds from §6, so it should read B1 before its iOS half.
