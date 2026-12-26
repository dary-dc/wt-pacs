state: done
started: 2026-12-26 18:29 UTC
heartbeat: 2026-12-26 18:32 UTC
by: RN7Miwf3
outputs: docs/queue/REACT-NATIVE-AROUND-THE-PAGE-FIX-REVIEW/findings.md on claude/work-ledger; ready to merge: claude/shell-react-native, 4882f9218 (PR 1006, not merged)

## Plan

Blind review of the fix on `claude/shell-react-native`: `5663dfefc` (page, README line) and `4882f9218` (line doc), against `d714f8838`.
1. Each of B1–B3, m1–m6 opened at its source: `react-native-webview` `d6af9c17273d`, RN website `ae08c875ac4b`, WebKit `WKWebsiteDataStore.h`, Apple's DPLA §3.3.1 B, `956fa267d` in this repository.
2. Word diff of the page: nothing changed beyond the findings.
3. `scripts/check_links.py` on the fix merged onto `claude/app-docs-gather` in a scratch tree, against the base's count; line doc size there.
Ends "ready to merge: branch, commit" or fix rows; not merged.

## Resume

2026-12-26 18:29 UTC: claimed. Next: the brief.

## Result

Blind review of the fix (5663dfefc, 4882f9218 on claude/shell-react-native, PR 1006): no blocker; nothing run, sources read.
B1 closed: react-native-webview d6af9c17273d puts its web views on the default data store (RNCWebViewImpl.m 450-453, cacheEnabled YES at 171), and WebKit's header gives that store's proxy to all its web views, iOS 17 on; theory, not built.
B2 closed: the Developer Program License Agreement 3.3.1 B quoted verbatim, fetched 12-26.
B3 closed: check_links on claude/app-docs-gather 4, merged before the fix 10, after it 5; the one left is the trial's link to its raw rows' folder (3ef0df47c), not the fix's.
m1-m6 closed at their sources; nothing else of the page changed; line docs within 12 288 bytes on the merged tree (app.md 12 287).
Minors: m1 "already sends" should read "can send" (theory); m2 the trial's link; m3 the line doc's "review owed" now stale. Findings: docs/queue/REACT-NATIVE-AROUND-THE-PAGE-FIX-REVIEW/findings.md.
ready to merge: claude/shell-react-native, 4882f9218, for the page's fix; PR 1006 also carries the trial in flight and waits on REACT-NATIVE-SHELL-TRIAL-REVIEW.
In plain words for the owner: the corrections are right. With the ready-made React Native web view, an iPhone app can still route the page's WebSocket through our connection without changing the library; serving our page from inside the app still needs our own web view component; Apple allows downloaded script within limits. Nothing was built.
