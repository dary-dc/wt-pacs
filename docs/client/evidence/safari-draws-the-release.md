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

## 4. Results

*To come.*
