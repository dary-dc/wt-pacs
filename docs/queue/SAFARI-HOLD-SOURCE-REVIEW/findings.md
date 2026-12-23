# SAFARI-HOLD-SOURCE-REVIEW: findings on PR 742 (2026-12-23)

Read: `claude/safari-hold-source` at `bdb6858bb` against its base `claude/safari-paint-hold` `33a0ae081`
(`where-safari-holds-the-asks.md` §14–§16, `docs/client/design.md`, `docs/lines/client.md`, the stand-in's `copied` arm,
`held_stacks.sh`, `stacks_summary.py`, rows `lab/redial-after-drop/rows/stacks-1/`). The reviewer wrote none of it.

## What was checked, and holds

* **Pre-registration.** §15 is in `54f0ec093` (13:05:22 UTC); run 51339378722 was created at 13:05:26 on that same commit
  (`head_sha`), so no counted round precedes the page. §15's text above *Result* is unchanged from `54f0ec093` to `bdb6858bb`.
* **Rows.** Both images' `handoff.jsonl` in the repository equal the run's artifacts byte for byte (macos-15 diffed; both
  downloaded). Every cell of §15's table recomputed from `handoff.txt`: `transferred` paints at 15.06–15.09 s, silence
  15.55–15.77 s, lost 15.09–15.77 s, restored within 0.63 s; `copied` 15.03–15.12 s, 15.58–15.96 s, restored within 0.04 s;
  `bitmap` silence 0.11–0.16 s; Chrome 0.24–0.56 s. All hold.
* **The log.** The `FlushContextSync … FailedToAcquireReplyBufferSpan` failure, the unresponsive GPU process and
  `reason=Unresponsive` are in every held round's log at 15.02 s from the round's first step (checked: macos-15 `copied-10`,
  13:15:42.383 → 13:15:57.407).
* **The stacks.** `stacks-summary.txt` shows the worker in `scheduleCommitToPlaceholderCanvas` →
  `surfaceBufferToImageBuffer` → `RemoteImageBufferProxy::flushDrawingContext`, blocked by the GPU process whose work
  queues are sampled; recounted from the full spindumps: both work queues in `semaphore_wait_trap` in every sample of
  every round on both images.
* **The source**, re-read at WebKit `d953bbedb` (its `Configurations/Version.xcconfig` is 625.2.8.18.4, the runners'
  21625.2.8.18.4) and `2c302603f` (626.1.17): `OffscreenCanvas.cpp:406,409,417`; `WebGLRenderingContextBase.cpp:797,807–810`
  and `878–885`; `RemoteImageBufferProxy.cpp:173,438`; `WebProcess.cpp:1565–1566`; `GPUProcessProxy.cpp:844–845`;
  `RemoteRenderingBackendProxy.cpp:111`, `RemoteGraphicsContextGLProxy.cpp:97,642–643` (7626); mac `TestExpectations`
  bug 296300 "[ Pass Timeout ]"; bugs 274301 and 296300's titles. Each says what §14 quotes.
* **(4) ours.** `client/paint/paint-worker.js:232` sets the size only when it changes; `client/view/view.js:25` makes the
  view worker from the page (not nested). As §14 says.
* Comment budget ok; `scripts/check_links.py` leaves the same 3 unresolved links as the base (none from this PR); the line
  doc is 12 283 bytes; the base is the target's tip, so the scratch merge is the branch itself.

## Blocker

