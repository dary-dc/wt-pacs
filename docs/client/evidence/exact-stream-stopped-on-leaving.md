# The exact frame's stream stopped when the reader leaves its slice: its trial

Row PR-STOP-ON-LEAVE-TRIAL (`claude/work-ledger:docs/queue-measure-2026-12-22.md`), 2026-12-23. The arm owed by
[`one-connection-for-both-series.md`](one-connection-for-both-series.md) §Under the new goal §5 (U:§5) once E failed J1
against PR ([`exact-frames-as-further-indexes.md`](exact-frames-as-further-indexes.md), the two-downloader advocate's). The
cancel is the one U:§3 counts. Labels: **read** (code), **derived** (arithmetic on what is cited), **measured** (rows here),
**theory**.

## The decision

*Decides:* whether stopping the exact frame's stream when the reader leaves its slice (PRS) takes J1 (a jump to the last slice
100 ms after the press) below PR's (two downloaders, the fill paused with its streams stopped while an exact frame is owed)
without costing the press, and at what bytes sent for each byte needed.

| outcome, by the rule below | leads to |
| --- | --- |
| J1 below PR's on at least one decided form, slower beyond the margin on none; the press and the link bytes pass on every decided form | PRS proposed to the owner over PR, its lines counted (below) |
| J1 no faster than PR's on every decided form (no gain), or slower on any | PR stays as it is; the cancel is not built into the product |
| the press or the link bytes fail on a decided form | PR stays; the failing reading named |
| a form not decided (under 8 paired kept rounds, or an interval of the press or J1 still over twice its margin at 48 rounds) | the verdict holds on the forms decided and names the rest |

## Predictions (theory) and what refutes them

* **The press ties PR** on every form: in X the reader never leaves the slice, so no cancel is sent and PRS runs PR's code.
  Refuted by: the press's interval's upper end at or over the margin on a decided form.
* **J1 below PR's on DEEP18 and LOSS**, by up to the exact frame's remaining time on the link less the queue already holding
  it: the exact frame (2 113 277 B) takes 0.94 s at 18 Mbit/s and 0.85 s at 20 (U:§3, derived), so 100 ms after the press most
  of it is still at the server; under PR the jump's frame shares the link with it (PR's J1 medians in E's count: DEEP18 827
  ms, LOSS 1 196, measured there). **A smaller gain on LTE** (0.34 s a frame; a 3 300-packet queue). **No gain on CLEAN**
  (0.19 s a frame at 90 Mbit/s: by the jump and the stop's half round trip, nearly all of it has left). Refuted by: J1 not
  below PR's on DEEP18 or LOSS when decided.
* **Bytes sent for nothing** (the exact frame stopped, its bytes thrown away), U:§3 derived: about the press-to-jump time ×
  the rate plus what is in flight, up to the frame: at 100 ms 1.1 MB CLEAN (capped at the frame), 0.63 LTE, 0.25 LOSS, 0.23
  DEEP18, plus the stop's half round trip and the bytes in flight. A reader who comes back pays the 2.11 MB again. **Link bytes
  in XJ not above PR's**: PR sends the whole exact frame for a reader who left (kept for a return); PRS sends part of it.
  Refuted by: PRS's link bytes in XJ above PR's beyond their interval.

## What was built (PRS under the lab key `stopOnLeave`, PR's tree otherwise)

At `b16e8beb5` on `claude/pr-stop-on-leave` (from `claude/one-downloader-trial` `2f051f131`, where PR is the lab key `pause: "stop"`). The wire needed nothing: a stop on a media stream ends that stream only, and the server drops the
rest of its frame (`docs/WIRE.md` §FoD messages, read).

| part (U:§3) | where | its test, mutated |
| --- | --- | --- |
| a cancel on `requestFrame`: the ask rejected as cancelled, its stream stopped at once or when its head comes | `frame-session.ts` `cancelFrame` | `aCancelledAskStopsItsStream`; the stop not called, the later head not stopped, the waiter left armed: each fails |
| the consumer's side: the ask rejected at once, the downloader told | `consumer.js` `cancel` | `aCancelRejectsAndTellsTheDownloader`; the unasked frame's cancel sent, rejected as lost: each fails |
| its release in the downloader: the record let go, nothing failed to the consumer, asked again on the wire | `downloader.js` `ask`, the `cancel` message | `aCancelledAskIsReleased`; the release removed, the record kept, the key ignored: each fails |
| a third outcome in `#fetchExact`: the slice still asked, the fill's pause lifted, asked again only when shown | `controller.js` `show`, `#left`, `#askExactAhead` | `the stopOnLeave key cancels an exact ask when the reader leaves its slice`; no cancel, no third outcome, re-asked while near, `#fetching` kept: each fails |

**Counted** (source lines, tests and comments left out; `git diff -U0 2f051f131 b16e8beb5 -- client`, read): **+30 −3**, of
which 5 are the lab key's (its entry, the controller's field, its two hand-offs, the downloader's check). Nothing in the server.
Over the WebSocket the stop is not built: its one stream carries every frame, so a stop there would end the session, as PR's
`endStream({ stop })` would; the trial is QUIC only.

## The trial

* **Arms**, Williams order (`lab/order.mjs`): **REL** (reference), **PR** (`pause: stop`), **PRS** (`pause: stop`,
  `stopOnLeave`), the release's send window on every server. E is not an arm (decided against PR on J1).
* **Cells**: nearby **X** (the press 1 s after frame 0 shown) and **XJ** (the press, then J1 100 ms later, to the last slice).
  The rig of E's trial (`lab/exact-pauses/run.mjs`): LOSS, DEEP18, LTE, CLEAN; BBR on every leg; no relay; the link relay
  (`lab/scripts/link_impair.py`) without its byte count; bytes on the link from quinn's `udp_tx_bytes`, the view's session and
  the exact one's summed. **One change, pre-registered here** (`REFILL_XJ=1`): XJ also waits for the refill's end, now the last
  data packet of either port, so the exact frame PR keeps sending is counted whole and XJ's link bytes are a full visit's.
* **Readings**: the press to *✓ Lossless* (`xMs`); J1 (`jumpMs`); link bytes in XJ, the fill done (`linkBytes`); the exact
  session's bytes (`exactUdpTxBytes`) and whether its stream was stopped (`exactStops`, quinn's `stop_sending_rx`); the first
  picture, the refill end, link bytes in X and the servers' CPU reported, not ruled.
