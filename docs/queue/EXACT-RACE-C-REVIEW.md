state: done
started: 2026-12-06 03:38 UTC
heartbeat: 2026-12-06 03:56 UTC
by: wGg2vyVW
outputs: findings in this file; nothing merged, nothing pushed to claude/exact-race. Reviewed claude/exact-race at 29dfdaa7a.
## Resume

Done. No blocker, so no fix row is appended. The minors (M1-M5) are for whoever next touches `lab/exact-race` or
`lab/exact-levers/run.mjs`; M1 does not touch EXACT-RACE-RUN, which runs three arms (an odd count, where the order is right).

## Method

Blind: built neither arm. Read whole at `29dfdaa7a`: `lab/exact-race/` (`src/main.rs`, `one-session.ts`, `floors.py`,
`build.sh`, README, `rows/`), the C arms in `lab/exact-levers/run.mjs`, `docs/lines/client.md`, against
`docs/queue/EXACT-PATH-OPTIONS/page.md` §1, §2, §6. Floors re-derived with `floors.py 2148202 6574218 1878348` and by
hand. Every committed summary regenerated from its rows with `summary.mjs` (all four identical). The pre-registration
checked by diff from `817804f3c` (01:29 UTC, before the first rows at 01:33) to HEAD: the floors and predictions were
not edited after the rows. Mutants run on this container (4 cores, headless Chromium, loopback, `dbts_b1-q8-g1` made by
`scripts/demo-series.sh`, 1 round, `--arms C`): the clean relay first (4 presses, every exact frame exact, wire
36/53/22/18 ms), then the mutant.

## Findings

No blocker.

**Is it option C?** Yes, in the ways that set the floor: one QUIC connection and one congestion controller toward the
page, and the exact frame's media streams at a higher quinn priority than the view's. The relay's browser-facing
connection takes `TransportTuning`'s defaults, so it runs the product's controller (`cubic-restart`) and quinn's default
send window, the same as both of A's servers under `demo-pair.sh` (*read from the source*, `server/src/transport/tuning.rs`).
It differs from a product C in three ways, and the README names all three: (1) the series is named by one byte at the
start of each stream, not in each message. The page's §2 allows either ("the series in each message or per stream").
(2) There are two server sessions behind a relay on loopback, outside the shaped link. (3) There are two downloader
workers joined by a `BroadcastChannel`, where the page's C has one worker. Each of these can only slow C down, never speed
it up.

**The floors**: re-derived and they match: C at rest 0.046 + 2 148 202 × 8 / 18e6 = 1.00 s; C ranked during 0.066 + 0.955
= 1.02 s (20 ms queue) and 0.846 + 0.955 = 1.80 s (800 ms queue); C unranked 1.98 and 3.38 s by `during()` with the
window already grown.

**The stages against the floors**: the README's ratios hold on the regenerated summaries. Choosing the queue-empty floor
for press 1 during on the 800 ms queue is justified by the procedure already corrected in `lab/exact-levers/README.md`:
press 1 comes 20-30 ms after its jump in every arm, and press 2 comes 394-442 ms after its jump in every arm (*measured*,
recomputed from `step` and `press`). So press timing differs by arm in neither cell.

**Could the gain come from the harness rather than the design?** I found no route by which it could:
* The swapped session module is bundled by the same esbuild command as `client/transport/ts/build.sh` (esm, browser,
  es2022), from the same `frame-session.ts` and `wire.ts`. `link()` returns null, which is also what the product's
  module returns on Chromium.
* The transport files: `demo-pair.sh` rewrites both on every load and `dev-server.py` reads them on every request, so
  an A load can never dial the relay.
* All three sessions share one `link_impair.py` queue.
* The interleaving is not a Williams design for even arm counts (M1), but the during-download gains of C have
  non-overlapping ranges (for example 1720-1763 against 2146-2217 ms), so arm order cannot produce them.
* The lost round of `18m-46-20-1206`: 66 of 72 rows; the 6 missing are round 5's during loads. That file is not used
  for the verdict, and the `-after` file run later agrees with it (C press 1 during 1087 against 1091 ms).

**Mutants**:
* Rank 0 for 1: this is the committed `Cunranked` arm. It moves press 1 during by +989 ms (20 ms queue) and +1254 ms
  (800 ms queue), so the rows catch it.
* Series byte swapped (the media tags 0 and 1 exchanged in `main.rs`): the during load and the rest load both time out
  at 60 s, and the guest's `BroadcastChannel` is closed. Caught.
* No test exercises the relay or the session module (M5). These run checks are their only guard.

**The 0.44 s of C's press 2 on the 800 ms queue**: still unexplained, and within the rule (1.21 times its floor). One
candidate the README offers is wrong (M3). One candidate it does not name: the browser's connection-level flow-control
credit, which in C is shared by the view's bytes in flight and the exact frame, and in A is the exact session's own.
The pause lowers the view bytes holding that credit. *Theory, not tested*: EXACT-RACE-RUN could log the relay's
`stats()` for blocked-by-flow-control frames.

