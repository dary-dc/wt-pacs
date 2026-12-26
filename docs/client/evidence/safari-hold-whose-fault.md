# Does Safari hold a worker's WebGL canvas with none of our code in the page?

Pre-registered 2026-12-26 by the session that runs it; §1–§3 are pushed before the first counted run, and the run cites
their commit.

## 1. The decision

[`where-safari-holds-the-asks.md`](where-safari-holds-the-asks.md) §14 (4) found no fault of ours in WebKit's source
or the stacks, but every arm that held there (§8, §10, §13, §15, §17) painted with `client/paint/paint-worker.js`, most
with `beat.js` beside it. No page without our code was run.

* **It holds** without our code: the fault is WebKit's; §6 drafts a report (not filed: the owner's), and the way round it
  is chosen among the documented ones (the documented ways are another question's page).
* **It does not hold**: something of ours starts it; it is found by adding our pieces to the smallest page one at a
  time and taking each away from the control (the brief's list, §5 if needed), and corrected; PR 796's hand-off is then
  not needed.

## 2. The pages

Each without a line of ours, served by Python's own `http.server` (no header of ours: no cross-origin isolation, no
policy); the headers each page was served with are kept in the rows (`headers.txt`).

* **(a) the smallest page**: [`lab/safari-hold-whose-fault/smallest.html`](../../../lab/safari-hold-whose-fault/smallest.html)
  and its worker. The page transfers a 512 × 512 canvas to a classic worker; the worker takes a WebGL2 context with the
  default attributes and, on each step, clears it in a new colour and answers. Painting outside an animation frame, as
  ours does, the frame committed at the task's end. The page's own timer drives it: a first clear, then seven 500 ms
  apart, the same schedule as §15's driver. Its only instrument is the reply times, printed on the page.
* **(b) three.js's own example**, unmodified: `examples/webgl_worker_offscreencanvas.html` at tag `r188`
  (`ef8cc6431ec0caea30aa9326dcf5d55d83f77391`, version 0.188.0), cloned on the runner with only its files (the
  page, `build/`, `examples/jsm/offscreen/`, `main.css`, the one texture it loads). Its worker renders 100 spheres with
  `WebGLRenderer` in the worker's `requestAnimationFrame`, on a transferred canvas, beside a WebGL canvas on the page's
  thread.
* **(c) a WebKit layout test of a worker's WebGL**: **none found, not run.** Searched 2026-12-26 at WebKit `main`
  `f86dfb23a30327aadf8a757f3dcbfe9e4dfe4ce5` (cloned without blobs): of 328,007 paths under `LayoutTests`, the 325
  whose path names `offscreen` (not counting `-expected` files and the 2D drawing folders of the imported WPT canvas
  tests) were read for `transferControlToOffscreen`, `Worker(` and `webgl`. The worker tests that show a transferred
  canvas (`fast/canvas/offscreen-worker-*`, through `resources/offscreen-worker-frames.js`) take a 2D context; those
  that show WebGL on a transferred canvas (`fast/canvas/offscreen-webgl-*`, through
  `resources/offscreen-webgl-frames.js`) draw on the page's thread; the WebGL conformance tests' `offscreencanvas`
  workers make an `OffscreenCanvas` and show none. A test outside paths naming `offscreen` is not excluded.

**The positive control**: §15's `transferred` arm (the stand-in, the product's painter of then), from the tree at
`54f0ec0934d07485491a3f2b6c0b860569c86563`, served by that tree's own `server/dev-server.py` as in §15. Not this branch's
painter, which carries PR 796's hand-off.

## 3. The run

