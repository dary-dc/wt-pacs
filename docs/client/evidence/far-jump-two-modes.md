# Why a far jump sometimes waits twice as long

*Opened 2026-12-22. Theory (T), derived (D) and measured (M) are labelled.*

[`keep-ahead-depth.md`](keep-ahead-depth.md) §6 and §7.1 on `claude/keep-ahead-depth` (**M**): on the product's
viewer, `dbts_b1-q8-g8` at 20 Mbit/s and 40 ms, a jump to frame 49 made 0.5 s after the decode part is held shows near
0.6 s or near 1.1 to 1.9 s, in every preset, today's default (*nearby*) 5 of 16 times; the slow jumps follow slower fills.

## 1 · The decision and its outcomes

*Decides:* whether a change to the product removes the slow mode, and which.

* **(L) The link.** The slow jump's frames 48 and 49 reach the downloader late, the decoders and the paint on time:
  the cause is in what the server sends. Then the server's other congestion controllers, flags that exist
  (`--congestion cubic-restart`, `bbr-bound`), are run as arms on the keep-ahead page's five cells (§4).
* **(Q) The decoders' queue or the ask's rank.** The frames arrive on time and wait for a decoder, or behind frames
  the want ranks first: a client change, behind a test that fails without it, mutated, then the arms of §4.
* **(H) The host.** The frames arrive on time and decode or paint late with nothing of the client in their way (the
  decoders on three cores): the page says so and nothing is changed.

## 2 · What the rows already hold (M, read before any visit of this page)

The relay's counters in the keep-ahead rows (`rows/rows.jsonl`, `rows/recheck.jsonl` on `claude/keep-ahead-depth`
`155ce6e33`), its `udp :5433` line, every JUMP visit of every arm, 96 kept: each jump over 1 000 ms has 4 040 or more
server-to-client datagrams dropped at the relay's 170-packet queue (`overflowed`), each under 900 ms has 730 or fewer,
most none. The visits are the whole visit's, the fill's included, so they do not say when the drops fall. A lead,
not a diagnosis.

*Theory* (T, [`../../transport/transport-conclusions.md`](../../transport/transport-conclusions.md) §1, row CC1):
quinn's BBR, the server's default controller, sends about twice what a 120 ms buffer drains and the bottleneck drops
half. If an overflow episode spans the jump, frame 48's and 49's lost datagrams are sent again a round trip or more
later, behind whatever else is in flight.

## 3 · The diagnosis (protocol, pushed before its first visit)

**Rig** `lab/far-jump/run.mjs`, the keep-ahead rig with its link, series, pinning and cells unchanged, plus: the
relay's `--drop-log` per visit (each dropped datagram's time); the jump's input time on the page's epoch clock; the view
worker's events; and, in arm **D**, after the cell, one lab call (`stamps.patch`, `client/view/view-worker.js`) that
reads each held frame's stamps: ask, last byte, dispatch, decode start and end, arrival in the view, paint.
Arms **N** (the base tree) and **D** (the base tree with `stamps.patch`), interleaved in `lab/order.mjs`'s order, cell
JUMP, 12 rounds. D is N's code until the cell is over, so its share of slow jumps is reported beside N's.

**Read per D visit:** for frames 48 and 49, last byte − input, decode end − last byte, paint − decode end; the
drops between the input and frame 49's last byte; the drops before the input.

**Predictions** (T): outcome **L**. In D's slow jumps frame 49's last byte is 400 ms or more later than in its fast
ones, and the relay drops server datagrams between the input and that last byte; decode end − last byte and paint −
decode end within 100 ms of the fast ones'. *Refuted* if a slow jump's frame 49 lands within 200 ms of the fast ones'
median (then Q or H, read from the decode and paint stamps).

## 4 · The arms (protocol, written before §3's first visit; run only under outcome L)

The base tree under three servers, one each controller: **N** (`bbr`, the default), **N2** (the same, A/A), **C**
(`cubic-restart`), **B** (`bbr-bound`). The keep-ahead page's five cells (SCROLL, SIL17, SIL30, JUMP, RETURN), 8
rounds, Williams order over the four, a server pair per arm started once.

**Rule** (the brief's): a controller is proposed if the slow mode's share of JUMP falls and no median of the five cells
worsens beyond N2's gap to N (the larger of 30 ms and that gap). The default is not changed on this branch: which
controller the server runs is the transport's open question T1 ([`../../transport/design.md`](../../transport/design.md)
§Open), decided by the loss on real links, which these cells do not carry.

**Predictions** (T): C has no overflow episode and no slow jump (its loss-based window drains the queue), its JUMP
median near N's fast mode; on the silences C may be later than N after the relay's drop (Cubic's cut); SCROLL and RETURN
within the noise. B between N and C.
