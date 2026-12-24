# Does the bitmap hand-off free the viewer in Safari, and what does it cost Chrome?

*2026-12-24. Pre-registered here, §1–§4, before the first counted run, by the session that builds and runs it. Labels:
**measured** (a row saw it, the rows named), **derived** (a step written out from code or rows), **theory** (follows from
code or earlier evidence, not checked here). Behaviour only on GitHub's macOS runners: no time from one is a reader's,
and times are compared only between arms interleaved on the same runner.*

## 1. The decision

On GitHub's macOS runners the release holds Safari's view worker about 15 s at 31 of 72 reader points and its own check
stops at "the WebGL2 context was lost" 12 of 12 ([`safari-draws-the-release.md`](safari-draws-the-release.md) §4). The
cause, read in WebKit's source and caught in its stacks, is the read of the WebGL canvas at the transferred canvas's
commit; a stand-in whose worker hands each paint as an `ImageBitmap` to a `bitmaprenderer` context of the transferred
canvas never held ([`where-safari-holds-the-asks.md`](where-safari-holds-the-asks.md) §14, §15, §17). Decided here:
whether the product takes that hand-off, in which of two forms, and whether the context restore built for the hold can
go.

* **The hand-off frees the release in Safari and costs Chrome no more than §4's bound**: form A (§2), for every browser,
  is proposed for the owner's merge.
* **It frees Safari but costs Chrome more than the bound**: form B, Safari only, with the cost measured as its reason.
* **Safari still holds with it**: the hand-off is not the fix on the product; the stand-in's cure did not carry, and
  the held round's rows say where.
* **The Chrome control fails, either tree**: the harness is at fault and the run is void.

## 2. Two forms, simplest first

**A. For every browser: one path.** `client/paint/paint-worker.js` alone. `start` takes a `bitmaprenderer` context on the
canvas the page transferred, and makes the WebGL2 context on an `OffscreenCanvas` of its own; each paint, the cleared
canvas and the refusal's clear included, ends with `transferFromImageBitmap(canvas.transferToImageBitmap())`. The page,
`client/view/view.js`, the view worker and the painter's page half (`client/paint/painter.js`) do not change: the
canvas is still transferred, no frame goes through the page's thread. A lost context is heard on the WebGL canvas, as
before. (*Added 2026-12-24, after the first counted run had started, at `bd50164bd`*: the two clears, the null frame's and
the refusal's, are removed: the paint check's mutant "the canvas not cleared" survived the hand-off, and HTML's
`transferToImageBitmap()` says why, verbatim: "Set this OffscreenCanvas object's bitmap to reference a newly created
bitmap of the same dimensions and color space as the previous bitmap, and with its pixels initialized to transparent
black, or opaque black if the rendering context's alpha is false." The context is made with `alpha: false`, and only the
place pass draws into the drawing buffer, always followed by the hand-off, so each paint begins on opaque black. The run
started before this measures the code with the clears; nothing it reads depends on them.) A readback (`read`) reads the drawing buffer before the hand-off; the paint check's three page-side cases
(`client/paint/check.html` `tables`, `limits`, `restore`) now read what the shown canvas holds, through
`createImageBitmap` of it, not the drawing buffer, which the hand-off empties.

**B. For Safari only: two paths.** Form A's code plus today's path, chosen at `start`. Nothing in the page can detect the
hold (it is a lost reply inside WebKit, §14 there), so the choice would be by the user agent, and every paint test would
run twice. It earns its second path only by a cost A puts on another browser; so B is not built unless §4's Chrome bound is
broken, and then built from A with the cost as its reason.

*Theory* for A's cost in Chrome: `transferToImageBitmap` on a WebGL canvas hands its drawing buffer over without a copy,
and a `bitmaprenderer` shows the bitmap without one, so a paint costs about what it did. Not checked in Chromium's source here.

## 3. The run

**Trees**, both served on each runner from the same built release:

* **before**: `claude/release-v0` at `8d8f81d40` (the release `b0faea90a` with the fixes gathered since; its client
  differs from `b0faea90a` only in `client/viewer/check.mjs`, which runs in Node), built as
  [`safari-draws-the-release.md`](safari-draws-the-release.md) §2 builds it.
* **after**: a copy of the before tree's built pages (`client/`, `lab/`, `fixtures/`, `server/dev-server.py`) with this
  branch's `client/paint/paint-worker.js` alone in place of its own (`after/TREE` names the commit; the workflow's
  `diff -r` shows the one file). One `series-server` serves both trees' pages.

