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

## Results (2026-12-22, *measured*; protocol at `d37c621ef`; Chromium as `run.mjs` launches it, headless, the 4-core container, nothing else running)

Rows in [`../../../lab/session-survival/rows/start-blackout-2026-12-22/`](../../../lab/session-survival/rows/start-blackout-2026-12-22/).

| cell | `release` | `stall` | `built` | prediction |
| --- | --- | --- | --- | --- |
| dark-start, 7 rounds | failed to start **7 of 7**, "Opening handshake failed." | failed to start **7 of 7**, the same | started **7 of 7**, 2 dials each, 80/80, 19.8–20.0 s | held |
| dark, 3 rounds | completed 3 of 3, 132.0–149.8 s, 8 re-dials each | completed 3 of 3, 65.5–71.8 s | — | not held: no page unfinished |
| dark, 4 more rounds (*added after the protocol's three gave no unfinished page*) | completed 2 of 4 (161.7, 162.1 s); **2 unfinished at 300 s with 56 and 72 of 80 frames** | completed 4 of 4, 60.0–66.0 s | — | held: no unfinished page had 0 frames |

*Misses.* None: every page ran to its end or its timeout. A page's time includes the 60 s or 300 s timeout when it did
not finish, so `took` is not a fill time for those.

## Verdict (scope: loopback, the userspace relay in drop mode, headless Chromium on one container)

* **The failure to start is the product's, in both revisions**: a first dial that Chromium's 4 s handshake idle timeout
  ends was never tried again, so a viewer opened while its path is dark for longer than that does not start. Fixed
  (`client/transport/downloader.js` `firstDial`): a first dial is tried as a re-dial is, `tries` dials 1 s apart (*changed 2026-12-27*: until one opens, and its clause now holds that; [`admission.md`](admission.md) §2026-12-27).
  Clause `aFailedFirstDialIsTriedAsARedialIs` (`client/contract/dispatch-rig.ts`) failed on the unchanged code, and
  catches a mutant that tries one dial too many. *Its cost (derived):* a dial the server or the certificate truly
  refuses is reported after 5 dials and 4 s of waits rather than at once.
* **The silent "hang" is the rig's**: `run.mjs` counted a page its timeout ended as "0/80 delivered"; the two such pages
  here had 56 and 72 frames. `run.mjs` now prints the frames an unfinished page had and says it is unfinished. What is
  the product's is the release's slow fill under repeated blackouts (its wait doubling without a reset), which the
  change on `claude/stall-from-oldest-ask` already addresses; its page's "5 of 13 hung silently at the start" is to be
  corrected there.
* Rig fixes on the way: a cell's dev server now serves the cell's own transport file (a first run in a fresh
  container had it rewritten to the dev certificate's port 4433 and every dial missed the relay); a past revision's
  client is written by `past_client.sh`, never by hand.

## For the owner, in plain words

If the network is completely silent for a few seconds at the moment someone opens a viewer, the browser gives up on
the first connection attempt after 4 seconds and reports it the same way it reports a server that refuses. The viewer
used to treat that as final and never loaded. It now tries again, as it already did for later reconnections, and in
every trial it loaded in about 20 seconds instead of not at all. The price is that a server that really refuses is
reported about 4 seconds later than before. The other symptom, a viewer that "never loaded", was the test tool's
mistake: those pages were loading slowly and had most of their frames when the tool stopped them.
