state: started
started: 2026-12-21 14:43 UTC
heartbeat: 2026-12-21 14:48 UTC
by: hkyxuNJF
outputs: (none yet)

## Plan

Decided by the brief: a blind review of §9 of `docs/native/evidence/app-shell-options.md` on PR 581 (`claude/app-shell-probe-theory`);
findings here, nothing merged, no fix branch unless a blocker needs one (the review fix loop appends FIX rows).
1. Re-fetch every quoted page (Android developers, androidx release notes, Apple docs, specs); mark each quote verbatim / differs / unreachable.
2. Re-read every source claim at its tag: Chromium `153.0.8010.0` (DIP, allowlist, mixed content, LNA in WebView, interceptor chunking),
   androidx.webkit at its tag, WebKit `WebKit-7625.2.8.18.3` (COOP on app scheme, SAB, mixed content ws, script messages); and the client
   claims (`view.js:162`, `configOf`, `consumer.js`) on the branch.
3. Match the checks I0-I4, W1-W3, S1, M1-M2, i1-i5 against (1)-(3): each expected result follows from a cited claim, each refutation is observable.
Simplest first: pages, then raw source via gitiles/GitHub. Blocker: a claim the source contradicts that moves a check or a design option.
Checked by: every finding names the file, tag and line, or the URL and fetch date.

## Resume

2026-12-21 14:48 UTC: 15:35 UTC: quotes re-fetched (all verbatim), Chromium and WebKit source re-read at the tags; B1 found (WKWebView SAB on an app-scheme page: the isolated-process swap is only triggered from the network process). Next: findings in the status file, FIX rows appended, done.
2026-12-21 14:43 UTC: claimed. Next: the brief.

## Result
