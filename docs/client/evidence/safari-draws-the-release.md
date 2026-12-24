# Does Safari draw the release?

*2026-12-24. Pre-registered here before the first counted run, by the session that runs it. Labels: **measured** (a row
saw it, the rows named), **derived** (a step written out from code or rows), **theory** (follows from code or earlier
evidence, not checked here). Behaviour only: GitHub's macOS runners, no time quoted as a reader's.*

## 1. The decision

May the next release go to a host that Safari readers open? The Linux WebKit stand-in fetched every frame of the
gathered release exactly over the WebSocket and could not draw ("WebGL2 is not available" in its worker), so it decided
nothing. Here Safari itself opens the release.

* **Every Safari arm passes on every image**: the release is fit for Safari at the versions named, within §3's scope.
* **Safari fails with the known hold** (the view worker silent about 15–16 s after a paint, then "the WebGL2 context was
  lost", [`where-safari-holds-the-asks.md`](where-safari-holds-the-asks.md) §5, §13): not fit as far as these runners
  show. The fault is Safari's WebGL2 in a worker on the runners' virtual GPU, already traced there; the release does not
  hold that page's §11 hand-off; whether a real Apple GPU does the same is not decided by any runner.
* **Safari fails otherwise** (a frame not exact, a fill short, the transport): a release fault, traced and given a fix row.
* **The Chrome control fails**: the harness is at fault and the run is void.

## 2. What is opened

**The release**: `claude/release-gather-4` at `b0faea90a` (PR 782), built on the runner: the server for macOS as
[`safari-session.md`](../../transport/evidence/safari-session.md) §The server on macOS does it, `--websocket` on, the
product's viewer from `server/dev-server.py`. Nothing of the release is changed but, for the build alone, its Linux-only
calls (`lab/safari-draws/macos_build.py`: the frame store's two, and the WebSocket listener's `TCP_USER_TIMEOUT`, which
only a dead peer reaches, never loopback).

**The series**: 80 frames, each the committed contract frame `client/contract/frames/grey-16.j2c` (38 331 B, 16-bit
grey, its xxh3-64 digest committed beside it), packed by the release's `pack-series`. Its limit: one picture repeated, so
a jump shows the picture already drawn, and "drawn" is read from the page and the screen, not from a new picture.

**Images**: `macos-26`, `macos-15`, `macos-15-intel`, each with the Safari it holds; the version is read from the bundle
and from Safari's WebDriver. `macos-14` is gone: GitHub refused its job, "The configuration 'macos-14-arm64-us-default'
is not supported" (setup run 51472839414, 2026-12-24). Safari 26.0–26.3 (no WebTransport) is tried only if an image holds
one.

**Transports**: WebTransport (the transport file names `ts`, a keychain-trusted local root, as the Safari rows did) and
the WebSocket (`ws`), each on its own page served beside the other.

**Arms**, each on each image, 3 rounds, interleaved in one seeded order (seed 1224), a fresh WebDriver session a round:

| arm | browser | transport | part |
|---|---|---|---|
| `safari-wt-check` | Safari | WebTransport | the page's own check |
| `safari-ws-check` | Safari | WebSocket | the page's own check |
| `chrome-wt-check` | Chrome (control) | WebTransport | the page's own check |
| `safari-wt-reader` | Safari | WebTransport | a reader |
| `safari-ws-reader` | Safari | WebSocket | a reader |
| `chrome-wt-reader` | Chrome (control) | WebTransport | a reader |
| `safari-probe` | Safari | none | the screenshot's own check |
| `chrome-probe` | Chrome (control) | none | the screenshot's own check |

**The check part**: `/?check=1`, the viewer's own in-page check (`lab/viewer/check-page.js`), its result read off the
page. Passes when, as `client/viewer/check.mjs`'s `judge` asks: every frame the preset fills received and exact (xxh3 of
the decoded pixels), no error, every readback of the canvas equal to the CPU reference (worst |Δ| 0), and the status
line naming the arm's client.

