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
browser session a round. No cut in any arm. A third page, on `http://10.77.0.1:8767`, serves the WebSocket arm (its
policy admits `wss://10.77.0.1`). Limits: a CI runner's GPU is a virtual one; one runner a job; no phone, no real Mac.

**The probe.** `?telemetry=1` (the product's own panel) asks the view worker for its telemetry once a second, the next
ask after the answer; the rig times every change of that panel. While the view worker's thread is held, the panel does
not change.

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

*(after the run)*
