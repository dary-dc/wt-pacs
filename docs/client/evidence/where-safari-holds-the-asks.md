# Safari's viewer stops painting when stepped on demand: which side holds the asks?

*2026-12-23. Follows [`redial-after-a-drop.md`](../../transport/evidence/redial-after-a-drop.md) §4, whose control
found it. This page pre-registers its run 2026-12-23, before the first counted run, by the session that runs it.
Labels: **measured** (a row saw it, the rows named), **derived** (a step written out from code or rows), **theory**
(follows from the code, not checked). Behaviour only: CI runners, no time quoted as a reader's.*

## 1. What was seen, and the decision

**Measured** (`redial-after-a-drop.md` §4, run 51273372010, `macos-26`, Safari 27.2, `?preset=on-demand`, a step every
500 ms for 3 s, no cut): Safari painted the first step (frame 2, 0.02 s) and nothing after it for 60 s, 3 of 3 counted
and 2 of 2 setup. The server wrote the asks for frames 3–8 (indices 2–5 and 7) at 16.06 s from the first step, in one
burst, on the session that served frame 2; the page showed "the WebGL2 context was lost" at 15.41–15.49 s, before that
burst. Chrome on the same runner painted every step.

The decision: **which side holds the asks, and is it the product's?**

* **(a) The view worker's thread is held** (by a WebGL call that waits on Safari's GPU process until it gives the context
  up): the fix is the painter's or the view worker's, and its row is appended.
* **(b) Safari's transport holds them** (the asks leave the view worker and the downloader on time, and the session sends
  them late): a WebKit defect to report, with the downloader's workaround if one exists; its row is appended.
* **(c) The server holds them**: the server's fix row.
* **(d) The runner's, not the product's**: the stall appears on one runner image and not the other, and nothing in the
  product's calls explains it — the page says so, and why; no fix row.

## 2. What the code predicts (*theory*, at `e8a4fba8e`)

`client/view/view-worker.js` holds the controller, the frame store and the painter on one thread. A step posts `show`
to it; `Controller.show` (`client/view/controller.js`) calls `store.want` at once, before any paint, and the want goes
over the port to the downloader's worker, which writes the ask on its session. So an ask leaves late only if the view
worker does not run `show` (its thread busy), the downloader does not run (its thread busy), or the session sends late.
The only call in the product that can wait on the GPU is in the painter (`client/paint/paint-worker.js`), on the view
worker's thread. The burst coming 0.6 s after the context was lost, in 5 of 5 rounds, fits (a) and no other:
*derived*, not tested.

## 3. The run

