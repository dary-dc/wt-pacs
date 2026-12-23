# SAFARI-HOLD-SOURCE-FIX-REVIEW: findings on PR 742 (2026-12-23)

Read: `claude/safari-hold-source` at `d81d4be82` against the reviewed `bdb6858bb` (5 commits, `4ec1cf074`..`d81d4be82`),
by the findings of `docs/queue/SAFARI-HOLD-SOURCE-REVIEW/findings.md`. The reviewer wrote none of the page, its review
or its fix. Its base `claude/safari-paint-hold` (`33a0ae081`) is still an ancestor, so the scratch merge is the branch itself.

## B1: the arm, pre-registered before its run and recomputed from its rows — holds

* **Order.** §17 (decision, arm, prediction, refutation) and the arm (`handoff-worker.js`, `handoff.py`, the workflow's
  `--arms`) are in one commit, `4ec1cf074` (13:47:55 UTC). Run 51347854385's `head_sha` is `4ec1cf074`, created 13:48:00,
  conclusion success: no counted round precedes the page. The only later change above *Result* (`552f80fca`) rewords
  the log note; the prediction is untouched.
* **The arm is the one the brief named**: the page transfers its canvas (`handoff.html:22`, every arm but `bitmap`); the
  worker paints into its own `OffscreenCanvas` and calls `shown.transferFromImageBitmap(canvas.transferToImageBitmap())`
  on a `bitmaprenderer` context of the transferred canvas. Chrome's twin is in `ARMS`. Seed 1224 shuffles the 12 rounds
  per image (interleaved).
* **Rows.** Both images' `handoff.jsonl` and `handoff.txt` equal the run's artifacts (17669402874, 17669698484) byte for
  byte, as do all 24 committed `stacks/*-log.txt` and `*-spindump.err`; `stacks-summary.txt` rebuilt from the artifacts'
  spindumps by `stacks_summary.py` equals the committed one on both images.
* **§17's table recomputed from `handoff.txt`**: `transferred` 2 paints then six at 15.04–15.11 s, silence 15.40–15.71 s,
  lost 15.06–15.71 s, restored within 0.36 s (0.02–0.36), 4 of 4; `worker-bitmap` 8 of 8, last at 3.74–3.94 s, silence
  0.12–0.13 s, never lost, 4 of 4; `bitmap` silence 0.12–0.23 s, never lost; Chrome 0.25–0.36 s, 12 of 12. A
  `FlushContextSync` line and 9 "unresponsive" lines in each `transferred` log, none in any `worker-bitmap` or `bitmap` log.
  Each log's first line falls after the previous round's end (`handoff.jsonl` `at`), so no log holds a predecessor's lines.
  The GPU process's two work queues are in `semaphore_wait_trap` in the `worker-bitmap` rounds' summaries. All hold.

## M1: the survey's sources — quoted as they are

Re-fetched 2026-12-23: three.js `db4f9a24cd39` `examples/webgl_worker_offscreencanvas.html:102,108,114` and
`examples/jsm/offscreen/scene.js:45,64`; Babylon.js Documentation `master` `…/scene/offscreenCanvas.md:21,29,36`;
Cornerstone3D `48fccf0f4e9d` `ContextPoolRenderingEngine.ts:815` (`onScreenContext.drawImage(`); WebKit bug 286707 (NEW,
created 2025-01-29, its title and first comment). Each quote matches. Its scope ("not an exhaustive survey") is said.

## m1–m9 — each closed as worded

m1 "every sample (200–344 a round)"; m2 the log cut at the round's start (`held_stacks.sh` `since`, `handoff.py` `began`)
and §15's attribution by time said; m3 `:795–796` and `:5691`, `:907` on a size change, the correction marked; m4
`:404`'s condition and `OffscreenCanvas.cpp:291` → `transferToImageBuffer`; m5 lines at `d953bbedb` (`:88`, `:606–607`
re-read there and match); m6 `StreamClientConnection.h:388–394` (re-read: `wakeUpServer`, `tryAcquireAll(timeout)`,
`FailedToAcquireReplyBufferSpan`), labelled *theory*; m7 §14 qualified by `transferred-8`; m8 noted in §15 and §17's
heading; m9 the design's labels (§15 measured, the 15 s *theory*) and "more plausible, not shown", the line doc's "an
unanswered flush". Nothing outside the findings changed: the workflow's one line, the lab's three files, the page, the
design's one paragraph, the line doc's two lines (one trimmed for size); comment budget ok; `check_links.py` the base's
same 3 unresolved.

## Minor (none blocks; for the row that gathers minors)

* **n1. The line doc is over its size.** `docs/lines/client.md` is 12 290 bytes, over the gate's 12 288 by 2, on the
  branch and so on the merged tree: the gate's line-doc step fails there. The fix's commit says "within its size" and its
  Result gives 12 290 bytes. A two-byte trim; the merge's gate catches it.
* **n2. §17's *theory* parenthesis misreads the buffer.** "its commit reads an unaccelerated buffer of the bitmap context
  … the buffer is `RenderingMode::Unaccelerated`": `ImageBitmapRenderingContext.cpp:113` makes an unaccelerated buffer
  only when `m_buffer` is empty. In `worker-bitmap` `transferFromImageBitmap` sets `m_buffer` to the bitmap's own buffer
  (`:75`, `:87`), which `WebGLRenderingContextBase::transferToImageBuffer` made by `createImageBufferForWebGLContextReads`,
  `RenderingMode::Accelerated` (`WebGLRenderingContextBase.cpp:776`, `:878`, at `d953bbedb`), with `paintToCanvas`'s draw
  on it. What the source shows is that the commit's read (`:110–120`) and `transferToImageBuffer` call no
  `flushDrawingContext`; whether `setPlaceholderBuffer` waits on an accelerated buffer with draws pending is the question
  the prediction left open, and the run answers it on these runners only (*measured*). Say that in place of the
  parenthesis; the measured verdict does not move.

## Verdict

B1 and M1 closed, m1–m9 closed as worded, nothing else changed; no blocker. **Ready to merge: `claude/safari-hold-source`,
`d81d4be82`**, after n1's two-byte trim, since the merge's gate runs the line-doc step (this container stops at the
missing WASM build in `--quick --no-browser`, as the fix's log shows; the steps this change touches were run by hand:
comment budget, line-doc size, links). Not merged by this row.