`lab/safari-hold-whose-fault/run.sh --rounds 3 --seed 1226`, workflow `safari-hold-whose-fault.yml`, on GitHub's
`macos-26` and `macos-15` images (§15's), each image its own run. Arms `transferred`, `smallest`, `three` in Safari,
`smallest` and `three` in Chrome, 3 rounds each, in one order shuffled with the seed. Each round a new WebDriver session:

* `transferred` and `smallest`: the first step, 1 s, seven steps 500 ms apart, then 30 s watched; then the page's events
  and one element screenshot of the canvas.
* `three`: loaded, 3 s, two screenshots of the worker's canvas; 30 s watched; two more.
* In every Safari round, during the watch, `held_stacks.sh` samples Safari's GPU and web content processes for 4 s
  (§15's), and after the round the WebKit log's lines since the round began are kept (`log show --start`, so no round
  holds another's lines, §15's caveat).

**The reading** (`summary.py`, *pre-registered*): a round is **held** when its WebKit log names a failed
`FlushContextSync` or a GPU process that "became unresponsive", or a step is answered more than 5 s after it was sent
(or never). For `smallest` it is **shown** when the end screenshot's middle is within 48 levels per channel of step 7's
colour (128, 0, 255). For `three`, **moving** when more than 1% of sampled pixels differ by over 16 levels between
each pair of screenshots a second apart. A page's verdict on an image: **holds** if held in 2 or more of its 3 rounds;
**does not hold** if held in none, every step answered within 2 s (`three`: moving at both pairs) and, for `smallest`,
shown; else **unclear**. **Void** if the control held in fewer than 2 of its rounds on that image. The reader's test:
`summary_test.py`, 9 claims; 7 mutants of the reader (each threshold, the void rule, the log's two names, a missing
reply) each fail it. (*Corrected 2026-12-27*: a review's mutants showed the log's two names tested only together and
the 5 s line from neither side; `summary_test.py` now holds 11 claims, which catch those mutants too.)

*Predictions* (theory, from §14–§15: the hold is WebKit's read of a WebGL canvas for its placeholder commit, a
synchronous request the GPU process leaves unanswered):

* The control holds as in §15 (8 of 8 rounds there).
* **(a) holds**, as the control: its commit takes the same path (`scheduleCommitToPlaceholderCanvas` →
  `surfaceBufferToImageBuffer` → `flushDrawingContext`), with no piece of ours in it. **Refuted** (the fault is then
  likely ours) if it does not hold in any round while the control holds.
* **(b)** not predicted by the source: it commits from the worker's animation frame, which may take another path or
  another timing. Reported as found; a hold there would widen the verdict past our pattern of painting.
* Chrome: no hold in any arm.

**If (a) or (b) does not hold**, §5 adds ours to (a) one piece at a time and takes each from the control alone, the
brief's list, pre-registered before that run. **If they hold**, §5 runs the same pages on every Safari the runners
offer (each macOS image, Safari Technology Preview, the iOS simulators), to say since which version.

*Fixtures and limits*: GitHub's macOS virtual machines and their virtual GPU; no real Apple device; Safari driven by
`safaridriver`; a screenshot read by WebDriver, which earlier rows found shows a worker's WebGL canvas
(`lab/safari-draws/probe.html`).

## 4. Result, run 51989198761

Rig `4c5a21888` (the protocol at `4b00dfce7`), 2026-12-26 18:22–18:34 UTC, `macos-26` (26.7.3) and `macos-15` (15.8.3),
both arm64; Safari 27.2 (21625.2.8.18.4 on `macos-26`, 20625.2.8.18.4 on `macos-15`; *corrected 2026-12-27*: this gave
the second for both); Chrome 159.0.8154.59; 15 rounds an image, one void (`macos-15`
`smallest` order 0: `safaridriver` timed out creating the session). *Measured*, rows
[`lab/safari-hold-whose-fault/rows/run-1/`](../../../lab/safari-hold-whose-fault/rows/run-1/): `rounds.jsonl`,
`summary.txt`, `headers.txt`, `where.txt`, each Safari round's `stacks/<arm>-<order>-log.txt` and `stacks-summary.txt`
per image; the full `spindump`s only in the run's artifacts. Delays are from each step's send.

| arm | `macos-26` | `macos-15` | steps 2–7 answered | WebKit log in the round |
|---|---|---|---|---|
| `transferred` (control) | held 3 of 3 | held 3 of 3 | 12.1–14.6 s late, every round | a failed `FlushContextSync`, the GPU process terminated, 6 of 6 |
| `smallest` (a) | held 3 of 3 | held 2 of 2 | 13.0–15.0 s late, every round | the same, 5 of 5 |
| `three` (b) | held 3 of 3 | held 3 of 3 | (no steps) | the same, 2 or 3 times a round, 6 of 6 (on `macos-26` counted by `rounds.py` from the uncut log, `rounds.jsonl`: the kept log is 400 lines of the refused IOSurface below and nothing else) |
| Chrome `smallest`, `three` | 0 of 6 | 0 of 6 | `smallest` within 0.19 s | (not read) |

**Verdict, as pre-registered: (a) holds and (b) holds on both images.** The control held in every round, so neither image
is void.

* **The fault is not ours.** A page with no line of ours, served by Python's own server with no header of ours, a worker
  clearing a transferred WebGL2 canvas outside any animation frame, holds exactly as the stand-in does: steps 0 and 1
  answered at once, step 2 about 14.5 s after it was sent, the five after it queued behind it, the context lost once.
  three.js's own example, unmodified, painting from the worker's `requestAnimationFrame`, holds as well, so painting
  outside an animation frame is not the cause.
* **The same call holds, in the same place.** In 9 of the 11 held rounds of (a) and (b), each counted by its own 4 s sample
  (every `smallest` round, 4 of 6 `three` rounds; in `macos-15`'s `three` 3 and `macos-26`'s `three` 13 the sample, taken
  at a fixed time, found the worker's thread elsewhere; *corrected 2026-12-27*: this said no worker thread), the worker's
  thread waits in
  `OffscreenCanvas::scheduleCommitToPlaceholderCanvas` → `WebGLRenderingContextBase::surfaceBufferToImageBuffer` →
  `RemoteImageBufferProxy::flushDrawingContext` → `semaphore_timedwait_trap`, "blocked by semaphore owned by
  com.apple.WebKit.GPU", as §15 found for the stand-in. A sample can hold an earlier round's process still alive: `three` 14's found `three` 13's
  (pid 14414 on `macos-15`, 15659 on `macos-26`) beside its own, so counted for that process's own round it is 10 of 11.
  The log, each held round: "RemoteGraphicsContextProxy::sendSync -
  failed, name:RemoteImageBuffer_FlushContextSync, error:FailedToAcquireReplyBufferSpan", then within 3 ms
  "GPUProcessProxy::didBecomeUnresponsive: GPUProcess with PID … became unresponsive, terminating it".
* **Not read: the screen.** Safari's WebDriver screenshots of a canvas are blank on these runners whatever draws it (as
  [`safari-draws-the-release.md`](safari-draws-the-release.md) found with its probe, 2D included), so "shown" and "moving"
  are read in Chrome only; Safari's verdict rests on the log and, for (a) and the control, the reply times, both
  pre-registered. Chrome's screenshots showed the last colour and moving spheres in every round.
* **Also in every round's log, the control's included: the web content process refused an IOSurface** ("IOSurface
  creation failed. IOSurface open failed: e00002e2 (likely sandbox violation)"; on `macos-26` forwarded through Safari's
  process, two lines a refusal). Not read before 2026-12-27; *measured*, lines in each round's kept log
  (`surface_refusals.py`, 4 claims, each mutant of it caught; rows `rows/surface-refusals.txt`):

  | arm | `macos-15` | `macos-26` |
  |---|---|---|
  | `transferred` (control) | 3–4 a round, 3 of 3 | 16, 3 of 3 |
  | `smallest` (a) | 15–19, 2 of 2 | 88–146, 3 of 3 |
  | `three` (b) | 4–5, 3 of 3 | 400 a round, the kept log's limit, 3 of 3 |

  §5.1 weighs what it can mean.
* *Scope*: Safari 27.2 on two macOS virtual machines and their virtual GPU; not a real Apple GPU, not an iPhone.

## 5. Since which Safari (pre-registered 2026-12-26, by the session that runs it, before the run)

*Decision*: §4 found the hold without our code on Safari 27.2; whether every Safari the runners offer holds the same
way says whether it is one release's fault or a standing one, and whether the iPhone's Safari (simulated) shares it.

**The run**, workflow `safari-hold-whose-fault.yml` as changed for this section, one push:

* **macOS, through WebDriver, §3's protocol unchanged** (`run.sh`, the control included, 3 rounds an arm, seed 1226):
  Safari on `macos-15-intel` (x86_64) and on `macos-14` if GitHub still offers it; Safari Technology Preview, installed by
  Homebrew's cask, on `macos-26` and `macos-15`, driven by its own `safaridriver`. The WebKit log's predicate now
  takes every process whose name begins "Safari", so that the Technology Preview's own lines are kept.
* **iOS simulators** (`ios.sh`): on `macos-26` and `macos-15`, every available iOS runtime, each on the first iPhone it
  supports. No WebDriver: each round opens the page in a new mobile Safari with `simctl openurl` (the smallest page with
  `?auto`, which starts the same schedule 3 s after it loads) and reads **the simulator's own screen** every 2 s for 40 s
  (`simctl io screenshot`), then the WebKit log since the round began. 3 rounds a page, in an order shuffled with
  seed 1226, Safari ended after each.

**The reading** (`ios_summary.py`, *pre-registered*; `ios_summary_test.py`, 8 claims, 9 mutants each caught): a round
is **held** when its log names a failed `FlushContextSync` or a GPU process that "became unresponsive". For the smallest
page, the step whose colour covers the most of the screen (5% at least, 48 levels per channel) is read from each shot:
**shown** when the last shot shows step 7's, **prompt** when it is on screen within 12 s of the page's opening and
still at the end. For three.js, **moving** when over 1% of the screen's right half (the worker's canvas) changes between
the second and third shots and between the last two. The verdict per runtime and per macOS Safari is §3's, with no
control on iOS: **holds** if held in 2 or more of 3 rounds; **does not hold** if held in none and every round prompt
(and, for the smallest page, shown); else **unclear**.

*Predictions* (theory): every Safari from the version that brought a worker's WebGL `OffscreenCanvas` (17.0, by the
three.js page's own check) holds, if the cause is the placeholder commit's synchronous read (§15), which the source has
carried since; the iOS simulator holds too if it runs WebKit's GPU process as macOS does (not read here: its log will
show it or not). A Safari that does not hold bounds the fault to a version range; a simulator screen that shows step 7's
colour promptly while the log is clean refutes the iPhone's share of it, within the simulator.

