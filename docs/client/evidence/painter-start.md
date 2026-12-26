# The painter's start: at connect, or a task later

*Question:* does starting the view worker's painter (its WebGL2 context) directly at `connect`, rather than one task
later, change the first picture or the fill? *Protocol pre-registered 2026-12-26 by the session that made the change,
pushed before the first counted run.*

## Why the deferral existed, and why it went

`client/view/view-worker.js` `connect` read, at `claude/release-v0` `2c2fc1849`:

> `// A task later, so the dial has been posted: connect posts it after a microtask.`
> `setTimeout(() => startPainter(gl.canvas));`

*Source, read:* `connect` calls `DownloaderClient.join`, and `join` dials nothing (`client/transport/consumer.js`:
`return DownloaderClient.#open(opts, () => {});`, "A downloader the page already started and dialled"). The page posts
the dial before the view worker joins (`docs/ARCHITECTURE.md`'s sequence). So the deferral only orders the context's
creation one task after the port's handshake starts; the reason it states is gone. The change calls `startPainter`
directly. Nothing else moves: `startPainter` still awaits a lab's settle first, and `paint` still waits on `gl`.

*Theory:* the first picture needs both the context and a decoded frame; the frame's path (dial, session, first bytes,
decode) is hundreds of ms against one task's order on the view worker, so a tie is predicted on the first picture and
on the fill.

## Protocol

* **Decision.** Keep the direct call (a tie or faster), or put the deferral back (a slowdown).
* **Arms.** *parent*: `claude/release-v0` `2c2fc1849`. *change*: `cb08329de` on `claude/clean-ups-of-three`, the commit that makes the
  call direct, the only client file that differs. Each arm serves its own work tree's client.
* **Cell.** `lab/painter-start/time.mjs` (the timing behind `cache-plan.md` §11.17, unchanged but for its paths): one fresh
  Chromium profile an arm and round, headless; the default preset; a cold open then a reopen, each to `fill N ms` on the
  viewer's status line, reading `first picture N ms` and `fill N ms` from it. Loopback, one `series-server` built once.
* **Fixture.** `lab/painter-start/make_series.sh`: 600 frames, 512 × 512, 12-bit CT-like content, lossless HTJ2K,
  packed with digests.
* **Order.** 15 rounds; in each, the two arms in the order `run.sh` draws from seed `20261226 + round`.
* **Machine.** One GitHub `ubuntu-24.04` standard runner (the workflow `painter-start.yml`, on a push to this branch
  only). A runner's times are compared only between the arms on that runner, never quoted as a reader's.
* **Slowdown, which blocks the change:** for the cold open or the reopen, the change's median first picture or fill
  above the parent's by more than 10 %, with the change slower in at least 12 of the 15 pairs.
* **Prediction.** A tie on all four: medians within 10 %, neither arm slower in 12 of 15. *Refuted by* the slowdown
  above, or by the change faster by the same rule (the deferral would then have cost a reader time).
* **Limits, named before the run.** One series and one size; loopback, no link; a runner's CPU and SwiftShader or the
  runner's GL, not a phone's GPU; Chromium only; the first picture as the viewer's own clock gives it.

## Results

*Measured 2026-12-26*, GitHub run 51942971326 on one `ubuntu-24.04` runner (4 vCPUs, AMD EPYC 7763), the protocol
as written; 15 rounds, 60 rows, none missing. Medians, with the 4th and 12th of 15 in brackets, ms:

| | parent | change | change / parent | change slower |
| --- | --- | --- | --- | --- |
| cold, first picture | 191 [185, 202] | 189 [183, 199] | 0.990 | 7 of 15 |
| cold, fill | 1 728 [1 716, 1 795] | 1 729 [1 702, 1 804] | 1.001 | 6 of 15 |
| reopen, first picture | 183 [179, 193] | 193 [171, 197] | 1.055 | 9 of 15 |
| reopen, fill | 1 135 [1 116, 1 157] | 1 137 [1 119, 1 152] | 1.002 | 6 of 15 |

**Verdict: a tie, as predicted; no slowdown, so the direct call stays.** No cell is past 10 % or slower in 12 of 15;
the reopen's first picture, +5.5 % in median, is slower in 9 of 15, inside the arms' spread. *Scope:* the limits above:
one 600-frame 512² series, loopback, one runner's CPU and GL, headless Chromium, the default preset. Raw rows:
`claude/work-ledger:docs/queue/CLEAN-UPS-OF-THREE/run-51942971326/`.
