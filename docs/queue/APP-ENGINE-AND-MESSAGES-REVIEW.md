state: done
started: 2026-12-23 15:34 UTC
heartbeat: 2026-12-23 15:38 UTC
by: iqbGfU2Y
outputs: claude/work-ledger docs/queue/APP-ENGINE-AND-MESSAGES-REVIEW/findings.md; reviewed claude/app-options 815164026, PR 707 not merged

## Plan
Blind review (§Reviews) of 815164026 on claude/app-options (PR 707), docs only, read and not run. Decided: whether the new §5.3 iOS column, §5.14, §5.15 and §8 hold.
1. Every quoted source re-found at its pin: WebKit c6cb3010c (WKUserContentController addBuffer, WebKitBuffer.idl, the buffer's string), Apple's and Android's pages, Chromium js_sandbox.
2. Each derived claim re-derived from the source (copies, Latin-1 round trip, Exposed=Window, removal); theory vs read labelled.
3. Brief coverage: (1)-(4) each answered; nothing outside the brief changed; front page and line doc in step; line-doc size on a scratch merge onto claude/app-frameworks.
4. End "ready to merge: claude/app-options, <commit>" or append FIX and FIX-REVIEW rows; minors in findings.md.

## Resume

2026-12-23 15:36 UTC: 15:50 UTC: WebKit c6cb3010c sources re-read (O84-O93 hold but the copy count: Swift addBuffer(RawSpan) copies twice, span->Vector->SharedMemory); next Android/Chromium/Hermes sources, then findings.md in docs/queue/APP-ENGINE-AND-MESSAGES-REVIEW/
2026-12-23 15:34 UTC: claimed. Next: the brief.

## Result

Done: blind review of `claude/app-options` `815164026` (PR 707, into `claude/app-frameworks`). The pages were read and nothing was run. One blocker, so it is not ready to merge. APP-ENGINE-AND-MESSAGES-FIX and its review are appended. Details: `docs/queue/APP-ENGINE-AND-MESSAGES-REVIEW/findings.md`.
Checked: every quote in O84–O102 was found at its pin (WebKit `c6cb3010c`, Apple's documentation JSON, Android's pages, Chromium's `js_sandbox_isolate.cc` at `HEAD`, Hermes `30a3e65a4`). The planner's 752 lines and its timer counts match the repository. The scratch merge onto `claude/app-frameworks` is clean, the line docs are within size, and the links show the same 3 unresolved as the base.
B1: Swift's `addBuffer(_: RawSpan, ...)` (O84) copies the bytes twice in the app's process, span → `Vector` → shared memory (`_addDataSpan`; `SharedBuffer(std::span)`; `SharedMemory::copyBuffer`, read at `c6cb3010c`, derived). The page says once. Only Objective-C's `NSData` form copies once. On §5.0's basis the buffer is 3–4 copies from Swift, level with the scheme handler, not 2–3.
M1: the shipped engine (Hermes) lacks the brief's items: WebAssembly, no JIT, threads, and how bytes cross.
m1 to m4: `console` exists in both engines; `requestAnimationFrame` and a channel are missing from clock.js's other sources; JSVirtualMachine's threading wording; the content world for `addBuffer`.
No defect or waste in the product was found, so no product fix. Fixtures: trunk WebKit, which is not what an iPhone ships, and pages fetched 12-23. Every count is derived, none measured.
For the owner: the extension answers both of your questions and its quotes hold. One number is wrong: Swift's way of passing an iPhone page raw bytes copies them twice, so in copies it is no cheaper than the scheme handler. A short fix row corrects it. Nothing is asked of you.