**Fixtures.** The rig of `redial-after-a-drop.md` §3 (`lab/redial-after-drop/run.sh`): the same 80-frame series (each the
contract's 16-bit grey frame), the product's server built for macOS with `--websocket` added (a TCP listener beside QUIC,
nothing else changed), the product's viewer from `server/dev-server.py`, Safari and Chrome by their WebDriver, one fresh
browser session a round (*Corrected 2026-12-23*: Safari's WebTransport sessions outlive their rounds, every one
closed by the peer only at the job's end in `server.log`, so later rounds share a Safari with earlier pages live; each
job's first round, `500ms`, has no earlier page and holds the same). No cut in any arm. A third page, on `http://10.77.0.1:8767`, serves the WebSocket arm (its
policy admits `wss://10.77.0.1`). Limits: a CI runner's GPU is a virtual one; one runner a job; no phone, no real Mac.

**The probe.** `?telemetry=1` (the product's own panel) asks the view worker for its telemetry once a second, the next
ask after the answer; the rig times every change of that panel. While the view worker's thread is held, the panel does
not change. (*Corrected 2026-12-23*: nor while the downloader's is, nor their port: the view worker's answer first
awaits the downloader's, so the probe does not single out the view worker; §6.)

**Arms**, Safari unless named, all `?preset=on-demand`, each step one `ArrowRight`:

| arm | page | steps |
|---|---|---|
| `as-counted` | the control exactly as counted: 500 ms for 3 s, no probe | 7 |
| `500ms` | `&telemetry=1` | 7, 500 ms apart |
| `2s` | `&telemetry=1` | 7, 2 s apart |
| `one` | `&telemetry=1` | 1 |
| `ws-500ms` | `&telemetry=1`, `client: ws` | 7, 500 ms apart |
| `chrome-500ms` | Chrome, `&telemetry=1`: the probe on a browser that paints | 7, 500 ms apart |

Each round watches 30 s after its last step at least, and until the last step's frame is painted or 60 s. Two rounds an
arm, the twelve rounds in one order seeded 1224. Two jobs, `macos-26` and `macos-15`, the same commit. The first run in
which every arm reads is counted; any run before it is setup, reported, not counted.

**Reads, per round**: each step's frame painted or not, and when; the asks the server wrote and when (`ask written`,
WebTransport; the WebSocket's count read from the status line); the probe's longest gap; the first error shown and when.

## 4. Predictions (*theory*, before the run)

* **(a)**: in `500ms` and `2s` the probe's panel stops changing from about the first step's paint until the context is
  lost (a gap of 10 s or more), and the asks are written only after the loss; `ws-500ms` stalls the same way (the
  transport is not in it); `one` loses its context too, about 15 s after its only paint, with no step pending;
  `chrome-500ms` shows no gap over 2 s. **Refuted** by a probe that keeps changing through a stall.
* **(b)**: the probe keeps changing (no gap over 2 s) while the asks are late; `ws-500ms` paints every step.
* **(c)**: as (b), but `ws-500ms` stalls too, on a server log that shows the asks read late (not separable from (b) by
  this run alone: a fix row would read the server's receipt first).
* **(d)**: the stall in one job and not the other.

## 5. Results

Pre-registration at `0efc53bbc`, pushed before both runs. Times are seconds from the first step, on the runner's clock.

**Setup run 1** (51280453176, rig `1f6658049`, not counted): every arm read but `ws-500ms`, whose page on
`http://10.77.0.1:8767` stayed at "loading…" (not a secure context); that page moved to `127.0.0.1:8767` with its socket on
`wss://127.0.0.1:4433` (a loopback address too; the WebTransport arms keep `10.77.0.1`). The arms that read show the counted
run's pattern (the probe silent 16.06–17.07 s from the first step's paint, every Safari round). Rows: [`lab/redial-after-drop/rows/held-setup-1/`](../../../lab/redial-after-drop/rows/held-setup-1/).

**Counted run** (51283299912, rig `ab1b92d5b`, 2026-12-23 08:12–08:26 UTC): two jobs, each 12 rounds, no void.
`macos-26` is macOS 26.7.3, `macos-15` is macOS 15.8.3; both arm64 virtual machines, Safari 27.2 and Chrome 159.0.8154.59
on each. *Measured*; rows and per-round summaries:
[`lab/redial-after-drop/rows/held-counted/`](../../../lab/redial-after-drop/rows/held-counted/) (`held.jsonl`,
`server.log`, `summary.txt`, read by `lab/redial-after-drop/held_summary.py`).

| arm | steps painted | probe's longest silence | "WebGL2 context was lost" | asks written after the first |
|---|---|---|---|---|
| `as-counted` (Safari) | the first only, 4 of 4 | (no probe) | 15.05–15.50 s | 16.05–16.12 s, all five at once |
| `500ms` (Safari) | the first only, 4 of 4 | 16.04–16.11 s, from the first step's paint | 15.06–15.65 s | 16.04–16.32 s, all five at once |
| `2s` (Safari) | the first only, 4 of 4 | 16.07–16.09 s, from the first step's paint | 15.38–15.61 s | 16.06–16.12 s, all five at once |
| `one` (Safari) | its one step, 4 of 4 | 16.04–16.10 s, from its paint | 15.04–15.55 s | none due |
| `ws-500ms` (Safari) | the first only, 4 of 4 | 16.06–16.09 s, from the first step's paint | 15.06–15.54 s | (WebSocket: not logged as `ask written`; 7 frames received by the end) |
| `chrome-500ms` | 7 of 7, 4 of 4 | 1.15 s (its 1 s poll) | never | one per step, each before its paint |

The ranges are over the four rounds of an arm, two a job; each row's cells hold in both jobs alike. Unread:
`macos-26`'s `server.log` has a WebSocket `TLS handshake: peer doesn't support any known protocol` at 08:13:53, inside
round 0 (a WebTransport arm); no row reads it.

**Per round** (added 2026-12-23 from the same rows, by the review's own script): seconds from the first step, the
probe's last answer before the silence / "the WebGL2 context was lost" shown / the probe's first answer after / that
answer's lag after the loss. `macos-26`: `500ms` 0.13/15.65/16.24/0.59, `2s` 0/15.61/16.09/0.48, `ws-500ms`
0/15.06/16.06/1.00 and 0/15.36/16.07/0.71, `one` 0/15.04/16.04/1.00 and 0/15.37/16.04/0.67, `2s` 0/15.56/16.07/0.51,
`500ms` 0/15.40/16.06/0.65. `macos-15`: `500ms` 0/15.06/16.06/0.99, `2s` 0/15.48/16.09/0.61, `ws-500ms`
0/15.43/16.07/0.64 and 0/15.54/16.09/0.55, `one` 0/15.36/16.04/0.68 and 0/15.55/16.10/0.55, `2s` 0/15.38/16.07/0.69,
`500ms` 0/15.29/16.04/0.75. In the first round the second paint came at 0.19 s, so its answer came 16.05 s after it.
Recomputed in `claude/work-ledger:docs/queue/SAFARI-STEPPING-STALL-REVIEW/recompute.txt`.

## 6. Verdict, with its scope

* **In the page's workers, measured; which worker, not read.** (*Corrected 2026-12-23*: this said the view worker's
  thread is held until Safari gives up the WebGL2 context, the asks leaving as soon as it runs. The probe does not
  isolate it, and the rows show it ran before the release.) In every Safari round, 20 of 20, the steps after the first
  painted nothing and the context was lost at 15.04–15.65 s. In every probed round, 16 of 16, the probe got no answer
  for 16.04–16.11 s from the first step's paint; where asks were logged, 8 of 8 (`500ms`, `2s`), they were written
  within 0.1 s of its first answer after that. It does not depend on the pace (`2s` as `500ms`), on a step pending
  (`one`, no ask due, the same silence), or on the transport (`ws-500ms` the same). Not (b), not (c): the asks go out
  as soon as the probe answers again. The page's main thread is not the one held: the steps, timed by its own timers,
  fire on schedule through the silence (`2s` to 12.02 s).
  * *Derived* from the code: the probe's answer crosses both workers (`controller.telemetry()` first awaits the
    downloader's `telemetry` over the port, `client/transport/consumer.js`) and the asks are written by the downloader,
    so a held view worker, a held downloader, or messages held between them all predict the same silence.
  * *Measured*, per round: "the WebGL2 context was lost" is posted from the view worker's thread (its painter's
    `webglcontextlost` handler) and reached the page 0.48–1.00 s before the probe's first answer, 16 of 16. The release
    falls 16.04–16.10 s from the first step (16.05 s from the paint in the round whose paint came at 0.19 s), a spread
    of 0.06 s, while the loss spreads 0.61 s, so the hold ends on
    a fixed ~16 s from the second paint, not at the loss, and the view worker was not held continuously through it.
* **Not (d) on this evidence, and not cleared of it.** Both runner images show it, the same Safari on two macOS
  majors; but both are virtual machines with a virtual GPU. Whether Safari on a real Apple GPU holds the asks is not
  measured. *Theory*, not tested: something that follows the second paint, in Safari's GPU process or between the page's
  workers, waits on a fixed ~16 s timeout; which worker or call is not read by this run. *Read in §8 and §10: the view worker, at the transferred canvas's hand-off, not a call.*
* **A second defect, derived from the same rows**: once the context is lost the painter never paints again
  (`client/paint/paint-worker.js` prevents the default on `webglcontextlost` and has no `webglcontextrestored` handler),
  so the page stays on the old frame for good: frames received after the loss, none painted, 20 of 20. *Fixed: §9, the painter repaints after the restore.*
* **The fix row** is appended to the queue: first separate the view worker from the downloader (a probe of each),
  then find the call that holds it (a lab-only timing on this rig), remove the hold, and repaint after a restored
  context; the real-GPU check is the owner's (§7).

## 7. For the owner

On Safari, our viewer showed the first step and then froze for about 16 seconds, after which its picture was gone for
good. This run found where it waits: not the network and not the server, but inside the viewer's own background
workers — the one that draws and the one that downloads. Right after the second picture of a page is drawn, the page's
telemetry panel, which asks those workers a question once a second, got no answer for 16 seconds, every time, on two
different macOS versions. The frames the reader asked for in the meantime went out the moment the panel was answered
again. Slower steps, a single step, and the WebSocket instead of WebTransport all freeze the same way; Chrome on the
same machines never does. (An earlier wording blamed the drawing worker alone; the rows do not single it out: it was
still able to report the lost graphics context about half a second before the freeze ended.) What we do not know yet
is which of the two workers waits, on what, and whether this happens on a real Mac or iPhone or only on these test
machines' virtual graphics chip. The fix row first tells the two workers apart, then removes the wait, and makes the
viewer draw again after Safari restores its graphics. One quick check
only you can do: on a Mac or iPhone, open the demo with `?preset=on-demand` and press the right arrow a few times — if
every press shows a new frame, real hardware is not affected.

## 8. Which worker is silent, and which call holds it (pre-registered 2026-12-23, by the session that runs it)

*Decision*: the fix. Each outcome and where it leads:

* **The view worker silent, inside one WebGL call** (that call posted ≥ 10 s): if it is in `upload()` (a texture's
  delete, re-create or upload), keep the textures and upload into them when the size holds; otherwise the call named.
* **The view worker silent, after its last call** (no call slow, an `after …` gap ≥ 10 s): the frame's hand-off at the
  task's end; try `preserveDrawingBuffer` or an explicit `transferToImageBitmap` hand-off.
* **The downloader or a decoder silent, the view worker beating**: the probe's silence and the asks' wait are that
  worker's (the review's reading, B1); this page's §6 reading of the thread is corrected in place, and the calls of
  that worker are timed next.
* **None silent while the probe is**: the hold is in a message's delivery, not a thread; the page says so.

Whichever holds, a `webglcontextrestored` handler that remakes the painter's state and repaints is built and checked by
`one` painting again after the loss.

**The reading** (lab only, no product change): `lab/redial-after-drop/beats.sh` makes, on the CI checkout alone, the
view worker, the downloader and each decoder import `lab/redial-after-drop/beat.js` first. Each posts a beat every 100 ms
on a `BroadcastChannel` the page stamps on receipt, and the view worker posts each WebGL, canvas-setter or
`postMessage` call of 20 ms or more and each gap of 20 ms or more from its last such call to its next task. Arms
`500ms`, `one`, `chrome-500ms` (§3), two rounds each, seed 1224, both runner images, workflow
`safari-paint-hold.yml`; read by `beat_summary.py`. The first run in which every arm reads is counted.

*Predictions* (theory): the stall still shows (Safari's first step only, the probe silent about 16 s); Chrome's
workers no silence over 1 s. Refuted if beat.js removes the stall: then the page says so and reads without it.

**Result, run 51288884642** (rig `6ba0d23ad`, 2026-12-23 08:40–08:49 UTC, both images, 6 rounds each, no void; *measured*,
rows [`lab/redial-after-drop/rows/beats-1/`](../../../lab/redial-after-drop/rows/beats-1/), `beats.txt` and `summary.txt`
per image). The stall held with beat.js loaded (Safari's first step only, 8 of 8 rounds; Chrome 7 of 7, 4 of 4).

* **The view worker is the silent one.** In 8 of 8 Safari rounds its first beat the page got came 15.04–16.45 s after the
  first step, and the page showed the loss 0.00–0.52 s after that beat (one at −0.01 s; corrected 2026-12-23, was "at
  the loss, its status shown within 0.4 s": the worker beats first, and §6's fixed ~16 s end stands); the downloader and the three decoders beat throughout, their
  longest silence 0.12–0.46 s. Chrome's view worker: 0.24–0.62 s at most.
* **No call holds it.** Not one WebGL call, canvas setter or `postMessage` in the view worker took 20 ms or more; the one
  gap posted was 0.44 s after the loss. So the thread is held **between tasks**, after a paint's last call returned:
  the frame's hand-off to Safari's compositor (*derived*: nothing else the worker runs is outside a timed call or a
  beat).
* In one round (`macos-15`, `one`, order 1) the step's own ask was written at 14.97 s and its frame never painted: the
  hold there began before the step, after frame 1's paint. The hold follows a paint, the first or the second.
* So §6's open question is read: the view worker, not the downloader, by their own beats.

## 9. A kept drawing buffer, and a repaint after a restored context (pre-registered 2026-12-23, by the session that runs it)

*Decision*: whether `preserveDrawingBuffer: true` ships as the fix (§8's second outcome, its simplest option), and whether
the painter paints again once Safari restores the context.

* **The fix** (theory): with the buffer kept, the hand-off copies it rather than swapping, so the worker does not wait for
  a buffer the compositor holds. **Holds** if `500ms-preserve` paints 7 of 7 steps in every round of both images with the
  view worker's longest silence under 2 s, and `chrome-500ms-preserve` paints 7 of 7 with each step painted no later than
  `chrome-500ms`'s by more than 0.1 s at the median. **Refuted** by any Safari round stalled; then the explicit
  `transferToImageBitmap` hand-off is next (a change to the page's canvas, proposed before it is built).
* **The restore** (product, both copies): `webglcontextrestored` remakes the painter's state and repaints the current
  frame. **Holds** if, in `one`, the view worker draws again after the loss; if Safari never restores the context, the
  page says so and the loss stays final on these runners.

**The run**: `variant.sh` copies the viewer and flips only that flag; `run.sh` serves the copy on ports 8768 (Chrome) and
8769 (Safari) beside the product's pages. Arms `500ms`, `500ms-preserve`, `one`, `one-preserve`, `chrome-500ms`,
`chrome-500ms-preserve`, two rounds each, seed 1224, both images, beat.js loaded in both copies. The first run in which
every arm reads is counted.

**Result, run 51291379017** (rig `3b839fea0`, 2026-12-23 08:53–09:04 UTC, both images, 12 rounds each, no void; *measured*,
rows [`lab/redial-after-drop/rows/preserve-1/`](../../../lab/redial-after-drop/rows/preserve-1/)).

| arm | steps painted | view worker's longest silence | after the loss |
|---|---|---|---|
| `500ms` | the first, then the last at 15.41–15.69 s; 4 of 4 | 15.06–15.10 s from the first step | the last step's frame painted; no silence over 0.12 s to the round's end (18 s) |
| `500ms-preserve` | the same, the last at 15.47–15.74 s; 4 of 4 | 15.06–15.46 s | the same |
| `one`, `one-preserve` | the one step; 8 of 8 | 15.06–16.52 s | draws after the loss in 8 of 8 (the frame was painted before the hold) |
| `chrome-500ms`, `-preserve` | 7 of 7; 8 of 8 | 0.23–0.66 s | never lost; each step painted within 0.01–0.10 s of the other copy's |

* **A kept drawing buffer does not free the thread: refuted**, 4 of 4 rounds, both images.
* **The restore holds**: Safari restores the context about 0.1 s after the loss, and the painter paints the reader's
  current frame on it: in `one` and `one-preserve` 8 of 8 rounds, as pre-registered, and in all 16 Safari rounds of the
  run; in §8's run, before the handler, none of its 8 Safari rounds (4 `500ms`, 4 `one`). (*Corrected 2026-12-23*: this
  read "5 of 8" in the table and "8 of 8 `500ms` rounds" here; `beat_summary.py` compared the first and last beats after
  the loss, so a repaint before the first missed it. It now counts from the last beat before the loss, and both runs'
  `beats.txt` are regenerated from the same rows.) (*Corrected 2026-12-23*: this said the restored context does not hold
  the thread again, so the wait was about 15 s once per context. These rounds carried one paint on each restored
  context and watched 13.8–18.4 s after the loss, so they could not show it; §13 measured it: it holds again.)

## 10. The hand-off, on a stand-in (pre-registered 2026-12-23, by the session that runs it)

*Decision*: whether an explicit hand-off (`transferToImageBitmap` in the worker, `transferFromImageBitmap` on a
`bitmaprenderer` canvas in the page) frees Safari's thread. It is a change to the page's canvas, so it is **proposed, not
built**, and only if this stand-in shows it frees the thread; if the stand-in's product-shaped arm does not hold, the
stand-in decides nothing and the page says so.

**The stand-in** (`lab/redial-after-drop/handoff.html`, `handoff-worker.js`, driven by `handoff.py`): the product's paint
module, unchanged, in a worker with beat.js, painting a new 512 × 512 16-bit frame each paint: one, then seven 500 ms
apart, then 30 s watched. Arm `transferred` gives it the page's canvas by `transferControlToOffscreen`, as the product
does; arm `bitmap` gives it an `OffscreenCanvas` of its own and posts each frame's `ImageBitmap` to the page. Safari and
Chrome each; three rounds an arm, seed 1224, both images. *What it lacks*: the controller, the store, the downloader, the
decoders and the session; a frame made in the worker, not received.

*Predictions* (theory): `transferred` holds as the product does (a silence of about 15 s after a paint, then the loss);
`bitmap` holds no more than 2 s, every paint done. **Refuted** if `bitmap` holds as well (then no hand-off the page can
choose frees it on these runners, and the real-GPU check decides). Chrome: no silence over 1 s in either arm.

**Result, run 51293963914** (rig `fb4fb5493`, 2026-12-23 09:07–09:19 UTC, both images, 12 rounds each, no void;
*measured*, rows [`lab/redial-after-drop/rows/handoff-1/`](../../../lab/redial-after-drop/rows/handoff-1/), `handoff.txt`
per image; times from the second paint).

| arm | paints done (of 8) | worker's longest silence | context |
|---|---|---|---|
| `transferred` (Safari) | 2, then the other six at 15.04–15.10 s; 6 of 6 rounds | 15.34–15.78 s, from the second paint | lost at 15.06–15.61 s, restored within 0.67 s |
| `bitmap` (Safari) | 8, 0.6–0.7 s apart; 6 of 6 | 0.11–0.12 s | never lost |
| `chrome-transferred`, `chrome-bitmap` | 8; 12 of 12 | 0.24–0.34 s | never lost |

* **The stand-in holds as the product does**, so it can decide: the product's painter on a transferred canvas, with no
  controller, store, downloader or session, is held about 15 s from its second paint, 6 of 6.
* **The explicit hand-off frees it, on these runners: the prediction holds.** The same painter on its own
  `OffscreenCanvas`, its frame posted as an `ImageBitmap` ~~and shown by the page's `bitmaprenderer`~~, is never held and
  never lost, 6 of 6, both images. *Corrected 2026-12-27:* that the page showed it is not shown: `handoff.html` puts
  `data.image` only when it is not `null` and records nothing else, and in the product's viewer the same post reaches the page
  as `null` in Safari 27.2 on these runners ([`safari-paint-three-ways.md`](safari-paint-three-ways.md) §5), as does every bitmap
  a worker posts there, 2D's included (§9 there, run 52166291258). What was measured is
  the worker not held, not a frame shown. So the hold is the transferred canvas's own hand-off in Safari (*derived*), not the
  painter's calls.
* Not measured: whether Safari on a real Apple GPU holds at all; what the bitmap hand-off costs a reader (one more
  message a paint, and the frame shown by the page's thread, which a busy page then delays). Chrome's times here are
  the worker's, not when the frame reached the screen.

## 11. Proposed, not built: the bitmap hand-off (2026-12-23)

The view worker paints into an `OffscreenCanvas` it makes, and after each paint posts `transferToImageBitmap()` to the page,
which shows it with `transferFromImageBitmap` on a `bitmaprenderer` canvas; the page's canvas is no longer transferred.
It changes the view's page half and its worker's paint call (`client/view/view.js`, `view-worker.js`), so it is a
structural change, proposed here for review. *Theory, to be measured on the product:* Safari's steps all paint on these
runners; the cost is the page's thread on every frame shown. *Decides it:* the owner's steps on a real Mac or iPhone
first: if real hardware does not hold, the restore (built) bounds the runners' wait and nothing more is owed; if it
holds, the hand-off is built and measured on the product, Safari's arms and Chrome's step-to-screen time interleaved.
(*Corrected 2026-12-23* by §13: the restore does not bound the runners' wait, a restored context holds again, so the
hand-off is owed on these runners whatever real hardware shows; the owner's check decides only whether readers on
real hardware are hit as well. *Superseded 2026-12-23* by §17: the same hand-off made in the worker, onto a
`bitmaprenderer` context of the transferred canvas, frees the thread too, keeps the page's canvas transferred and sends
no frame through the page's thread; it changes the view worker's paint call only, and `client/view/view.js` stays.)

## 12. For the owner (2026-12-23)

The freeze has a precise cause now. On these Mac test machines, Safari stalls our viewer's drawing thread for about
15 seconds right after it shows a picture: not while drawing, and most likely at the moment the finished picture is
handed to the screen (inferred, and shown on a test page, not on the viewer itself). Everything queued behind that
thread waits, including the asks for the next frames. Within a second after the stall ends, Safari gives up its
graphics context. The viewer now redraws as soon as Safari gives the context back, so it no longer freezes for good.
But it is not enough: a later check stepped through frames after that recovery, and the stall came back at the next
picture, every time (*corrected 2026-12-23*: this said it does not freeze again in that session; the earlier rounds
had shown only one picture after the recovery). So on these machines a reader would wait about 15 seconds every
picture or two. We also found a way around the stall: when the drawing thread hands the picture over as an image that
the page puts on screen, instead of drawing straight onto the page's canvas, Safari never stalled on the same
machines. That changes how the viewer's page shows its pictures, so it is a proposal, not built; on these machines it
is now the only fix found. Your quick check on a real Mac or iPhone (`?preset=on-demand`, press the right arrow a few
times) tells whether real readers are hit too: if it freezes, the hand-off is urgent; if not, it is still owed for
Safari on machines like these test ones.

## 13. Steps on a restored context (pre-registered 2026-12-23, by the session that runs it)

*Decision*: whether the restore (built, §9) is enough on these runners. §9's rounds carried one paint on each restored
context and sent no step after it, so they cannot show a hold after a restored context's next paint (§8: the hold
follows a paint, the first or the second).

* **Holds**: in `after-restore`, all 7 steps after the restore paint, and the view worker's longest silence from the
  first of them is under 2 s, every round of both images. Then §9, §11's rule and §12 stand, scoped to these rounds.
* **Refuted**: a second silence of about 15 s after a step on the restored context. Then the reader on these runners
  waits about 15 s every one or two steps, the restore is not enough, and §11's bitmap hand-off is owed on these
  runners whatever real hardware shows.
* **Neither**: no loss within 45 s of the first step, or no draw after it; the round says so and decides nothing.

**The run**: `held_asks.py` arm `after-restore`, the product's Safari page: one step; once the page shows the loss and
the view worker's draw count passes its last count before the loss, seven steps 500 ms apart, then 30 s watched.
Interleaved with `500ms` (§3), two rounds each, seed 1224, both runner images, beat.js loaded (§8); workflow
`safari-paint-hold.yml`, read by `beat_summary.py` and `held_summary.py`. The first run in which every arm reads is
counted. *Fixtures*: §3's (80 copies of one 16-bit grey frame on the runner's loopback); GitHub's macOS runners,
virtual machines, not a real Apple GPU (§10).

**Result, run 51299294269** (rig `8cb166661`, 2026-12-23 09:35–09:42 UTC, both images, 4 rounds each, no void; *measured*,
rows [`lab/redial-after-drop/rows/restore-1/`](../../../lab/redial-after-drop/rows/restore-1/), `summary.txt` and
`beats.txt` per image; times from the first step).

| arm | the restore | steps after it | view worker's longest silence from them | the last step's frame |
|---|---|---|---|---|
| `after-restore` | lost at 15.07–15.74 s, drawn again at 15.62–16.68 s | from 15.79–16.71 s: the first painted 0.02–0.05 s later, the other six never | 15.03–15.53 s, starting at the first; 4 of 4 | painted at 31.38–34.35 s, 12.6–15.3 s after the last step |
| `500ms` | lost at 15.56–15.71 s | none sent | — (15.06–15.70 s from the first step) | painted at 15.62–15.77 s; 4 of 4 |

* **A restored context holds again: refuted, 4 of 4 rounds, both images.** The restore's repaint and the next step's
  paint went through, and then the view worker ran nothing for about 15 s, as on the first context; the steps' asks
  were written 15.12–15.14 s after the first of them. The other workers beat throughout (longest silence 0.11–0.31 s).
  The hold follows the context's second paint, the restore's being its first (*derived*, as §6's "second paint").
* So on these runners the reader waits about 15 s every second paint, the restore included, not once per session:
  the restore turns a permanent freeze into repeated ones. By this section's rule, §11's hand-off is owed on these
  runners whatever real hardware shows. Not read: whether the context was lost a second time (the page's status keeps
  the first loss's text after a restore).

## 14. What WebKit's source says about the hold (a reading, 2026-12-23)

*Decides:* whether readers on real Apple devices are likely hit by the hold (§12, PR 731); no Apple device is at hand,
so the source carries what it can. *Read at* WebKit's `safari-7625.2.8.18-branch`, `d953bbedb`: the runners' own Safari
27.2 is WebKit 7625.2.8.18 (its GPU process reports "Version: 21625 (21625.2.8.18.4)", "Source Version:
7625002008018004", **measured**, §15). The GPU process's and ANGLE's files were first read at `safari-7626-branch`,
`2c302603f` (WebKit-7626.1.17); the lines cited below from them are the runners' own, at `d953bbedb` (*corrected
2026-12-23*: they were cited at *7626*); only the layout tests in (3) are still read at *7626*. Paths are under `Source/`. Every claim is
*theory*, read and not run, unless §15 is cited for it.

**(1) The path, call by call.**

* A draw on a transferred `OffscreenCanvas` posts its commit as a task of the worker's own:
  `scriptContext->postTask(... commitToPlaceholderCanvas(); ...)` (`WebCore/html/OffscreenCanvas.cpp:417`), so the commit
  runs after the paint's task returns, outside every call `beat.js` timed: §8's "between tasks".
* The commit (`OffscreenCanvas.cpp:404–409`): `m_context->prepareForDisplay();` when
  `m_context->compositingResultsNeedUpdating()` (`:404`), then
  `surfaceBufferToImageBuffer(CanvasRenderingContext::SurfaceBuffer::DisplayBuffer)`, then `setPlaceholderBuffer(...)`.
* `surfaceBufferToImageBuffer` makes a new image buffer on the worker's rendering backend and **waits for it** before
  copying WebGL's buffer into it: `m_readDisplayBuffer = createImageBufferForWebGLContextReads(...)`, then
  `buffer->flushDrawingContext();` under the comment "FIXME: Remote ImageBuffers do not flush the buffers that are drawn
  to a buffer." (`WebCore/html/canvas/WebGLRenderingContextBase.cpp:797,807–810`). For a buffer with draws pending the
  flush is a synchronous call to the GPU process, `sendSync(Messages::RemoteImageBuffer::FlushContextSync());`
  (`WebKit/WebProcess/GPU/graphics/RemoteImageBufferProxy.cpp:438`). §15 finds the worker in exactly this call.
* `drawImage` of a WebGL canvas onto a 2D one reads through the same function (`makeRenderingResultsAvailable`, §15's
  stacks), so `copied` takes the same wait. `transferToImageBitmap` does not: it reaches `WebGLRenderingContextBase::transferToImageBuffer`
  (`OffscreenCanvas.cpp:291`), which makes its buffer, prepares, copies and paints with **no** `flushDrawingContext`
  (`WebGLRenderingContextBase.cpp:878–885`). That is why the bitmap hand-off
  is not held (*derived*; measured §10, §15; *corrected 2026-12-27:* the worker not held, its frame not shown to reach the page,
  [`safari-paint-three-ways.md`](safari-paint-three-ways.md) §5).
* **The ~15 s.** The worker's channels to the GPU process are made with `gpuProcessTimeoutDuration()`, which is
  `constexpr Seconds defaultTimeoutDuration = 15_s;` unless the process is being debugged
  (`WebKit/WebProcess/WebProcess.cpp:1565–1566`; the channels' construction,
  `RemoteRenderingBackendProxy.cpp:111`, `RemoteGraphicsContextGLProxy.cpp:88`).
* **Why the context is then lost.** The failed send logs "RemoteGraphicsContextProxy::sendSync - failed" and calls `didBecomeUnresponsive();` (`RemoteImageBufferProxy.cpp:173`),
  which reaches the UI process, whose handler logs "GPUProcess with PID %d became unresponsive, terminating it" and calls
  `terminate();` (`WebKit/UIProcess/GPU/GPUProcessProxy.cpp:844–845`). Every WebGL context then sees its channel close
  and is lost (`abandonGpuProcess(); markContextLost();`, `RemoteGraphicsContextGLProxy.cpp:606–607`), a real
  loss that WebGL restores once the GPU process is relaunched: the loss 0–0.52 s after the worker resumes in §8, though
  in §15's rows it can come first (`macos-26` `transferred-8`: lost at 15.09 s, the worker's silence ending at 15.69 s),
  and the restore within 0.67 s (§9, §10). §15's log shows this sequence in every held round.
* **Which read holds.** §8, §10, §13 and §15 agree on one rule: on a context, the first read through
  `surfaceBufferToImageBuffer` passes and the second holds (the restore's repaint is a new context's first). Why the
  second sync is not answered is **not decided by the source** read here: the read keeps its buffer
  and returns it with no flush while no new draw is made (`:795–796`); a frame's `prepareForDisplay` drops it
  (`m_readDisplayBuffer = nullptr;`, `:5691`), so the next read makes a new one and flushes it (`:907` drops it too, but
  on a size change, which the stand-in never makes). The source shows neither why that new buffer has a draw pending to
  flush, nor what the second read inherits from the first. (*Corrected 2026-12-23*: this said each read makes a new
  buffer.)

**(2) What frees the wait on a real GPU, and what the virtual machine lacks.** Nothing frees it: the source has no
wait without a deadline, and §15 measured that the GPU process is **not working** during the hold: its WebGL and
rendering work queues sit in `semaphore_wait_trap`, their idle wait for work, in 8 of 8 held rounds, while the worker
waits on "semaphore owned by com.apple.WebKit.GPU". So the hold is not a slow virtual GPU finishing late; it is a
request the GPU process never answers (*derived*). The one difference between the images in the log, the web content
process refused an IOSurface ("IOSurface open failed: e00002e2 (likely sandbox violation)"), appears on `macos-26` only,
and both images hold. *What would hold a real device too* (theory): the same request left unanswered, which nothing read
ties to the virtual machine; *what would spare it*: a timing or a GPU-process state particular to these machines, not
found in the source read. Neither is shown.

**(3) WebKit's own record.** No layout test in the tree read (*7626*) reads a worker's WebGL canvas twice and checks
the frame reached the screen: `LayoutTests/webgl/webgl-worker.html` reads results back,
`fast/canvas/offscreen-nested-worker-serialization.html` paints a 2D canvas once in a nested worker. The mac expectations
mark `offscreencanvas-transfer-image-bitmap.html` "[ Pass Timeout ]" on Sequoia debug arm64 (bug 296300). WebKit's bug
search for "transferControlToOffscreen", "OffscreenCanvas placeholder", "OffscreenCanvas context lost" and "GPU
process unresponsive WebGL" (2026-12-23) finds no report of this hold; the nearest, 274301 ("render not work in
offscreencanvas in some case", Safari 17.4.1), hands a canvas between workers. How other public viewers show a worker's
WebGL in Safari: see (5).

**(4) Whether any fault is ours.** None the source or the stacks make one. The commit is posted at any draw, with or
without `requestAnimationFrame` (`OffscreenCanvas.cpp:417`). The product sets the canvas's size only when it changes
(`client/paint/paint-worker.js:232`); the stand-in never does (512 × 512 from the page) and holds as the product. The
view worker is the page's worker, not nested (`client/view/view.js:25,53`), as the stand-in's is. The wait is inside
WebKit's own read of the canvas, reached by any page that shows a worker's WebGL on a transferred canvas or draws it
onto another canvas.

**(5) How other public viewers put a worker's WebGL on screen** (a survey of their own code and docs, 2026-12-23).
None found hands the frame off by `bitmaprenderer`, in the worker or in the page; the two that draw WebGL in a worker
do it as the product does, and the one medical viewer read draws on the page's thread.

* three.js, example `webgl_worker_offscreencanvas.html` (branch `dev` at `db4f9a24cd39`): the page's canvas transferred,
  the renderer in the worker, drawn on every animation frame (`jsm/offscreen/scene.js`: `new THREE.WebGLRenderer( {
  antialias: true, canvas: canvas } )`, `self.requestAnimationFrame( animate )`). For Safari it checks only the
  version: "If it's Safari, then check the version because Safari < 17 doesn't support OffscreenCanvas with a WebGL
  context." then `supportOffScreenWebGL = safariVersion >= 17;`, and `canvas2.transferControlToOffscreen()`.
* Babylon.js, its documentation's *Using Offscreen Canvas* (`BabylonJS/Documentation`, `master`): "Starting with
  Babylon.js v4.1, you can create an engine inside a worker by initializing it with an offscreen canvas.", with `var
  offscreen = canvas.transferControlToOffscreen();` and `worker.postMessage({ canvas: offscreen }, [offscreen]);`. No
  word on Safari.
* Cornerstone3D (`cornerstonejs/cornerstone3D`, `main` at `48fccf0f4e9d`), the rendering library of a public medical
  viewer: no worker draws; WebGL renders into an offscreen canvas on the page's thread, copied to each viewport's 2D
  canvas by `onScreenContext.drawImage( offScreenCanvas, … )` (`packages/core/src/RenderingEngine/ContextPoolRenderingEngine.ts`),
  the read §15's `copied` held on, but in a worker; whether it holds on the page's thread is not read.
* WebKit bug 286707, "OffscreenCanvas with WebGL goes blank" (NEW, 2025-01-29, Safari 18): "When displaying a canvas
  that has been transferred to an offscreen canvas, the offscreen canvas may go blank", after Safari is in the
  background; not this hold, the nearest report found.

So the engines that show a worker's WebGL in Safari use the product's shape, with continuous animation frames, and
none was found that measured Safari on demand; the worker-side `bitmaprenderer` hand-off of §17 is not found in use
(*searched*: the three repositories and docs above and a web search, not an exhaustive survey).

## 15. Where Safari waits, read on the runner; a copied hand-off (pre-registered 2026-12-23, by the session that runs it)

*Noted 2026-12-23*: pre-registered and run by one session, as its brief asked; the standing rule asks for a session
that does not run it. §17 is pre-registered and run by one session too, as its brief asked.

*Decision*: whether §14's reading of WebKit's source holds on the runner, and whether a hand-off that keeps the frame off
the page's thread (`copied`) frees the hold as `bitmap` does. If it does, it is proposed beside §11's; if not, §11's stays
the only fix found.

*Theory* (§14, from the source, not checked): the hold is a synchronous call from the worker's thread to Safari's GPU
process in the canvas's commit to its placeholder, which gives up after WebKit's 15 s; the web process then reports the
GPU process unresponsive, the UI process terminates it, and the context is lost and restored when it relaunches.

**The run**: `handoff.py --stacks`, §10's stand-in with one more arm: `copied` paints into the worker's own
`OffscreenCanvas` and draws it with `drawImage` onto the transferred canvas's 2D context. Arms `transferred`, `bitmap`,
`copied` in Safari, the same three in Chrome, two rounds each, seed 1224, both runner images, workflow
`safari-hold-source.yml`. In every Safari round, from the last step's send, `held_stacks.sh` samples every thread of
Safari's GPU and web content processes for 4 s (`spindump`), and after the round keeps the WebKit log's lines of the
last 75 s that name a timeout, an unresponsive or terminated process, a lost context or the GPU process. The first run in
which every arm reads is counted. *Fixtures and limits*: §10's; the runners' virtual GPU; `spindump` and `log` as root.

*Predictions* (theory):

* `transferred` holds as in §10 (6 of 6 there). During its hold, the stacks show the worker's thread in the web content
  process waiting in a synchronous send under `OffscreenCanvas::commitToPlaceholderCanvas`; the log shows a failed
  synchronous send and the GPU process terminated as unresponsive, within 1 s of the loss. **Refuted** if the log names
  no unresponsive or terminated GPU process in a round that lost its context (the loss then has another source), or if
  the worker's thread is not in that commit during the hold.
* The GPU process's stacks name what its work queue waits on; the source does not predict it (§14 (2)), so any reading
  is reported as found.
* `bitmap`: no hold, as in §10. `copied`: the source does not decide it: it holds if the wait is in the placeholder's
  path (shared by every context), not if it is in WebGL's display buffer (§14 (1)). Chrome: no hold in any arm.

**Result, run 51339378722** (rig `54f0ec093`, 2026-12-23 13:05–13:18 UTC, both images, 12 rounds each, no void;
*measured*, rows [`lab/redial-after-drop/rows/stacks-1/`](../../../lab/redial-after-drop/rows/stacks-1/): `handoff.txt`,
each Safari round's `stacks/<arm>-<order>-log.txt` and `stacks-summary.txt` per image; the full `spindump`s, 8 MB each,
only in the run's artifacts. Safari 27.2 = WebKit 7625.2.8.18 on both images; times from the first step).

| arm | paints done (of 8) | worker's longest silence | context |
|---|---|---|---|
| `transferred` (Safari) | 2, the other six at 15.06–15.09 s; 4 of 4 rounds | 15.55–15.77 s | lost at 15.09–15.77 s, restored within 0.63 s |
| `copied` (Safari) | 1, the other seven at 15.03–15.12 s; 4 of 4 | 15.58–15.96 s | lost at 15.58–15.96 s, restored within 0.04 s |
| `bitmap` (Safari) | 8; 4 of 4 | 0.11–0.16 s | never lost |
| Chrome, each arm | 8; 12 of 12 | 0.24–0.56 s | never lost |

* **The prediction holds: the hold is a synchronous request the GPU process never answers.** In 8 of 8 held rounds the
  log has "RemoteGraphicsContextProxy::sendSync - failed, name:RemoteImageBuffer_FlushContextSync,
  error:FailedToAcquireReplyBufferSpan" at 15.01–15.03 s, then within 0.01 s "GPUProcess with PID … became
  unresponsive, terminating it" and "gpuProcessExited: reason=Unresponsive"; in the 4 `bitmap` rounds, none. Each
  round's log kept the last 75 s, longer than the gap between rounds, so a log can hold its predecessor's lines
  (`bitmap-11` holds `copied-10`'s failure): these lines are given to rounds by their times (*added 2026-12-23*).
* **The worker waits in WebKit's read of the canvas**, 8 of 8: `transferred` in the commit task
  (`OffscreenCanvas::scheduleCommitToPlaceholderCanvas` → `WebGLRenderingContextBase::surfaceBufferToImageBuffer` →
  `RemoteImageBufferProxy::flushDrawingContext` → `semaphore_timedwait_trap`), `copied` in its `drawImage`
  (`CanvasBase::makeRenderingResultsAvailable` → the same two), "blocked by semaphore owned by com.apple.WebKit.GPU".
  Refines §14 as first pushed (`26c542901`), which placed it in the worker's copy to the layer: the read before it.
* **The GPU process is idle meanwhile**: its "RemoteGraphicsContextGL work queue" and "RemoteRenderingBackend work queue"
  threads are in `semaphore_wait_trap` in every sample (200–344 a round; *corrected 2026-12-23*, was "all 243
  samples", one round's count), 8 of 8 rounds, as in the `bitmap` rounds. So nothing in it waits
  on the GPU (*derived*).
* **`copied` holds: refuted as a fix.** A 2D canvas fed by `drawImage` reads the WebGL canvas the same way, and holds
  one read earlier (its first step, the canvas's second read). Only the bitmap hand-off avoids the read (§14 (1)).
* Not read: why the GPU process leaves the request unanswered (a lost wake-up, a request to a buffer it has not made,
  or another cause: the stacks show only that it is idle); whether a real Apple GPU changes that. The error's name
  narrows it (*theory*, added 2026-12-23): `FailedToAcquireReplyBufferSpan` is returned when, after the message is
  written to the stream buffer and `wakeUpServer` called, no reply appears within the timeout
  (`WebKit/Platform/IPC/StreamClientConnection.h:388–394` at `d953bbedb`); with the GPU process's stream queue idle, the
  request was most likely never read (a missed wake-up among the causes), not read and left unfinished.

## 16. For the owner (2026-12-23)

We read Safari's own source code at the exact version the test machines run, and caught Safari in the act. When our
viewer's drawing thread hands a picture to the screen, Safari first copies the picture inside its graphics helper
process and asks that process to confirm the copy. On the test machines, from the second picture on, the confirmation
never comes. Safari waits its built-in 15 seconds, decides the graphics helper is hung, kills it, and starts a new one,
which is why the picture is lost and then comes back. During those 15 seconds the helper was not busy at all; it was
idle, waiting for work. So this is not the test machines' slow virtual graphics chip; it is a request Safari loses
inside itself. That makes it more plausible, though not shown, that a real Mac or iPhone is hit too. Drawing the picture
onto a second canvas instead hits the same wait; handing it over as an image (the bitmap hand-off) never goes through
that step, and never froze. **Recommendation: build the bitmap hand-off now** (§11, held for your check; *corrected 2026-12-23* by §17: build it
in the worker, onto the canvas the page already hands it, not through the page),
measured on the product with Chrome's step-to-screen time interleaved, rather than wait for a device: it is small,
it avoids the step that hangs by Safari's own code, and the device check then only tells how urgent it was. Reporting
the hang to WebKit, with the test page, is yours to decide.

*Added 2026-12-23 (§17).* We then tried the same image hand-off without involving the page at all: the drawing thread
turns its finished picture into an image and puts it on the screen canvas it already owns. It never froze either, on
both test machines, every time. So the fix to build is that smaller one: only the drawing thread's last step changes,
the page stays as it is, and no picture has to travel through the page's own thread, which a busy page would delay.
Still owed: that the picture really appears (the test checked the calls, not the screen) and what it costs per frame,
both measured on the viewer itself.

## 17. The worker's own bitmap hand-off (pre-registered 2026-12-23, by the session that runs it, which wrote neither §1–§16 nor their review)

*Decision*: which hand-off §16 recommends. **Held** (the new arm holds as `transferred` does): §16 keeps §11's, frames
through the page's thread to a page-side `bitmaprenderer`. **Not held** (it paints as `bitmap` does): §16 recommends the
worker's own, which keeps the transferred canvas, sends no frame through the page's thread and leaves `client/view/view.js`
as it is; the change is then the view worker's paint call only. Either way the held bitmap hand-off's brief is restated by
the coordinator from the result.

**The arm** `worker-bitmap`, in §10's stand-in: the page transfers its canvas, as `transferred` does; the worker paints
into an `OffscreenCanvas` of its own (the WebGL canvas, as in `bitmap`), and after each paint calls
`transferToImageBitmap()` on it and `transferFromImageBitmap` on a `bitmaprenderer` context of the transferred canvas, in
the worker. Chrome's twin `chrome-worker-bitmap`. The run: `handoff.py --stacks`, arms `transferred`, `bitmap`,
`worker-bitmap` and the same three in Chrome, two rounds each, seed 1224, interleaved, both runner images, workflow
`safari-hold-source.yml`. `held_stacks.sh log` now keeps the log since the round began (§15's kept the last 75 s, so its
attribution of lines to rounds is by their times). The first run in which every arm reads is counted. *Fixtures and limits*: §10's and §15's; the runners'
virtual GPU; the stand-in, not the product's viewer, so no number here is a reader's wait.

*Prediction* (theory, from the source at `d953bbedb`): not held. `transferToImageBitmap` reaches `transferToImageBuffer`,
which has no `flushDrawingContext` (`WebGLRenderingContextBase.cpp:878–885`); the transferred canvas's commit then reads
`ImageBitmapRenderingContext::surfaceBufferToImageBuffer`, which returns its buffer with no flush
(`WebCore/html/canvas/ImageBitmapRenderingContext.cpp:110–120`). So no read in the path waits on the GPU process: every
paint done within 2 s of its send, the worker's longest silence under 2 s, the context never lost, no
`FlushContextSync` failure in the round's log. The source does not decide whether `setPlaceholderBuffer` with a buffer that
has draws pending waits elsewhere. **Refuted** if `worker-bitmap` holds in any round (a silence over 2 s, or a lost
context); the round's stacks then say where. `transferred` holds and `bitmap` does not, as in §10 and §15; Chrome: no
silence over 1 s in any arm.

**Result, run 51347854385** (rig `4ec1cf074`, the pre-registration's own commit, created 13:48:00 UTC after its push;
2026-12-23 13:50–13:59 UTC, both images, 12 rounds each, no void; *measured*, rows
[`lab/redial-after-drop/rows/worker-bitmap-1/`](../../../lab/redial-after-drop/rows/worker-bitmap-1/): `handoff.txt`, each
Safari round's `stacks/<arm>-<order>-log.txt` and `stacks-summary.txt` per image; Safari 27.2 and Chrome 159 on both;
times from the first step).

| arm | paints done (of 8) | worker's longest silence | context | `FlushContextSync` failure in the round's log |
|---|---|---|---|---|
| `transferred` (Safari) | 2, the other six at 15.04–15.11 s; 4 of 4 rounds | 15.40–15.71 s | lost at 15.06–15.71 s, restored within 0.36 s | 4 of 4 |
| `worker-bitmap` (Safari) | 8, the last at 3.74–3.94 s; 4 of 4 | 0.12–0.13 s | never lost | 0 of 4 |
| `bitmap` (Safari) | 8; 4 of 4 | 0.12–0.23 s | never lost | 0 of 4 |
| Chrome, each arm | 8; 12 of 12 | 0.25–0.36 s | never lost | (not read) |

* **The prediction holds: the worker's own bitmap hand-off is not held**, 4 of 4, both images: every paint done at its
  step (the last at 3.74–3.94 s), the worker never silent past 0.13 s, the context never lost, and no failed flush or unresponsive
  GPU process in its rounds' logs (each now cut at its round's start). Its stacks find the GPU process's work queues idle
  as in every other round. So a `bitmaprenderer` on the **transferred** canvas, fed in the worker, avoids the held read
  as the page-side one does (*measured*), as the source predicted: its commit reads an unaccelerated buffer of the
  bitmap context with no flush (`ImageBitmapRenderingContext.cpp:110–120`; the buffer is `RenderingMode::Unaccelerated`,
  *theory*).
* `transferred` and `bitmap` repeat §10 and §15; Chrome holds in no arm.
* *Limits*: the stand-in, not the product's viewer (no controller, store, downloader, decoders or session), so these
  times are not a reader's wait; the runners' virtual GPU; two rounds an arm an image. **Not measured**: that the frame
  reached the screen (no arm here reads the screen; the worker's calls returned), what the extra
  `transferToImageBitmap` costs a frame, and any real Apple GPU.

*Verdict, with its scope*: on these runners, the worker's own hand-off frees Safari's view worker as §11's does, without
sending each frame through the page's thread. §16's recommendation moves to it (corrected there).
