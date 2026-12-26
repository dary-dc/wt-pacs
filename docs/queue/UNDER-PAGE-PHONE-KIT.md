state: done
started: 2026-12-26 03:09 UTC
heartbeat: 2026-12-26 05:15 UTC
by: n43AmdQP
outputs: claude/under-page-phone-kit cbda7ffd8, PR 961

## Plan

Decided by the brief: both arms in one APK (arm64-v8a for the phone, x86_64 for the rehearsal), frames in the APK, no server host.
* Frames: `dbts_a1`'s `.sbnd` and metadata in the APK's assets; the app decodes them once with the native client's decode, each
  checked by its digest, before any step (the step, not the load, is timed). Arm A paints them with wgpu on the SurfaceView
  under the page, one message a step; arm B hands the same samples to the page, which paints them with the product's painter
  (`client/paint/painter.js`), no message a step.
* The step: one injected `input motionevent MOVE` of 8 CSS px (one slice in `touch.js`), steps spaced, the controls hidden in
  both arms so only the picture changes. Start: the MotionEvent's own event time, read in `Activity.dispatchTouchEvent`
  (`uptimeNanos`, CLOCK_MONOTONIC). Stop: SurfaceFlinger's actual present time of the layer holding the picture
  (`dumpsys SurfaceFlinger --latency`, the same clock): the SurfaceView's layer in A, the window's in B. Simplest that reads
  both arms alike; ruled out: rAF (frame start, not present), FrameMetrics (no SurfaceView), video (not adb-only).
* Phone commands: one Python script (`adb` and the standard library), the same on the emulator and the phone.
* Checked: a CI job builds both APKs with `SHA256SUMS`, then runs the script as written on the x86_64 emulator; the trial's
  `under.sh` with its two mutants still runs and must still kill both. Protocol (table, counts, interleave, void rule,
  15-minute parts) in the evidence file before any counted row.

## Resume

2026-12-26 05:14 UTC: 08:10 UTC: waiting on rehearsal 4 (CI 51899374500 at eaea55add).
2026-12-26 04:53 UTC: 07:40 UTC: rehearsal 3 (CI 51897208430 at 4da8b5e2a) ran end to end, both arms read on one clock (emulator: app 175-300 ms, page 80-145 ms, not a phone's), part 3.6 min; void rule refined, pushed. Next: rehearsal 4 at the tip, then the result.
2026-12-26 04:32 UTC: 06:55 UTC: rehearsal 2 (CI 51894999326): SurfaceFlinger --latency read the SurfaceView's presents (29 of 29 shows); page arm failed on SharedArrayBuffer; emulator steps overlapped. Fixed at the pushed tip; next: rehearsal 3.
2026-12-26 04:12 UTC: 06:25 UTC: draft PR 961 into claude/paint-under-page-android opened. Waiting on the run at 099612bfc (rehearsal 2).
2026-12-26 04:11 UTC: 06:15 UTC: rehearsal 1 (CI 51890826929, kit at 724036459) ran every command, 21 min, 0 steps counted: layer names under Android 16's RequestedLayerState{}, page arm never ready (timeout). Fixed and pushed; next: the next run's rehearsal artifact under-page-phone-rehearsal.
2026-12-26 03:52 UTC: 05:40 UTC: CI 51889414300 at 5f03fdadf: the trial (android job, 1 round [setup]) passed, opaque and drop mutants killed. Waiting on CI 51890826929 (724036459): kit, rehearsal.
2026-12-26 03:32 UTC: 05:05 UTC: CI 51889414300 (5f03fdadf): kit failed on the transport bundles missing (fixed, pushed); its android job (the trial, both mutants) still running. Next: the newest run's kit and rehearsal; local gate stops at prerequisites (no WASM client in this container): named, not installed.
2026-12-26 03:20 UTC: 04:20 UTC: a7c700307 pushed: protocol in docs/native/evidence/paint-under-page.md §The phone. Next: read the CI runs of paint-under-page-android on claude/under-page-phone-kit (jobs kit, rehearsal, android with its mutants), fix, rerun, then draft PR into claude/paint-under-page-android.
2026-12-26 03:18 UTC: 03:55 UTC: claude/under-page-phone-kit 5f03fdadf pushed (kit.sh, phone.py, the two arms in UnderActivity and under.js, CI jobs kit and rehearsal in paint-under-page-android.yml) [setup]. Next: read that CI run (gh api actions/runs?branch=claude/under-page-phone-kit), fix, write §The phone's protocol in docs/native/evidence/paint-under-page.md, open the draft PR into claude/paint-under-page-android.
2026-12-26 03:09 UTC: claimed. Next: the brief.

## Result

Done: the phone's kit for the paint under the page, nothing run on a phone. `claude/under-page-phone-kit` cbda7ffd8, draft PR 961 into `claude/paint-under-page-android`.
* Kit: CI artifact `under-page-phone-kit` (run 51899374500 at eaea55add): one debug APK, arm64-v8a and x86_64, the series dbts_a1 (56 frames) inside, no server host, with SHA256SUMS and build.txt. Both arms: `app` (wgpu on a SurfaceView under the page, one message a step) and `page` (the product's painter in the page, no message a step).
* One clock in both arms: from the MotionEvent's event time to SurfaceFlinger's actual present of the picture's layer (`dumpsys SurfaceFlinger --latency`); left out: touchscreen and driver (injected touches), panel scan-out.
* Phone commands: `python3 -I lab/viewer-shell/android/phone.py kit out <part>` (adb and Python only), 3 parts of 8 visits (ABBA twice), 96 steps an arm a part, void rule and table pre-registered in `docs/native/evidence/paint-under-page.md` §The phone.
* Rehearsed on the emulator as written: 96 of 96 steps an arm read, 3.8 min a part (emulator times, not a phone's: app 187 ms, page 93 ms median). The trial's mutants (`opaque`, `drop`) still killed.
* Not run: `scripts/gate.sh` stopped at prerequisites (no WASM client in the container); CI's gate did not run (PR not into release-v0). The arm64 half is built, never run.
Owner: run the 3 parts on the S23 from the kit artifact; the review row is next.
