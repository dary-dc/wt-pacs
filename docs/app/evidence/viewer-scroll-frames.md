# While our viewer scrolls on iOS, does the picture follow the page's slowed frame loop, and do our paints slow it?

Pre-registered 2026-12-26 by the session that builds the tools (one session: no separate advocate; the review is blind).
Found in [`viewer-scroll-hold.md`](viewer-scroll-hold.md)'s run 51860602448 (its review's rerun 51869730547 repeats it):
under the `window` probe our viewer's main thread is free 0.88–0.96 of a scripted scroll, yet the page's
`requestAnimationFrame` loop ran 134–258 frames a 5 s phase, p95 gap 40–113 ms, against 155–300 frames, mostly 18–56 ms,
on the empty page, and 18–102 ms for the viewer at rest (*measured*, simulators, behaviour only).

## The decision

| outcome | leads to |
| --- | --- |
| the picture's paints follow the slowed loop, and the loop slows only when our paints reach the canvas | a fix row: the simplest change that keeps the picture's cadence, and what it removes |
| the loop slows without our paints reaching the canvas, or the picture's paints do not follow it | nothing to change in the viewer; the phone row reads the frame gaps |

## Theory, before the run

Read in WebKit's `main` at `6cd733493799` on 2026-12-26; iOS 26's build is not known to match.

