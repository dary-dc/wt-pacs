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

### 3.1 · Results (M, 2026-12-22, rounds 1 to 12)

From `103f4dd65` (this page before its first visit) on `claude/release-v0` `524e57ed0`, the tree with and without
`stamps.patch`; rows `lab/far-jump/rows/diag.jsonl`, drop logs `rows/drops/`, 24 visits, one void (N, round 6), none
failed; the table per visit is `rows/diag-summary.txt` (`summary.py diag`). A smoke of two visits before them (round
0) is not counted.

| mode | visits (N, D) | 49's last byte | decode end − last byte | paint − decode end | drops in the visit |
| --- | --- | --- | --- | --- | --- |
| fast (< 900 ms) | 4, 4 | 414 | 137 | 32 | **none**, in every fast visit |
| slow (≥ 900 ms) | 6, 8 | **911** | 224 | 38 | 1 100 to 9 700, in every slow visit |

Medians of D's visits, ms from the input. The slow mode took 6 of 11 N visits and 8 of 12 D visits here (5 of 16 in
the keep-ahead page's N): D is N's code until the cell is over, and its share is within N's.

**Outcome L, the prediction met.** In every slow jump frame 49's last byte comes 780 to 970 ms after the input, against
413 ms in every fast one; decode and paint add 87 and 6 ms to the median, frame 49 waiting on frame 48's decode where
48 landed late too (rounds 2, 5, 9). Where the time goes:

* **The connection, not the jump, is in the slow mode** (M). Every slow visit's first drop falls 0.79 to 0.85 s after
  the dial, inside the fill, and the drops go on to the end of the visit, 1.6 to 1.8 s after the jump; every fast
  visit has no drop at all. So a session either crosses its start without overflowing the relay's queue or overflows
  it from then on, whatever the jump does. It is the fills' slowness too: 3.71 to 4.10 s in the slow mode, 3.63 to 3.74 s in the fast.
* **The asked frames finish together** (M): in the slow mode frames 40 and 41, asked with 48 and 49 at the input,
  end within 40 ms of 49 (768 to 1 003 ms); in the fast mode they end one frame time apart (48 at 230, 49 at 413, 40 at
  600). The four asks' 1.84 MB at 20 Mbit/s take 0.74 s; with a round trip, 0.78 s, the slow mode's floor.
* **Why** (T, not measured here): the server ranks the asked streams and sends 48, then 49; a datagram the relay drops
  is sent again later, and with half of them dropped (`transport-conclusions.md` §1: BBR "sends about twice the fill's
  bytes and the bottleneck drops half") each frame's last byte waits on a resend that rides behind the other streams'
  data, so the rank stops holding and the four frames arrive as one.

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