**The reader part**: `/` with the default preset, as a reader opens it. Each point below passes when the frame number reads
`k / 80` without " · …" (the viewer writes that only once the view worker reports the frame shown,
`client/viewer/screen.js` `numberOf`) within 45 s, the status line holds no "context was lost", and the view canvas
in a WebDriver screenshot holds at least 5 % of its pixels more than 8 levels from the page's background:

1. the first picture (frame 1);
2. three steps, one key press every 2 s (frames 2–4);
3. a jump: `End` (frame 80);
4. a return from another tab: a new tab in front for 10 s, then this one again, and `Home` (frame 1) and one step (frame 2).

A round passes when every point does; a failed point is named with what the page showed.

**The screenshot's own check** (added 2026-12-24 after the setup runs, before the counted run): a page of no product
code, `lab/safari-draws/probe.html`, with three 300 × 300 canvases cleared to mid grey: by 2D, by WebGL2 on the page,
and by WebGL2 in a worker through `transferControlToOffscreen` (the viewer's way). Each is screenshot as the viewer's
canvas is and judged by the same 5 % rule. It tells whether a black viewer canvas in Safari is the page's or the
WebDriver screenshot's.

**Setup runs, not counted** (both on `macos-26` and `macos-15`, 3 rounds an arm, at `41630569a`, run 51473580746):
Chrome passed every round; every Safari check round ended "the WebGL2 context was lost"; every Safari reader round's
canvas screenshot was black from the first picture on, though the number read `1 / 80` and the status line "received
80, exact 80"; the loss came at point 3 or 4. That black screenshot is why the probe was added.

## 3. Predictions (*theory*, before the run)

* **P1.** Chrome passes every round of both its arms on every image. Refuted by any failed Chrome round (the run is void).
* **P2.** Safari's check part receives every frame exact over both transports (the WebSocket fill was 40 of 40 exact,
  WebTransport frame 0 exact, [`safari-session.md`](../../transport/evidence/safari-session.md)). Refuted by any
  frame short or not exact.
* **P3.** Safari's reader part fails on every image at point 2 or later, on both transports, with "context was lost" after
  a silence of about 15 s (`where-safari-holds-the-asks.md` §13: the restore repaints, the next step holds again).
  Refuted by a Safari round that passes every point.
* **P5.** The probe's three canvases are drawn in both browsers (nothing in the WebDriver specification excepts a
  worker's canvas). Refuted by a probe canvas under 5 % drawn; then a black viewer canvas in Safari is the
  screenshot's, the reader part's screen rule is void there, and "drawn" is read from the number alone.
* **P4.** No image holds Safari 26.0–26.3 (the Safari rows saw 27.2 on `macos-15` and `macos-26`). Refuted by one that does.

## 4. Results (*measured*, counted run 51476198867 at `9a9421433`)

The run is the first on a commit holding §2's probe and P5 (`74fd07546`); GitHub cancelled that commit's own run while it
was still pending, before any job ran, when the next push queued (`9a9421433`, the setup rows only). Raw rows:
[`lab/safari-draws/rows/counted/`](../../../lab/safari-draws/rows/counted/), a line an arm from `lab/safari-draws/summary.py`.
`macos-15-intel`'s first attempt stopped before the release was built (Homebrew's download of coreutils timed out); its
rerun (attempt 2 of the same run, on the same commit) is the one counted.

| image | macOS | Safari | Chrome |
|---|---|---|---|
| `macos-26` | 26.7.3 | 27.2 | 159.0.8154.59 |
| `macos-15` | 15.8.3 | 27.2 | 159.0.8154.59 |
| `macos-15-intel` | 15.8.3 (x86_64) | 27.2 | 159.0.8154.59 |

On `macos-26` and `macos-15`, 3 rounds an arm:

| arm | passed | how the failures went |
|---|---|---|
| `chrome-probe`, `chrome-wt-check`, `chrome-wt-reader` | 3 of 3 each | — |
| `safari-probe` | 0 of 3 | every canvas, 2D included, 0.0 % drawn in the screenshot; the worker said "ok" |
| `safari-wt-check`, `safari-ws-check` | 0 of 3 each | the page's check ended "uncaught: Error: the WebGL2 context was lost" |
| `safari-wt-reader`, `safari-ws-reader` | 0 of 3 each | every point's screenshot black (0.0–1.0 %); "context was lost" from point 3 or 4 on |