* **A paint's way to the screen.** A draw to a WebGL canvas's own framebuffer schedules the commit; a draw into a
  framebuffer object does not: `WebGLRenderingContextBase.cpp`, "`// If we're not touching the default framebuffer,
  nothing visible has changed.`". The commit is a task of the worker
  (`OffscreenCanvas::scheduleCommitToPlaceholderCanvas`: "`scriptContext->postTask(… commitToPlaceholderCanvas(); })`").
  On Cocoa it copies the frame to the placeholder's layer from the worker's thread
  (`PlaceholderRenderingContext.cpp`, `copyFrame` … `m_delegate->tryCopyToLayer`), and the remote layer tree's
  delegate sends it to the UI process at once, outside the page's rendering update
  (`GraphicsLayerCARemote.mm`: "`m_connection->send(Messages::RemoteLayerTreeDrawingAreaProxy::AsyncSetLayerContents(*m_layerID, …`"),
  which the UI process applies on arrival (`RemoteLayerTreeHost::asyncSetLayerContents` → `node->applyBackingStore`).
  The page's main thread then hears of the frame only to update the canvas's state
  (`setPlaceholderFrameWithoutBuffer`, "`callOnMainThread(…)`", which calls `canvas->willUpdateContents`).
* **What the page's rendering update waits for besides its main thread.** On iOS's remote layer tree, after each
  commit of the page's layers the next update waits for the UI process (`RemoteLayerTreeDrawingArea.mm`,
  `updateRendering`: "`if (m_waitingForBackingStoreSwap) { m_deferredRenderingUpdateWhileWaitingForBackingStoreSwap = true; return; }`",
  cleared in `displayDidRefresh`, which the UI process's display link sends). So the loop slows with the main thread
  free when the UI process is late with that answer.
* **Predicted** (*theory*): (T1) the picture's paints reach the screen through the UI process, not through the page's
  rendering update, so they need not follow the loop. (T2) Each paint costs the UI process a layer's contents and the
  page one more rendering update (the canvas's state); if that is what makes the UI process late, the loop slows only
  when paints reach the canvas.

## Protocol

**The tools**, on `claude/viewer-scroll-frames-ios` (from `claude/viewer-scroll-hold-fix` at `bd8ae0277`):
`.github/workflows/viewer-scroll-frames-ios.yml` on a push to that branch, the job of `viewer-scroll-hold.yml` with
`STILL=1 PROBES=window`: `macos-26`, the newest Xcode, every iOS 26 simulator runtime it has (iOS 27 if any), iPhone
16; `lab/viewer-shell/ios/hold.sh`; read by `lab/viewer-shell/frames_read.py`.

**The load visit** of [`viewer-scroll-hold.md`](viewer-scroll-hold.md) §Protocol, unchanged in what it drives, under
the `window` probe only. Added: the loop's frame times, and the view worker's paints:
`lab/viewer-shell/paints.js`, the first import of the run's copy of `client/view/view-worker.js` (not the product's),
stamps each paint that reaches the canvas in the worker, epoch ms: *amended after the setup run*, by its `clear` of
the canvas's own framebuffer, which every paint makes first (`paint-worker.js` `paint`, with or without a frame), not
by `placePass`'s `drawArrays`, which a slice shown before its frame lands does not make;
`load.js` asks for them over a `BroadcastChannel` only after each phase's watch, and keeps those in its span.

**Arms**, each once a round per runtime, in the order `random.Random(20261226 + int(f"{round}{runtime index}"))`, 3
rounds; the phase order `random.Random(20261225 + …)` as before:

* `empty`: `lab/viewer-shell/empty.html`, no script of the page, no view worker;
* `viewer`: `/client/viewer/index.html?preset=on-demand&client=app`, the `dbts_a1` demo series, `LINK=scheme`;
* `still`: the same viewer in a second shell app whose `paints.js` has `STILL = true`: the place pass's `clear` and
  `drawArrays` to the canvas are skipped, so no commit is scheduled; everything else (the asks, the decode, the
  upload and the window pass into its framebuffer object, the status line) runs as in `viewer`.

**Read**, per runtime, page and phase (one value a round, and the median of the rounds): the held share (`window`); the
loop's frames and their p95 gap; the paints and their p95 gap; the paints **superseded** (*derived*: a later paint lands
before the same next frame of the loop, so a picture waiting for the page's rendering update would never show it).

**Predictions.** P1 (the finding, again): `viewer` while scrolling has fewer frames and a larger p95 gap than `empty`.
P2 (T2): `still` while scrolling is within the empty page's spread, not the viewer's. P3 (T1): in `viewer` the paints'
p95 gap is below the loop's, and superseded paints are many. P2 fails: the loop slows without our paints, and the cause
is elsewhere in the scroll (layout, the asks, the decode). P3 fails: the paints themselves arrive at the loop's cadence.

**What decides.** Row 1 of the decision needs P2 to hold *and* the picture to follow the loop; by T1 a paint does not
wait for the loop, so P3 holding sends it to row 2 unless a phone shows otherwise. **What this run cannot see:** when a
paint is on the screen. The UI process's display is outside the page; a paint's stamp is when the worker drew it, not
when it showed. T1 is the reading for what the reader sees, and it is theory.

**Limits.** Simulators on a shared runner: behaviour and order only; no time here is a phone's. Scripted events: the
browser's touch handling is not in them. `still` removes the commit and the place pass's GPU work together.

## Setup runs

* **51877449786** at `62266fcde`, one round, iOS 26.2, 26.4, 26.5 (no iOS 27): every visit painted; the paints reach
  `load.js` over the `BroadcastChannel`; `still` ran its phases and showed 56–60 slices as `viewer` did. Only the
  paints with a frame were stamped then (4–83 a scroll phase against 56–60 slices shown), hence the amendment above.
  The empty page's loop on 26.5 ran 24–70 frames a scroll phase that round: the runner's spread is wide. Rows:
  [`lab/viewer-shell/runs/setup-51877449786/`](../../../lab/viewer-shell/runs/setup-51877449786/).

## Results (*measured*, 2026-12-26, behaviour only)

Protocol pushed at `62266fcde`, amended at `3535fcdcf`, both before the counted run: run **51883261759** at `3535fcdcf`,
`macos-26`, Xcode 26.6 (iOS SDK 26.5), iPhone 16 simulators on iOS 26.2, 26.4 and 26.5; no iOS 27 runtime on the
runner. 27 visits (3 rounds × 3 runtimes × 3 arms), every one painted, none missed. Raw rows:
[`lab/viewer-shell/runs/51883261759/`](../../../lab/viewer-shell/runs/51883261759/), read by `frames_read.py`
(`read.txt` there). Fixture: the `dbts_a1` demo series, `preset=on-demand`, the `app` client on the scheme; scripted
wheel and slider events every 16 ms; every scroll phase of `viewer` and `still` showed 56–59 slices.

Over the 18 scroll phases (2 phases × 3 rounds × 3 runtimes) of each page, and the 9 idle ones:

| page | idle: loop frames, p95 gap ms | scroll: loop frames | scroll: p95 gap ms | scroll: held share | scroll: paints a phase | superseded |
| --- | --- | --- | --- | --- | --- | --- |
| empty | 196–297, 21–67 | 160–300 | 18–101 | 0.01–0.03 | — | — |
| still | 180–298, 19–103 | 88–248 | 45–181 | 0.01–0.06 | 4–56 (none drawn) | 94 of 389 |
| viewer | 259–300, 17–48 | 80–261 | 30–205 | 0.03–0.16 | 4–64 | 102 of 486 |

Medians of the rounds per runtime are in `read.txt`'s second table: while scrolling, `viewer` 111–181 frames, `still`
116–187, `empty` 226–300. Paired in the same round, runtime and phase, `viewer` minus `still` is −95 to +158 frames
(ten below zero, eight above, the middle two −8 and +10); `empty` minus `still` is 0 to +194, never below zero.

**The predictions.** P1 held: the viewer's loop slows while scrolling (80–261 frames against 160–300). P2 **refuted**:
`still`, whose paints never reach the canvas, slows as much as `viewer`. P3 failed as worded: a paint's p95 gap is
404–2279 ms against the loop's 60–137 ms (the medians), because the view worker paints 4–64 times a 5 s scroll phase,
not because a paint waits for the loop; the superseded paints are a like share in both (94 of 389 in `still`, 102 of 486 in `viewer`).

## Verdict, and its scope

* **Our paints do not slow the page's frame loop.** With every paint kept off the canvas, so that no commit reaches the
  placeholder or the UI process, the loop slows as much as with them: the slowdown comes with the scroll itself, from
  something `still` keeps (the input, the status line's layout, the asks, the decode, the upload), not from the picture.
* **The picture does not wait for that loop** (*theory*, §Theory: a commit goes from the worker to the UI process
  directly), and in this fixture it changes far less often than the loop ticks (4–64 paints a phase against 80–261
  frames), so the loop's slowdown is not what a reader would see in the picture. When a paint reaches the screen is not
  measured here.
* **Nothing to change in the viewer**: the decision's second row. What a reader sees is owed to the phone row, which reads
  the loop's frame gaps beside the paints, with a finger's scroll.

Scope: three iOS 26 simulators on one shared Mac runner, the Mac's processor; scripted events; one series, on demand;
the runner's spread is wide (the empty page's p95 gap 18–101 ms). No time here is a phone's.

## For the owner, in plain words

The earlier test noticed that while our viewer scrolls on the iPhone simulator, the page's own screen-refresh rhythm
slows down, although the page is not busy. The question was whether our drawing of the picture causes it, and whether
the picture itself stutters with it. We ran the viewer twice side by side, once normally and once with every drawing of
the picture switched off, plus a blank page. The rhythm slowed just as much with the drawing switched off, so our
drawing is not the cause; the slowdown comes with scrolling the page itself. And by WebKit's own code, the picture is
handed straight from our background worker to the part of iOS that puts it on screen, without waiting for that rhythm.
So there is nothing to fix in the viewer. These are simulator results; how smooth it looks on a real phone is for the
phone test to measure.