*Fixtures and limits*: §3's; the simulators run on the runners' virtual GPU, so a simulator's verdict is behaviour, not
an iPhone's. The Technology Preview installed is whatever its cask names on the day (its version is kept in `where.txt`).

### 5.1 Result on macOS, run 51991200542

Rig `fab25a689` (the protocol at `528c05043`), 2026-12-26 18:40–19:05 UTC. *Measured*, rows
[`lab/safari-hold-whose-fault/rows/run-2/`](../../../lab/safari-hold-whose-fault/rows/run-2/).

| Safari | image | control `transferred` | `smallest` | `three` |
|---|---|---|---|---|
| **Technology Preview 27.0** (21627.1.9.19.2) | `macos-26` | **no hold**, 3 of 3: steps answered within 0.9 s | **no hold**, 3 of 3: within 0.02 s | **no hold**, 3 of 3: no failed flush logged |
| 27.2 (20625.2.8.18.4) | `macos-15-intel` (x86_64) | void, 3 of 3: the worker not ready in 30 s | context lost 8 ms after it was made, every round | nothing logged; Chrome's WebGL is absent there too |
| — | `macos-14` | not offered: "The configuration 'macos-14-arm64-us-default' is not supported" | | |
| Technology Preview | `macos-15` | not installed: "This cask does not run on macOS versions older than Tahoe" | | |

