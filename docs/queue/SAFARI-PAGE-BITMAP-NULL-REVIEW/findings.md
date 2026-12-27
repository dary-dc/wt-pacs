# SAFARI-PAGE-BITMAP-NULL-REVIEW: findings (2026-12-27)

Blind review of SAFARI-PAGE-BITMAP-NULL (`claude/safari-paint-three-ways` 5d29092fb..9f8797117, draft PR 1071 into
`claude/release-v0`). The reviewer wrote none of the work.

## What was checked

* **Pre-registration.** §9 and the probe's changes are in 73c3ec55b (committed 20:22 UTC), the commit whose `[diagnose]` push ran
  52166291258 (rows 20:26–20:28 UTC). The page came before the run.
* **Each case traced to its row**, recounted from both images' `ways.jsonl` in `lab/safari-draws/rows/diagnose-52166291258/`
  (*measured*, by script):
  Safari, 4 of 4 rounds each: WebGL2 and 2D 64 × 64 transferred: `inWorker [64, 64]`, `arrived "null"`; cloned: `in the worker:
  TypeError: Type error`; `createImageBitmap`: `InvalidStateError: Cannot create ImageBitmap from canvas that can't be rendered`;
  800 × 563 and the six viewer's-shape cases (8 rows each): `UnknownError`. Viewer check `page-bitmap` 4 of 4 failed with
  `bitmaps: [{"arrived": "null", "sent": 800}]`; `worker-bitmap` 4 of 4 passed; `page-bitmap` steps 4 of 4 passed (they read the
  status line, §9 says so). Chrome 159: all 13 cases arrive, centre `[128, 128, 128, 255]`, 4 of 4. §9's table matches the rows.
* **Chromium here** (headless, SwiftShader), the probe at 9f8797117 served as is: all 13 cases arrive, centre grey, as §9 says.
* **The claim "Safari's" against the cases:** it holds. A page and worker with none of the viewer's code lose a transferred 2D
  bitmap the same way the viewer loses its WebGL2 one, and the viewer's record shows the bitmap existed (800 wide) before the post,
  so the refutation did not occur. Scope as written: Safari 27.2 under safaridriver on `macos-15` and `macos-26`, virtual GPUs.
* **The fix:** none was made, as the brief allows when no post arrives; so no mutant is owed. The code change is the record the
  brief asked for (`view-worker.js` adds `width` to the bitmap message; `view.js` passes bitmap messages to `watch`, which is
  `null` outside the check; `hooks.js` keeps four; `carriesPixels` does not count an `ImageBitmap`, so the check's pixel count is
  unchanged). Nothing outside the brief changed.
* **CI:** gate run 52169011070 green at 9f8797117; the `[diagnose]` run 52166291258 green at 73c3ec55b. PR 1071 draft, base
  `claude/release-v0`. Commits by `dary-dc`, no trailer. No runner home path in the rows.

## Blockers

None.

## Minors (wording; for the gathering row, no fix row)

* **m1** §9's heading says "pre-registered 2026-12-27 20:50 UTC, before its run"; the commit is 20:22 and the run 20:26. The time
  is wrong, not the order.
* **m2** §9's table and the Result say the 800 × 563 and viewer's-shape cases throw "at `transferToImageBitmap`". The probe's
  `try` holds both `make()` and `postMessage`, and an error row carries no `inWorker`, so the rows cannot say which call threw.
  Write "throws in the worker" (as the cloned row does for the post) or record the step.
* **m3** The result is outside §9's four pre-registered outcomes: "Safari's" was written as "no WebGL2 case arrives, 2D's do",
  and 2D's did not arrive either. The reading as Safari's is sound (it rests on a probe with none of the viewer's code), but §9
  should say the outcome was not one of those listed before reading it.
* **m4** §8's decision for the owner still offers "or waits for the third way's fault to be found"; §9 found it (Safari's, on these
  runners). The choice now is whether 796 goes ahead, or waits for a real Mac's or iPhone's run.
* **n1** `post-probe.html`'s `onmessage` awaits before writing `centre`, so `done` can be set while the last case's centre is still
  pending; no row here is affected (Safari's cases carry errors, Chrome's all have a centre).
* **n2** The "viewer's shape" case did not reproduce the viewer: the viewer's worker made its 800-wide bitmap, the probe's threw.
  §9 names it under *Not decided*; a later probe that wants the viewer's shape should start the cases in a fresh worker each.

## Verdict

Ready to merge: `claude/safari-paint-three-ways`, 9f8797117.
