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
  workers, waits on a fixed ~16 s timeout; which worker or call is not read by this run.
* **A second defect, derived from the same rows**: once the context is lost the painter never paints again
  (`client/paint/paint-worker.js` prevents the default on `webglcontextlost` and has no `webglcontextrestored` handler),
  so the page stays on the old frame for good: frames received after the loss, none painted, 20 of 20.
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
