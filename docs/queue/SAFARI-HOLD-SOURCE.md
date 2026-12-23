state: done
started: 2026-12-23 12:58 UTC
heartbeat: 2026-12-23 13:30 UTC
by: HNZNEYdc
outputs: claude/safari-hold-source, bdb6858bb, PR 742

## Resume

2026-12-23 13:29 UTC: §14–§16 and rows pushed, draft PR 742 into claude/safari-paint-hold at bdb6858bb, line doc 12283 bytes. Next: gate --quick --no-browser log to ledger, then ledger.py done
2026-12-23 13:27 UTC: rows pushed b9d382d5c (run 51339378722: 8/8 held rounds FlushContextSync unanswered 15 s, GPU terminated as unresponsive; worker in surfaceBufferToImageBuffer->flushDrawingContext; GPU queues idle; copied holds too; runner Safari = WebKit 7625.2.8.18). Next: rewrite §14 at safari-7625.2.8.18-branch d953bbedb, §15 result, §16 owner, line doc, PR
2026-12-23 13:16 UTC: run 51339378722 in its rounds on both images; §14 at 26c542901. Next: artifacts -> lab/redial-after-drop/rows/stacks-1/, §15 result
2026-12-23 13:09 UTC: §14 pushed 26c542901; run 51339378722 (§15) in progress. Next: download artifacts safari-hold-source-macos-{26,15}, commit to lab/redial-after-drop/rows/stacks-1/<image>/, read stacks (worker thread in commitToPlaceholderCanvas? GPU work queues) and log, write §15 result, §16 for the owner, line doc, PR into claude/safari-paint-hold
2026-12-23 13:06 UTC: pushed 54f0ec093 (§15 pre-registered, copied arm, held_stacks.sh, safari-hold-source.yml); run 51339378722 in progress. Next: write §14 (source reading, WebKit safari-7626-branch 2c302603f, sparse clone /tmp/claude-0/wk/src), then read the run's artifacts (gh api artifacts), commit rows to lab/redial-after-drop/rows/stacks-1/
2026-12-23 12:58 UTC: branch claude/safari-hold-source made from claude/safari-paint-hold 33a0ae081; next: read WebKit source (OffscreenCanvas placeholder path, GPU process timeouts), write §14 of where-safari-holds-the-asks.md
2026-12-23 12:58 UTC: claimed. Next: the brief.

## Result

Done: `where-safari-holds-the-asks.md` §14–§16 on `claude/safari-hold-source` `bdb6858bb`, draft PR 742 into `claude/safari-paint-hold`.
Source: WebKit `safari-7625.2.8.18-branch` `d953bbedb`, the runners' own Safari 27.2 (WebKit 7625.2.8.18, measured from its GPU process); GPU-side and ANGLE files at `safari-7626-branch` `2c302603f`, marked.
Measured (§15, pre-registered at `54f0ec093`, run 51339378722, both macOS images, 12 rounds each): in 8 of 8 held rounds the worker waits in WebKit's read of the WebGL canvas (`surfaceBufferToImageBuffer` -> `RemoteImageBufferProxy::flushDrawingContext`, a synchronous `FlushContextSync`), the GPU process's WebGL and rendering queues sit idle, and at 15.01–15.03 s the send fails, WebKit's 15 s timeout (`WebProcess.cpp:1565`) makes the UI process terminate the GPU process "as unresponsive": hence the lost and restored context.
`transferToImageBitmap` never flushes (source), so the bitmap hand-off is never held (4 of 4); a `drawImage` copy onto a transferred 2D canvas holds as the transferred canvas does (4 of 4): refuted as a fix.
Rule across §8–§15: a context's first read passes, its second holds. Not decided: why the GPU process leaves the request unanswered; whether a real Apple device does too. No WebKit bug or layout test covers it; other viewers' approach not surveyed.
Fixtures and limits: the hand-off stand-in (no controller, store, downloader, session); GitHub's macOS runners, virtual machines with no Apple GPU; Safari 27.2, Chrome 159; behaviour only. Gate: stops at its prerequisites in the container (WASM client not built); comment budget ok; line doc 12 283 bytes; no CI check runs on this branch.
For the owner: the GPU process is idle, not slow, during the hold, so a real Mac or iPhone being hit is more plausible, not shown. Recommended: un-hold SAFARI-BITMAP-HANDOFF and build the bitmap hand-off now, measured on the product with Chrome's step-to-screen interleaved; whether to report the hang to WebKit with the stand-in page is yours.
