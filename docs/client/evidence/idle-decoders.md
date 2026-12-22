# Decoders with nothing owed: end them, and start the exact series' decoder on its first ask?

Opened 2026-12-22 with the settings it measures (`claude/idle-decoders`, from `claude/release-v0` `55da266aa`).
The waste was counted by the decode area's waste count (its rows `claude/waste-decode:lab/waste-decode/rows.jsonl`,
its page on `claude/work-ledger`): after the fill, 3 decoders hold 38.7 MB (`dbts_a1`) to 95.2 MB (`dbts_b1`) of WASM heap that never
shrinks, and the exact series' downloader starts its decoder at the dial though no exact frame may be asked (4.3 MB).
The pool's resizing was measured for pace and not adopted ([`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §The
decoders, *Follow the queue, measured*); memory after the fill was not counted there.

## The decision

Whether decoders with nothing owed are ended and started again on need. Options, simplest first:

1. **The exact series' decoder started on its first ask** — `decodersAtStart: false` on its downloader.
2. **A downloader's decoders ended once nothing has been owed for T** — `idleDecoderMs: T`, the pool started again by
   the next frame queued.
3. **Nothing.**

What rules an option out: a longer wait beyond noise — of the first exact frame for (1), of a jump after the idle for (2) —
on the product's viewer, interleaved against today, unless the owner takes the trade. Both are lab settings
(`client/transport/consumer.js` `LAB_KEYS`), off by default; a change of default is proposed here, not made.

Outcomes: (2) holds memory down and costs no wait beyond noise → proposed as the default, T as run; (2) costs a wait →
the trade (MB held against ms) put to the owner, default unchanged; (2) does not free the memory → a defect in the
setting, fixed before any proposal.

## The settings (built, `544b52fa5`)

* `decodersAtStart: false`: no decoder at the start; the first frame queued starts the pool as the start would have.
* `idleDecoderMs: T`: once no frame is queued, decoding, or decoded and not yet acknowledged by the view for T ms, every
  decoder is terminated; the next frame queued starts the pool again (one decoder under `startOnNeed`). A frame in
  flight to the view keeps its decoder, and so does a decoder owed the next frame of its group (`groupLength` > 1): that
  frame, still on the wire past T, would otherwise find no decoder holding its predecessor and fail. Corrected
  2026-12-22: the pool as first built ended such a decoder; the rows below are at `groupLength` 1, where nothing changes.

`client/transport/downloader.test.mjs` *decodersStartOnTheFirstFrame*, *idleDecodersEndAndStartAgain*,
*idleDecodersStartAgainOnNeed*, *aFrameQueuedDuringTheCountdownKeepsThePool*, *aGroupsNextFrameLatePastTheCountdownIsDecoded*;
mutants killed: the pool not marked ended, an unacknowledged frame ignored, `decodersAtStart` ignored, no restart, no
terminate, all `decoders` restarted under `startOnNeed`, the countdown not rechecked when it fires, a group's owed frame ignored.

## Predictions (theory), and what refutes each

