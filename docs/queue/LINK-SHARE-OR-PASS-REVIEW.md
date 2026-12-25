state: done
started: 2026-12-25 17:37 UTC
heartbeat: 2026-12-25 17:44 UTC
by: 4cYEvzc2
outputs: docs/queue/LINK-SHARE-OR-PASS-REVIEW/findings.md, ledger 19487ef2e, PR 899 not merged

## Plan

Decided: whether `docs/app/evidence/link-share-or-pass.md` (PR 899, `claude/link-share-or-pass` db6d70d5b) stands, blind.
1. Count first, before reading the page's counts: the copies and process hops of the page's own WebTransport, socket
   to `ArrayBuffer`, from Chromium 162.0.8239.0 (Android WebView) and WebKit-7626.1.17.10.8 (WKWebView) source,
   fetched by file at those tags; kept in `docs/queue/LINK-SHARE-OR-PASS-REVIEW/count.md` and pushed before reading.
2. Then read the page: each count against mine, each quote checked verbatim at its tag, each claim labelled
   (theory, derived, measured), scope and fixtures named, the brief's five parts all answered.
3. Look for one way to share or pass that the page does not name (candidates: `postMessage` transfer of
   `ArrayBuffer`/`ImageBitmap`/`VideoFrame` across, WebGPU external texture, `ReadableStream` transfer, file
   descriptors via `MessagePort`, `blob:` or `Response` bodies); say if it beats the page's best.
4. Findings in `docs/queue/LINK-SHARE-OR-PASS-REVIEW/findings.md`: blockers append a fix row and its review; else
   minors only; ends with whether the page stands (not merged, per the row).

## Resume

2026-12-25 17:40 UTC: Blind count pushed (docs/queue/LINK-SHARE-OR-PASS-REVIEW/count.md): Android 3+D, iOS 3+D document / 4+D worker. Next: read PR 899's page against it and the brief; one unnamed way; findings.md.
2026-12-25 17:37 UTC: claimed. Next: the brief.

## Result

Done, blind, read only: PR 899 (`claude/link-share-or-pass` db6d70d5b) reviewed; one blocker, not merged. Findings: `docs/queue/LINK-SHARE-OR-PASS-REVIEW/findings.md`; the reviewer's own count, pushed before the page was read: `count.md` (ledger 0de6a1b25).
Count from source (Chromium 162.0.8239.0, quiche 625458a8, WebKit-7626.1.17.10.8), derived: Android's own WebTransport 3 + D; WKWebView's 3 + D from the document, 4 + D from a worker, its main thread always in the path. This agrees with the page. About 25 quoted lines checked at their tags, all as given.
B1: the port carrying `byte[]` is 3 + D only above 64 KiB. At or below 64 KiB the BigBuffer is inline and mojo copies it into the message (`array_serialization.h:144`), so it is 4 + D, a floor. The "tie by the port" in the answer, §5 and the owner's paragraph depends on size. The decision does not move: shared memory, at 1 + D, still beats the browser's own.
m1: WebView's network service in the app's process is derived (`aw_main_delegate.cc:255-257`), not theory. m2: iOS BYOB reads cost one copy more (`ReadableByteStreamController.cpp:324`), and the client's `readMin` mode uses them. m3: a way not named: files under `loadFileURL` (WA a15). It is out because of the origin, and theory says it is no cheaper than the scheme.
Appended: LINK-SHARE-OR-PASS-FIX (it takes B1 and m1 to m3, one commit on PR 899) and its review.
Scope: one tag of each engine; closed iOS libraries and ipcz's carriage are not read; nothing was run or timed.
Owner, in plain words: the earlier page's conclusion holds. On Android, an app's shared memory can hand each picture to our page with fewer copies than the browser's own connection makes. The app's message channel only ties with the browser for pieces over 64 KiB; smaller pieces cost one copy more. No new decision.
