# PAGE-NATIVE-CHANNELS-REVIEW: findings (2026-12-25)

Reviewed: PR 853, `claude/page-native-channels` at `b982449c5`, against `claude/app-routes-without-link` at `721af2dd9`.
Blind: this session wrote none of the work. Read and theory only, as the work is; nothing run.

## What was checked

* **Quotes refetched 2026-12-25 02:45–03:00 UTC, all verbatim** (whitespace and backticks aside): A1 (14 lines), A2, A3
  (116, 1.16.0-alpha03, 1.19.0-alpha03's `SharedArrayBuffer`; stable 1.18.0, alpha 1.19.0-alpha04 of 2026-12-16), A4 (3),
  A5, A6, A7 (3), A8 (3). iOS, though the page did not refetch them: O21 ("Allowed types are NSNumber, NSString, NSDate,
  NSArray, NSDictionary, and NSNull"), O130 ("Apps may only use public APIs"), and WebKit at `d34fe31ff`:
  `WebKitNamespace.idl` `Exposed=Window`, `WKWebExtensionMessagePort.h` "JSON-serializable", `WKUserContentController.h`
  `addBuffer:` `ios(27.0)`, `WKURLSchemeTask.mm` `callOnMainRunLoopAndWait`. "WebView 82": A1's table, "Version 82 (and
  Jetpack Webkit 1.3.0)". K-h's counts (24 messages, 166 Swift, 248 Rust, 1749 lines) match `paint-under-page.md`.
* Every "does not exist" reads **not found** with a vendor's or engine's line beside it: the brief's check holds.
* Labels: read, theory, derived and measured are marked; the order is marked provisional; fixtures named.

## Blockers

**B1. §7.5 orders K-h against an iOS order the target no longer holds.** `721af2dd9` (02:27, after PR 853's 01:25)
corrected §6 and the plain words to *D*'s order on iOS, "the page kept first, tried on an iPhone; no web view if that
refutes it". PR 853 conflicts with it in two places (summary point 5/6, §6/§7), and its §7.5 reasons from the old order:
"it stays behind no web view only on the engine's memory at rest", and its owner's decision "whether the iPhone's order
(no page first, then messages only) stands". Merged as written, the page would state two iOS orders. Fix: merge the
target into the branch, resolve both conflicts keeping `721af2dd9`'s §6, and restate §7.5's iOS paragraph, point 6 and
the owner's decision against the page-kept-first order (where K-h sits among the page-kept forms the iPhone cell tries).

**B2. §7.2 is titled "every channel" and lacks channels the project's own inventory has** (`ways-into-an-app.md` §9,
on the same branch), found before reading §7's conclusion:
* a navigation the app watches: iOS `decidePolicyFor` (*WA* a19), Android `shouldOverrideUrlLoading`, ↑ text;
* `prompt()` answered by the app: `runJavaScriptTextInputPanelWithPrompt` (a32), `onJsPrompt` (A13), ↑↓ text, synchronous;
* `WKJSHandle` (a14, iOS 27), by reference;
* a packet tunnel carrying the page's own packets (a34, `NEPacketTunnelProvider`), and Android's `VpnService`, not read anywhere;
* WebTransport to an app part on loopback (a26, A8 list it; §7.2's loopback rows say "WebSocket, HTTP"): from a worker,
  binary, the page's main thread out of the path, so it bears on the port-to-worker question;
* iOS `addScriptMessageHandler` without reply (iOS 8, ↑ only) and `WKUserScript`; Android's service-worker requests
  (`ServiceWorkerClient.shouldInterceptRequest`), and whether a dedicated worker's request reaches
  `shouldInterceptRequest` (the iOS row says a worker reaches its scheme; the Android row says nothing).
None of them, by theory, changes 7.3–7.5 (text-only, or the page's own link), but the table claims completeness the
brief asked it to have. Fix: the rows, or the binary rows kept and one line naming the rest with their *WA* rows.

## Minors

* m1. §7.2's `executeJavaScript` row cites "androidx 1.16.0": it came in 1.16.0-alpha03 (A3); stable 1.16.0 is 2026-05-06. Fine; name the alpha or leave it.
* m2. The line doc's size: not checked on the merged tree, which does not merge cleanly (B1); the fix row checks it.

## Gate

Not run: the merge into the target conflicts (B1), and the change is docs only. CI did not run.

Not ready to merge. Fix rows: PAGE-NATIVE-CHANNELS-FIX, PAGE-NATIVE-CHANNELS-FIX-REVIEW.
