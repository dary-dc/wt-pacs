# PAINT-UNDER-PAGE-ANDROID-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/paint-under-page-android` at `3b24e66a2` (draft PR 871 into
`claude/app-trial-paint-under-page`, open, mergeable), 2026-12-25. No blocker. **Ready to merge: `claude/paint-under-page-android`, `3b24e66a2`** (not merged).

## What was checked, and how

1. **Protocol before the first counted run.** `f91db8335` (the protocol, 05:10 UTC) is an ancestor of `336b387fc`, the
   first counted run's commit (CI 51736499946, created 06:04:01 UTC). Setup runs (51729684258, 51732358875,
   51734588556) carry `[setup]`; the commits between the protocol and the first counted run (`ddca1bf90`, `31011e50d`,
   `336b387fc`) change only the environment (the full-screen notice marked seen, no action bar, the screen size
   logged). The two amendments (`ddaa759e6`, `8ed23325d`) are written into the protocol, dated, before each rerun, and
   change only `under.sh`'s handling of a system dialog (16 lines); no check, threshold or mutant changed.
2. **Rows are the runs' own.** `rows.jsonl` and `verdict.json` committed for all three counted runs are byte-equal to
   the CI artifacts (`paint-under-page-android` of 51736499946, 51739368518, 51741637147; `device.txt` too for the third).
   All ten focus lines of the third run name `UnderActivity`.
3. **Verdict recomputed** (*measured*, from the third run's artifact 17831128920, its lossless screens and read-backs):
   `under_verdict.py` rerun on a copy gives a `verdict.json` identical to the committed one. An independent check
   (PIL/numpy, this review's own masking of the three controls at 6 CSS px): picture through **1.0, largest difference 0**
   on every `under` and `drop` screen, before and return; `opaque` 0.0 / 255; controls drawn on every screen. From the
   rows: 56 of 56 loaded exact; scroll 24 messages, 24 painted, 0 differing; jump 1, 1, 0 (to 37, then 1); return one
   repaint, `away` 0; `drop` dropped 8 and 9 shows (painter 18 and 19 against 26 and 28). The same recomputation over the
   first counted run gives its committed FAILED (picture through 0.485 / 0.463), and its kept screen shows the
   "System UI isn't responding" dialog over the app's picture (*measured*, viewed). Outcome A holds within its fixtures.
4. **Counts.** `wc -l`: `UnderActivity.kt` 187 + `Painter.kt` 19 = 206; iOS's `Under.swift` 166; `android.rs` 153;
   `lib.rs` 283 against the base's 248. As the page says.
5. **Scope.** The diff is the brief's: the workflow (push to its own branch only, `contents: read`, no secret, actions
   pinned by commit, no existing workflow changed), the Android app, `android.rs`, `lib.rs`'s surface made optional,
   `under.js`'s reply proxy (7 lines), `client/native/build.rs`'s Android link (iOS and host paths unchanged), the
   evidence page, native design Open 4's one line, the line doc. The simpler form looked for: the Kotlin is one
   activity with the painter called in the listener; the page's reply queue is the least `addWebMessageListener` allows
   (its only reply is the proxy). Nothing simpler found.
6. **Gate.** `scripts/gate.sh --quick --brief` on `3b24e66a2` (a no-op merge onto the target) stops at its
   prerequisites here (no WASM build), as the work's own run did; run by hand: comment budget ok, `client/native`
   tests 16 passed 1 ignored. CI's gate did not run (no PR into `claude/release-v0`). Log: `gate.log` beside this file.

## Against `SurfaceView`'s documented limits

Sources: Android developer reference, `android.view.SurfaceView` and `SurfaceHolder.Callback`, fetched 2026-12-25 by this review. Quoted verbatim:

* "The surface is Z ordered so that it is behind the window holding its SurfaceView; the SurfaceView punches a hole in
  its window to allow its surface to be displayed. The view hierarchy will take care of correctly compositing with the
  Surface any siblings of the SurfaceView that would normally appear on top of it." — the form used: the `WebView` is
  the sibling on top, transparent. Holds (check 4).
* "This can be used to place overlays such as buttons on top of the Surface, though note however that it can have an
  impact on performance since a full alpha-blended composite will be performed each time the Surface changes." — a cost,
  not exercised on a software renderer (m2).
* "The transparent region that makes the surface visible is based on the layout positions in the view hierarchy. If the
  post-layout transform properties are used to draw a sibling view on top of the SurfaceView, the view may not be
  properly composited with the surface." — named by the page as not exercised; the trial's `WebView` is untransformed.
* "You must ensure that the drawing thread only touches the underlying Surface while it is valid -- between
  SurfaceHolder.Callback.surfaceCreated() and SurfaceHolder.Callback.surfaceDestroyed()." and `surfaceDestroyed`:
  "If you have a rendering thread that directly accesses the surface, you must ensure that thread is no longer touching
  the Surface before returning from this function." — met: every paint runs on the main thread, `surfaceDestroyed`
  calls `Painter.detach`, which drops the wgpu surface and then releases the `ANativeWindow` before returning; `show`
  answers "no surface" while detached (check 7's events: pause, surface destroyed, resume, created, changed).
* `setZOrderMediaOverlay`: "Control whether the surface view's surface is placed on top of another regular surface view
  in the window (but still behind the window itself)." (m1).

## Minors (no fix row: the file's rule gathers doc-only minors at the end)

* **m1.** The protocol (`paint-under-page.md`, the Android paragraph: "Outcome B leads to `setZOrderMediaOverlay(true)`
  once") and the brief name a remedy that, by its reference, keeps the surface behind the window and so could not show a
  picture the page hides; `setZOrderOnTop` puts it over the page, which is the second form's problem. Not taken, so the
  verdict is untouched; correct the line in place.
* **m2.** The page's "Documented limits not exercised" omits the alpha-blended composite on each Surface change, the one
  limit the proposed S23 cell (a step's time from gesture to paint) would meet; add the quote there.
* **m3.** The paint runs synchronously on the main thread inside the message listener. Fine for behaviour; a phone's
  step time includes it (*theory*), so the S23 cell should say which thread painted.
* **m4.** The Result says the line-doc size step passed. On the PR's tree the gate's step fails on
  `docs/lines/release.md` (12 676 bytes), inherited unchanged from `claude/app-trial-paint-under-page`; `native.md`
  (11 117) is within. Not this PR's; `claude/release-v0` has it at 12 255.
* **m5.** The S23 cell is proposed on the evidence page, not written into the sitting's list as the brief asks: for the
  coordinator.
* **m6.** No void rule was pre-registered for a run spoiled by the emulator; both amendments followed a failed counted
  run. Mitigated: they touch the environment only, all three runs are reported with their rows, and the dialog is in the
  kept screen. A future protocol on an emulator could pre-register it.

## For the owner, in plain words

Someone who did not do the work checked it. The test that the app can draw the images underneath a see-through page on
Android was set up honestly: the rules were written down before the runs that count, and the two fixes made between
runs only got the emulator's own pop-up out of the way, without moving any of the pass marks. I took the screenshots
and the app's own copies of what it drew from the CI run and compared them again with a separate program: the image on
screen is the app's image, pixel for pixel, with the slider and buttons on top, and both deliberately broken versions
fail as they should. Android's documentation agrees with how it is built, with two notes: putting a see-through page
over the picture makes the phone blend the two every time the picture changes, which is a speed cost only the real phone
can show, and one fallback named in the plan would not have helped had it been needed. Nothing blocks merging it into its trial branch.
