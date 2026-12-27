state: done
started: 2026-12-27 02:01 UTC
heartbeat: 2026-12-27 02:07 UTC
by: rSUuEca4
outputs: docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS-FIX-REVIEW/findings.md at b26069699; PR 1023 not merged; FIX-2 appended

## Resume

2026-12-27 02:05 UTC: B1 and B2 corrections verified at source; found: §3 C's cost 'no copy' contradicted by transferToImageBuffer and the clone (d953bbedb). Next: findings.md on the ledger, fix row + review appended, ledger done
2026-12-27 02:04 UTC: re-read: 3c5ef8070 message verbatim; StreamClientConnection.h at d953bbedb/2c302603f/617681eab (no member tryAcquire) and f86dfb23a (present); PlaceholderRenderingContext.cpp:63-66, ImageBuffer clone, RemoteImageBufferProxy.cpp:431-438/495-499 hold; bug quotes checked. Next: 7626 branch context, STP 27.0 claim, rest of page for stale claims, findings
2026-12-27 02:02 UTC: claimed; brief read, diff 709ab7bff..c1dc5f7c1 read. Next: re-read 3c5ef8070 and the branches (d953bbedb, 2c302603f, 617681eab, f86dfb23a), PlaceholderRenderingContext/RemoteImageBufferProxy lines, the new quotes
2026-12-27 02:01 UTC: claimed. Next: the brief.

## Result

done, not ready to merge: one blocker, fix rows appended. Reviewed `claude/safari-paint-documented-ways` `709ab7bff..c1dc5f7c1` (PR 1023, draft into `claude/safari-bitmap-handoff`), not merged. A reading only: nothing run on a browser. Findings: `docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS-FIX-REVIEW/findings.md`.
Holds: `3c5ef8070` (324364@main, bug 328269) re-read, and every quote of it is verbatim. Its absence was re-read in `StreamClientConnection.h`: not at `d953bbedb`, `2c302603f` or `617681eab`, which `ls-remote` gives as the three Safari branches; present at `f86dfb23a`. No 7627 branch or 21627 tag is published, so "Technology Preview 27.0 … not shown" stands. The clone's flush was re-read at `d953bbedb`: `PlaceholderRenderingContext.cpp:63–66`, `ImageBuffer.cpp:245–265, 283–286` (the clone always copies), `RemoteImageBufferProxy.cpp:431–438, 495–499`. Every changed claim is corrected in place, and nothing outside B1, B2 and m1–m7 changed. The new quotes were opened and are verbatim (#187660 only against its ledger raw row: github.com refused this session). The line doc is at 12 288 bytes on a scratch merge, which passes.
B1 (new): §3 row C's cost says "no copy". By the source C copies twice each frame (`transferToImageBuffer` at `WebGLRenderingContextBase.cpp:868–891`, then the placeholder clone) and makes a synchronous flush. §4 and §5 weigh C against D without this. Theory; not timed.
Minors: m1, the 332832 quote is put on 332839 too. m2, row names in two ledger paths. m3, a fair quote fragment, noted only.
Appended: SAFARI-PAINT-DOCUMENTED-WAYS-FIX-2 and its review (not before 12-27 02:05).
Line doc: not updated. This review pushes no output branch, and FIX-2 will update `docs/lines/client.md`.
Plain words: the fix is right on both counts it was asked to fix. The October WebKit change is real and missing from the Safari our test machines run. PR 796's way does make one waiting call per frame. But the page still calls PR 796's way copy-free. WebKit's code copies the whole picture twice a frame on that way and once on the documented way. So the cost comparison you will choose on is one-sided. One more small correction is queued before the page can merge.
