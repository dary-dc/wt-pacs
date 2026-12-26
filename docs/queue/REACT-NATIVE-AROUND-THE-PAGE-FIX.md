state: done
started: 2026-12-26 18:17 UTC
heartbeat: 2026-12-26 18:22 UTC
by: q9UdGD8T
outputs: claude/shell-react-native, 4882f9218, PR 1006

## Resume

2026-12-26 18:22 UTC: 18:22 page fix 5663dfefc, line doc 4882f9218 (12 287 bytes merged). Next: ledger.py done
2026-12-26 18:20 UTC: 18:20 B1-B3, m1-m6 pushed at 5663dfefc. Next: scratch merge onto claude/app-docs-gather, check_links, line doc size, line doc update
2026-12-26 18:18 UTC: 18:22 claimed; branch claude/shell-react-native at d714f8838 (the trial also pushes here). Next: B1-B3, m1-m6 in docs/app/evidence/shell-react-native.md
2026-12-26 18:17 UTC: claimed. Next: the brief.

## Result

Done 12-26: `docs/app/evidence/shell-react-native.md` corrected in place on `claude/shell-react-native` at 5663dfefc, line doc at 4882f9218 (PR 1006, draft, not merged); theory, nothing run.
B1 (read + source, each reopened at d6af9c17273d and WebKit 3bc7b87e74f9): `RNCWebViewImpl.m` 449–453 takes the default data store unless `incognito` or `cacheEnabled` false (`YES` at 171, `true` in `WebView.ios.tsx` 47); `WKWebsiteDataStore.h` 125–132 `proxyConfigurations` "override networking in all WKWebViews that use this WKWebsiteDataStore". The iOS proxy cell, the short answer, §4's last row, §6 item 4, the plain-words end and the `docs/app/README.md` line now say: the library on iOS by the proxy link, WebSocket only, no patch (*theory*, not built); each marked *Corrected 2026-12-26* with what it said.
B2: §5 quotes Apple's Developer Program License Agreement §3.3.1 B verbatim (fetched 12-26); the conclusion stands.
B3: the five outside paths named beside their commit (RN ae08c875ac4b, RW d6af9c17273d, `Relay.kt` and `App.swift` at 956fa267d). check_links on the merged tree: 5 unresolved against the base's 4; the fifth is the trial's own `shell-react-native/` raw-rows link (its protocol commit 3ef0df47c), which resolves when the trial commits its rows; none is this fix's.
m1 (scheme, scheme handler, proxy, loopback, bytecode, subclass, the door's key, cold start, Metro, cookie said in plain words at first use), m2 (WebRTC row, theory), m3 (method swap clause; 415–491), m4 (Codegen's NPM line, Metro at `get-started-without-a-framework.md` 74), m5 (curly quotes, RW paths), m6 (iOS cites `App.swift`, `run.sh`, `relay.h`, `page-whole-iphone.md`).
Checks on the merged tree (onto `claude/app-docs-gather`): line doc 12 287 bytes (limit 12 288; trimmed four clauses), comment budget ok. Documents only: the full gate and CI did not run.
REACT-NATIVE-SHELL-TRIAL pushes to this branch too: its §6 now says on iOS the library could be built by the proxy link.
In plain words: the review was right. On the iPhone the ready-made React Native web view already sends the page's WebSocket through our app's connection with no change to its code; only the app-served page needs our own component. Apple does allow downloaded script within limits. The page now says both, and its file references pass the docs check.
