state: done
started: 2026-12-27 07:03 UTC
heartbeat: 2026-12-27 07:38 UTC
by: ecMWrE16
outputs: claude/viewer-page-cache-hold-fix-review 1f7e5c68bf (rows, not for merge); findings d1b1643c22..332700dec6; fix row VIEWER-PAGE-CACHE-HOLD-FIX-2 appended; PR 1065 not merged

## Resume

2026-12-27 07:30 UTC: waiting on run 52073278683 (ff6f211d9a); next: artifact page-cache-hold-fix-review-rows to lab/page-cache-hold/review-rows-52073278683.tsv and touch-52073278683.tsv, findings, fix row
2026-12-27 07:10 UTC: protocol pushed d1b1643c22 (findings.md); workflow pushed ff6f211d9a on claude/viewer-page-cache-hold-fix-review; next: wait for page-cache-hold-fix-review run, download artifact page-cache-hold-fix-review-rows, commit rows on the review branch, write findings, append fix row
2026-12-27 07:09 UTC: sources checked (quotes verbatim), artifact rows identical to the committed tsv (20/30 vs 0/30 recomputed), CI green on 82a68ffc00; found: the touch-reload cancels a slow leave (stand-in, Chromium 159, 0/30 reached vs 30/30); next: workflow on claude/viewer-page-cache-hold-fix-review, mutant 6badada991 (listener kept, close dropped) vs fix, plus the stand-in on 141
2026-12-27 07:04 UTC: claimed; reviewing claude/viewer-page-cache-hold-fix 82a68ffc00 (PR 1065): sources, artifact rows, mutant redo by a workflow on claude/viewer-page-cache-hold-fix-review
2026-12-27 07:03 UTC: claimed. Next: the brief.

## Result

Not ready to merge: one blocker, B1, with its fix row VIEWER-PAGE-CACHE-HOLD-FIX-2 and that row's review appended. Findings: docs/queue/VIEWER-PAGE-CACHE-HOLD-FIX-REVIEW/findings.md.
Design against its sources: the HTML standard (unload a document; beginning navigation; the 204/205/attachment sentence) and web.dev's bfcache are quoted verbatim and read correctly. Candidates (2) and (3) are ruled out on the costs named.
Rows: artifact 17959247841 of run 52066942528 is byte-identical to rows-52066942528.tsv. Recomputed: unchanged 20/30 refused, fix 0/30 refused and 30/30 restored. The page (e7d4ca85be) was pushed before the counted run and is unchanged after it. CI on PR 1065 at 82a68ffc00 is green.
Mutant redone, narrower (run 52073278683, Chromium 141.0.7390.37, ubuntu-24.04, seed 20261228; protocol pre-registered at d1b1643c22). The beforeunload listener is kept and only its view.close() dropped: refused 18/30. The fix: 0/30. So the close is the cause.
B1: the fix's pointerdown/keydown listeners reload the viewer if the reader taps or presses a key while the next page is loading. On a stand-in page (the fix's listener alone, a next page 1.5 s late, Chromium 141), the reader reached the next page 0/30 by tap and 0/30 by key, against 30/30 without the listener. The simplest fix is to drop the listeners: the viewer starts no navigation that does not unload.
Scope: loopback, one page at a time, --max-sessions-per-address 1, CI's Chromium 141 and this container's 159. The stand-in is not the product's viewer. Behaviour only. Gate not run here: the review branch adds only a lab script, a workflow and rows, and is not for merging. The line doc is unchanged, since release.md is at 12 283 of its 12 288 bytes.
For the owner, in plain words: the fix's main idea works. Hanging up when the reader starts to leave gives the place back every time on the older Chrome. But a safety net it added backfires. If the next page is slow and the reader touches the screen while waiting, the viewer reloads and the reader never gets where they were going. The next row removes that net.
