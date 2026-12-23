# SAFARI-STEPPING-STALL-REVIEW: findings

*2026-12-23, blind (this session wrote none of the work). Read: `claude/safari-stepping-stall` at `0405a5b9a` (PR 726,
draft, into `claude/viewer-across-drops`), the page `docs/client/evidence/where-safari-holds-the-asks.md`,
`lab/redial-after-drop/` (`held_asks.py`, `held_summary.py`, `run.sh`), `.github/workflows/safari-held-asks.yml`,
`client/view/view-worker.js`, `client/view/controller.js`, `client/paint/paint-worker.js` at that commit; runs
51280453176 and 51283299912 (GitHub API). `recompute.py` here re-reads the committed rows independently of
`held_summary.py`.*

## What holds

* **Pushed before the first counted run.** `0efc53bbc` (07:51:50 UTC) pre-registers §1–§4; setup run 51280453176 was
  created 07:53:11 at `1f6658049`, the counted run 51283299912 08:09:26 at `ab1b92d5b`. Between `0efc53bbc` and
  `ab1b92d5b` the page is not touched; the rig moves the WebSocket arm's page to `127.0.0.1` after setup, disclosed in §5.
* **The rows are what the page says.** Two jobs, 12 rounds each, the seeded order, no void; `where.txt` gives macOS 26.7.3
  and 15.8.3, Safari 27.2, Chrome 159.0.8154.59. `held_summary.py` over the committed rows reproduces both `summary.txt`.
* **The numbers recompute** (`recompute.py`): probe silence 16.04–16.11 (`500ms`), 16.07–16.09 (`2s`), 16.04–16.10
  (`one`), 16.06–16.09 s (`ws-500ms`); loss 15.05–15.50, 15.06–15.65, 15.38–15.61, 15.04–15.55, 15.06–15.54 s; asks
  after the first 16.04–16.32 / 16.06–16.12 / 16.05–16.12 s; Chrome 1.15 s, every step painted. In `500ms` and `2s` the
  asks are written 0.00–0.08 s after the first probe answer that ends the silence.
* **(b) and (c) are refuted as the page says**: the WebSocket arm (`client ws` in its status line, `WebSocket session
  ended` in `server.log`) holds the same; the asks go out as soon as the probe answers again.
* **The page's main thread is not the one held** (the page does not say it; the rows do): the steps, timed by the page's
  own `setTimeout`, fire on schedule through the silence (`2s` to 12.02 s) and the page shows the loss at 15.x s.
* **The derived second defect** holds in the code: `paint-worker.js` prevents the default on `webglcontextlost`
  and has no `webglcontextrestored` handler; no frame painted after a loss, 20 of 20.
* **The workflow** keeps the file's *CI machines* rule (push to the row's branch only, `contents: read`, no secret,
  actions pinned by commit, rows as an artifact, no existing workflow touched). Outside `lab/`, `docs/` and the new
  workflow nothing changed. The comment budget passes and `docs/lines/client.md` is 12 284 bytes on a scratch merge onto
  `claude/viewer-across-drops` (limit 12 288). `held_asks.py`, `held_summary.py` compile; `run.sh` parses.

## B1 (blocker): the thread named is not the one the rows show held

The verdict (§6, the Result, `design.md` §Open, `redial-after-a-drop.md`'s correction, the line doc, and
SAFARI-PAINT-HOLD-FIX's premise) says the **view worker's** thread answers nothing **until Safari gives up the WebGL2
context**, and that the asks leave "as soon as the thread runs". Two things in the code and the rows say otherwise:

1. **The probe does not isolate the view worker.** `controller.telemetry()` begins `await this.client.telemetry()`, a
   round trip over the port to the downloader's worker (`client/transport/consumer.js`, `kind: "telemetry"`); the asks
   too are written by the downloader. A silent probe and held asks are what a held view worker, a held downloader, or
   messages held between them all predict. (*Derived*, from the code.)
2. **The view worker ran before the release, and the release does not follow the loss.** "The WebGL2 context was lost"
   is posted by the painter's `webglcontextlost` handler, on the view worker's thread (`view-worker.js` line 61). In every
   probed round, 16 of 16, it reached the page 0.48–1.00 s before the first probe answer; the release falls at
   16.04–16.10 s from the first step (16.05 s from the paint in the round whose paint came at 0.19 s), a spread of 0.06 s,
   while the loss spreads 0.61 s (15.04–15.65). *Measured*, per round in `recompute.txt` (`recompute.py`'s output). So the
   hold ends on a fixed ~16 s from the second paint, not at the loss; and the view worker was not held continuously
   through it.

What stands: the stall is in the page's workers, not the transport or the server; it follows the second paint; it
ends about 16 s later; the painter never repaints. What the rows do not say: which worker, or which call.

Per round (`macos-26` then `macos-15`; seconds from the first step: last answer before, loss shown, first answer after, lag):
500ms 0.13/15.65/16.24/0.59, 2s 0/15.61/16.09/0.48, ws 0/15.06/16.06/1.00, ws 0/15.36/16.07/0.71, one 0/15.04/16.04/1.00,
one 0/15.37/16.04/0.67, 2s 0/15.56/16.07/0.51, 500ms 0/15.40/16.06/0.65; 500ms 0/15.06/16.06/0.99, 2s 0/15.48/16.09/0.61,
ws 0/15.43/16.07/0.64, ws 0/15.54/16.09/0.55, one 0/15.36/16.04/0.68, one 0/15.55/16.10/0.55, 2s 0/15.38/16.07/0.69,
500ms 0/15.29/16.04/0.75.

## Minors

* **m1.** "20 of 20" is the stall and the loss; the probe's silence is 16 of 16 (`as-counted` has no probe), and the asks
  written within 0.1 s of the probe's first answer is 8 of 8 (`500ms`, `2s`; `one` asks nothing, the WebSocket's are not
  logged). §6, the Result and `design.md` say 20 of 20 for the silence.
* **m2.** Safari's WebTransport sessions outlive their rounds: every Safari WebTransport round's session ends only at the
  job's end (`server.log`, 8 `closed by peer` at 08:25:23 and 08:23:55), so later rounds share a Safari with earlier pages
  live. The first round of each job (`500ms`, order 0, no earlier Safari page) holds the same, so the verdict does not
  rest on it; §3's "one fresh browser session a round" should name it.
* **m3.** `macos-26`'s `server.log` has a WebSocket `TLS handshake: peer doesn't support any known protocol` at
  08:13:53, inside round 0 (a WebTransport arm). Unexplained; no row reads it.

## Verdict

Not ready to merge as written. Fix row SAFARI-STEPPING-STALL-FIX (the page and its echoes corrected in place from these
rows; no run) and its review appended; SAFARI-PAINT-HOLD-FIX's brief gains a line: separate the view worker from the
downloader first.