**What Safari's reader rounds showed, read from the page** (12 rounds, 84 points): the frame number read each point's
frame as shown, 84 of 84, within the 45 s; the status line read "received 80, exact 80" at the last point of every round,
over both transports. Waits after the key press (*derived*: the time between points less the 2 s pace or the 10 s away;
runners' behaviour only, no reader's time): 31 of Safari's 72 points after the first waited 13.1–16.9 s, every step to
frame 3 (12 of 12), every jump (12 of 12) and 7 of 12 returns; Chrome's 36 waited none over 10 s.

**`macos-15-intel` is void.** Its Chrome control failed every round: "WebGL2 is not available" on the page and in the
worker, the probe's two WebGL2 canvases 0.0 % drawn, its 2D canvas 100 %. Safari there lost its context before the first
paint, every round of every arm, and the renderer's name read "Spread syntax requires ...iterable not be null or
undefined": the painter's start reads `MAX_VIEWPORT_DIMS` from a context already lost, which answers null
(`client/paint/paint-worker.js` `start`; *derived*). Every fill was still received and exact.

* **P1** holds on `macos-26` and `macos-15`: Chrome passed every round of its three arms. Refuted on `macos-15-intel`,
  which has no WebGL2 for either browser: that image decides nothing.
* **P2** holds from the status line, not from the check: every fill received and exact over both transports; the check
  itself stopped at the loss each time, so its readbacks never ran.
* **P3** holds: no Safari round passed; the loss came at point 3 or 4, after a wait of about 15 s, on both transports.
* **P5** is refuted: on the two Apple-silicon images Safari's WebDriver screenshot shows no canvas, even one drawn by 2D
  on the page (on `macos-15-intel` it shows the 2D one). The screen rule is
  void for Safari, and "drawn" is read from the number alone: the view worker reported each frame shown.
* **P4** holds: no image holds Safari 26.0–26.3, all three 27.2; `macos-14` is refused.

**Its action** (the queue's same-day rule): the hold's fix is the bitmap hand-off, already a row held for the owner's
real-device check, so none is added for it; the painter's start on a lost context names the wrong error, and gets a fix
row of its own.

## 5. Verdict, with its scope

**Not fit for Safari as far as these runners show.** Safari 27.2 receives every frame exact over WebTransport and the
WebSocket, and the view worker reports each frame shown, but a reader there waits about 15 s at the second step, at a
jump and at most returns, and the page's own check cannot finish. The failure is the known hold
([`where-safari-holds-the-asks.md`](where-safari-holds-the-asks.md) §8–§13: Safari's WebGL2 in a worker at the transferred
canvas's hand-off; §10's stand-in, the product's painter alone with no controller, store, downloader or session, held
the same), not something the release added, and not the transport.
It is not called a fault for readers: whether a real Apple GPU holds is not decided by any runner, and nothing here ran
on one. The only fix found, that page's §11 bitmap hand-off, is not in the release.

Scope: two GitHub macOS images (Apple-silicon virtual GPUs; the Intel image void, no WebGL2), one Safari version (27.2), loopback, 80 copies of one 38 KB 16-bit grey
frame, the default preset, 3 rounds an arm an image; the screen unreadable in Safari; no Safari 26.0–26.3, no iPhone.

## 6. For the owner

We opened the release in real Safari on GitHub's test Macs, over both of its connections. Every picture arrived and was
correct, bit for bit. But on these machines Safari's graphics freeze for about 15 seconds after the first steps, at a
jump to the last frame and often after coming back from another tab, so a reader there would wait that long again and
again. This is the same freeze found yesterday, which our drawing code alone, on a test page without the rest of the viewer,
also shows on these machines; the
change that cured it on that test page is not in this release. These Macs have virtual graphics chips, so they cannot
say whether a real Mac or iPhone freezes. Before the release goes to a host Safari readers open: open it on a real Mac or
iPhone and step through a few frames; if each step shows at once, the freeze is the test machines'. If it freezes there
too, the bitmap hand-off has to be built first.
