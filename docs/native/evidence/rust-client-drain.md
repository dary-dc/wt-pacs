# Does the Rust QUIC client drop fewer packets if its endpoint is driven off the readers' runtime, or reads until empty?

Pre-registered 2026-12-26 by the session that builds the arms, before the setup run; fixtures and limits: §Limits.
What it starts from: [`asked-frame-steps.md`](asked-frame-steps.md) §Results and §Verdict (runs 51887324138 and
51896160970, one emulator, `rmem_max` 262 144): under the server's `bbr` the Rust QUIC client's socket (the carrier's,
the relay's) drops 30–37 thousand packets in 100 asks against Chromium's 2–3 thousand at the same 256 KiB, and its
asks step. The server's loss bound (`bbr-bound`) is the server's half of it; this page is the client's.

## The decision

| outcome | leads to |
| --- | --- |
| an arm's carrier drops at most twice Chromium's packets in the asks under `bbr`, decode off | that change, in `native_client::transport` (one way to make a client endpoint), kept, and what it removes |
| no arm does | the part of quinn's receive path that is slower, measured, and the verdict that the server's bound is the fix |

## The arms

Each visit is `lab/link-total-cost/page.js`'s, 20 asks each after 300 ms idle, decode off, the server on `bbr`;
`android.sh` sets the system property `debug.wtpacs.drain` before each visit and the carrier reads it at its dial
(`carrier/src/android.rs`'s `drain`; the arms' code is at `9f8380282`, taken back after the run: §Verdict):

* **`quinn`**: as shipped. The carrier's endpoint and connection are driven on the readers' two tokio workers;
  quinn's endpoint reads for at most `RECV_TIME_BOUND`, 50 µs, a wake, then wakes itself and yields.
* **`own-runtime`**: the endpoint and its connection made under a tokio runtime of their own, one worker
  (`quic-endpoint`), so quinn's drivers and the UDP socket's readiness are off the readers' workers; the readers stay.
* **`until-empty`**: the endpoint's read bound set to 1 s (`patches/quinn-0.11.11-recv-bound.patch` at `9f8380282`, taken back since), so each wake
  reads until the socket is empty; on the readers' workers as shipped.
* **`wt`**: the page's own WebTransport, Chromium's QUIC client: the yardstick, the same visit, the same server.

Chromium's reader, for the theory below (source, Chromium `main` at `a6ea89b98de0`, 2026-12-26, read by this session;
the WebView snapshot run here may differ), `net/quic/quic_chromium_packet_reader.h`:

> // If more than this many packets have been read or more than that many
> // milliseconds have passed, QuicChromiumPacketReader::StartReading() yields by
> // doing a QuicChromiumPacketReader::PostTask().
> const int kQuicYieldAfterPacketsRead = 32;
> const int kQuicYieldAfterDurationMilliseconds = 2;

## What is read

`lab/link-total-cost/losses.py` on `OUT/drain/`, each ask inside its own window
([`asked-frame-steps.md`](asked-frame-steps.md) §What is read), summed over each arm's 100 asks: the carrier's
`SO_MEMINFO` drops from ask written to frame whole (the carrier arms), the device's `/proc/net/udp` drops of
Chromium's connected socket (`wt`; its read lands up to ~20 ms after its stamp, so a drop can fall in the next ask's
window: only an arm's sum is quoted), the server's lost packets, bytes sent for each byte needed as
the asks' sums, the wait's median, asks in a step and visits in steps. `own-runtime` is checked to have run by its
`quic-endpoint` thread in the visit's per-thread samples.

## Predictions (*theory*, before the run)

* D1: `quinn` drops at least 5× `wt`'s packets in the asks, as before.
* D2: `own-runtime` drops at most 2× `wt`'s and under half of `quinn`'s: quinn's driver is queued behind the readers
  on two workers while the socket fills; Chromium's reader runs on a thread with nothing else ahead of it. *Refuted* if
  over 2× `wt`'s.