**Minor**:
* **M1. The run order is not a Williams design for an even number of arms.** `williams()` in `lab/exact-levers/run.mjs`
  shifts only every second round (`Math.floor(round / 2)`) and reverses only for odd n. So with even n, rounds 0 and 1
  repeat the same order, and 6 rounds cover 3 of the 4 orders (800 ms cell). On loopback (2 arms), base runs first in 4
  of 6 rounds. Its comment, "each arm follows each other arm once over a pair of rounds", is false for even n.
  Fix: for even n, shift by `round` with no reversal; test it and mutate it. The README's "Williams order" is true
  only for the 20 ms cell (3 arms).
* **M2. Two predictions missed, and the README does not say so.**
  - 800 ms queue, C ranked press 1: predicted 1.8-2.0 s, measured 1.05 s. The prediction ignored the press-at-the-jump
    procedure.
  - "The view's refill ends about where A's base does": measured 0.44 s earlier on the 20 ms queue, [-562, -337]. This
    is reported, but neither as a missed prediction nor with any explanation. *Theory*: one Cubic flow instead of two on
    a 45 KB queue means fewer losses. The drop log could test this.
* **M3. A wrong candidate for the 0.44 s.** The README says "its retransmissions, which quinn sends ahead of new data
  whatever the rank". In quinn-proto 0.11.18 (*read*, `connection/streams/state.rs` `write_stream_frames` and
  `send_buffer.rs` `poll_transmit`), the stream to send is popped from the priority heap first. Retransmissions go
  ahead only of that stream's own new data. So the view's retransmissions wait behind the ranked exact stream. Correct it
  in place.
* **M4. `docs/lines/client.md` says "the view's refill no later".** On the 800 ms queue it is +126 [+91, +353] ms later
  on press 1. The README says so correctly; the line doc should say the same.
* **M5. Nothing tests `one-session-relay` or `one-session.ts`.** The digest check and the 60 s timeout of the run are
  the only guards. For lab code this is acceptable if the README says it.

**Nits**:
* N1. On loopback the README attributes C's +4 to +34 ms to the relay's copies and the `BroadcastChannel`. There is a
  third source: `Owner.route` wraps every view stream in an extra `ReadableStream` (`prepend`), adding one promise hop
  per chunk.
* N2. A backend stream that ends in error leaves its browser stream neither finished nor reset, and `Guest.close` never
  closes the exact control stream. This is harmless in the lab, and no load failed.

## Result

EXACT-RACE-C's build is option C where it counts: one connection, one product controller, and the exact frame ranked
first. Its floors re-derive, its summaries regenerate byte for byte from its rows, and its predictions were committed
before its rows and not edited after. I found no route by which the harness rather than the design produces the gain.
The two mutants are caught: rank 0 is the `Cunranked` arm, about +1 s on every during press, and the series byte
swapped makes every load time out. No blocker; nothing merged. Five minors, M1 to M5:
* the run order is not a Williams design for even arm counts;
* two missed predictions are not marked as missed;
* one wrong candidate for the 0.44 s, corrected from quinn's source;
* `client.md` overstates "no later";
* nothing tests the relay or the session module.
Fixtures and limits: those of EXACT-RACE-C (one 4-core cloud host, headless Chromium, `dbts_b1` with its view at
Q 8 G 1, 18 Mbit/s at 20 and 800 ms queues, and loopback). The mutants ran on loopback only, one round each.

**In plain words, for the owner.** A session that wrote none of it read the whole of the lab's "one line for both"
build: the relay that makes two servers look like one, and the page code that shares the line.

- **It is the design it claims to be.** The lossless frame really rides the view's already-fast connection and is
  really sent first, with the same congestion rules as the product.
- **The arithmetic and the published tables both check out.** The expected best times work out again, and every table
  rebuilds exactly from the raw measurements. The predictions were written down before the measurements and not
  changed afterwards.
- **The two key parts are each needed.** Breaking each on purpose broke the result: without "send first" the press
  takes about a second longer, and with the two series swapped nothing loads at all.
- **Its big wins (3.2 s down to 1.1 s) are not a test artefact.**

Five small corrections remain:
- The order the variants ran in was less balanced than stated for even numbers of variants. The gaps are too large for
  that to matter, and the race now running uses three variants, where the order is right.
- Two predictions that missed are not marked as missed.
- One suggested cause of the unexplained 0.44 s is ruled out by the network library's own code.
- One sentence in the client notes overstates "no later".
- There is no automatic test for the lab relay.

No decision is asked of you here. The decision is the race (EXACT-RACE-RUN).
