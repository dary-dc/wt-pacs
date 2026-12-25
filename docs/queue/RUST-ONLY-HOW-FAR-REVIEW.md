state: done
started: 2026-12-25 17:43 UTC
heartbeat: 2026-12-25 17:48 UTC
by: V2QjWnUu
outputs: docs/queue/RUST-ONLY-HOW-FAR-REVIEW/findings.md on claude/work-ledger 69a2f9de1; PR 889 not merged

## Plan

Blind review of PR 889 (`claude/rust-only-how-far` cb3ade4a2 into `claude/channels-joined`); reading only, not merged.
1. Read the page and its diff; check every quoted source against the source itself (docs pages, crate source at the version named).
2. Open the source of every "must be Kotlin/Java" and "must be Swift/ObjC"; look for a binding or crate that already covers it
   (jni-min-helper, android-activity, ndk, objc2-*, block2, Slint/winit's own Java, wry). A covered one is a finding.
3. Recount the line numbers (wc) on the branch: client/native Rust, the trial apps' Kotlin/Swift; toolkit/wry counts at their tags.
4. The claim stays inside its scope (read, not run; estimates labelled); nothing outside the brief changed; README and line doc.
5. Findings in `docs/queue/RUST-ONLY-HOW-FAR-REVIEW/findings.md`; blockers append a fix row and its review; else "ready to merge".

## Resume

2026-12-25 17:47 UTC: 18:25 checks done (wry, objc2-web-kit, objc2-ui-kit, netwatcher, jni-min-helper, tauri 3.0.0-alpha.7 crates read; Android docs fetched). One blocker (web view client not a must), M1 netwatcher. Next: findings.md, fix rows appended, done
2026-12-25 17:44 UTC: 17:50 plan pushed; reading PR 889 page (cb3ade4a2). Next: recount local lines, open each 'must' source, look for covering bindings; findings in docs/queue/RUST-ONLY-HOW-FAR-REVIEW/findings.md
2026-12-25 17:43 UTC: claimed. Next: the brief.

## Result

Done 12-25: blind review of PR 889 (`claude/rust-only-how-far` cb3ade4a2 into `claude/channels-joined`); one blocker, not merged.
Findings: `docs/queue/RUST-ONLY-HOW-FAR-REVIEW/findings.md`. Fix row RUST-ONLY-HOW-FAR-FIX and its review appended.
Confirmed at the source: NetworkCallback is a class to extend; no Activity subclass from JNI alone; objc2-web-kit binds WKWebView
for macOS only and wry carries its own iOS binding (625 lines); every iPhone need is bound in objc2-ui-kit 0.3.2, so no Swift.
B1: "a web view needs its client classes" is not a must. Android's own page: shouldOverrideUrlLoading "is not called for
navigations which the app initiated with loadUrl()"; a bare WebView made by JNI calls can show our page served on loopback by
our Rust (theory). The headline "two languages is a cost of routes A and B on Android" rests on it, and the page's own route-B
row already says 0 lines are possible.
M1: netwatcher 0.8.0 (MIT) already watches network changes on Android with its own NetworkCallback compiled to dex by build.rs:
a crate covers the one need the page calls without a C route (scope: interfaces over all networks, not the default network).
m1: Tauri's counts are of 3.0 alpha (`dev`), two not reproduced as stated; m2: iOS safe areas and rotation are bound (read).
Link check unchanged (3 unresolved, as on the base); line docs in size; CI did not run (reading only). Line doc left to the fix row.
For the owner: the page's answer stands in spirit and gets smaller: on the iPhone no Swift; on Android likely no Kotlin of ours
on any route, the Java there being libraries' (theory until the trial runs).
