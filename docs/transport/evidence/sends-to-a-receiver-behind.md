# Does the loss bound stop the server sending every byte twice to a Chrome reader on a fast loopback?

Protocol pre-registered 2026-12-26 by the measuring session, before any counted run. Input:
[`../../native/evidence/computer-receive-cost.md`](../../native/evidence/computer-receive-cost.md) §5.1 (on
`claude/computer-receive-cost`, PR 922): on a Linux runner's loopback, Chrome 158 reading 800 × 250 000 B made the server
send a median 280 375 packets where a quinn reader took 141 000, 140 080 of them declared lost, with 1 792 congestion
events, in 7 of 7 fills, under `bbr`. It was 1.00× to quinn, to Chrome at 32 KB, and on Windows (**measured**, there).

## 1 · The decision

| outcome | leads to |
| --- | --- |
| `bbr-bound` holds Chrome's fill to ≤ 1.05 sent per packet needed, its fill time within 5 % of `bbr`'s (median of the per-round ratio ≤ 1.05) | a fix row: `bbr-bound` the default, nothing else removed; or what it costs elsewhere, from its cells on file ([`../transport-conclusions.md`](../transport-conclusions.md) §1 *The bound, measured*; [`sent-bytes.md`](sent-bytes.md) §9) |
| it does not | where the extra sends come from (the reader's socket drops, or loss declared for packets that arrived), and the simplest server change that stops them |

## 2 · Predictions (*theory*)

* **P1.** The loss is the reader's socket overflowing: Chrome's UDP socket holds at most `net.core.rmem_max` × 2 (the
  kernel doubles `SO_RCVBUF`, socket(7)), and `bbr`'s window on loopback (a median 56 MB in §5.1's rows) bursts past it
  while Chrome's network thread is busy. Refuted if the reader socket's drop count is under a tenth of `lost`.
* **P2.** `cubic` cuts its window on each loss event and sends ≤ 1.05×. Refuted by a median above 1.05.
* **P3.** `bbr-bound` caps its in-flight once loss passes 2 % of a round, so it sends ≤ 1.05× at a fill time within
  5 % of `bbr`'s (`bbr`'s resends cost it time too). Refuted by either half of §1's first row failing.

## 3 · Fixtures and limits

* **Runner:** GitHub's `ubuntu-24.04`, one job, every arm on it. No time is compared across runners; times here are
  only between arms interleaved in this job.
* **Server:** `series-server` from this branch (`claude/release-v0`'s tree plus this page's driver), default build, on
  `127.0.0.1`, pinned to core 0 as §5.1's run was. The one change between arms is `--congestion bbr | bbr-bound |
  cubic`. §5.1's run also passed `--peer-ack-every 10`; Chromium ignores it (it does not advertise ACK frequency), and
  the flag is not on this branch, so it is left out.
* **Reader:** the runner's installed Chrome, headed under `xvfb-run`, pinned to cores 1–2, running the product's
  `client/transport/ts/dist/session.js` in a dedicated worker with the downloader's options:
  `lab/recv-cost/run.py`'s Chrome arm and page, copied unchanged from PR 922 and called by `lab/overrun-sends/run.py`.
* **Series:** 800 × 250 000 B of random bytes, packed, every frame checked by SHA-256 after the clock stops (cell
  `loop-250k`).
* **Order and counts:** 7 rounds; inside each the three arms in `lab/scripts/order.py`'s Williams order for that round.
* **Read around each fill:** the server's own path line (`sent`, `lost`, `congestion_events`); `/proc/net/snmp`'s UDP
  `RcvbufErrors`, `InErrors`, `InDatagrams` before the server starts and after Chrome exits (host-wide; nothing else
  runs); every 20 ms during the fill, each loopback UDP socket's receive queue and `drops` from `/proc/net/udp`, the
  reader's (remote port = the server's) and the server's; the reader socket's receive buffer from `ss`'s `skmem rb`;
  `net.core.rmem_max` and `rmem_default`.
* **Metric:** **sent per packet needed** = the server's `sent` ÷ 141 000, the count it sent a lossless quinn reader of
  this series at `mtu=1452` (§5.1's rows: 141 010–141 073). Fill time: dial to the last frame whole, in the page.
* **Limits:** a loopback reader above 1 Gbit/s, which only a wired computer next to the server or a 10 Gbit/s LAN
  would meet; nothing here is about Wi-Fi or a phone, whose link is far below the reader's pace.
* Misses are reported: a fill that times out or is not exact is a row with its error.

## 4 · Results

None yet.
