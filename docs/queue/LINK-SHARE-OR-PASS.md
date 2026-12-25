state: done
started: 2026-12-25 16:43 UTC
heartbeat: 2026-12-25 16:59 UTC
by: T24Vyho9
outputs: claude/link-share-or-pass, db6d70d5b, PR 899

## Resume

2026-12-25 16:58 UTC: Page pushed: claude/link-share-or-pass db6d70d5b (docs/app/evidence/link-share-or-pass.md, line doc, README line). Next: scripts/gate.sh --brief (log to ledger), line-doc size check merged onto claude/app-docs-gather, draft PR into claude/app-docs-gather, ledger.py done.
2026-12-25 16:54 UTC: Engine source read (Chromium 162.0.8239.0, WebKit-7626.1.17.10.8, quiche 625458a8, quinn-proto 0.11.19) into ~/src; notes not yet pushed. Next: write docs/app/evidence/link-share-or-pass.md on claude/link-share-or-pass, push, draft PR into claude/app-docs-gather.
2026-12-25 16:44 UTC: Claimed 16:44; branch claude/link-share-or-pass from origin/claude/app-docs-gather (aa62b4f8d), not yet pushed. Next: read engine source (Chromium, WebKit tags), write docs/app/evidence/link-share-or-pass.md, draft PR into claude/app-docs-gather.
2026-12-25 16:43 UTC: claimed. Next: the brief.

## Result

Done, read only: `docs/app/evidence/link-share-or-pass.md` on `claude/link-share-or-pass` db6d70d5b, draft PR 899 into `claude/app-docs-gather`. Source read at Chromium 162.0.8239.0 (quiche 625458a8), WebKit-7626.1.17.10.8, quinn-proto 0.11.19 and quinn 0.11.11; nothing was run or timed.
Android (derived): the page's own WebTransport makes 3 + D copies past decryption, and its network service runs in the app's own process. The port carrying `byte[]` also makes 3 + D, a tie. Shared memory makes 1 + D: the native transport can cost less than the browser's own.
A large port `ArrayBuffer` travels in shared memory above 64 KiB, but it is copied in and copied out. Shared memory sits in androidx 1.19.0-alpha (notes: alpha03; reference: alpha04), needs isolation, and gives no notification. What keeps it alpha: not found.
iOS (derived): the page's own WebTransport makes 4 + D from a worker, and every byte passes the web process's main thread. The scheme makes 3–5 + D on the same thread, and adds the app's main thread with the caller waiting: that is the least extra. Named buffers (iOS 27) make 0–1 copies, then one script pass on the main thread. WebKit copies a `SharedBuffer` into shared memory, then again on the receiving side.
Nothing new to fix: the waste found is covered by LINK-RING-LEAN (`ring.slice`) and LINK-IPHONE-LEAN, and WebKit's own extra copy in WebTransport is upstream's.
Gate: `scripts/gate.sh` stopped at its prerequisites. The WASM client is not built in this container, and building it would need a wasm toolchain installed. Its docs steps ran by hand: line docs within size, links unchanged from base (3 unresolved there already), no personal path. CI did not run.
Scope: one tag of each engine. Closed iOS libraries are not read, so iOS's page-side counts are a floor.
Owner: no new decision.