* **The pilot**, before the count, its findings written here first: each arm, XJ, DEEP18 and CLEAN, three visits: every visit
  completes and PRS's exact session shows a stop where the exact frame was still owed at the jump. Not counted.
* **Rounds**: 12 of each cell, form and arm; then, form by form, rounds added in the same order while the press's or J1's
  interval against PR is wider than twice its margin, up to 48 a form; voids counted by arm and form.
* **The rule** (`lab/stop-on-leave/rule.py`): PRS's round-paired median Δ against PR in the same cell and round, its 95 %
  bootstrap interval (10 000 resamples); the margin 10 % of PR's median. **The press** (X) passes if the interval's upper end
  is under the margin. **J1** (XJ) is **below** PR's if the upper end is under 0, **slower** if the lower end is over the
  margin, **no gain** otherwise. **Link bytes** (XJ, fill done) pass if the interval's lower end is at or under 0. A form short
  of 8 paired kept rounds, or whose press or J1 interval stays wider than twice its margin at 48 rounds, is **not decided**.
* **Bytes sent for each byte needed** (reported, derived): link bytes in XJ over the bytes the reader needed, the series'
  view frames (the release's median link bytes on CLEAN X, as E's page takes them); and the stop's bytes for nothing, PRS's
  exact session where its stream was stopped.

## The pilot (2026-12-23, before the count; not counted)

Run at `b16e8beb5` with `lab/one-bundle/log.patch`, servers built `--features lab-levers`, `REFILL_XJ=1`. Rows:
[`pilot-1223.jsonl`](../../../lab/stop-on-leave/rows/pilot-1223.jsonl) (REL, PR, PRS; XJ; DEEP18 and CLEAN; 3 rounds: 18).
**Measured**: every visit completed, none void, every fill done. PRS's exact session showed a stop in each of its 6 visits
(`stop_sending_rx` 2 on DEEP18, 1 on CLEAN) and sent 254 kB of the exact frame on DEEP18 and 0.75-1.21 MB on CLEAN, against
2.16-2.18 MB under REL and PR, whose exact frame finished after the jump. Nothing is restated before the count.

## Fixtures and limits

* `dbts_b1-q8-g8` (50 frames, 2560 × 3328, 10-bit, 23 206 924 B) and its exact series `dbts_b1` (107 407 602 B of frames),
  coded here by `scripts/demo-series.sh`. One series.
* Headless Chromium (Playwright's), software decode, one 4-vCPU cloud container: the browser and the servers on CPUs 0-2, the
  link relay on CPU 3 at FIFO priority. Times are this container's, between arms interleaved on it; a mechanism's numbers,
  **never a reader's wait**, and no phone, radio or lab host.
* **Not a stand-in**: PRS is the product's own client and server, the cancel under a lab key. What it lacks as a product: the
  WebSocket's stop (above). One jump, 100 ms after the press, to the far end; a reader who returns is not trialled.
