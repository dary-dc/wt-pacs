# FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE-REVIEW: findings (2026-12-27)

Blind review of `docs/queue/FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE/` (protocol `0091547fc`, page `20b29fa36`) and its rows on
`claude/first-flight-pause-short-queue` at `2af1a74c7` (PR 1054), by a session that wrote none of it.

## Checked and holding

* **Protocol before the rows.** The protocol's ledger commit is 03:09:14 UTC; the earliest row (`first-flight-pause-q50.jsonl`) is
  stamped 03:09:33. The push time itself is not on record here; the commit order is.
* **Arms read off the rows.** 160 rows, 5 per arm and cell, one seed per file. Banners: `iw12k` `congestion=cubic-restart`; `iw38k`
  `initial_window=38400,congestion=cubic-restart`; `iw240k` `initial_window=240000,congestion=cubic-restart`; `bbr` `congestion=bbr`.
  Two void (`iw38k` `pause`, q10 round 4, late p99 4.84 ms; q32 round 2, 1.23 ms), as the page says.
* **Medians and pair counts recomputed** with a script of this review's own (paired by round, a void visit drops its pair), not
  `summary.py`: every cell of the page's table matches to the millisecond and the pair count. Every frame exact, no error, in all 160.
* **P1, P2 and the idle-spell reading.** `server/src/transport/restart.rs` `on_sent` (line 66, "Nothing was owed before this send: an
  idle spell is no outage") and its test at line 336 bear the page out: the ask after the pause ties (−2, −6, −8 ms for `iw240k`).
  The restart refill is −197 ms for `iw240k`, 4.5 %, under the bar.

## B1 (blocker): the 10- and 32-packet queues never ran

*Read from the source*: `run.mjs` line 120 starts the relay with `--queue-ms 100` **and** `--queue-pkts N`; `link_impair.py` lines 809–810:

```
    if args.queue_bytes or args.queue_ms:
        args.queue_pkts = 0
```

so the packet limit is set to 0 and the byte limit binds: 100 ms at 103 Mbit/s, 1.29 MB, in every file, q10 and q32 included. Its usage
line (line 15) lists `--queue-pkts 50 | --queue-bytes N | --queue-ms N` as alternatives. The protocol's lines 300–301 and 350–352 are the
check; it missed the override.

*Measured* (this review, the branch's `link_impair.py`, 10 Mbit/s, 5 ms, a 200-packet burst of 1 400 B server→client):

| flags | delivered | overflowed |
|---|---|---|
| `--queue-pkts 10` | 10 | 190 |
| `--queue-ms 100 --queue-pkts 10` (as `run.mjs` passes them) | 89 | 111 |
| `--queue-ms 100` | 89 | 111 |

The rows agree: the overflowed count is 1 854–1 860 at "10", "32" and "50" packets alike (P4's "overflow equal"), which a 10-packet tail
drop could not give a 240 000 B flight. So:
* the page's "queues of 10 and 32 packets were run: no loss", P3 and P4, and the verdict's "behind a short queue" are unsupported;
  those cells ran a third and a fourth time behind 1.29 MB, and each row's `queuePkts` records a flag that did nothing;
* the "correction" written in place on the parent page (`FIRST-PICTURE-UNDER-CUBIC-RESTART/page.md` line 39: 50 packets, not 1.29 MB) is
  wrong: the parent's 1.29 MB was right. It is retracted in place, and so are `run.mjs` line 30 and `README.md` line 12;
* the pause and restart cells stand: they ran behind the same 1.29 MB as the parent run, which the page should say.

The question the row was for, does 240 000 B lose behind a queue shorter than the flight, is still open. Fix row appended.

## m1: `bbr`'s losses under the protocol's own rule are not all named

The protocol counts a loss on bytes at +0.05 and on overflowed packets at 5 % of delivered packets. Against `iw12k`, `bbr` passes both:
overflowed +0.87 of delivered packets at q10 `open`, +0.36 at q10 `jump`, +0.80 at q32 `open`, +0.43 in `restart` (5, 5, 4 and 4 of 5), and delivered bytes
+0.06 in `restart` (5 of 5). The page names only the ask after the pause. `bbr` is not the decision's arm; the fix row names them.

## m2: the "not balanced" paragraph, a reading for RELAY-BYTES-BALANCE

*Read from the source*: the flow tally `run.mjs` reads (`toClientBytes`) is `Link.count`, called as a packet leaves the link (it takes the
sojourn), and `s2c[0]` is `bytes[0]` summed in `ready()`; an overflowed packet is dropped in `offer()` before either. So both count what was
**delivered**, and a dropped packet's resend replaces it there: delivered ≈ needed is what a working count shows, and bytes sent ≈ delivered
+ overflowed (*derived*: ~1.06 per byte needed for a fresh `cubic-restart` visit, ~1.9 for `bbr` at `open`). Not measured here; the brief of
RELAY-BYTES-BALANCE carries the reading so its worker starts from it.

## Scope

The rows on one 4-core cloud container, headless Chromium, software WebGL, a userspace relay on loopback; one synthetic 0.97 MB-a-frame
series; no phone. The burst check is the relay alone, no server, no browser.

Raw: `burst.py` and its output `burst.txt` (run from the branch's tree at `2af1a74c7`); `recompute.py` and `recompute.txt` (run in
`lab/release-whole/rows/` at `2af1a74c7`).