* **Safari Technology Preview 27.0 does not hold, in any arm, our stand-in's included.** By the pre-registered rule its
  verdicts are *void* (the control did not hold), a rule written for a control expected to hold; read as found, the
  newer WebKit (21627.1, beside Safari 27.2's 21625.2 on the same image) answered every step of all nine Safari rounds
  within 0.9 s and logged no failed `FlushContextSync` and no unresponsive GPU process. That points to **a fix already
  made in WebKit after Safari 27.2's branch** (*derived*, not read in WebKit's history here). Three cautions: the
  Technology Preview runs its own GPU process build and settings, so a different default could explain it as well as a
  fix; and its screenshots, like Safari's, are blank on the runner, so "shown" is unread (two of three `smallest` rounds
  read not shown for that reason alone); and its control answered later at each step, steps 2–7 from 0.04 to 0.33 s,
  0.15 to 0.88 s and 0.13 to 0.71 s in its three rounds, within §3's 2 s but growing (*measured*).
* **A rival to "a fix after 27.2"** (*corrected 2026-12-27*: this page first gave the fix alone). In the same kept logs
  (§4's last bullet; `rows/surface-refusals.txt`, and §17 of the earlier page for its hand-offs):

  | Safari, image, arms | refused IOSurface lines a round | held |
  |---|---|---|
  | 27.2, `macos-15` and `macos-26`, §4's (a), (b) and control | 3 to 400, every round | 17 of 17 |
  | Technology Preview 27.0, `macos-26`, all three | 0, in rounds whose web content process logged 2–5 lines (forwarded) | 0 of 9 |
  | 27.2, `macos-15-intel`, all three (no WebGL there) | 0 | void |
  | 27.2, `macos-15` and `macos-26`, `bitmap` and `worker-bitmap` of [`where-safari-holds-the-asks.md`](where-safari-holds-the-asks.md) §17 | 1–12, every round | 0 of 8 |
  | 27.2, the same rounds' `transferred` | 2–16 | 4 of 4 |

  So on these machines Safari 27.2's web content process is refused IOSurfaces and the Technology Preview's is not, and
  the Technology Preview does not hold. *Theory*, two readings the rows do not separate: (i) WebKit changed the held
  read after 27.2's branch, and the refusal is a separate difference; (ii) the hold needs a condition of the virtual
  machine that refuses 27.2's surfaces, which the Technology Preview's sandbox or GPU process does not meet, so a real Mac
  would not hold on 27.2 either. The §17 rows bound (ii): the refusal is logged in rounds that did not hold, so it is
  not enough to hold (*measured*); whether it is needed is not shown. What decides: Safari 27.2 on a machine where its
  web content process is not refused a surface (a real Mac), or the Technology Preview where it is; neither is offered
  by the runners. Until then "a fix after 27.2" is one of two readings, not the finding. The hand-off rows of
  [`bitmap-hand-off.md`](bitmap-hand-off.md) keep no WebKit log, so they add nothing here.
* **`macos-15-intel` is void**: its virtual GPU gives no working WebGL (the context lost at birth in Safari; Chrome's
  WebGL2 absent, as `safari-draws-the-release.md` found).
* No older Safari is offered: both offered images carry Safari 27.2, so "since which version" is not answerable on
  GitHub's runners below 27.2.

### 5.2 The iOS rerun (amended 2026-12-26 before it, by the session that runs it)

The first iOS rounds (run 51991200542) read one round of each page on iOS 18.5 before `simctl openurl` timed out
(`NSPOSIXErrorDomain` 60) on both images, and `simctl io screenshot` took 3 to 60 s a shot, so §5's "every 2 s" and
"within 12 s" could not be met. In that one round the page's own text, on the simulator's screen, read every step
answered on schedule (step 7 at 3.00 s) with step 7's violet shown, and the log named no failed flush: one round, below
the verdict's two.

**Amended for the rerun**: Safari is launched once per new simulator before its rounds; an `openurl` that fails voids
its round, not the run. Four screenshots a round (two at once, two 25 s later). The smallest page with `?auto` reports its
own event log, 25 s after the first step, as a request to the static server, whose request log `ios.sh` reads
(`page.json`): **held** is then §3's, a step answered over 5 s after it was sent or a failed flush or unresponsive GPU
process logged; **prompt**, every step within 2 s and the last screenshot in step 7's colour; three.js's reading is
unchanged on its first and last pairs. Runtimes: the oldest and newest of each line the images hold (iOS 18.5 and 18.6
on `macos-15`; 26.0.1 and 26.5 on `macos-26`), each line its own job. *Amended again before its second run*: the first (run 51994213325) stopped after its first round on iOS 18.5, as `ios.sh` read a page report after a three.js round, which sends none (fixed); its `macos-26` runner held 26.2, 26.4.1 and 26.5 only, so 26.2 replaces 26.0.1. `ios_summary_test.py`: 10 claims, 10 mutants each
caught.

### 5.3 Result on the iOS simulators, runs 51994213325 and 51995717425

Rig `370a8c4c2` (amended at `6c0c39068`, then `370a8c4c2`), 2026-12-26 19:04–19:57 UTC; `macos-15` with Xcode 16.4,
`macos-26` with Xcode 26.6; iPhone 16 Pro (iOS 18) and iPhone 17 Pro (iOS 26) simulators. *Measured*, rows
[`lab/safari-hold-whose-fault/rows/run-3/`, `run-4/`](../../../lab/safari-hold-whose-fault/rows/run-4/), each
runtime's `summary.txt`; every screenshot kept for iOS 18.5, the last of each round for the others.

| runtime | `smallest` | `three` |
|---|---|---|
| iOS 18.5 | **does not hold**, 3 of 3: every step answered within 0.02 s of its send, step 7's violet on screen | **does not hold**, 3 of 3: the worker's half moving early and late |
| iOS 18.6 | **does not hold**, 3 of 3: within 0.02 s | **does not hold**, 3 of 3, the runner's `summary.txt` |
| iOS 26.2 | 1 round read: answered within 0.02 s, shown; then the simulator shut down ("Unable to lookup in current state: Shutdown") | void |
| iOS 26.5 | 2 rounds read (one a run): within 0.02 s, shown; the simulator shut down after the first three.js round | 1 round read: moving, the runner's `summary.txt` |

* **No simulator held in any of the 19 rounds read on four runtimes (15 in run 51995717425, the rest in the two before it; *corrected 2026-12-27*: this said 16), and no log named a failed flush or an unresponsive GPU
  process**, though each simulator ran WebKit's GPU process (its launch is in every round's log). By the pre-registered
  rule iOS 18.5 and 18.6 do not hold; 26.2 and 26.5 are *unclear* (fewer than 2 rounds a run). The two three.js
  readings marked the runner's cannot be recomputed from the committed rows, which keep only each round's last shot
  (the reader then voids them); run 51995717425's artifacts hold every shot.
