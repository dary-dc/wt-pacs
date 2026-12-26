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
(`carrier/src/android.rs`'s `drain`):

* **`quinn`**: as shipped. The carrier's endpoint and connection are driven on the readers' two tokio workers;
  quinn's endpoint reads for at most `RECV_TIME_BOUND`, 50 µs, a wake, then wakes itself and yields.
* **`own-runtime`**: the endpoint and its connection made under a tokio runtime of their own, one worker
  (`quic-endpoint`), so quinn's drivers and the UDP socket's readiness are off the readers' workers; the readers stay.
* **`until-empty`**: the endpoint's read bound set to 1 s (`patches/quinn-0.11.11-recv-bound.patch`), so each wake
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
