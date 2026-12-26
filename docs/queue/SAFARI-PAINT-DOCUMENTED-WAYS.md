state: done
started: 2026-12-26 18:29 UTC
heartbeat: 2026-12-26 18:54 UTC
by: p2uvDaqU
outputs: claude/safari-paint-documented-ways, 709ab7bff, PR 1023

## Resume

2026-12-26 18:54 UTC: Page done at 709ab7bff on claude/safari-paint-documented-ways; next: gate (--quick --no-browser), draft PR into claude/safari-bitmap-handoff, ledger.py done.
2026-12-26 18:41 UTC: §1.1–1.3 and §2, §3 drafted on claude/safari-paint-documented-ways; waiting on the libraries' survey for §1.4 and §3's 'who ships it'; then §4, line doc, draft PR into claude/safari-bitmap-handoff.
2026-12-26 18:39 UTC: Raw rows on the ledger 288071f17 (docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS/); bugs searched and triaged (270955, 286707, 303827, 331017 key), WebKit main read at f86dfb23a: flush still in surfaceBufferToImageBuffer, no Cocoa fix; spec quoted; next: write docs/client/evidence/safari-paint-documented-ways.md on claude/safari-paint-documented-ways, merge the two subagents' surveys (scratchpad libs/ notes/).
2026-12-26 18:30 UTC: Claimed 18:30; branch claude/safari-paint-documented-ways from claude/safari-bitmap-handoff (local, not pushed); two subagents surveying libraries and release notes/MDN into scratchpad; next: bugs.webkit.org REST searches, WebKit commits after d953bbedb, spec text, page.
2026-12-26 18:29 UTC: claimed. Next: the brief.

## Result

`docs/client/evidence/safari-paint-documented-ways.md` on `claude/safari-paint-documented-ways` 709ab7bff, draft PR 1023 into `claude/safari-bitmap-handoff`; a reading, nothing run; search rows in `docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS/`.
Record: 1170 WebKit bugs since 2022 found, 306 titles read, 39 opened; no report of this hold. The nearest is 270955 (open since 2024: a worker's WebGL drawn on demand is not shown, "known issue"), and 303827 (iOS 26.1: a 15 s hang, then context lost, on the page's thread).
Fix: 200 WebKit commits on main after 27.2's branch point, up to f86dfb23a; the flush in `surfaceBufferToImageBuffer` and `FlushContextSync` are still there; the only zero-copy commit path is GTK/WPE. No fix on Apple's platforms.
Notes: Safari 16.4 to 27.4 beta (30 versions), WebKit's blog, Apple's forums and MDN have no record. MDN names two display ways.
Standard vs ours: one departure (we paint outside a worker's animation frame). The standard permits it, and in WebKit's source the held commit is the same either way.
Ways: the source refutes the transferred canvas (with or without an animation frame) and WebGPU in a worker. It does not refute the bitmap hand-offs.
Recommendation: the most documented of those is MDN's "synchronous display" (bitmap posted to the page, `bitmaprenderer` there), which Flutter's Skwasm ships on Safari. PR 796's (the bitmap on the transferred canvas, in the worker) is not that way: as safe by the source, but documented and shipped by no one found.
No fix row: the choice waits on SAFARI-HOLD-WITHOUT-OUR-CODE (if the fault is ours, neither hand-off is needed) and on the owner.
Gate: stops at prerequisites in this container (no built WASM client). Docs only: line-doc size and comment budget checked by hand. CI did not run.
Owner: choose MDN's documented way (one post to the page per frame) or PR 796's measured but undocumented way, after SAFARI-HOLD-WITHOUT-OUR-CODE.
