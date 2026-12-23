state: done
started: 2026-12-23 13:46 UTC
heartbeat: 2026-12-23 14:04 UTC
by: kcTLVeAb
outputs: claude/safari-hold-source, d81d4be82, PR 742

## Resume

2026-12-23 14:03 UTC: All findings closed on claude/safari-hold-source; §17 result pushed. Next: gate --quick --no-browser log to ledger, PR 742 comment, ledger done.
2026-12-23 14:02 UTC: Run 51347854385 rows pushed (worker-bitmap 4 of 4 not held). Next: §17 result, §16, §11, design line, line doc trim, PR 742 body note.
2026-12-23 13:51 UTC: M1 (§14 (5)) and m1–m9 pushed at e785b3a67; run 51347854385 in its rounds. Next: artifacts → lab/redial-after-drop/rows/worker-bitmap-1/<image>/, §17 result, §16, design line, line doc, PR into claude/safari-paint-hold? (check PR 742's base).
2026-12-23 13:48 UTC: §17 pre-registered and arm pushed at 4ec1cf074 (wording 1 commit after); run 51347854385 on it. Next: M1 survey, m1–m9 in the page; then commit the run's rows to lab/redial-after-drop/rows/worker-bitmap-1/ (gh api .../actions/runs/51347854385/artifacts), §17 result, §16.
2026-12-23 13:47 UTC: Claimed; on claude/safari-hold-source bdb6858bb. Next: §17 pre-registration + worker-bitmap arm + workflow arms in one push (fires safari-hold-source.yml), then M1 survey and m1–m9 while it runs.
2026-12-23 13:46 UTC: claimed. Next: the brief.

## Result

Done on `claude/safari-hold-source` (PR 742, draft, not merged), `4ec1cf074`..`d81d4be82`. B1: §17 pre-registered and pushed at `4ec1cf074`; run 51347854385 was created on that commit (13:48:00 UTC). *Measured*, both macOS images, 12 rounds each, no void: `worker-bitmap` (the worker's `transferToImageBitmap` onto a `bitmaprenderer` context of the transferred canvas) was never held in 4 of 4 rounds. All 8 paints finished, the longest silence was 0.12–0.13 s, the context was never lost, and no round's log had a `FlushContextSync` failure. `transferred` held as before (4 of 4, 15.40–15.71 s, failure in 4 of 4 logs), `bitmap` was not held, and Chrome held in no arm. Rows: `lab/redial-after-drop/rows/worker-bitmap-1/`.
So §16's recommendation moves to the worker's hand-off: the view worker's paint call changes, `view.js` does not. The held SAFARI-BITMAP-HANDOFF's brief is for the coordinator to restate on that basis.
M1: §14 (5) quotes three.js's example and Babylon.js's docs. Both show a worker's WebGL through a transferred canvas, as we do. Cornerstone3D draws on the page's thread and copies with `drawImage`. WebKit bug 286707 is the nearest report. No viewer was found using a `bitmaprenderer` hand-off. m1–m9 are closed as worded: lines cited at the runners' `d953bbedb`, the log now cut at each round's start, and the design's labels fixed.
Limits: this is the stand-in, not the viewer. The runners have a virtual GPU. Whether the frame reaches the screen, and what it costs per frame, was not measured. No real Apple GPU was used.
Gate: `--quick --no-browser` stops at a missing WASM build in this container (log in the ledger), and no CI gate runs on this branch. The comment budget is ok, the link check shows the base's same 3, and the line doc is 12 290 bytes.
For the owner: Safari freezes our viewer when the drawing thread hands its picture to the screen. Turning the picture into an image first, in that same thread, avoids the freeze every time on both test machines. The fix is one step in the drawing thread; the page itself does not change. Yours to decide: whether that hand-off is built (proposed, structural).
