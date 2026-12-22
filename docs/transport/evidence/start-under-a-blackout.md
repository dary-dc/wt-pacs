# A viewer opened while its path is dark

**The question.** In `lab/session-survival`'s `dark` cell (a 3.5 s blackout every 6 s, 20 Mbit, 80 ms) a page either
never loaded and reported nothing (the `release` arm, 5 of 13 pages, 600 s, "0/80 delivered", no error) or failed at
once ("the downloader failed to start: Opening handshake failed.", `built`, 1 of 13):
[`stall-at-a-reading-pace.md`](stall-at-a-reading-pace.md) on `claude/stall-from-oldest-ask`. Which is the product's,
which the rig's, and the fix.

## What the code and a smoke run show (2026-12-22, before the protocol; not counted)

*Measured, one smoke round an arm, headless Chromium.* A blackout over the first dial (`cells.sh dark-start`): both
arms' first dial ends in Chromium's `QUIC_NETWORK_IDLE_TIMEOUT` ("No recent network activity after 4002511us.
Timeout:4s") and the page is told "Opening handshake failed." 4.1 s after it dialled. *From the code:* the
downloader's `firstDial` tried again only a `DialTimeoutError` (its own 5 s deadline), and Chromium's 4 s handshake
idle timeout ends the dial first, as a failure the page cannot tell from a refusal; a re-dial (`resume`) already
tries every failure `tries` times.

*Measured, one round of `dark`, the `release` arm written by `past_client.sh`:* the page reached the 240 s timeout
with dials still going out for `fill:47-79` at 58 s, yet `run.mjs` printed "0/80 delivered": a page that has not
finished publishes no result, and `run.mjs` read its absence as no frames. The rows carried `done: false` all along.
So the "hang" is a slow fill misreported (theory, from `downloader.js` at `524e57ed0`: `quietMs` doubles at every
re-dial and is never reset, 3, 6, 12 … 192 s; the change on `claude/stall-from-oldest-ask` resets it once a session
delivers).

## Protocol (written 2026-12-22, before any counted run, by the session that built the change)

*Decision.* Ship the first-dial change (a first dial tried as a re-dial is) or not; and whether `dark`'s silent
starts are the product's.

*Arms.* `release`: `524e57ed0`; `stall`: `claude/stall-from-oldest-ask` `1b9e2b0a3`; each written to
`client/arm-<name>/` by [`past_client.sh`](../../../lab/session-survival/past_client.sh) with its `worker.js`, which
refuses a revision whose transport session differs from the tree's. `built`: this branch. The cell's own rotation
interleaves them, one page a round each.

*Cells.*

1. `PAST="release=524e57ed0 stall=1b9e2b0a3" VARIANTS=release,stall,built lab/session-survival/cells.sh dark-start 7`:
   one 3.5 s blackout poked before the page opens, a fill of 80 frames, a 60 s timeout.
2. `PAST=… VARIANTS=release,stall RUN_ARGS="--timeout 300000" lab/session-survival/cells.sh dark 3`: the
   reported "hang", with `run.mjs` now printing the frames an unfinished page had.

*Predictions (theory, from the code) and what refutes them.*

| cell | `release` | `stall` | `built` | refuted if |
| --- | --- | --- | --- | --- |
| dark-start | fails to start, 7 of 7, "Opening handshake failed." | the same | starts on a second or third dial, 80/80, 7 of 7 | `built` fails to start once, or either other arm starts |
| dark | some pages unfinished at 300 s, each with frames landed | completes, about 60–70 s | — | an unfinished page with 0 frames landed |

*Outcomes.* `dark-start` as predicted: the change ships, and the rule in `ARCHITECTURE.md` §A dial that never settles
("a dial refused outright is reported at once") is changed in place. `built` failing: the change is not enough, and
the next cause is traced before anything ships. `dark` as predicted: the product is not at fault for the silent
starts; the rig was, and the stall change's correction is corrected again. An unfinished page with no frame: a start
hang is real and is traced.

*Fixtures and limits.* Loopback, `lab/scripts/link_impair.py` (userspace, Python) in drop mode, headless Chromium as
`run.mjs` launches it, one 4-core cloud container, nothing else running; 87 frames of 428 KiB random bytes, 80
filled. Behaviour and order only: no time here is a reader's wait. Chromium's 4 s handshake idle timeout is this
build's; another browser's handshake on a dark path is not measured.
