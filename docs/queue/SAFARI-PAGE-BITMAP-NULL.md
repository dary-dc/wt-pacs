state: done
started: 2026-12-27 20:18 UTC
heartbeat: 2026-12-27 21:04 UTC
by: WXRhRmLj
outputs: claude/safari-paint-three-ways 9f8797117, draft PR 1071

## Resume

2026-12-27 20:45 UTC: 9f8797117: rows' runner home as ~ (CI gate 52167796568 failed on personal paths only). Waiting on the new gate run; then done.
2026-12-27 20:36 UTC: fed1c5f51 pushed, PR 1071 body updated, line doc 12 288 bytes on the merged tree. Waiting on CI gate run 52167796568; then ledger.py done with the result.
2026-12-27 20:35 UTC: fed1c5f51: §9 result (run 52166291258: Safari's, 2D too), docs follow. Next: gate CI on 73c3ec55b/fed1c5f51, scratch merge onto claude/release-v0 for line-doc size, PR 1071 body, done.
2026-12-27 20:23 UTC: 73c3ec55b pushed: §9 pre-registered, probe and viewer record, [diagnose] run started. Next: wait for the run, download rows into lab/safari-draws/rows/diagnose-<run>/, read, write §9's result.
2026-12-27 20:19 UTC: Claimed 20:18. Read §5–§6, the probe and the viewer's page-bitmap path on claude/safari-paint-three-ways 5d29092fb. Next: probe per-case errors and results as they land, viewer shape case, viewer width record; §9 pre-registered; [diagnose] push.
2026-12-27 20:18 UTC: claimed. Next: the brief.

## Result

Safari's, not the viewer's (safari-paint-three-ways.md §9, pre-registered and run in the same commit 73c3ec55b; result fed1c5f51).
Run 52166291258 ([diagnose], macos-15 and macos-26, Safari 27.2 and Chrome 159, two rounds each, seed 1228; the first of two allowed; measured):
a probe with none of the viewer's code posts bitmaps from a worker, each case posted as it lands. In Safari, 4 of 4 rounds on both
images, the WebGL2 and the 2D 64 x 64 bitmaps, present in the worker, arrive null; cloned, the post throws TypeError; by
createImageBitmap(canvas), InvalidStateError; the 800 x 563 and viewer's-shape cases throw UnknownError at transferToImageBitmap
(their cause not decided; the verdict does not rest on them). Chrome: every case arrives, centre grey. The viewer's own record
(page-bitmap check): 800 wide sent, null arrived. So no fix to the viewer; the third way is not available in Safari 27.2 on these
runners (virtual GPUs, safaridriver; behaviour only; a real Mac and iPhone not run). §7, §8, design.md's line and
where-safari-holds-the-asks.md §10 corrected in place. Kept: the view worker's bitmap message carries its width, recorded by the
check's page (lab/viewer/hooks.js). Local gate stops at its prerequisites (no WASM build tool here); CI gate green at 9f8797117 (run 52169011070).
For the owner: the empty picture in the third way is Safari's fault on these machines, not our code: in Safari no picture a worker
sends reaches the page, plain or WebGL, so the third way cannot work there and PR 796's way stays the only one that does in Safari.
