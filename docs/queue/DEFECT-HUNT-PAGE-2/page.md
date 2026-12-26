# DEFECT-HUNT-PAGE-2: the page at gather 13, read for defects

Read 2026-12-26 at `claude/release-gather-13` `f85ee6319` (PR 999): `client/` but `client/native/` and the app's shells.
First the client findings of 12-22 (`docs/queue/DEFECT-HUNT/page.md`), so that none is found twice; then what changed since
(`git diff aa8e4958e...f85ee6319 -- client/`), then what those changes touch. Two subagents read in worktrees, one the transport
(`client/transport/`), one the view, paint, viewer, decode and telemetry; every test they wrote was run again here on the
branch and seen failing under `DEFECTS=1`, and passing without it.

**A defect counts only with a failing test.** Each is on `claude/defect-hunt-page-2` `ec0c3786c` (tests `6ce69a7e6`,
`c4b3ecb00`; line doc `ec0c3786c`), gated by `process.env.DEFECTS`, so the gate stays green until its fix lands. For each,
the smallest fix was applied, the test seen passing with its suite green, and the fix reverted; T1's and T3's fixes were
applied again here and their failures went (measured). **No fix here** (the brief): the review appends the fix rows.

## The 12-22 findings at `f85ee6319`

* C1 (cache writes never woken after a failure): closed, `fail()` calls `wakeIfQuiet()` (`downloader.js:117`), read.
* C2, C3 (and its late-picture follow-up): closed by PR 621, merged (`downloader.js:788`, `controller.js:179`).
* C4 (a lost whole named n+i): closed, `i: i % this.#n` (`controller.js:488`, `:493`).
* Suspicions: `lastPainted` before the paint: does not stand (each throw before the upload repeats on the retry; the restore
  resets it). WebGL context never restored: fixed (`webglcontextrestored`, `prepare()`). `errors` growing in an outage: stands,
  low (`controller.js:487-489`, one per retry period; also one per cine tick while the context is lost, `:279`). htj2k
  previous pixels: narrowed (a throw is caught, `htj2k.js:57-64`; a silent short decode only meets the length check, untested
  without the WASM build). `#wait`'s timers on close: stand, harmless (each fires once and fails cleanly). `consumer.js`
  `telemetry()` unsettled when the worker dies without "closed": stands (`consumer.js:208-213`, no deadline). A stream cut
  mid-run failed as refused: stands, narrower: over the WebSocket the close is now heard first and the run resumes; over
  WebTransport a stream that ends cleanly mid-envelope with the session open still fails the run whole as refused
  (`frame-session.ts:206`, `downloader.js:596-598`).

## Confirmed, worst first