* The screen was read, not only the page: in every `smallest` round read the simulator's own screenshot showed step 7's
  violet at the end.
* *Not read*: why the iOS 26 simulators shut down mid-run (once a three.js round or a Safari ended); an iPhone's GPU
  (the simulator draws through the Mac's, here a virtual one). So the simulators say only that iOS WebKit, as simulated,
  does not take the held path on these machines; they do not say an iPhone is spared.

## 6. A report ready to file (not filed: the owner's)

**Title**: A dedicated worker's WebGL2 `OffscreenCanvas`, transferred from a `<canvas>`, stalls the worker for 15 s at
its third frame; the GPU process is then killed as unresponsive and the context lost.

**Component**: Canvas (or WebGL). **Versions**: Safari 27.2 (20625.2.8.18.4 on macOS 15.8.3; 21625.2.8.18.4 on macOS
26.7.3), arm64 virtual machines (GitHub-hosted runners, virtual GPU). Not reproduced in Safari Technology Preview 27.0
(21627.1.9.19.2) on macOS 26.7.3, in the iOS 18.5 and 18.6 simulators, or in Chrome 159. On these machines every Safari
27.2 round, held or not, also logs the web content process refused an IOSurface (below), and no Technology Preview round
does; so the Technology Preview's clean rounds may reflect the machine as well as a change in WebKit, and a real Mac has
not been tried.

**Steps**: open `smallest.html` (below, with `smallest-worker.js` beside it, any static server, no special headers) and
press *run*: the worker clears the canvas in a new colour on each of eight messages, the first, then seven 500 ms apart.

**Expected**: each message answered at once, the canvas showing each colour.

**Actual**: the first two answered at once; the third answered about 14.5 s after it was sent, the rest queued behind
it; a `webglcontextlost` event on the `OffscreenCanvas`. 5 of 5 rounds on two machines.

**Log** (`log show`, each held round):

```
com.apple.WebKit.WebContent [com.apple.WebKit:RemoteLayerBuffers] RemoteGraphicsContextProxy::sendSync - failed, name:RemoteImageBuffer_FlushContextSync, error:FailedToAcquireReplyBufferSpan
Safari [com.apple.WebKit:Process] GPUProcessProxy::didBecomeUnresponsive: GPUProcess with PID … became unresponsive, terminating it
Safari [com.apple.WebKit:Process] GPUProcessProxy::gpuProcessExited: reason=Unresponsive
```

and in every Safari 27.2 round, those that do not hold included:

```
com.apple.WebKit.WebContent (IOSurface) IOSurface creation failed. IOSurface open failed: e00002e2  (likely sandbox violation)
```

**Stack** of the worker's thread during the stall (`spindump`), while the GPU process's "RemoteGraphicsContextGL work
queue" and "RemoteRenderingBackend work queue" threads sit idle in `semaphore_wait_trap`:

```
WebCore::WorkerDedicatedRunLoop::Task::performTask
WebCore::OffscreenCanvas::scheduleCommitToPlaceholderCanvas()::$_0
WebCore::WebGLRenderingContextBase::surfaceBufferToImageBuffer(SurfaceBuffer)
WebKit::RemoteImageBufferProxy::flushDrawingContext()
semaphore_timedwait_trap  (blocked by semaphore owned by com.apple.WebKit.GPU)
```

**Also**: three.js r188's own `webgl_worker_offscreencanvas.html`, unmodified, stalls the same way in the same frame
(6 of 6 rounds). Transferring each frame as an `ImageBitmap` to a `bitmaprenderer` context does not stall
(`where-safari-holds-the-asks.md` §10, §17).

**Attach**: `smallest.html`, `smallest-worker.js` (lab/safari-hold-whose-fault/, 45 lines together), one round's log and
`spindump` from run 51989198761's artifacts.

**The page for a borrowed browser**: small enough, two static files with no header needed and the reply times printed
on the page, to open by a link on any browser.

## 7. For the owner

**Verdict, with its scope.** The hold is WebKit's, not ours. On Safari 27.2, on both macOS runner images, a page with
no line of our code, served with no header of ours, holds exactly as our viewer does: a worker clearing a transferred
WebGL2 canvas stalls about 15 s at its third frame, in the same WebKit call, until Safari kills its GPU process; so does
three.js's own unmodified example, which paints in the worker's animation frame. Painting outside an animation frame,
our textures, our fences, our headers and `beat.js` are all absent from those pages, so none of them is the cause
(§4). Safari Technology Preview 27.0, a newer WebKit, held in no round, our own stand-in's included, which may
mean WebKit has already changed this after Safari 27.2, or that the hold needs something these machines do to Safari
27.2 alone: its web content process is refused graphics surfaces in every round and the Technology Preview's is not
(*theory*, two readings the rows do not separate; that refusal also comes in rounds that do not hold, so it is not
enough alone) (§5.1). The iOS 18.5
and 18.6 simulators do not hold; the iOS 26 simulators held in none of the few rounds they ran before shutting down
(§5.3). All of it on virtual machines with a virtual GPU; no real Mac or iPhone.

**In plain words.** We asked whether we were doing something wrong. We are not: the smallest page anyone could write
for this, and the most used 3D library's own example, freeze Safari the same way ours does. Apple's preview build did
not freeze, but on these test machines it also differs from today's Safari in another way (its graphics surfaces are not
refused), so we cannot yet say a future Safari is fixed, nor that a real Mac with today's Safari freezes: only a real Mac
would tell. Today's Safari 27.2 freezes on these machines.
So PR 796's hand-off is a way round a WebKit fault, not a correction of ours; whether it is the best documented way is
the other open question's (the documented ways' page), and whether it is needed at all on an iPhone is still unmeasured:
the simulators did not freeze, but they draw through the Mac's GPU, not an iPhone's.

**The owner's**: whether to file §6's report (with the two files and one round's log and stack attached); whether PR
796 is merged as a way round until a fixed Safari ships.
