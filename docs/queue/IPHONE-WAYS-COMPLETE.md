state: done
started: 2026-12-23 16:27 UTC
heartbeat: 2026-12-23 16:42 UTC
by: ib9bbq7S
outputs: claude/app-options, 8919bf6e0, PR 707

## Resume

2026-12-23 16:39 UTC: Gap reader folded into §9 (468de4174). Waiting on the advocate helper; then §9.5 advocates, PR 707 body note, ledger done.
2026-12-23 16:37 UTC: §9 + answer + line doc pushed (95dcf9183); trial rows APP-TRIAL-NAMED-BUFFER, APP-TRIAL-PAINT-UNDER-PAGE appended on work-ledger. Waiting on the advocate helper and gap reader; then §9.5, line-doc size check on scratch merge into claude/app-frameworks, PR 707 body, ledger done.
2026-12-23 16:36 UTC: §9 inventory pushed on claude/app-options (1c26aa731). Next: advocates (a1-a3, a13, c1, b1, a24) and one gap reader as subagents; fold their findings into §9.5; append T1/T2 trial rows + reviews to queue-measure; answer/owner/line doc; ledger done.
2026-12-23 16:32 UTC: Sources fetched to scratch (WebKit d34fe31ff public headers, BrowserEngineKit EU page, TN3179, guidelines 2.5.6, clipboard, app-bound domains, UniFFI, JNI tips, NativeScript, Lynx, QuickJS, wasmtime tiers, wasm3). Next: write §9 inventory in docs/app/evidence/ways-into-an-app.md on claude/app-options, push.
2026-12-23 16:27 UTC: Claimed 16:27; output claude/app-options (PR 707, base claude/app-frameworks). Next: fetch Apple's WebKit/framework index JSON and WebKit headers into scratch, write §9 'Every way, from zero' + inventory table in docs/app/evidence/ways-into-an-app.md, then Android pass, bindings, advocates, gap reader, append trial rows.
2026-12-23 16:27 UTC: claimed. Next: the brief.

## Result

Done. §9 of docs/app/evidence/ways-into-an-app.md on claude/app-options (8919bf6e0, PR 707): every way between our code and an iPhone's screen, from WebKit's 61 public headers at d34fe31ff and Apple's and the engines' pages (O103–O128). Each way is judged from its source and labelled. Read, not run.
The inventory: 34 ways between the app and a page, 14 with no page, and 5 that leave the page only the controls, each marked for socket (none, loopback, network). An Android pass (13 ways) and the Kotlin/Swift↔Rust bindings are also covered.
With no socket and exact frames, four ways remain:
- the scheme handler, iOS 11. New: its request carries the page's ask as a body, and a worker reaches the handler.
- the named buffer, iOS 27, read losslessly by asUTF16String.
- the app's Metal paint under a page made transparent by isOpaque, with touches kept native by hitTest.
- JavaScriptCore with no page.
Ruled out, each by source or labelled step: the pasteboard (needs the reader's gesture), BrowserEngineKit (EU terms, not for the app's own content), images and video (8-bit or lossy), and per-frame documents or user scripts.
One helper advocated all five finalists in turn, rather than one helper each. It corrected the c1 cell: the page goes transparent through isOpaque, not underPageBackgroundColor. A separate gap reader added 7 ways and corrected 3 cells. Every quote they gave was checked.
Two trials were appended with their reviews: APP-TRIAL-NAMED-BUFFER and APP-TRIAL-PAINT-UNDER-PAGE. Both wait on this row's review.
Gate: docs only, and the gate was not run. The line-doc size and comment budget checks passed on a scratch merge into claude/app-frameworks.
Fixtures and limits: WebKit trunk, not a shipped iOS; Japan's terms, NativeScript's and Lynx's byte types, and UniFFI's and JNA's per-call costs were not read. Nothing was timed.
For the owner: there are four ways with no connection inside the phone. Two are not yet tried, and trials for both are queued.