* D3: `until-empty` drops fewer than `quinn` but more than `own-runtime`: a longer read per wake helps only while the
  driver is running, not while it waits for a worker. *Refuted* if at or under `own-runtime`'s (then the bound is the
  cause, not the workers) or at or over `quinn`'s.
* D4: the arm that drops least also has the fewest asks in a step and sends closest to `wt` for each byte needed.

## Limits, stated before the runs

One GitHub ubuntu-24.04 runner, its android-36 x86_64 emulator (swiftshader, 4 GiB, `rmem_max` 262 144), the
Chromium snapshot's WebView `rust-client-drain.yml` names, the demo's first set `dbts_a1`; server and relay on the
emulator, a loopback between them and the client: a sender faster than the client drains is the fixture, so nothing
here is claimed about Wi-Fi or a phone. Five rounds, the four arms in a seeded order each round, one visit an arm a
round, 1 GiB a visit (the setup run: one round, 256 MiB, behaviour and order only). Ratios between arms on the one
runner only.

## Setup run 1 (behaviour and order only)

Run 51905225097 at `44884b245`: one round, 256 MiB a visit, order `wt own-runtime until-empty quinn`, 20 asks each,
every ask counted at both ends. Rows: [`run-51905225097-44884b245/`](rust-client-drain/run-51905225097-44884b245/)
(`losses.jsonl`, `losses-verdict.json`, `path.jsonl.gz`, `visits.tar.gz`). The property reached the carrier: the
`quic-endpoint` thread is in the `own-runtime` visit's samples (11 of them) and in no other.