**B1. The recommendation chooses a hand-off without its nearest rival, which the source read points to.** §16 recommends
building §11's bitmap hand-off, in which the page's thread receives every frame and shows it on a `bitmaprenderer` canvas
(the page's canvas no longer transferred). The variant that keeps the product's shape, the worker's own WebGL canvas
handing `transferToImageBitmap()` to a `bitmaprenderer` context on the **transferred** canvas in the same worker, was not
an arm. The source §14 read predicts it avoids the held read (*theory*): `transferToImageBitmap` has no
`flushDrawingContext` (`WebGLRenderingContextBase.cpp:878–885`), and the transferred canvas's commit then reads
`ImageBitmapRenderingContext::surfaceBufferToImageBuffer`, which returns its buffer with no flush
(`WebCore/html/canvas/ImageBitmapRenderingContext.cpp:110–120` at `d953bbedb`). What the source does not decide:
whether `setPlaceholderBuffer` with a buffer that has draws pending waits elsewhere. It is the brief's (4) "cheap change
that follows from the source", one arm in the existing stand-in, and it changes which build the owner is told to do: no
frame through the page's thread, `view.js` unchanged. By CLAUDE.md §Measurement ("choose between candidates so none loses
to its build") and §Reviews ("is any arm below its best"), the recommendation waits on it.

## Major

**M1. The brief's (3) second half is not done.** "How other public viewers put a worker's WebGL on screen in Safari" is
marked *not surveyed*. A short sourced survey (their own code or docs, quoted) either corroborates the hand-off chosen or
shows a third way.

## Minor (none blocks)

* **m1.** §15: "all 243 samples, 8 of 8 rounds": 243 is one round's count (macos-26 `transferred-8`); the held rounds have
  200–344 samples per thread, every one in `semaphore_wait_trap` (recounted from the artifacts). Say "every sample".
* **m2.** `held_stacks.sh log` keeps the last 75 s, longer than the gap between Safari rounds: `bitmap-11-log.txt` (both
  images) holds `copied-10`'s failure, and `copied-10`/`transferred-9` hold their predecessors'. "In the 4 `bitmap` rounds,
  none" holds only by the lines' times; say the attribution is by time, or cut each log at its round's start.
* **m3.** §14 (1): "each read makes a new buffer (`:907` and `:5691`)": `:907` is `didUpdateCanvasSizeProperties` (a size
  change, never in the stand-in); the per-frame reset is `:5691` in `prepareForDisplay`; with no new draw,
  `surfaceBufferToImageBuffer` returns the kept buffer with no flush (`:795–796`).
* **m4.** §14 (1): the commit's `prepareForDisplay()` is conditional (`if (m_context->compositingResultsNeedUpdating())`,
  `:404`); `:878–885` is `transferToImageBuffer`, which `transferToImageBitmap` reaches; say so.
* **m5.** The GPU-side files cited at *7626* exist at the runners' own `d953bbedb` (`RemoteRenderingBackendProxy.cpp:111`
  is the same line there): cite the runners' branch.
* **m6.** The error name is in the source: `FailedToAcquireReplyBufferSpan` (`Platform/IPC/StreamClientConnection.h:394` at
  `d953bbedb`) is returned when, after the message is written to the stream buffer and `wakeUpServer` called, no reply
  appears within the timeout. With the GPU process's stream queue idle, that narrows §15's "Not read" toward a request the
  GPU process never read (a missed wake-up among them), *theory*; worth one line.
* **m7.** macos-26 `transferred-8` is lost at 15.09 s while the worker's silence ends at 15.69 s: the loss precedes the
  worker's resume by 0.60 s. §14's "the loss 0–0.52 s after the worker resumes (§8)" should be qualified by §15's rows.
* **m8.** §15 was pre-registered by the session that ran it (its heading says so). The brief asked for the arm in the same
  row, so it stands; the 11-24 standing rule asks for a session that will not run it, noted only.
* **m9.** `docs/client/design.md` labels "waits on a flush … until WebKit's 15 s timeout kills that process" *measured*
  over §14–§15 (the 15 s constant is the source's, *theory*; the kill is measured), and its *Open* says "likely" where §16
  says "more plausible, not shown". `docs/lines/client.md`'s "a lost flush" names one of §15's three causes.

## Verdict

Not ready to merge: B1 (the recommendation's rival arm) and M1 go to SAFARI-HOLD-SOURCE-FIX, with m1–m9;
SAFARI-HOLD-SOURCE-FIX-REVIEW then reads them. The measurement and the source reading otherwise hold as written.
