# Does the loss bound stop the server sending every byte twice to a Chrome reader on a fast loopback?

Protocol pre-registered 2026-12-26 by the measuring session, before any counted run. Input:
`docs/native/evidence/computer-receive-cost.md` §5.1 (on
`claude/computer-receive-cost` at `6faa7cbba`, PR 922): on a Linux runner's loopback, Chrome 158 reading 800 × 250 000 B made the server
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

## 4 · Results (measured 2026-12-26)

**Run.** Protocol at `73b0dc1b1`; counted run 51892192452 at `864f53d43`, one `ubuntu-24.04` job; one local smoke round
before it, not counted. Rows: [`lab/overrun-sends/rows/`](../../../lab/overrun-sends/rows/). **21 of 21 fills, 16 800 of
16 800 frames exact, no miss.** Chrome 158 (the page's user agent). `net.core.rmem_max` 1 048 576, `rmem_default`
1 048 576; the reader's socket buffer (`skmem rb`) 2 097 152 B in every fill, one reader socket a fill, `mtu=1452`.

| arm | sent per packet needed | lost | reader socket drops | `RcvbufErrors` | congestion events | fill, ms | fill ÷ `bbr`'s, by round |
| --- | --: | --: | --: | --: | --: | --: | --: |
| `bbr` | **1.951** [0.994–2.058] | 134 749 [0–149 937] | 134 749 | 134 749 | 1 725 [0–1 867] | 952 [916–1 046] | 1 |
| `bbr-bound` | **1.037** [0.994–1.091] | 5 988 [0–13 523] | 5 988 | 5 988 | 258 [0–393] | 957 [922–1 514] | **0.999** [0.888–1.625] |
| `cubic` | **1.003** [1.001–1.012] | 1 166 [926–2 404] | 1 166 | 1 166 | 24 [15–44] | 878 [838–970] | 0.934 [0.810–1.019] |

Median [min–max] of 7; `run.py summary`'s table, columns cut.

* **Every packet the server declared lost was dropped by the reader's socket**, in all 21 fills: `lost` equals the
  reader socket's `drops` and the host's `RcvbufErrors` exactly; the server's own socket dropped none, and no other UDP
  error was counted. None was loss declared for a packet that arrived. The reader's receive queue peaked at
  1.54–1.98 × 10⁶ B of its 2 097 152 in every fill that lost.
* **`bbr`** sent over 1.05× in 6 of 7 fills (1.24–2.06×); in one (round 2) its window stayed at 69 698 B and nothing was
  lost. Its final window in the other six was 3.5–146 × 10⁶ B.
* **`bbr-bound`** sent over 1.05× in 1 of 7 (1.091×, round 2). One fill took 1 514 ms, 1.62× its round's `bbr`.
* Against Chrome's own lossless count in this run (140 176 and 140 181 packets, the two fills that lost nothing) in place
  of quinn's 141 000, every ratio is 0.6 % higher: `bbr-bound`'s median 1.043, `cubic`'s 1.009 (*derived*).

**Predictions.** P1 holds: the extra sends are the reader's socket overflowing. P2 holds (1.003). P3 holds on the
medians: 1.037 ≤ 1.05 and 0.999 ≤ 1.05.

## 5 · Verdict, with its scope

§1's first row: **`bbr-bound` holds Chrome's loopback fill to 1.037 sent per packet needed, at 0.999 of `bbr`'s fill
time** (medians of 7). The cause is the reader's 2 MiB socket buffer overflowing under `bbr`'s unbounded window, which
a BBRv1 port does not shrink for loss; Cubic, which halves on loss, sends 1.003× and fills in 0.934 of `bbr`'s time here.

The row's fix, `bbr-bound` the default, is **not made**: its cells on file cost elsewhere, and the default is the owner's
open choice ([`../design.md`](../design.md) §Open, *quinn's `bbr` sends about twice what a 150 ms path holds*). Its
costs on file: 2.3–3.2 % of its packets meet CoDel against a 2 % bar and an ask at 4 % loss +375 ms over `bbr` against
a +73 ms bar ([`../transport-conclusions.md`](../transport-conclusions.md) §1 *The bound, measured*); through a kernel link the
fill F +1.5–1.8 % ([`sent-bytes.md`](sent-bytes.md) §9). This result joins that item as one more cell where `bbr` sends
twice and the bound does not.

*Scope:* one runner, loopback, Chrome 158 on Linux, 250 KB frames, a reader the server can outrun by more than 1 Gbit/s.
Only a wired computer on the server's host or a multi-gigabit LAN meets it (*theory*); nothing here is about Wi-Fi, a
phone, or Chrome on Windows or macOS, where §5.1 saw 1.00–1.01×.

## 6 · For the owner, in plain words

When Chrome on a fast Linux machine downloads a series straight from the server, the server's current congestion
controller sends almost every byte twice. We now know why: Chrome's network socket has a 2 MB inbox, the controller
keeps pushing faster than Chrome empties it, the overflow is thrown away by the operating system, and the server resends
it without slowing down. The bounded variant we already have (`bbr-bound`) stops that: 1.04 copies per byte instead of
1.95, and the download takes the same time. Plain Cubic does even better here (1.00 copies, 7 % faster). By theory
(*theory*, not measured here) this only happens where the network is faster than the browser, so a phone or Wi-Fi
reader should not be affected; none was measured. It adds weight to the
open question of whether `bbr` should stay the default; switching has costs measured elsewhere (slower asks under heavy
loss), so that choice stays yours.