The floor of decoders alive once nothing is owed is 0 (the waste count's floor). A decoder's start is a module
worker (`decoder.js`, `htj2k.js`, `wasm-glue.js` from the HTTP cache), `openjph.wasm` (260 KB) compiled and
instantiated, and its heap grown again by its first frame.

| | what | `today` | `idle` (T = 5 000 ms) | refuted by |
| --- | --- | --- | --- | --- |
| P1 | decoders alive 8 s after the fill's last decode, and their WASM bytes | 3; ≈ 38.7 MB `dbts_a1`, ≈ 95.2 MB `dbts_b1` | 0; 0 | `idle` holding any decoder |
| P2 | jump to the last slice, `dbts_a1` (all 56 held: no decode) | — | the same as `today`; no decoder started | a decoder started, or the wait longer beyond noise |
| P3 | jump to the last slice, `dbts_b1` (budget 15 of 50: decoded on the jump) | — | longer by one decoder's start: + 20 to + 300 ms | no difference beyond noise (then the start costs nothing seen), or over + 300 ms |
| P4 | decoders alive after the jump's decodes, `dbts_b1` | 3 | 3, started again | fewer than 3 |

*Beyond noise*: paired by round, `idle` slower in at least 5 of 6 pairs **and** the median of the paired differences
over half the range of `today`'s six waits.

Option (1) has its own predictions and protocol below (§Option 1).

## Protocol

`lab/idle-decoders/session.mjs`, its host and DevTools plumbing taken from `lab/waste-decode/count.mjs`
(`claude/waste-decode`): the product's viewer page, unmodified, served by `series-server` and `server/dev-server.py` on
loopback, in headless Chromium driven over the DevTools protocol; the arm by the viewer's lab `?opts`
(`{}` or `{"idleDecoderMs":5000}`). A probe (`lab/idle-decoders/probe.js`) is put before every target's own script: each
WASM memory's size, each `decode` a decoder receives with its time, the view's `shown` and `progress` events and the page's
key presses with their times (epoch ms, comparable across targets).

**The session**: open; first picture; the fill ends when no decode has begun for 2 s (limit 90 s); 8 s idle; the decoder
targets still attached and their WASM bytes read; `End`; the jump's wait, from the page's `keydown` to the view's `shown`
of the last slice (limit 30 s); the decodes settle again (limit 30 s); the decoders read again.

**Cells and order**: `dbts_a1` and `dbts_b1` × `today` and `idle`, 6 rounds, each round's four cells in an order shuffled
by seed 20261222 (`lab/idle-decoders/run.sh`). Rows: `lab/idle-decoders/rows.jsonl`; summary
`python3 lab/idle-decoders/summary.py lab/idle-decoders/rows.jsonl`. A session whose first picture, fill end or jump
missed its limit is a miss, reported and left out of the medians, never re-run in place.

**Fixtures and limits**: `dbts_a1` (56 × 1142 × 1785, 12-bit; all 56 inside the memory window) and `dbts_b1`
(50 × 2560 × 3328, 10-bit; window 15), each the exact HTJ2K series by `from_dicom.py --codec htj2k` (`docs/FIXTURES.md`).
Headless Chromium (Playwright's 1243 build), SwiftShader, software decode, one 4-core cloud container, loopback,
1024 × 768 at DPR 1. Times are quoted only between the two arms interleaved on this machine, never as a reader's wait on a
phone or desktop. The probe wraps WASM instantiation in every target, in both arms alike.

## Results (measured, 2026-12-22)

Rows: `lab/idle-decoders/rows.jsonl`, 24 sessions (6 rounds × 4 cells, seed 20261222), run on `116739af4`, the page
pushed before them at that commit; recomputed by `python3 lab/idle-decoders/summary.py lab/idle-decoders/rows.jsonl`.
**Misses: none.** Median (range) over the six rounds; MB = 10⁶ bytes.

| | `dbts_a1` `today` | `dbts_a1` `idle` | `dbts_b1` `today` | `dbts_b1` `idle` |
| --- | --: | --: | --: | --: |
| decoders alive 8 s after the fill, their WASM bytes | 3, 38.7 MB | **0, 0** | 3, 95.2 MB | **0, 0** |
| jump to the last slice | 10.2 (7.6–13.6) ms | 9.8 (8.1–10.3) ms | 313.8 (102.0–358.6) ms | 378.9 (184.8–427.0) ms |
| decoders alive after the jump's decodes, their WASM bytes | 3, 38.7 MB | 0, 0 | 3, 95.2 MB | 3, 95.2 MB |

`idle` − `today` by round: `dbts_a1` −4, −0, −0, +1, −0, −1 ms; `dbts_b1` +251, +96, +100, +5, +83, −119 ms (median
+89.2, `idle` slower in 5 of 6, half `today`'s range 128.3 ms).

* **P1 held**: every `idle` session held no decoder and no decoder heap 8 s after the fill; every `today` session held 3,
  the same bytes as the waste count's.
* **P2 held**: on `dbts_a1` the jump decoded nothing in either arm, no decoder was started, the waits alike.
* **P3 refuted as registered**: on `dbts_b1` the start's cost is not beyond noise by the page's rule — `idle` slower in 5
  of 6 pairs, but the median difference (+89 ms) under half `today`'s range (`today`'s jumps are spread 102–359 ms
  on this host). The direction agrees with theory; the size is not resolved here.
* **P4 held**: the jump started 3 decoders again, and their heaps grew back to 95.2 MB with the jump's window.

**Verdict, inside its scope.** Ending the decoders after 5 s with nothing owed frees all their WASM memory (38.7 and
95.2 MB) for as long as the reader stays inside what is held, at no jump wait beyond this rig's noise; a jump outside
the memory window takes the memory back. By §The decision, option (2) is **proposed as the default, T = 5 000 ms, not
made**; the cost this rig cannot resolve (a decoder's start, +89 ms in the paired median here) is larger on a phone's
slower compile, so the proposal carries a check on one: the same session on the phone with both arms interleaved.

Scope: two DBT volumes of one dataset, one session shape (open, fill, 8 s idle, one jump to the end), one container
(4 cores, SwiftShader, software decode, loopback), headless Chromium. Not run: a phone, Firefox, WebKit, a real link, an
idle shorter than T, a jump during a decoder's start, the AV1 view's G 8 groups (a group's frame late past T is
held by its decoder since the correction above, shown by test only).

## Option 1: the exact series' decoder started on its first ask

Added 2026-12-22, pushed before its first counted row. The setting reaches the exact series' downloader by the
viewer's lab `?exactOpts` (`lab/viewer/levers.js`, any key outside `LAB_KEYS` refused; spread into `connectExact`'s
options in `client/viewer/viewer.js`).

**Outcomes.** `on-ask` holds no exact decoder before the ask and its first exact frame waits no longer beyond noise →
`decodersAtStart: false` on the exact series' downloader proposed as the default, not made; it waits longer beyond noise
→ the trade (MB held from the dial against ms on the first lossless ask) put to the owner, default unchanged; it holds a
decoder before the ask → a defect in the setting, fixed before any proposal.

**Predictions (theory), and what refutes each.** A decoder's start as in §Predictions: a module worker, `openjph.wasm`
compiled and instantiated. The first exact frame's wait is its frame's fetch over the exact series' session, its decode
and its paint, and in `on-ask` also that start.

| | what | `today` | `on-ask` | refuted by |
| --- | --- | --- | --- | --- |
| E1 | the exact series' HTJ2K decoders alive 8 s after the view's fill, before any ask, and their WASM bytes | 1; ≈ 4.3 MB | 0; 0 | `on-ask` holding one |
| E2 | the lossless ask of the slice shown to its exact frame shown | — | longer by one decoder's start: + 20 to + 300 ms | no difference beyond noise (then the start is hidden or costs nothing seen), or over + 300 ms |
| E3 | the exact series' decoders after the ask, their WASM bytes | 1; the heap grown by one frame | the same | any other count, or the bytes differing |

*Beyond noise*: §Predictions' rule, `on-ask` in place of `idle`.

**Protocol.** `lab/idle-decoders/session.mjs --exact`: the view `dbts_a1-q8-g8-cut` (AV1, Q 8, G 8, depth cut) and its
exact series `dbts_a1` (HTJ2K), both built by `scripts/demo-series.sh demo-series dbts_a1` at the pins of
`ingest/tools.sh`, each on its own `series-server`, `server/dev-server.py --exact-metadata --exact-transport` serving the
pair; the arm by `?exactOpts` (`{}` or `{"decodersAtStart":false}`), `?opts` `{}` in both. **The session**: open; first
picture; the view's fill ends when its progress holds all 56 (limit 90 s); 8 s idle; the exact series' decoders (those
whose `init` named HTJ2K: the view's decoders are AV1's) and their WASM bytes read; the lossless button once shown
(limit 30 s) clicked for the slice shown; the wait from the page's `click` to the view's `shown` of that slice with
quality `lossless` (limit 30 s); the exact decoders read again. **Cells and order**: the two arms, 6 rounds, each round's
order shuffled by seed 20261222 (`EXACT=demo-series/dbts_a1.sbnd ARMS="today on-ask" lab/idle-decoders/run.sh OUT
dbts_a1=demo-series/dbts_a1-q8-g8-cut.sbnd`). Rows: `lab/idle-decoders/exact-rows.jsonl`; summary
`python3 lab/idle-decoders/summary.py lab/idle-decoders/exact-rows.jsonl`. Misses as §Protocol's. One uncounted pilot
per arm checked the harness before this was written (`today` 1 decoder, 4.3 MB; `on-ask` 0) and enters no row.

**Fixtures and limits**: §Protocol's host, browser and screen; one DBT volume, its first slice asked once per session,
cold (a new browser profile each session, so no cached exact frame). Times are quoted only between the two arms
interleaved on this machine.

### Option 1's results (measured, 2026-12-22)

Rows: `lab/idle-decoders/exact-rows.jsonl`, 12 sessions (6 rounds × 2 arms, seed 20261222), run on `172ffda4b`, this
section's protocol pushed before them at that commit; recomputed by `python3 lab/idle-decoders/summary.py
lab/idle-decoders/exact-rows.jsonl`. **Misses: none.** Slice 0 asked in every session. Median (range); MB = 10⁶ bytes.

| | `today` | `on-ask` |
| --- | --: | --: |
| exact series' decoders before the ask, their WASM bytes | 1, 4.3 MB | **0, 0** |
| the ask to its exact frame shown | 263.9 (243.4–288.3) ms | 278.2 (204.3–359.8) ms |
| exact series' decoders after the ask, their WASM bytes | 1, 10.4 MB | 1, 10.4 MB |

`on-ask` − `today` by round: +68, +4, −83, +87, +9, +4 ms (median +6.5, `on-ask` slower in 5 of 6, half `today`'s range
22.5 ms).

* **E1 held**: no `on-ask` session started the exact decoder before the ask; every `today` session held one, 4 325 376
  bytes.
* **E2 refuted as registered**: the start's cost is not beyond noise by the page's rule — slower in 5 of 6 pairs, but
  the median difference (+6.5 ms) under half `today`'s range, and `on-ask`'s own waits spread twice as wide. The
  direction agrees with theory; the size is not resolved here.
* **E3 held**: after the ask both arms hold one exact decoder of 10 354 688 bytes.

**Verdict, inside its scope.** Starting the exact series' decoder on its first ask frees its 4.3 MB for every session
that never asks a lossless frame, at no wait beyond this rig's noise on the first one. By this section's outcomes,
`decodersAtStart: false` on the exact series' downloader is **proposed as the default, not made**; as for option 2, a
decoder's start is slower on a phone's compile, so the proposal carries the same check on one.

Scope: one DBT volume (`dbts_a1`, its AV1 view `-q8-g8-cut`), slice 0 asked once per session after an 8 s idle, cold;
one container (4 cores, SwiftShader, software decode, loopback), headless Chromium. Not run: a phone, Firefox, WebKit, a
real link, an ask during the view's fill, a second ask, `dbts_b1` (whose larger frame grows a larger heap; the start's
cost does not depend on it by theory).