| arm | server's lost packets | the receiving socket's drops | asks in a step | wait, median ms | sent a byte needed (sums) |
| --- | --- | --- | --- | --- | --- |
| `wt` | 3 580 | 3 580 (Chromium's) | 14 | 27.4 | 1.23 |
| `quinn` | 6 368 | 277 (the carrier's) | 8 | 11.5 | 1.40 |
| `own-runtime` | 5 750 | 251 | 7 | 9.4 | 1.36 |
| `until-empty` | 6 495 | 285 | 12 | 34.0 | 1.41 |

*Measured*, one visit an arm: no number here is a result.

**The count the decision reads, fixed after this run and before the counted one.** The carrier's socket keeps the UDP
GRO quinn-udp asks for ([`asked-frame-steps.md`](asked-frame-steps.md) §A change tried and taken back), so one of its
drops is a whole batch of the server's segments (about 23 here) and Chromium's one packet. "Packets dropped" is
therefore the server's lost packets in the asks, which [`asked-frame-steps.md`](asked-frame-steps.md) P2 found to be
packet for packet the receiving socket's drops; the socket's own count is reported beside it. D1 to D4 are unchanged.

## Results (run 51907504565 at `9f8380282`)

Five rounds, 1 GiB a visit, the four arms in each round's seeded order (`wt own-runtime until-empty quinn`, `until-empty
quinn wt own-runtime`, …, in `visit.json`'s `order`), one job on one runner (4 processors), Chromium's WebView
162.0.8232.0, the server on `bbr`, decode off; every visit's 20 asks counted at both ends, the `quic-endpoint` thread in
each `own-runtime` visit's samples (12–14) and in no other. Rows:
[`run-51907504565-9f8380282/`](rust-client-drain/run-51907504565-9f8380282/) (`losses.jsonl`, `losses-verdict.json`,
`path.jsonl.gz`, `visits.tar.gz` with each visit's samples and `socket-drops.txt`); both runs' `losses` files are
`losses.py`'s at this page's commit, the device's read placed by its end.

Each arm's 100 asks (*measured*; "against `wt`" *derived*; the carrier's drops its own `SO_MEMINFO` count, Chromium's
`/proc/net/udp`'s):

| arm | server's lost packets | against `wt` | the receiving socket's drops | asks in a step | visits in steps | wait, median ms | sent a byte needed (sums) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `wt` | 8 057 | 1 | 8 057 (Chromium's) | 28 | 1 of 5 | 18.1 | 1.11 |
| `quinn` | 35 392 | 4.4 | 1 540 (the carrier's) | 65 | 4 of 5 | 39.0 | 1.44 |
| `own-runtime` | 31 781 | 3.9 | 1 368 | 51 | 1 of 5 | 35.8 | 1.40 |
| `until-empty` | 41 998 | 5.2 | 1 829 | 74 | 4 of 5 | 42.1 | 1.52 |

By round, the server's lost packets (*measured*):

| round | `wt` | `quinn` | `own-runtime` | `until-empty` |
| --- | --- | --- | --- | --- |
| 1 | 1 111 | 7 311 | 6 032 | 10 309 |
| 2 | 1 489 | 7 691 | 7 353 | 6 639 |
| 3 | 2 973 | 7 812 | 5 212 | 8 157 |
| 4 | 792 | 5 180 | 7 346 | 8 747 |
| 5 | 1 692 | 7 398 | 5 838 | 8 146 |

Every stepped carrier ask holds a server loss (51 of 51, 65 of 65, 74 of 74). Over a whole visit (the fill with it) the
carrier's QUIC threads take 4–5 % of one processor (`quic-endpoint`, or the two `tokio-rt-worker`s), Chromium's
`NetworkService` 14–15 % (*measured*, the per-thread ticks of the first and last sample). Those are averages over a visit,
not a burst's ceiling: where the host saturates (the emulator on 4 processors, software rendering) is not measured here.

* **D1 refuted as worded:** `quinn` loses 4.4× `wt`'s packets, not 5×. The yardstick moved: `wt` lost 8 057 here against 2 975 in
[`asked-frame-steps.md`](asked-frame-steps.md)'s run 51887324138 (the same visit, `bbr`, decode off), 2.7× more, while
`quinn` matched (35 392 against 37 145); the cause is not known. The brief's gap was about 12×, this run's 4.4×. The verdict
holds against either (twice 2 975 or twice 8 057 is far under 31 781). (Corrected 2026-12-26: it read "the gap is the
one the brief starts from".)
* **D2 refuted:** `own-runtime` loses 3.9× `wt`'s, 10 % under `quinn`'s (lower in 4 of 5 rounds), far from half.
* **D3 refuted:** `until-empty` loses more than `quinn` (5.2×, more in 4 of 5 rounds): a longer read per wake makes it worse.
* **D4 holds:** `own-runtime`, the Rust arm that loses least, has the fewest stepped asks (51 of 100) and sends least
  (1.40×) of the three; all three stay far from `wt` (28, 1.11×).

## Verdict

The decision's second row: no change of these two brings the Rust client within twice Chromium's lost packets. Where
quinn's drivers run accounts for about a tenth of the gap; reading until empty makes it worse, and no read bound between 50 µs and 1 s (such as Chromium's) was tried; and
the client is not short of processor time over a visit. So the slower part is not the endpoint's scheduling nor its
read per wake, measured; what is left is *theory*, not measured here: the time from the socket becoming readable to
the endpoint's task running, per wake, against a sender faster than the client on a loopback. The fix for the steps is
the server's: its loss bound ([`asked-frame-steps.md`](asked-frame-steps.md) §Verdict, 1.16–1.21× sent a byte needed by
the sums), whose default is the transport's open question ([`../../transport/design.md`](../../transport/design.md)
§Open). Neither arm is kept: the carrier's switch, the quinn patch and the A/B's loop and workflow are taken back after
`9f8380282`, where they stay; `losses.py`'s sums stay, an additive read the page's table uses. Scope: one emulator on one runner, a loopback, decode off,
`rmem_max` 262 144; nothing about Wi-Fi or a phone.

## In plain words, for the owner

The app's own network code loses about four times as many packets as Chrome's when the server sends a frame faster
than the phone can take it in, on the test machine's internal network. Two fixes on the app's side were tried: giving
the network code a thread of its own, and letting it read the network for longer each time it wakes. The first helped
a little (a tenth fewer losses); the second made it worse. Neither comes near Chrome, so neither is kept. The fix that
works is on the server: its gentler sending mode already removed the delays on the same test machine. Whether that mode becomes the default is
your decision, already open on the transport page.