| id | where | what goes wrong, and for whom | test (fails under `DEFECTS=1` with) | smallest fix |
| --- | --- | --- | --- | --- |
| **T1** must-fix | `client/transport/downloader.js:698` (`resume`) | Two dials at once. The session has closed and a command's `live()` dial is under way (`connect`, `:1014`); a network `change` runs `lost(true)` and `resume`, which sets `dialling = null` and dials a second session beside the first. One of the two sessions is never closed. A phone at a network switch. | `downloader.test.mjs` `aChangeDuringACommandsDialDialsNoSecond`: `one dial at a time: 2 were under way at once (3 dials)`; `sessions 2,3 are open` | Drop `dialling = null` in `resume`, so it joins the dial under way (a joined dial's opening-fill callbacks carry the old epoch: that run is re-served by the stall, not at once). |
| **T3** must-fix (a paired view with groups longer than 1) | `downloader.js:871` | A failed exact frame not on a multiple of the view's group length is taken for a broken chain and its decoder replaced; the exact decoder is not in `decoders`, so it is terminated and never respawned. Nothing is failed to the page: its wait, which has no timer, never ends, nor does any later exact ask. | `aFailedExactFrameIsFailedNotStranded`: `the failed exact frame 11 is failed to the consumer (undefined), its decoder kept (terminated: true)` | `d !== exact?.decoder &&` before the chain test. |
| **T4** should-fix | `downloader.js:744-753` with `:814`, `:819` | An exact decoder that crashes or passes its 10 s decode deadline is terminated by `replace` and not respawned: the frame it held is never answered and later exact frames go to the dead worker. A wait with nothing that ends it. | `aCrashedExactDecoderIsReplaced`: `the exact frame the crash took is answered ([])`; `dead:10,11` | About 8 lines: keep the exact decoder's init and the indices it holds; in `replace`, for the exact decoder, respawn from that init and fail each held index as lost. |
| **T2** should-fix | `downloader.js:1031-1040` with `connect` `:1014` | The first dial is refused; during its `redialMs` wait an `ask` or `want` dials through `live()` and opens S2; the first dial's next try opens S3, adopts it and leaves S2 open. A session held open on the server for nothing. | `aCommandsSessionDuringTheFirstDialsWaitIsTheOne`: `3 dials, sessions 2,3 left open` | `if (session && !session.stats().closed) return;` at the top of `connect()`. |
| **P1** low | `client/viewer/screen.js:36-38` | A paint tried while the WebGL context was lost (`"worker: paint: the WebGL2 context was lost"`, `controller.js:279`) stays on the status line after the restore and the repaint: only `"worker: painter: "` errors are cleared. A phone reader back from the background. | `screen.test.mjs` "a paint tried while the context was lost…": `a paint failed during the loss still stands after the restore` | `/^worker: paint(er)?: /.test(e)` for the `startsWith`. |
| **P2** low | `client/paint/paint-worker.js:211-215`, `client/view/view-worker.js:196` | A context lost at start and given back never names its renderer: the status line reads `renderer the WebGL2 context was lost`, and the telemetry report's `device.renderer` reads `hardware` whatever the GPU, so a software renderer is misreported. | `paint-worker.test.mjs`, the lost-then-restored block: `the restored context's renderer is never named` | `onRestored(rendererName())`, and the view worker emits `renderer` before `restored` (that half untested). |

Nothing found painted a frame for the wrong place, or showed a lossy, level or preview picture without its mark.

## Suspicions, not proven

* `downloader.js:637`: while a command's `live()` dial is pending on a closed session, a `watch()` past `quietMs` runs
  `lost(true)`: a slow dial moves the page to the WebSocket and opens T1's race.
* `downloader.js:699-712`: `resume` re-dials every `redialMs` without end while anything is owed, failing nothing to the page.
* `downloader.js:1098`: `telemetry` awaits `session.link()` (getStats) with no deadline.
* `downloader.js:104-107`: `sleepUnlessNetwork` keeps one global resolver; two sleeps would share a wake (they do not overlap today).
* `controller.js:262`: on a level series, the current slice's whole refused before its level picture arrives leaves the
  previous slice's picture under the new slice's number until the level picture lands (a probe showed it; transient).
* `viewer.js:222`: the opening `showFrame` on demand sends a `step` with no step recorded, which can pair with a step taken while connecting.
* `client/telemetry/tap.ts:151`: `readCosts` grows one entry per media read (the lab recorder only).

## Fixtures and limits

Node 22 unit and module suites with their stand-ins: the downloader's fake transport and hand-driven decoders, the
controller's rig, the paint worker's fake WebGL2 context, the screen's status rig. No browser, no network, no phone; a phone's
suspension was read and modelled by its effects (a lost context, a closed session, a network `change`), not run. Read, not
exhausted: `client/native/`, the app's shells, `client/contract/`, the WASM sources. The TS session tests ran from source
(`bun client/transport/ts/test/run.ts`, `node --experimental-strip-types client/telemetry/test/run.ts`: both pass);
`client/telemetry/test/session.ts` did not run (syntax Node's stripping refuses).

Gate: `scripts/gate.sh --quick` stops at its prerequisites (`client/transport/wasm/pkg/` not built; not installed, procedure
step 6): `gate.log`. Ran instead: the 30 node suites the gate lists from `htj2k.test.mjs` to `clock.test.mjs`, all exit 0 on
`ec0c3786c`; `scripts/comment_budget.sh` ok; the line doc 12 272 bytes, under 12 288. CI did not run: the draft PR is into
`claude/release-gather-13`, not `claude/release-v0`.

## For the owner

The page's network code can, at a network switch on a phone, open two connections at once and leave one open (T1), and an
early refused connection can do the same (T2): the server holds a session nobody uses. On a paired view (exact frames beside
the fast ones), one failed or crashed exact decode silently stops every later exact frame from arriving, and the reader waits
for nothing (T3, T4). The two others only leave a stale message on the status line or misname the graphics chip after the
phone gives the page its drawing context back. No picture was found painted in the wrong place or marked exact when it is
not. The review appends fix rows for T1 to T4; nothing is asked of you.
