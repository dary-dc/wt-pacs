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

## Results (*measured*, 2026-12-25, behaviour only)

Protocol pushed at `f1331fda4`, amended at `351fe722f`, both before the counted run: run **51860602448** at `4f6626fe5`,
`macos-26`, Xcode 26.6 (iOS SDK 26.5), iPhone 16 simulators on iOS 26.2, 26.4 and 26.5; no iOS 27 runtime on the runner.
36 visits (3 rounds × 3 runtimes × 4 arms), every one painted, none missed. Raw rows:
[`lab/viewer-shell/runs/51860602448/`](../../../lab/viewer-shell/runs/51860602448/), read by `hold_read.py` (`read.txt` there).
Fixture: the `dbts_a1` demo series, `preset=on-demand`, the `app` client on the scheme; scripted wheel and slider events
every 16 ms; the scroll phases showed 56–60 slices and received 0–31 frames.

Held share, median of 3 rounds (the range of the 9 rounds of the three runtimes in brackets), and the page's own JS share:

| page, phase | `channel` held | `window` held | page JS share | `window`: longest gap, gaps > 50 ms a phase |
| --- | --- | --- | --- | --- |
| empty, idle | 0.10, 0.36, 0.24 (0.02–0.59) | 0.01, 0.01, 0.01 | 0 | 13 ms, 0 |
| empty, wheel | 0.14, 0.17, 0.29 (0.11–0.51) | 0.01, 0.01, 0.01 | 0 | 12 ms, 0 |
| empty, slider | 0.17, 0.32, 0.40 (0.12–0.67) | 0.02, 0.01, 0.02 | 0 | 21 ms, 0 |
| viewer, idle | 0.14, 0.25, 0.10 (0.09–0.62) | 0.01, 0.01, 0.01 | 0.000–0.002 | 21 ms, 0 |
| viewer, wheel | 0.65, 0.87, 0.75 (0.27–0.99) | 0.08, 0.08, 0.05 (0.05–0.10) | 0.001–0.024 | 105 ms, 0–2 |
| viewer, slider | 0.67, 0.82, 0.82 (0.49–0.91) | 0.08, 0.06, 0.04 (0.04–0.12) | 0.001–0.021 | 135 ms, 0–3 |

(medians in the order 26.2, 26.4, 26.5.) Under `window` the mean wait of a posted task is 0.0–0.1 ms on the empty page
and at rest, 0.4–3.9 ms while the viewer scrolls; under `channel` it is up to 178.8 ms on the empty page. The page's
callbacks over all viewer visits: the wheel listener 796 ms, the slider's `oninput` 732 ms, the view worker's messages
437 ms, of 180 s of scroll phases.

**The predictions.** P1 held under `window` (0.01 against 0.01); under `channel` the viewer at rest is at most 0.04 above
the empty page and on 26.4 and 26.5 below it, by 0.11 and 0.14. P2 held under `channel` (+0.42 to +0.70) and failed
under `window` (+0.02 to +0.07). P3 **refuted**: the page's callbacks run 0.1–2.4 % of a scroll phase. P4 held
(the empty page at rest, 0.01 under `window`).

## Verdict, and its scope

* **The finding's hold is the probe's, not our viewer's work.** A loop on a `MessageChannel` waits 0.02–0.67 of its
  time on an empty page with no script; a loop of the window's own messages, on the same pages in the same order, sees
  the main thread free 0.98–1.00 of the time there and 0.88–0.96 of it while our viewer scrolls. What the channel loop
  waits on is, by WebKit's source (*theory*, §Theory), the networking process's answer to each delivery, not the page's
  thread. `leanest-link-on-the-iphone.md` §Results 3 is to be corrected in place (a fix row is queued for it).
* **Our viewer holds its main thread 0.04–0.12 of a scripted scroll**, a posted task waiting 0.4–3.9 ms on average,
  with at most 3 gaps over 50 ms in 5 s (the longest 135 ms). Its own callbacks are at most 2.4 % of that time; the rest
  is the engine's work during the scroll (layout, paint, the canvas's frames, the scheme's loads), unattributed here.
  **Nothing to remove in the viewer's code**: no callback of it is large enough to be the cause.
* **Was open, theory only; measured 2026-12-26:** the channel loop waits longer while the viewer scrolls (0.65–0.87
  against 0.14–0.40) than on the empty page, and our downloader and view worker talk over a `MessageChannel` too
  (`View.dial`). On the same simulators a port between two workers was slower than a relay through the page in every
  pair, by 0.3–1.3 ms a turn, within its own noise for frames; nothing changed ([`worker-port-wait-ios.md`](worker-port-wait-ios.md) §Verdict).

Scope: three iOS 26 simulators on one shared Mac runner, the Mac's processor; scripted events, so the browser's own
touch handling is not in them; one series, on demand. No time here is a phone's; a phone owes the `window` probe's
held share during a finger's scroll.

## For the owner, in plain words

The earlier test said our viewer kept the iPhone's main thread busy for most of a scroll. That was wrong: the way it
measured "busy" (a ping-pong of messages through a message channel) is itself slow on iOS, because WebKit routes each
such message past another process, so the meter read high even on a blank page with nothing running. Measured instead
with messages that stay inside the page, the blank page is free 99 % of the time, and our viewer while scrolling is
free about 92 % of the time, a task waiting about a millisecond on average. The viewer's own code accounts for at most
2 % of the time, so there is nothing in it to remove. Two things follow: the earlier page gets corrected, and one
question is queued: whether our own two background workers, which also talk through a message channel, pay that same
detour for every picture on iOS. These are simulator results; a phone has not been measured.
