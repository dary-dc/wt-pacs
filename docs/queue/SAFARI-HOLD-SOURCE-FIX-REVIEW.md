state: done
started: 2026-12-23 14:07 UTC
heartbeat: 2026-12-23 14:11 UTC
by: reUqpWZn
outputs: findings at da3308db7; PR 742 at d81d4be82 not merged

## Resume

2026-12-23 14:10 UTC: 14:25 UTC: read d81d4be82 vs bdb6858bb; §17 pre-registered at 4ec1cf074 (run 51347854385 on it), rows equal artifacts, table recomputed, sources rechecked; one source misread found (minor). Next: gate --quick --no-browser on d81d4be82, findings, done.
2026-12-23 14:07 UTC: claimed. Next: the brief.

## Result

Done: PR 742 (`claude/safari-hold-source`) read at `d81d4be82` against `bdb6858bb`; no blocker; not merged. Findings: `docs/queue/SAFARI-HOLD-SOURCE-FIX-REVIEW/findings.md`.
B1 holds: §17 and its arm in `4ec1cf074`, run 51347854385 created on that commit after its push; both images' rows, logs and spindump errors equal the run's artifacts byte for byte; `stacks-summary.txt` rebuilt equal; every cell of §17's table recomputed (`worker-bitmap` 4 of 4 not held, silence 0.12–0.13 s; `transferred` 4 of 4 held, 15.40–15.71 s).
M1 holds: the three.js, Babylon.js, Cornerstone3D and WebKit bug 286707 quotes re-fetched and matching. m1–m9 closed as worded (the WebKit lines re-read at `d953bbedb`); nothing outside the findings changed.
Minors for the row that gathers them: n1 `docs/lines/client.md` is 12 290 bytes, 2 over the gate's limit (the fix said within); n2 §17's "unaccelerated buffer" parenthesis misreads the source: the bitmap's buffer is `RenderingMode::Accelerated` (`WebGLRenderingContextBase.cpp:776`, `:878`); the measured verdict does not move.
Ready to merge: `claude/safari-hold-source`, `d81d4be82`, after n1's two-byte trim (the merge's gate checks it).
Gate: `--quick --no-browser` stops at the missing WASM build in this container (as the fix's log shows); the steps this change touches were run by hand: comment budget ok, line-doc size (n1), links the base's same 3. The line doc was not updated by this row: a review changes no file of the work, and it is already over its size.
Limits, as §17 says: the stand-in, not the viewer; the runners' virtual GPU; two rounds an arm an image; the screen and the per-frame cost not measured.
For the owner: the test that tried the smaller fix (the drawing thread turns its picture into an image and puts it on its own screen canvas) was set up before it ran, and its numbers check out from the raw files: it never froze. One explanatory remark about why, in Safari's code, was wrong and should be corrected; it does not change the result. The fix is ready for review once a two-byte trim of a status page is made. Yours: whether to build that hand-off.
