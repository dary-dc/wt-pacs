# FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE: the protocol (pre-registered 2026-12-27, by the worker running the row, before any counted run)

**Decision.** Whether a larger first flight under `cubic-restart` loses anywhere a reader goes: after an idle pause, after a
server restart, or behind a queue shorter than the flight. The owner chooses the default; this row changes none.
* `iw240k` loses in no cell: 240 000 is proposed to the owner.
* `iw240k` loses in a cell and `iw38k` loses in none: 38 400 is proposed.
* Both lose: 12 000 stays, and each loss is named with its cell.

**Arms**, as FIRST-PICTURE-UNDER-CUBIC-RESTART ran them (its protocol, `claude/work-ledger` `24033bbdf`): one server build,
`claude/release-next` `edf816bd5` `series-server --release`; that tree's `server/dev-server.py` and TS client.
`iw12k` = no flag (`cubic-restart`, 12 000 B, the shipped default); `iw38k` = `--initial-window-bytes 38400`;
`iw240k` = `--initial-window-bytes 240000`; `bbr` = `--congestion bbr` (its own 240 000 B). Each row carries its server's banner.

**Tool.** `lab/release-whole/run.mjs` on `claude/first-flight-pause-short-queue`, with one change: `--queue-pkts N` sets the relay's
packet limit and each row records it as `queuePkts`. Its default, 50, is what every earlier run of this harness had without naming it:
`link_impair.py`'s `--queue-pkts` defaults to 50 and binds before `--queue-ms 100` (50 × 1 451 B = 72.5 KB, 5.6 ms at 103 Mbit/s;
*read from the source*, `link_impair.py` lines 300–301 and 350–352). The parent page's "this relay's queue holds 1.29 MB" is therefore
not what ran; its runs were behind 50 packets. Series: `lab/release-whole/fixture.py`, seed 7 (64 frames, 61 858 122 B, mean 966 533 B).

**Runs**, all on `cellular` (103/19 Mbit/s, 46 ms RTT), 5 rounds each, each round's visits shuffled by SHA-256 of `<seed>/cellular/<round>`:
1. `q50`: cells `pause`, `restart`; seed `first-flight-pause-short-queue-2026-12-27/q50`; rows `rows/first-flight-pause-q50.jsonl`.
2. `q10`: cells `open`, `jump`, `pause`, `--queue-pkts 10` (14.5 KB, 1.1 ms); seed `.../q10`; rows `rows/first-flight-q10.jsonl`.
3. `q32`: the same cells, `--queue-pkts 32` (46 KB, 3.6 ms); seed `.../q32`; rows `rows/first-flight-q32.jsonl`.
Wi-Fi only if time is left. Void rule as before: a visit whose relay self-timing p99 is over 1 ms is `void`.

**Reads.** `summary.py ROWS --arms iw12k,iw38k,iw240k,bbr --pairs iw38k-iw12k,iw240k-iw12k,bbr-iw12k,iw240k-bbr`:
first picture (`firstMs`) in every cell; `jumpMs`; `askMs` (frame 64 after a 15 s idle, on-demand preset); `afterRestartMs` (server killed
at 1 s, back at 2 s, to the page's fill); fill; bytes sent ÷ needed (`sentPerNeeded`: bytes the relay delivered); packets the relay's
queue overflowed (`s2c[2]`, the direct read of a flight that does not fit).
A **gain** or **loss** of `iwN` against `iw12k` is a read better or worse by more than 10 % **and** 50 ms (bytes: 0.05; overflowed packets:
5 % of the visit's delivered packets) at the median of the paired differences, **and** in at least 4 of 5 pairs. Any frame not exact, never
shown, or an error shown is a loss on one occurrence.

**Theory** (*derived from the source*, not measured):
* `cubic-restart` does **not** restart slow start after an idle spell: `server/src/transport/restart.rs` `on_sent` — "Nothing was owed
  before this send: an idle spell is no outage." It rebuilds the controller only on a congestion event whose losses predate a silence.
  quinn's Cubic keeps its window across the pause, so the ask after the pause is sent at the window the open left, the same for every
  `cubic-restart` arm. (The row's brief expected the larger flight to be sent again after a pause; the source says otherwise.)
* A server restart is a new connection: the first flight applies again, so `afterRestartMs` should gain like the first picture
  (−100 to −200 ms for `iw240k` on ~5 s of refill, under the 10 % bar: a tie by the rule is expected).
* quinn 0.11.19 paces at 1.25 × window ÷ smoothed RTT, in bursts of window × 2 ms ÷ RTT clamped to 10–256 packets
  (`connection/pacing.rs` lines 92, 129–151). A 240 000 B first flight at 46 ms paces at 52 Mbit/s (under the link's 103) in bursts of
  10 packets: it should fit even a 10-packet queue except at the edge of each burst.

**Predictions** (pre-registered):
* P1 `q50` `pause`, `askMs`: every `cubic-restart` arm within 50 ms of the others (no gain, no loss). Refuted if `iw240k` gains or loses.
* P2 `q50` `restart`: `afterRestartMs` and fill no loss for `iw240k` or `iw38k`; the first picture as in the parent run.
* P3 `q32`: `iw240k` still gains the first picture against `iw12k` (−100 ms or more), no loss in jump or pause, overflowed packets within the bar.
* P4 `q10`: the first picture gains less than at `q50`, or ties; `iw240k`'s overflowed packets above `iw12k`'s but within the bar.
  Refuted, and a loss, if `iw240k` loses on any read.

**Limits, stated in advance.** One 4-core cloud container, headless Chromium, software WebGL, loopback below a userspace relay
(`docs/rig-limits.md` §3); one synthetic series; no phone, no real path, no other flow on the link; container times quoted only between
these interleaved arms, never as a phone's.

*Corrected 2026-12-27, FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE-FIX* (the protocol otherwise unchanged): §Tool's "binds before `--queue-ms 100`" was
wrong: `link_impair.py` then set the packet limit to 0 beside `--queue-ms`, so runs 2 and 3 first ran behind 1.29 MB. The relay now refuses the
pair and `run.mjs` passes one (`claude/first-flight-pause-short-queue` `4a6a732ce`); runs 2 and 3 were made again as written, to
`rows/first-flight-q{10,32}-pkts.jsonl`.
