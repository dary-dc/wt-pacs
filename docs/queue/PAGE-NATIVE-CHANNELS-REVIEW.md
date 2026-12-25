state: done
started: 2026-12-25 02:43 UTC
heartbeat: 2026-12-25 02:47 UTC
by: 1h9Luqxs
outputs: claude/work-ledger, b1cd627c0, findings on PR 853; fix rows appended

## Plan

Decided: a blind review of PR 853 (`claude/page-native-channels` at b982449c5), read and theory only; not merged.
1. Before reading §7's conclusion, list every channel I can find myself (Android WebView/AndroidX webkit, WKWebView, HTML), then compare with §7's table: a channel it lacks is a finding.
2. Refetch every quoted source line; a quote that does not match verbatim, or a "does not exist" with no vendor or engine line, is a finding.
3. Check theory/read/measured labels, fixtures named, the order's "provisional" mark, words per glossary, nothing outside the brief, the line-doc size step on the merge into `claude/app-routes-without-link`.
4. Blockers append their fix row and its review; minors in findings.md. Ends "ready to merge: branch, commit" or the fix rows.

## Resume

2026-12-25 02:45 UTC: 02:58 all Android A1-A8 quotes and iOS O21/O103/O130/O133/WA a1 refetched: verbatim; next: channels the table lacks, then findings.md and the result
2026-12-25 02:43 UTC: claimed. Next: the brief.

## Result

done. Blind review of PR 853 (`claude/page-native-channels` at b982449c5): **not ready to merge**; fix rows PAGE-NATIVE-CHANNELS-FIX and its review appended. Findings: `docs/queue/PAGE-NATIVE-CHANNELS-REVIEW/findings.md`. Read only; nothing run.
Quotes: every Android line (A1–A8) and the iOS lines the page leaned on (O21, O130, WebKit `d34fe31ff`) refetched 2026-12-25: all verbatim. Every "does not exist" reads "not found" with a vendor's or engine's line. K-h's counts match `paint-under-page.md`.
B1: the target moved after the PR (`721af2dd9`, 02:27) and now orders iOS "the page kept first"; PR 853 conflicts in two places and §7.5 still reasons from "no web view first", so merged it would state two iOS orders.
B2: §7.2 claims every channel but lacks some the project's own `ways-into-an-app.md` §9 lists: a watched navigation, `prompt()`, `WKJSHandle`, a packet tunnel (and Android's `VpnService`), WebTransport on loopback from a worker, iOS's reply-less handler, Android's worker and service-worker requests. By theory none changes §7's conclusion.
Minors: m1 a release named stable where it came in alpha (harmless); m2 the line-doc size not checkable until the merge resolves.
Gate not run (docs only, the merge conflicts); CI did not run. The app line doc is left to the fix row, which owns the branch.
For the owner, in plain words: the answer the page gives you holds up. Every quote says what it claims, and yes, Android's recommended channel carries raw bytes both ways at a copy per crossing. Two things need fixing before it joins its page. While it was being written, the page it belongs to changed its iPhone plan to "try our page in the app first". This section still argues from the old plan, so the two would contradict each other. And its list of every way to talk misses a few, mostly text-only ones our earlier study already had. They don't change the conclusion, but the list says it is complete. A short fix row does both.
Owner: none new; the PR's own decision (whether messages only becomes the form for page-kept routes) waits for the fix.
