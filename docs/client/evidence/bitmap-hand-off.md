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
broken, and then built from A with the cost as its reason. (*Built 2026-12-24*, §7: the bound broke in §5 and again in §6.)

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

**Setup run, not counted**: 51492605436 at `bd50164bd` (2026-12-24 02:34–03:05 UTC, both images). Every check arm, both
trees and both browsers, stopped in the harness: `draws.py` read the result's `fill`, which `claude/release-v0` no longer
reports (it holds the whole series and reports `n`), so no check arm read and, by §3's rule, the run is not counted. Its
other arms read as the counted run's below. Rows: [`lab/safari-draws/rows/handoff-setup/`](../../../lab/safari-draws/rows/handoff-setup/).
A run at `718c03b3f` (§2's clears removed) was cancelled for the harness fix.

**Counted run 51497424167** at `9ff9ffed7` (the harness fix alone after the pre-registration at `7f041450b`; the after
tree's paint module is `718c03b3f`'s, the clears removed), 2026-12-24 03:10–03:34 UTC, 54 rounds an image, no void;
*measured*, rows [`lab/safari-draws/rows/handoff/`](../../../lab/safari-draws/rows/handoff/), each arm's line from
`lab/safari-draws/handoff_summary.py`. `macos-15` (15.8.3) and `macos-26` (26.7.3), Safari 27.2 ("Apple GPU"), Chrome
159.0.8154.59 ("ANGLE Metal Renderer: Apple Paravirtual device").

| arm, both images pooled | before | after |
|---|---|---|
| Safari check, WebTransport and WebSocket | 0 of 12: "the WebGL2 context was lost" | **12 of 12**: 80 of 80 received and exact, 4 readbacks each worst \|Δ\| 0 |
| Safari reader: points waiting over 10 s | 28 of 72, the longest 17.36 s | **0 of 72**, the longest 1.42 s |
| Safari reader: points whose status read "context was lost" | 55 of 84 | **0 of 84** |
| Safari reader: points whose frame number read as shown | 84 of 84 | 84 of 84 |
| Safari stand-in (`transferred`, the tree's paint module) | 0 of 6: silent 15.33–15.61 s, lost 6 of 6 | **6 of 6**: 8 of 8 painted, silent 0.12 s, never lost |
| Chrome check, reader, stand-in | 18 of 18 | 18 of 18 |

Safari's reader rounds still "fail" by the screenshot rule alone: its WebDriver screenshot showed the canvas black in both
trees, as the release's run found for every canvas (§4 there), so that rule stays void for Safari.

**Chrome's cost**, canvas 1024 × 455 (`macos-15`) and 1024 × 448 (`macos-26`) at DPR 1, the runners' maximized window:

| image | step `screen`, median of 60: before → after | cine paint, median: before → after |
|---|---|---|
| `macos-15` | 12.71 → 11.94 ms (−0.77) | 17.03 (128 paints) → 21.11 ms (129), **+4.08** |
| `macos-26` | 11.59 → 16.69 ms, **+5.10** | 28.08 (115) → 31.75 ms (107), **+3.67** |

* **P1 holds**: Chrome passed all 36 rounds of its check, reader and stand-in arms on both images.
* **P2 holds**: before, Safari's check failed 12 of 12 at the loss, its readers waited over 10 s at 28 of 72 points
  (the release run saw 31 of 72), and the stand-in held 6 of 6.
* **P3 holds**: after, every Safari check passed with every readback exact, no reader point waited over 10 s, no status
  read "context was lost", and the stand-in painted every step without a silence over 0.12 s, on both transports and
  both images.
* **P4 is broken**: the cine paint's median rose 3.7–4.1 ms on both images (bound +1 ms), and `macos-26`'s step median
  5.1 ms (bound +2 ms). By §1 that is form B's outcome. *But* the per-round medians fall in two modes in **both**
  trees, about 17 ms and about 30–34 ms (cine, before: 16.1, 21.3, 16.8 and 34.2, 29.9, 18.9; after: 17.2, 32.7, 33.5
  and 33.9, 33.1, 30.1), so with 3 rounds a tree the pooled median moves with how many rounds fell in the slow mode;
  the run cannot tell the hand-off's cost from that (*derived* from the rows).
* **P5 holds**: no after round lost a context, so the restore was never reached.

## 6. Re-check of form A's loss on Chrome's cost (pre-registered 2026-12-24, before its run, by the session that runs it)

CLAUDE.md's rule re-checks a loser once for losing to its implementation; here form A lost on a bound its 3 rounds a tree
cannot separate from the runners' two modes (§5). *The run*: the same rig and trees, the two cost arms alone,
`chrome-wt-cost-before` and `chrome-wt-cost-after`, **10 rounds each**, interleaved, seed 1225, both images; the same
bound on the same pooled medians, and each round's median reported with its mode (under 25 ms, or over).
*Predictions* (theory): A costs nothing measurable. **Held** if both bounds hold on both images: §5's loss was the
runners' modes, form A stands. **Broken** on either: the cost is A's, and form B is built from A with this run as its
reason. Either way §5's counted numbers stand as measured.

**Result, run 51501814180** at `6661f596d` (this section's own commit, pushed before the run), 2026-12-24 03:40–03:44
UTC, 20 rounds an image, no void; *measured*, rows [`lab/safari-draws/rows/handoff-cost/`](../../../lab/safari-draws/rows/handoff-cost/).

| image | step `screen`, median of 200: before → after | cine paint, median: before → after | cine, each round's median, before / after |
|---|---|---|---|
| `macos-15` | 14.22 → 16.29 ms, **+2.07** | 21.29 (348) → 24.53 ms (396), **+3.24** | 16.6–29.6 / 18.0–33.5 |
| `macos-26` | 11.72 → 13.71 ms, **+1.99** | 28.12 (346) → 31.26 ms (366), **+3.14** | 18.1–36.7 / 28.9–33.4 |

**Broken again**, on both images: the cine bound by 2.1–2.2 ms and the step bound on `macos-15` by 0.07 ms
(`macos-26`'s step, +1.99, holds by 0.01). With 10 rounds a tree the rise is about 3 ms a cine paint on both images
as in §5, so it is the hand-off's, not the runners' modes: on these runners' Chrome, at a 1024-wide canvas, form A costs
about 2 ms a step and 3 ms a cine paint (*measured*; which call costs it is not measured). By §1, form B.

## 7. Form B, built and checked (pre-registered 2026-12-24, before its run, by the session that runs it)

**Built** from A: `holdsAtRead(userAgent)` in `paint-worker.js`, WebKit's engine (`AppleWebKit` and no `Chrome/`: Safari,
and every iOS browser, which must use WebKit), chooses the hand-off at `start`; every other engine draws on the
transferred canvas as before, and the two clears §2 removed are back, since only the hand-off leaves the buffer black.
`start` takes the choice as a fourth argument, defaulting to the engine's, so the paint check runs its limit, table and
restore probes on both paths, and a new probe reads seven browsers' user agents. Mutants, run locally on Chromium:
the canvas not cleared (caught on the transferred path), the cleared canvas not handed off and the paint not handed off
(on the hand-off path), the hand-off for every engine and Chromium taken for WebKit (by the engine probe); all caught.

*The run*: §3's rig and arms, all 18, the after tree's paint module form B's; 3 rounds an arm, seed 1226, both images.
*Predictions* (theory): Safari's arms read as §5's after (B's Safari path is A's): checks pass, no point over 10 s, no
loss, the stand-in paints; Chrome's cost arms within §4's bound of before (B's Chrome path is before's code); Chrome's
check, reader and stand-in pass. **Refuted** by a Safari after round that holds (then the engine was misread in Safari's
worker) or by Chrome's after cost over the bound (then Chrome took the hand-off).

**Result, run 51503392105** at `15d33bb84` (this section's own commit, pushed before the run), 2026-12-24 03:53–04:16
UTC, 54 rounds an image, no void; *measured*, rows [`lab/safari-draws/rows/handoff-b/`](../../../lab/safari-draws/rows/handoff-b/).

| arm, both images pooled | before | after (form B) |
|---|---|---|
| Safari check, both transports | 0 of 12, the loss | **12 of 12**, every readback worst \|Δ\| 0 |
| Safari reader: points over 10 s; points with a lost context | 30 of 72, the longest 16.55 s; 55 of 84 | **0 of 72**, the longest 1.53 s; **0 of 84** |
| Safari stand-in | 0 of 6, silent 15.29–15.52 s | **6 of 6**, silent 0.12 s |
| Chrome check, reader, stand-in | 18 of 18 | 18 of 18 |
| Chrome step `screen`, median of 60: `macos-15`; `macos-26` | 13.91; 12.90 ms | 13.11 (−0.80); 12.53 ms (−0.37) |
| Chrome cine paint, median: `macos-15`; `macos-26` | 18.52; 21.53 ms | 21.28 (+2.76); 32.44 ms (+10.91) |

* **Safari's predictions hold**: WebKit's engine was read in Safari's worker and took the hand-off; every Safari after
  round read as §5's after.
* **Chrome's steps hold** within the bound, as theory says for code that, in Chrome, is before's.
* **Chrome's cine bound is broken, by code identical to before's in Chrome** (*derived*: `holdsAtRead` is false there,
  so `start` takes the transferred canvas and `show` does nothing). Each round's cine median, before / after:
  `macos-15` 19.8, 16.7, 24.3 / 23.0, 17.6, 22.3; `macos-26` 25.4, 18.0, 34.0 / 29.5, 33.5, 32.6. So at 3 rounds a tree
  the cine paint's median moves by up to 11 ms with no change of code: the runners' between-round spread (16–37 ms a
  round in every run here) is larger than §4's 1 ms cine bound. That reading also bounds §5's: its cine rise is not
  the hand-off's by itself. §6's 10 rounds a tree saw the same +3 ms on both images and +2 ms a step, and it stands as
  measured. *Corrected 2026-12-24* (was "at the edge of what these runners resolve"): tested at the level of whole
  rounds (*derived* from the committed rows by `lab/safari-draws/round_test.py`: the difference of the medians of each
  round's median, two-sided permutation, 20 000 shuffles, seed 1), §6's rise is resolved, cine +6.5 ms p = 0.036 on
  `macos-15` and +2.8 ms p = 0.010 on `macos-26`, step +2.5 ms p = 0.026 and +1.9 ms p = 0.14; this run's cine rise,
  with Chrome's code unchanged, is not (+7.2 ms on `macos-26`, p = 0.40), nor any of §5's 3-round arms (p 0.20–1.0).
  So §6's rise is the hand-off's and this run's is the runners' spread. The path `start` took in the runner's Chrome is
  derived above, not recorded: a field for it in the cost rows is owed to the next run on this rig.

## 8. Verdict, with its scope

**The bitmap hand-off frees the release in Safari on these runners**, measured in three runs (§5, §7, and the setup
run), both transports, both images: every check exact as read (Safari's readbacks read the drawing buffer before the
hand-off, and its screen cannot be read), no reader wait over 10 s where before 28–31 of 72 points waited
13–17 s, no context lost, the stand-in never held. **Its cost to Chrome is at most about 2 ms a step and 3 ms a cine
paint** at a 1024-wide canvas (§6, 10 rounds a tree), resolved at the level of whole rounds where §7's is not (§7,
*derived*). By the pre-registered
bound that makes **form B**, WebKit alone, the built form at the branch's tip; form A, one path, is the branch's
`82eddc317` paint module and costs readers in other browsers that much or nothing.

**The context restore** (`webglcontextrestored` in `start`, the view worker's repaint) was built for the hold
([`where-safari-holds-the-asks.md`](where-safari-holds-the-asks.md) §9); no after round of any run lost a context, so as
far as these runners show it is no longer reached. It can go if it is kept for that cause alone: about ten lines and the
restore probe's six mutants. A loss with another cause (a GPU reset, a phone putting the page away) is what WebGL's
event is for, and nothing here measured one (*theory*).

*Scope*: GitHub's `macos-15` and `macos-26` images, virtual GPUs, Safari 27.2 and Chrome 159; loopback; 80 copies of one
38 KB 16-bit grey frame; Safari's screen not readable (its screenshot shows no canvas), so "shown" is the page's word
and "exact" the drawing buffer's; what the hand-off puts on screen is checked in Chromium alone, every 1:1 cell read
from the shown canvas on both paths (`client/paint/README.md`, since 2026-12-24);
Chrome's cost at a 1024 × 455 and 1024 × 448 canvas, DPR 1, the fence settled before the hand-off, so the compositor's
work after it is not in the number; no real Apple GPU, no iPhone, no Firefox.

## 9. For the owner

On GitHub's test Macs our viewer froze in Safari for about 15 seconds at a step or a jump. The change here makes
Safari's drawing thread hand each finished picture to the screen as a ready-made image, instead of letting Safari read
the drawing back, which is where Safari got stuck. With it, Safari never froze: the viewer's own check passed with every
picture exact as drawn (what Safari puts on its screen cannot be read on these machines; our paint test reads the
screen's picture on both paths in Chrome's engine instead), and stepping, jumping and coming back from another tab showed each picture within about a second and a
half, on both test Macs and both connections (*corrected 2026-12-27*: a later run's seven quick steps found the last one
waiting about 4 seconds on one of the Macs, every round: `safari-paint-three-ways.md` §5, §10). In Chrome the same change made each picture take about 2 to 3
thousandths of a second longer to draw on these machines, a cost so small the test machines can only just see it. So the
change is built for Safari and every iPhone browser only; other browsers draw as before. If you prefer one path for all
browsers at that small cost, the earlier commit on the branch is that version. The recovery we added for the freeze
(redrawing after Safari reset its graphics) was never needed once the change was in; it can be removed unless you want
it kept for other, rarer resets. Still owed: a real Mac or iPhone, which no test machine replaces.
