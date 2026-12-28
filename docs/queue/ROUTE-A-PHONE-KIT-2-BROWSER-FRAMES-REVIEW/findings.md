# ROUTE-A-PHONE-KIT-2-BROWSER-FRAMES-REVIEW: findings (2026-12-28)

Blind review of `a3b295fe9..fa8b98519` on `claude/route-a-phone-kit-2` (PR 1083): `frames.py`, `frames.pbtxt`, `read.py`,
`read_test.py`, `run.sh`, the workflow's upload, `docs/app/evidence/links-on-a-phone.md` §What is read and its two run
sections. The brief's question: is "shown" the display's for every arm, or labelled otherwise; the mutant rerun.

**Verdict: not ready to merge. One blocker (B1); fix rows appended.** Counts are sound; one source's times are not the display's.

## Fixtures

Run 52210837512 (`af9680cfd`; `frames.py` unchanged to `fa8b98519`), its artifact `route-a-phone-kit-2-dry-run`
(id 18018726616): the 12 `links/*-whole/frames.pftrace`, with the committed `visits.tar.gz` of that run for samples
and page results. API 36 emulator (SwiftShader), the Chromium snapshot's browser, one round each plus round 0; behaviour
only. Trace processor: the `perfetto` Python package from PyPI, in a scratch venv. Scripts are the reviewer's, not committed.

## Reproduced (measured)

* `frames.py` at `fa8b98519` re-run on each trace gives the run's own `frames.json` count in 12 of 12 visits.
* Inside the scroll and cine windows (read.py's bounds), each arm has exactly one layer of its package: the browser its
  `SurfaceView` (timeline 0, tracer 39/38 scroll, 88/91 cine), each web view arm its `MainActivity` window (timeline and
  tracer within 1 frame of each other). No frame is counted twice across layers in a window.
* **Mutant**, the browser's `SurfaceView` rows dropped from the tracer, same traces: browser scroll 0 and 0, cine 0 and 0.
* `read_test.py`: 13 pass. Mutants of `frames.py`, each restored from git after: the tie given to the tracer (1 fails),
  both sources' frames summed (3), "Untimed" counted late (1), the `TX - ` prefix kept (3), the timeline only (2). All killed.

## B1 (blocker): a timeline frame's time is the app's finish, not the display's present

`frames.py`'s docstring and §What is read say "`shown` is the display's present of the frame" / "SurfaceFlinger's present
of that layer's frame". For a layer read from the frame timeline, `actual_frame_timeline_slice.ts + dur` on the app's
layer is not that. Perfetto's page (*FrameTimeline*, `docs/data-sources/frametimeline.md`, read 2026-12-28), verbatim:
"The end time of the slices here represent `max(gpu time, post time)`. **Post time** is the time the app's frame was
posted to SurfaceFlinger."

Measured on the 10 web view visits: the timeline's end equals the buffer's `AcquireFenceSignaled` (median 0.000 ms;
within 0.1 ms in 96–103 of 105–110 frames, three visits checked). Joined to its display frame
(`cast(d.name as int) = a.display_frame_token`, `d.layer_name is null`), the display frame's end lies 1.9 to 237 ms after
it (medians 17.0–20.7 ms), and that end is within 1 ms of the tracer's `PresentFenceSignaled` for 1043 of 1069 frames
(every visit 101–111 of 103–112). This is the evidence page's own "2 to 237 ms apart (median 20)", explained. The
browser's `SurfaceView` presents are within 1 ms of a display frame's end in 161 of 161 and 180 of 180: those are the display's.

So: the browser arm's `shown` is the display's; the web view arms' `shown` times are when the app's frame was ready.
Each count shifts by at most one frame a window on this run (the windows are seconds long), and present type is the
display's, so no number on the page moves by more than one; but the label is false for the app arms, the windows are
cut on a different instant per arm, and a "shown" time read against the page's paint times would be early by about a
refresh. **Fix (simplest):** TIMELINE takes `present` from the joined display frame's `ts + dur`; the docstring and
§What is read say so; a test where the app frame's end and its display frame's end differ takes the display's; the run's
rows re-read from its traces.

## Minor

* **m1** (before this change): `frames` and each window's count include a "Dropped Frame" row, so a dropped frame is
  counted as shown. None was dropped on this run. Count `shown` without dropped ones, or name the field otherwise.
* **n1**: `run.sh` keeps the last stdout line; if `frames.py` fails, `frames.json` holds a non-JSON line and `read.py`
  silently gives no shown fields. `frames.log` keeps the error, so it is findable; a miss naming it would be plainer.

Nothing outside the brief changed. The simpler form looked for: one source for every layer would be simpler, but the
timeline does not see the browser's page and the tracer has no present type; two, per layer, is the least that works.

## For the owner, in plain words

The browser's frames are now really counted, and counted from the screen. The app's frames are counted right too, but
the time stamped on each is when the app finished drawing it, about one screen refresh before the screen showed it. The
numbers barely move; the description is wrong for the app and the fix is a small change to one query. Not merged.
