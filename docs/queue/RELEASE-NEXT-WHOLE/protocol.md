# RELEASE-NEXT-WHOLE: the protocol (pre-registered 2026-12-27, by the worker running the row, before any counted run)

**Arms** (each its own page, served by its own `server/dev-server.py`, and its own `series-server`, built `--release` from that commit):
`v0` = `claude/release-v0` `2c2fc1849`; `g13` = `claude/release-gather-13` `f85ee6319` (PR 999, which holds 972, 975, 994);
`next` = `claude/release-next` `edf816bd5` (g13 + PR 959 `50aacdd88`; the deployed candidate `1a5f52324` plus a test comment and two line docs).
Each server at its own default controller (`v0`, `g13`: `bbr`; `next`: `cubic-restart`), read off its banner in every row.

**Browser.** Playwright's headless Chromium (the container's), 1024×768 at DPR 1, a fresh browser per visit, client `ts`.

**Series** (`lab/release-whole/fixture.py`, seed 7): 64 synthetic 12-bit grey frames of 1024×1024, smooth structure plus noise,
lossless HTJ2K by OpenJPH 0.31.0's `ojph_compress` with the ingest's arguments, ~0.97 MB a frame, 61.9 MB in all; xxh3 digests as the ingest takes them.
Not a clinical series: the sizes stand in for a tomosynthesis series' frames, the content for nothing.

**Link** (`lab/scripts/link_impair.py`, the session's UDP only; the page and metadata over loopback): one way the delay, both directions.
1. `cellular` first: 103 Mbit/s down (Ookla mobile world p50, `docs/transport/link-profiles.md` §4G/LTE), 19 up (`link-conditions.md`, the cellular uplink median),
   46 ms RTT (the idle RTT `link-conditions.md` §Verdicts' arithmetic uses at 103 Mbit/s), a 100 ms tail-drop queue each way (a choice, not sourced: the loaded RTTs say deeper).
2. `wifi`: 218 Mbit/s down (Ookla fixed world p50), the same up (not sourced), 10 ms RTT (the same table's p50), a 100 ms queue.
`edge`: 2 Gbit/s, no delay, to find where this host stops: measured first, one round, all arms.
A visit whose relay self-timing p99 is over 1 ms is `void` and not counted.

**Visits** (one cell each; `lab/release-whole/run.mjs`; the page's number, quality label and status line watched on its own clock):
* `open`: the default preset (nearby). Reads: navigation to frame 1 shown; the page's fill ms; exact of received.
* `jump`: 500 ms after frame 1 shown, End: the wait from the key to frame 64 shown; then the fill.
* `scroll`: from frame 1 shown, ArrowDown every 100 ms through frame 64: steps shown before the next key; the wait at the stop (last key to frame 64 shown).
* `pause`: `?preset=on-demand`; frame 1 shown, 15 s idle, End: the wait to frame 64 shown.
* `restart`: 1 s after frame 1 shown the server is killed, and 1 s later started again on the same port and key: the time from its start to the fill's end.
* `refused`: the server at `--max-sessions 1`; a first tab fills and stays; a second opens: what it says after 10 s; the first closes: the wait to the second's frame 1.
Every visit also reads: bytes the relay delivered to the client ÷ bytes needed (the frames received, at the mean frame size; `pause`: frames 1 and 64),
the dials (the relay's flows toward the client), any frame not exact, any error the page shows.

**Order.** Per link, 5 rounds; each round all 18 (arm, cell) visits in an order shuffled by SHA-256 of `release-next-whole-2026-12-27/<link>/<round>`.

**Verdict rule.** Per (cell, read): medians of each arm over the counted rounds; paired by round, the difference against `v0` and between `g13` and `next`.
A **loss** is a read worse by more than 10 % and 50 ms (or 0.05 in bytes per byte) at the median *and* in at least 4 of 5 pairs; any frame not exact,
any frame shown under another's number (the page's per-index digest check catches it) or a visit that never shows its frame is a loss on one occurrence.
A loss is named with the change that brings it: `g13` against `v0` is gather 13 (with 972, 975, 994); `next` against `g13` is PR 959.

**Limits, stated in advance.** One 4-core cloud container, no GPU (software WebGL), loopback below the relay; one synthetic series; Chromium only; no phone.
The relay is a userspace model (`docs/rig-limits.md` §3); nothing is claimed at a rate where the edge run shows the host bound.
