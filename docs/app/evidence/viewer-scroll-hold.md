# What holds our viewer's main thread while a reader scrolls on iOS: the viewer's code or WebKit's?

Pre-registered 2026-12-25 by the session that builds the tools (one session: no separate advocate; the review is blind).
Found in [`leanest-link-on-the-iphone.md`](leanest-link-on-the-iphone.md) §Results 3 (run 51834414809): on the iOS 26.2,
26.4 and 26.5 simulators the product's viewer on the app's scheme held its main thread 0.71–0.99 of each 5 s of scripted
scroll, 0.19–0.68 at rest with nothing received, with gaps up to 476 ms; no empty page was run beside it. On iOS every
frame of every link waits for that thread (same page, §Results 1).

## The decision

| outcome | leads to |
| --- | --- |
| the page's own callbacks start in most of the viewer's held time, and the empty page holds far less | the largest callback is named at its line and removed in its simplest form; a second run gives the hold before and after, interleaved |
| the empty page holds about as much as the viewer, or the viewer's held time has no callback of the page in it | nothing to fix in the viewer: the hold is WebKit's on the simulator, and a phone row owes it |

## Theory, before the run

* The viewer paints in a worker (`client/paint/painter.js` `transferControlToOffscreen`); its main thread runs the input
  handlers (`viewer.js` `wheel`, `slider.js` `oninput`: each calls `show`, which posts to the view worker and rewrites the
  status line, `status()`), and the view worker's events (`viewEvents`: `progress`, `shown`, each calling `status()`).
  At rest none of these runs but a `progress` event; no timer or frame loop of the page runs on the main thread (`strip.js`
  only under `?strip=1`, the telemetry poll only with telemetry on). *Predicted:* at rest the viewer holds as little as
  the empty page; while scrolling, its own callbacks start in most held gaps.
* *Amended after the first setup run.* The probe's loop may time WebKit's message ports, not the main thread. WebKit's
  `Source/WebKit/WebProcess/WebCoreSupport/WebMessagePortChannelProvider.cpp` (`main` at `e3a486c029c5`, read
  2026-12-25; iOS 26's build is not known to match) sends each port's fetch of its messages to the networking process:
  "`protect(networkProcessConnection())->sendWithAsyncReply(Messages::NetworkConnectionToWebProcess::TakeAllMessagesForPort { port }, …`".
  If so, a `MessageChannel` turn waits on another process, and a gap may be a wait, not work. A message a window posts to
  itself is a task of the page's own process (*theory*, not read here). The run therefore times both loops.
* On the app's scheme a worker's fetch is answered through the page's main thread (WebKit's loader; §Results 1 of the
  finding). A frame received while scrolling then holds that thread with no callback of the page in it: that share is
  WebKit's, not the viewer's code.

## Protocol

**The tools**, on `claude/viewer-scroll-hold-fix` (from `claude/release-v0` with `claude/link-iphone-lean` at
`32e74ddc6` merged, for its `app` client and its load visit): `.github/workflows/viewer-scroll-hold.yml` on a push to
that branch, `macos-26`, the newest Xcode, every iOS 26 simulator runtime it has (iOS 27 if any), iPhone 16;
`lab/viewer-shell/ios/hold.sh`; read by `lab/viewer-shell/hold_read.py`.

**The load visit** of the finding, unchanged in what it drives (`lab/viewer-shell/load.js`: after the first paint,
`idle`, `wheel` and `slider`, 5 s each after 4 s of rest, in the order `random.Random(20261225 + round·10 + runtime
index)`; a `MessageChannel` loop's gaps over 4 ms kept whole). Added: each kept gap's start, and the page's callbacks.

**The page's callbacks.** `lab/viewer-shell/callbacks.js`, first in the head of every page of the run (the build's copy
of `client/viewer/index.html`, not the product's): it wraps every listener, `on…` handler, timer, frame callback and
observer that a script of the page's own origin registers, and logs each call's start and length. `load.js`, run by the
shell, registers its own with no frame of the origin, so the probe's loop is not logged. A gap is **the page's** when a
logged callback starts inside it, else **the engine's**; each kind's time is summed.

**Arms**, each once a round per runtime, in the order `random.Random(20261226 + round·10 + runtime index)`, 3 rounds; an
arm is a page under a probe (*amended after the first setup run*: the probe `channel`, the finding's `MessageChannel`
loop, or `window`, the same loop of messages the window posts to itself; `--probe` to the shell):

* `empty`: `lab/viewer-shell/empty.html` on the same scheme, the elements `load.js` drives and no script of the page;
* `viewer`: `/client/viewer/index.html?preset=on-demand&client=app`, the `dbts_a1` demo series, `LINK=scheme`;
* `before` (the second run only): the same viewer at the commit named `[before <commit>]` in the push's message, its
  `client/` from that commit, in a second shell app installed beside the first.

**Read**, per runtime, page, probe and phase (one value a round, and the median of the rounds): the held share; the
page's JS share (its callbacks' own time over the span, *amended after the first setup run*: callbacks every 16 ms start
in nearly every gap, so the gaps' split bounds nothing); the gaps holding a callback; the mean wait of a task posted at a random moment (Σ g² / 2·span, *derived*); the longest gap; gaps
over 50 ms; the page's JS time by kind.

**Predictions** (*theory*). P1: at rest, the viewer's held share is within 0.1 of the empty page's. P2: while scrolling,
the viewer's held share exceeds the empty page's by more than 0.2. P3: of that excess, the page's share is most. P4 (*amended
after the first setup run*): under `window` the empty page at rest holds under 0.05; if it holds as much as under
`channel`, the loop's gaps are not the ports'. P1
fails: something runs at rest that the theory above misses. P3 fails: the hold is WebKit's work for the viewer (its
loader or its paint), and the fix, if any, is not in a callback.

**Limits.** Simulators on a shared runner: behaviour and order only; no time here is a phone's. Scripted events: the
browser's touch handling is not in them. A gap holding a callback is all given to the page even if the engine's work
fills part of it, so the page's share is an upper bound. Microtasks a callback starts are inside its gap, not its length.

## Setup runs

* **51851448809** at `f1331fda4`, one round, `channel` only, iOS 26.2, 26.4, 26.5 (no iOS 27): every visit painted. The
  empty page held 0.21–0.56 at rest and 0.13–0.60 under scripted input; the viewer's callbacks ran 0.7–2.1 % of each
  scroll phase (36–106 ms of 5 s) yet started in most gaps; on 26.4 and 26.5 no frame was received during the wheel
  phase (its status line's count unchanged). Hence the `window` probe and the JS share above. Rows:
  [`lab/viewer-shell/runs/setup-51851448809/`](../../../lab/viewer-shell/runs/setup-51851448809/).

* **51855938851** at `351fe722f`, one round, both probes, the same runtimes: every visit painted. Under `window`
  the empty page held 0.01–0.02 in every phase; under `channel` 0.10–0.81. The viewer under `window`: 0.01–0.02 at
  rest, 0.04–0.10 while scrolling. No protocol change; `load.js` makes its channel only under `channel` before the
  counted run. Rows: [`lab/viewer-shell/runs/setup-51855938851/`](../../../lab/viewer-shell/runs/setup-51855938851/).

## Results

## For the owner, in plain words
