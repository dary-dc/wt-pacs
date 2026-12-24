state: done
started: 2026-12-24 22:56 UTC
heartbeat: 2026-12-24 23:01 UTC
by: 8DysyREx
outputs: docs/queue/APP-FEATURES-BY-ROUTE-REVIEW/findings.md on claude/work-ledger; claude/app-features-by-route ff57a2847 (line doc); PR 838 not merged

## Plan

Decided: whether PR 838 (`docs/app/evidence/features-by-route.md` at 288fccd5d) is ready to merge into `claude/app-options`, or which fix rows it needs.
(1) Needs missing from the list: grep `client/` at 2b7610d05 for browser APIs (navigator.*, window/self globals, Worker, caches, indexedDB, storage, crypto, Intl, media queries, events) and diff against the page's 33 needs.
(2) Each cell that rules out a route, and each "no": its source opened (MDN BCD 8.1.14 row recomputed from the committed rows/script, the platform page quote checked verbatim, the named run found).
(3) The top half page: does it follow from the cells; are the pairs and not-knowns right; anything outside the brief changed on the branch.
Checked by: each finding with its file:line or source; blockers append a fix row and its review; else "ready to merge: branch, commit". Reading only; no merge (row says not merged).

## Resume

2026-12-24 22:58 UTC: 23:10 UTC: plan pushed; bcd.txt recomputed identical from 8.1.14; code grep at 2b7610d05 found missing needs (Promise.withResolvers 119 -> oldest WebView wrong; webglcontextlost on OffscreenCanvas; prefer-software). Next: check measured cells (IS i1/i1b/i3/i4, VS 133/162), P quotes, write findings
2026-12-24 22:56 UTC: claimed. Next: the brief.

## Result

Done, reading only: PR 838 (`claude/app-features-by-route` 288fccd5d) not ready to merge: two blockers; findings in `docs/queue/APP-FEATURES-BY-ROUTE-REVIEW/findings.md`.
Recomputed: `bcd.txt` byte for byte from MDN 8.1.14; the iOS-shell and in-app-shell runs cited as they read; P4 verbatim.
B1: `Promise.withResolvers` at the viewer's start (`client/view/view.js:67`, three workers) needs WebView 119 (MDN), so the page's floor "back to 109" is wrong; five more built-ins absent from its list.
B2: n2 (WebGL2 in a worker) reads "yes" on iOS, but the release's own evidence has Safari losing that context on every macOS-runner round, the hand-off fix proposed and not built, a device's answer not known; the context-loss need is missing from the list.
M1: the AV1 decoder is configured `prefer-software`, left out of n6/n7. m1 to m4: a paraphrase quoted as P2, needs that move no cell, the README line, Lockdown Mode (theory).
Fix rows appended: APP-FEATURES-BY-ROUTE-FIX and its review. Line doc updated on the branch (ff57a2847).
For the owner: the list is mostly right and no route is ruled out, but two things are wrong. Older Android phones (WebView 109–118) would not open the viewer at all, so the oldest it can take is 119. And on iPhones the way the viewer draws is known to freeze and lose its picture on Apple's test machines, which the page should have counted as a question still open. Whether a real iPhone does the same could change the choice.