**The rig**: `lab/safari-draws/run.sh` with `AFTER` set, `draws.py --after`, workflow
`.github/workflows/safari-bitmap-handoff.yml`, on `macos-26` and `macos-15` (the Apple-silicon images that read in the
release's run; `macos-15-intel` has no WebGL2 for the control, void there). Series: the release run's, 80 copies of the
committed 38 331 B 16-bit grey frame `client/contract/frames/grey-16.j2c`. **Arms**, each on each tree (`-before`,
`-after`), 3 rounds an arm, all 18 arms interleaved in one order shuffled with seed 1224, a fresh WebDriver session a
round:

| arm | browser | part |
|---|---|---|
| `safari-wt-check`, `safari-ws-check` | Safari, WebTransport and the WebSocket | the page's own check, as the release's run |
| `chrome-wt-check` | Chrome (control) | the page's own check |
| `safari-wt-reader`, `safari-ws-reader` | Safari, both transports | the reader's seven points, as the release's run |
| `chrome-wt-reader` | Chrome (control) | the reader's seven points |
| `safari-wt-standin` | Safari | the stand-in's round, its `transferred` arm (`handoff.py`'s: a first paint, seven 500 ms apart, 30 s watched): the product's paint module alone, served by the tree |
| `chrome-wt-standin` | Chrome | the same |
| `chrome-wt-cost` | Chrome | the paint's cost: the window maximized, then `?preset=on-demand&after=20&post=…`, 20 steps asked one at a time, each step's `screen` (decoded to drawn, the fence settled, the hand-off after it: `lab/viewer/levers.js`); then `?cine=5&post=…`, a 5 s cine after the fill, each paint's `end − start` (`client/view/clock.js`) |

The reader points and their rules are the release run's (§2 there): the first picture, three steps 2 s apart, `End`,
then a return from another tab after 10 s with `Home` and one step. The screenshot rule is kept and read, but Safari's
screenshot showed no canvas on these images (§4 there), so "shown" is read from the page's frame number and status line.
A wait is the time between points less the 2 s pace or the 10 s away (*derived*, as there).

**Fixtures and limits**: the runners' virtual GPUs; Safari and Chrome as each image holds them (versions in `where.txt`
and each row); loopback; one picture repeated (a jump shows the picture already drawn); the canvas at the runner's
maximized window, which is the largest canvas this window shows, not a reading-room monitor's; the fence settles the GL
work before the hand-off, so `screen` holds the hand-off's call but not the compositor's work after it, and nothing
reads the screen itself in Safari. The first run in which every arm reads on both images is counted; a void round is
reported, not rerun.

## 4. Predictions (*theory*, before the run)

* **P1.** Chrome's check, reader and stand-in arms pass every round on both trees. Refuted by any failed Chrome round:
  the run is void.
* **P2.** Before: Safari's check fails 6 of 6 rounds an image at "the WebGL2 context was lost", and its reader rounds
  wait over 10 s at about 31 of 72 points with a lost context (the release run repeated); the stand-in's `transferred`
  arm holds (a silence over 2 s, a lost context) as in §10, §15 and §17 there. Refuted by a before Safari round that passes:
  then the hold is not repeated on this run and the after arms decide nothing.
* **P3.** After: every Safari check round passes as `judge` reads it (every frame received and exact, the readbacks
  worst |Δ| 0); no Safari reader point waits over 10 s and no status line says "context was lost"; the stand-in paints
  all 8 with the worker silent under 2 s and no lost context. Refuted by one Safari after round that holds (a wait over
  10 s, a silence over 2 s, a lost context), on either transport or image: §1's third outcome.
* **P4.** Chrome's cost, on each image over the 3 rounds' steps and paints pooled: after's median step `screen` no more
  than before's + 2 ms, and after's median cine paint no more than before's + 1 ms (the bound §1 uses; the row's plan
  asked only for 0.1 s at the median, which these bounds include). Broken on either image: form B (§1's second outcome).
  Theory says no change beyond the runners' noise.
* **P5.** The restore (`webglcontextrestored` in `paint-worker.js` `start`, the view worker's repaint on it) is not
  reached in any after round (no loss). It cannot be judged by this run for losses with other causes; §6 says what
  decides it.

## 5. Results

*Not yet run.*

## 6. Verdict, with its scope

*After the run.*
