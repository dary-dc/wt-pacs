state: done
started: 2026-12-28 01:26 UTC
heartbeat: 2026-12-28 03:30 UTC
by: u8y7uJqL
outputs: claude/route-a-phone-kit-2, fa8b98519, PR 1083

## Resume

2026-12-28 03:27 UTC: 2026-12-28 03:27 UTC: waiting on run 52210837512; result drafted.
2026-12-28 03:07 UTC: 2026-12-28 03:07 UTC: waiting on run 52210837512; result drafted.
2026-12-28 02:48 UTC: 2026-12-28 02:48 UTC: waiting on run 52210837512; result drafted.
2026-12-28 02:38 UTC: 2026-12-28 02:38 UTC: line doc pushed (23c66b3f2). Waiting on run 52210837512 (af9680cfd); then its links/rows.jsonl browser scroll_shown/cine_shown, then ledger.py done.
2026-12-28 02:37 UTC: 2026-12-28 02:37 UTC: pushed af9680cfd (one source a layer; run 52202897580's rows re-read: browser scroll 37/41, cine 85/88 shown; mutant none; evidence page corrected). Its push starts a new route-a-phone-kit-2 run: next, read that run's rows (browser scroll_shown/cine_shown non-zero), the line doc docs/lines/app.md, then ledger.py done.
2026-12-28 02:32 UTC: 2026-12-28 02:32 UTC: still waiting on run 52202897580; next as above.
2026-12-28 02:13 UTC: 2026-12-28 02:13 UTC: still waiting on run 52202897580 (started 01:37; the earlier Resume lines' clock times were mistyped, the heartbeats are right); next as above.
2026-12-28 02:02 UTC: 2026-12-28 03:02 UTC: still waiting on run 52202897580; next as above.
2026-12-28 01:52 UTC: 2026-12-28 02:52 UTC: still waiting on run 52202897580; next as above.
2026-12-28 01:43 UTC: 2026-12-28 02:42 UTC: still waiting on run 52202897580; next as above.
2026-12-28 01:33 UTC: 2026-12-28 02:30 UTC: waiting on run 52202897580 (route-a-phone-kit-2 on 8445c3c0c). Then: gh api .../actions/runs/52202897580/artifacts, download route-a-phone-kit-2-dry-run, read */*-whole/frames.json, mutant = frames.py with the browser's SurfaceView layer filtered out on the uploaded traces; evidence page §What is read and the run's section.
2026-12-28 01:32 UTC: 2026-12-28 02:20 UTC: pushed 8445c3c0c on claude/route-a-phone-kit-2 (frames.py merges the frame timeline with the frame tracer's present fences; tests + 4 mutants fail as claimed; tracer query checked on a made-up trace with trace processor v60). The gate cannot run here (no WASM build in the container): CI's. Next: wait for the route-a-phone-kit-2 workflow run on that commit, read frames.json of every *-whole visit and the browser arm's scroll_shown/cine_shown, rerun frames.py on its traces with the browser layer filtered out (mutant), then the evidence page.
2026-12-28 01:30 UTC: 2026-12-28 02:05 UTC: sourced why: on the emulator Chrome turns SurfaceControl off (hardware EGL swiftshader/emulation), so its page reaches SurfaceFlinger through the SurfaceView's buffer queue with no frame-timeline token, and SurfaceFlinger traces no SurfaceFrame without one; android.surfaceflinger.frame (FrameTracer) traces each buffer's present fence by layer regardless. Also: the first frames.json of a run holds the trace processor's download line (0-browser-whole unreadable). Next: frames.py reads both sources merged per layer, tests, push to claude/route-a-phone-kit-2 (starts the dry run).
2026-12-28 01:26 UTC: claimed. Next: the brief.

## Result

Done: the browser arm's page frames are now counted as shown. They are read the way the app arms' frames are, from SurfaceFlinger, in the same trace. Commits `8445c3c0c`, `af9680cfd` and the evidence through `fa8b98519` on `claude/route-a-phone-kit-2` (PR 1083). Not merged.
* Why the timeline missed them (sourced): SurfaceFlinger traces no frame-timeline frame that has no vsync id (`FrameTimeline.cpp`). Chrome turns its SurfaceControl path off when the EGL is "swiftshader" or "emulation" (`gpu_finch_features.cc`), so on the emulator its page reaches its SurfaceView with no vsync id. On a phone, Chrome sets the vsync id on its own layers (theory, not seen on a phone).
* The fix: a second source in the same trace, `android.surfaceflinger.frame` (each buffer's present fence, by layer). Each layer is read from whichever source saw more of its frames, the timeline on a tie. A frame read from the tracer is "untimed": it is not called late or on time.
* Measured, run 52202897580, re-read with the final reader: browser scroll 37 and 41 frames shown, cine 85 and 88 of the 100 frames the page asked for. The web view arms, still read from the timeline: scroll 15–20, cine 66–72. Where both sources see the app window, they differ by 0 to 3 frames a visit.
* The workflow's own read, run 52210837512 (`af9680cfd`): browser scroll 39 and 38, cine 88 and 91. Web view arms: scroll 17–20, cine 68–73. 12 of 12 and 4 of 4 visits exact.
* Mutant (the browser's SurfaceView layers filtered out, the same traces): the browser shows 0 in scroll and cine. 5 unit mutants each fail their test.
* Corrected in place: the reader as first pushed merged the two sources by a present within 1 ms. The two sources' presents of one frame are 2–237 ms apart on this emulator, so it counted each web view frame twice. Its rows are kept as `rows-as-run.jsonl`.
* Also fixed: the first trace of a run had the trace processor's download line written into its JSON, which left one visit's frames unreadable.
* Fixtures: one round, an API 36 emulator (SwiftShader), the Chromium snapshot's browser. Behaviour only: no figure is a phone's. The gate cannot run in this container (no WASM build); CI's gate is not attached to this workflow.
* In plain words: the kit can now say how many of the browser's frames reached the screen, as it already did for the app. On the phone it will most likely read the browser from the same source as the app, but no phone run has confirmed that.
