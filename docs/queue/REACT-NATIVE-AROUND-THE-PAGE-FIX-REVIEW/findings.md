# REACT-NATIVE-AROUND-THE-PAGE-FIX-REVIEW: findings

Blind review (the fix's `by:` is `q9UdGD8T`; this session wrote none of the page, the fix or the trial), 2026-12-26
18:30–18:50 UTC, of `5663dfefc` (`docs/app/evidence/shell-react-native.md`, `docs/app/README.md`) and `4882f9218`
(`docs/lines/app.md`) on `claude/shell-react-native`, against their parent `d714f8838`, by the findings of
`docs/queue/REACT-NATIVE-AROUND-THE-PAGE-REVIEW/findings.md`.

Sources opened: `react-native-webview` at `d6af9c17273d9fa95ef1cefcbd65edd542284a12`; React Native's website at
`ae08c875ac4b67f602f567205060fdfff919d3a1`; WebKit `WKWebsiteDataStore.h` at `3bc7b87e74f9`; Apple's Developer Program
License Agreement page, fetched 2026-12-26 18:40; this repository at `956fa267d`.

## Each finding's fix, at its source

* **B1 closed.** `RNCWebViewImpl.m` 450–453 at the commit: `if (_incognito) { … nonPersistentDataStore] } else if
  (_cacheEnabled) { … defaultDataStore] }`; `_cacheEnabled = YES;` at 171; `cacheEnabled = true,` in `WebView.ios.tsx` 47.
  The one other store assignment (1829–1830, `if(!_incognito && !_cacheEnabled)` under `sharedCookiesEnabled`) is inside
  the page's own exception. `WKWebsiteDataStore.h` 125: "Gets or sets the proxy configurations to be used to override
  networking in all WKWebViews that use this WKWebsiteDataStore", `ios(17.0)` at 130 and 132: quoted verbatim. The short
  answer, the §2 cell, §4's last row, §6 item 4, the plain words and the README line each say it, labelled *theory: not
  built*, the WebSocket only, each with its *Corrected 2026-12-26* clause (claim, refutation, corrected claim).
* **B2 closed.** The agreement's text, fetched: "Interpreted code may be downloaded to an Application but only so long as
  such code: (a) … (c) for Applications distributed on the App Store, does not create a store or storefront for other
  Applications." It sits under "3.3.1 … B. Executable Code"; the page's quote matches it word for word; ST names the
  agreement; the conclusion stands.
* **B3 closed.** `scripts/check_links.py` on `claude/app-docs-gather` (`863b412e6`): 4 unresolved. Merged with
  `d714f8838` (before the fix): 10, the five paths B3 named and one link. Merged with `4882f9218`: 5, the base's 4 and
  that link (below, m2); the five resolve. `956fa267d` holds `Relay.kt`, `ios/run.sh`, `ios/relay.h` and `ios/App.swift`
  at the named paths (`App.swift` has `NWPathMonitor` and `relay_network_changed`), on `claude/page-whole-iphone`.
* **m1–m6 closed.** Each term B's m1 lists is said in plain words at or before its first use (scheme and scheme handler 33,
  proxy 31, loopback 59, bytecode 67, subclassing 126, the door's key 180, cold start 183, Metro 212, cookie 226 as the
  door's key). m2: the WebRTC data channel row added, *theory*. m3: the method swap clause; 415–491 (`setUpWkWebViewConfig`
  at 415, `return` at 490). m4: Codegen's quote is `docs/the-new-architecture/what-is-codegen.mdx` 11, Metro's "similar to
  bundlers such as Vite and webpack" `get-started-without-a-framework.md` 74, both verbatim. m5: `React’s`
  (`website/architecture/threading-model.md` 19) and `we’re` (`website/releases/overview.md` 18) as the source writes
  them; RW's code and `docs/` placed. m6: the iOS halves cite `956fa267d` and `page-whole-iphone.md`.
* **Nothing else changed.** The word diff of `5663dfefc` holds only the edits above. `4882f9218` trims two line-doc
  entries' wording for size; every line doc on the merged tree is within 12 288 bytes (`docs/lines/app.md` 12 287).

## Minors (none blocks)

* m1. The plain words say the community web view "already sends the page's WebSocket through our connection with no
  change to its code": it can, once the app sets the proxy (*theory*, not built); "can send" says it.
* m2. The one new unresolved link, `shell-react-native.md` 266 → `shell-react-native/`, is from the trial's protocol
  (`3ef0df47c`), its raw rows' folder not yet pushed: REACT-NATIVE-SHELL-TRIAL's to close, not this fix's.
* m3. `docs/lines/app.md` still says "its fix's review owed"; "its fix reviewed" is shorter and true now. Not pushed here:
  the branch is the trial's, in flight.

## Verdict

ready to merge: claude/shell-react-native, 4882f9218, for the page's fix. The same branch carries the trial's work in
flight (`3ef0df47c`, `646328f10`, `d714f8838`), which REACT-NATIVE-SHELL-TRIAL-REVIEW reviews; PR 1006 merges after it.
