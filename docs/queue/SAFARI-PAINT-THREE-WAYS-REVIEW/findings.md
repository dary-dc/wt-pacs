# SAFARI-PAINT-THREE-WAYS-REVIEW: findings (2026-12-27)

Reviewed: `claude/safari-paint-three-ways` at `5d29092fb` (draft PR 1071), blind: this session wrote none of it. Later commits on the
branch (`73c3ec55bd`, SAFARI-PAGE-BITMAP-NULL's) are not reviewed here.

## What was rerun or reopened

* **The arms are what they are named** (read, `e208489b60`): `transferred` draws on the transferred canvas, nothing posted;
  `worker-bitmap` draws on a canvas of its own and `transferFromImageBitmap(transferToImageBitmap())` on a `bitmaprenderer` of the
  transferred one (PR 796); `page-bitmap` keeps the page's canvas, the worker posts `transferToImageBitmap()` with a transfer, the page's
  `put` sizes its canvas and calls `transferFromImageBitmap` on its own `bitmaprenderer` (MDN's synchronous display). `?paint=` is refused
  for any other name (`lab/viewer/levers.js`).
* **The source lines opened** (WebKit `d953bbedb`, raw files fetched by this session, 2026-12-27): `OffscreenCanvas.cpp:398-421, 345-350,
  283-294`; `ImageBitmapRenderingContext.cpp:67-119`; `WebGLRenderingContextBase.cpp:774-777, 868-891`; `RemoteImageBufferProxy.cpp:430-440,
  256-259, 495-510`; `PlaceholderRenderingContext.cpp:52-91`; `SerializedScriptValue.cpp:5363-5367`; `ImageBitmap.cpp:149-152, 185-196`;
  `CanvasRenderingContext.cpp:103-106`; `GraphicsLayerCARemote.mm:148-155`; `RemoteGraphicsContextGLProxyCocoa.mm:163`. Each says what §2
  quotes. Not checked: §2's remaining ~15 files.
* **Each mutant voids its arm** (this container, Chromium, SwiftShader; scratch, not pushed): `client/paint/check.mjs --zoom1` passes on all
  three ways at DPR 1 and 2. One mutant per arm, each run on every way's exact cells:
  | mutant | transferred | worker-bitmap | page-bitmap |
  |---|---|---|---|
  | `transferred` draws on a canvas never shown | **caught** (69 cells; the canvas shown unreadable) | not caught | not caught |
  | `worker-bitmap`'s bitmap closed, not handed off | not caught | **caught** (69, \|Δ\| 255) | not caught |
  | `page-bitmap`'s bitmap closed, not put | not caught | not caught | **caught** (69, \|Δ\| 255) |
  `check.mjs mutants` as written: the same set uncaught as at the parent `a44242dde1` (seven VOI and filter mutants caught by no exact cell,
  "the viewport's bound dropped" not caught): pre-existing, not this change.
* **The measurement**: the protocol (§3–§4) at `78a4a7971` (18:40:24 UTC) before the counted run 52155497485 (created 18:53:12, at
  `638f67e0f`, which changes only the workflow, `run_check.sh` and the line doc). Both images' `summary.txt` recomputed from `ways.jsonl`
  with `ways_summary.py`: equal. §5's table checked cell by cell against them: equal, but for m1 below.
* **Scope**: 24 files outside the rows; nothing outside the brief (the three ways, the levers, the checks, the rig, the docs).
* **Gate**: CI's gate at `5d29092fb` was cancelled (run 52165280849); its last full run (52160243912, `04ff4036b`) failed only on
  `check_personal_paths.sh`, which this session reran at `5d29092fb`: no personal path. Also rerun here: comment budget ok, line docs within
  12 288 bytes, `unset_settings.sh` ok, `check_links.py` 3 unresolved, the same 3 as `claude/release-v0`'s tip. Not run here: the rest
  (no wasm-pack); CI did not complete a gate on this commit.

## Blocker

**B1. A systematic 4 s wait on PR 796's way is in the rows and not in the result; §8 tells the owner the opposite.** In Safari 27.2 on
`macos-15`, the seventh step of every `steps` round waits 4.03–4.08 s, on `worker-bitmap` and on `page-bitmap` alike: 6 of 6 rounds in
the counted run 52155497485 and 6 of 6 in the repeat 52158863764 (`waitsMs` in each image's `ways.jsonl`; the other six steps 8–34 ms).
On `macos-26` and in Chrome no step waits over 0.32 s. `bitmap-hand-off.md` §5 found 796's way's longest point 1.42 s and 1.53 s on the
same images. §5 gives only "the longest 4.06 s"; §8 says "PR 796's way never froze". The owner's decision (796 now or later) rests on
that sentence. Fix: SAFARI-PAINT-THREE-WAYS-FIX.

## Minors

* **m1.** §5's P5: "about 11–14 ms more on both bitmap ways" — `macos-26`'s `page-bitmap` is 28.27 against 20.70 ms, 7.6 ms more (and
  `macos-26`'s `transferred` median is from one round, n 36). Say 8–14 ms and name the one-round arm.
* **m2.** For SAFARI-PAGE-BITMAP-NULL (*theory*, lines opened above): WebKit yields a `null` bitmap at two places on this path. The worker's
  `transferToImageBitmap()` returns `null` when the canvas's size is empty (`OffscreenCanvas.cpp:287-288`); and on the receiving side a
  bitmap whose `detach()` failed (`ImageBitmap.cpp:192-194`: `sinkIntoSerializedImageBuffer` returned null, which
  `RemoteImageBufferProxy.cpp:502-509` does when the rendering backend is gone or `ensureBackend()` fails) deserializes as `jsNull()`
  (`SerializedScriptValue.cpp:3482-3487`) with no error. The second matches "arrives `null`, no exception" and a probe that stops.
* **m3.** `view-worker.js`: `gl.canvas` holds either a canvas or the function a bitmap is posted with, and `start(target, …)` takes either;
  a name per role (`present`, as `paint-worker.js` already has) would say it. Wording only.
* **m4.** The iOS controls (P6) cannot show which way painted (said in §5); the viewer's status line naming its way would make every row
  self-identifying. No action needed for this result.
