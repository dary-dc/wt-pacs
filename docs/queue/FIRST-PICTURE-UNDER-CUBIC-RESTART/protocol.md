# FIRST-PICTURE-UNDER-CUBIC-RESTART: the protocol (pre-registered 2026-12-27, by the worker running the row, before any counted run)

**Decision.** Whether, under `cubic-restart` (PR 959's default), a larger first flight gives back the first picture `bbr` had,
and keeps PR 959's jump and scroll. The owner chooses; this row changes no default.
* A larger window (38 400 or 240 000) wins the first picture and loses neither jump nor scroll: the owner is asked one word, the
  window's new default (a default-change row is appended only on that word).
* It wins the first picture but loses the jump or the scroll: the cost and the gain set side by side; 12 000 stays unless the owner says.
* No first-picture gain at either window: the gap is not the first flight; a cause row is appended.

**Arms** (one server build, `claude/release-next` `edf816bd5`'s `series-server --release`; one page, that tree's `server/dev-server.py`, client `ts`):
`iw12k` = no flag (`cubic-restart`, its own 12 000: the shipped default); `iw38k` = `--initial-window-bytes 38400`;
`iw240k` = `--initial-window-bytes 240000`; `bbr` = `--congestion bbr` (its own 240 000). Each row carries its server's banner.

**Tool.** `lab/release-whole/run.mjs` as RELEASE-NEXT-WHOLE ran it (its protocol `docs/queue/RELEASE-NEXT-WHOLE/protocol.md` for the
browser, the series, the links, the void rule and the cells' reads), with one change: an arm may add server flags. Cells `open`, `jump`, `scroll` only.
Series: `lab/release-whole/fixture.py`, seed 7 (64 frames of 1024×1024 12-bit, lossless HTJ2K by OpenJPH 0.31.0 `c68064d0e`, ~0.97 MB a frame).

**Links.** `cellular` first (103/19 Mbit/s, 46 ms RTT, 100 ms queue), then `wifi` (218/218 Mbit/s, 10 ms, 100 ms queue). 5 rounds each.
The host's edge is RELEASE-NEXT-WHOLE's (2 Gbit/s: the host bound); not re-measured; a visit whose relay self-timing p99 is over 1 ms is `void`.

**Order.** Per link, 5 rounds; each round all 12 (arm, cell) visits shuffled by SHA-256 of `first-picture-under-cubic-restart-2026-12-27/<link>/<round>`.

**Reads and verdict.** `summary.py --arms iw12k,iw38k,iw240k,bbr --pairs iw38k-iw12k,iw240k-iw12k,bbr-iw12k,iw240k-bbr`:
first picture (`firstMs`, in each of the three cells), jump wait, scroll steps on time and wait at the stop, fill, bytes sent ÷ needed.
A **gain** or **loss** is a read better or worse by more than 10 % and 50 ms (steps: 1; bytes: 0.05) at the median of the paired differences *and* in at least 4 of 5 pairs;
any frame not exact or never shown is a loss on one occurrence.

**Predictions** (*derived*, slow start doubling a round trip, not measured): a 0.97 MB frame needs 7 round trips from 12 000, 5 from 38 400, 3 from 240 000.
On `cellular` (46 ms): `iw38k` −50 to −100 ms and `iw240k` −100 to −190 ms on the first picture against `iw12k`; `iw240k` within 50 ms of `bbr`.
On `wifi` (10 ms) every gap under 50 ms. The 240 000 B flight fits the 100 ms queue (1.29 MB at 103 Mbit/s), so no jump or scroll loss is predicted.
Refuted if `iw240k` does not gain on `iw12k` in the open cell on `cellular`, or loses the jump or the scroll.

**Limits, stated in advance.** One 4-core cloud container, headless Chromium, software WebGL, loopback below a userspace relay
(`docs/rig-limits.md` §3); one synthetic series; no phone; container times quoted only between these interleaved arms.
