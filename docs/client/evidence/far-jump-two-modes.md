# Why a far jump sometimes waits twice as long

*Opened 2026-12-22. Theory (T), derived (D) and measured (M) are labelled.*

`claude/keep-ahead-depth:docs/client/evidence/keep-ahead-depth.md` §6 and §7.1 at `155ce6e33` (**M**): on the product's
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

*Amended 2026-12-22, after round 21's first visits and before any summary:* the relay voids a visit whose own timing ran
late, and its load is the datagrams it handles, so a void falls more often on a session that overflows. The medians are
given kept and over every finished visit; the verdict reads both.

### 4.1 · Results (M, 2026-12-22, rounds 21 to 28)

From `103f4dd65`, the base tree `524e57ed0`, servers `--congestion bbr` (N, N2), `cubic-restart` (C), `bbr-bound` (B);
rows `lab/far-jump/rows/arms.jsonl`, 160 visits, none failed, 10 void (N2 5, one of them on JUMP; B 3; N 1; C 1);
summary `rows/arms-summary.txt` (`summary.py arms`). Medians of 8 (6 or 7 where void), kept visits; every finished
visit's are in the summary, C's and B's differences to N the same in sign in every cell.

| cell | N | N2 (A/A) | C | B |
| --- | --- | --- | --- | --- |
| SCROLL, ms | 3 588 | 3 921 | **3 117 (−471)** | 3 313 (−275) |
| SIL17, ms | 2 380 | 1 917 | **1 568 (−812)** | 1 729 (−652) |
| SIL30, ms | 2 542 | 2 404 | 2 288 (−254) | 2 322 (−220) |
| JUMP, ms | 1 148 | 587 | **581 (−566)** | 595 (−552) |
| JUMP in the slow mode | 5 of 8 | 3 of 7 | **0 of 8** | **0 of 8** |
| JUMP, the fast mode's median | 595 | 575 | 581 | 595 |
| RETURN, ms | 776 | 857 | 744 (−32) | 792 (+16) |
| sessions overflowing 1 000+ datagrams, of 40 | 29 | 27 | **0** (most 797) | 10 (most 2 108) |

Bytes are the same in every arm (23.2 MB on the paths that show the series, 11.0 to 11.9 on JUMP, 18.7 on RETURN).
The noise floor, N2's gap to N: 333 ms (SCROLL), 464 (SIL17), 138 (SIL30), 560 (JUMP: BBR's two modes), 81 (RETURN).

Against §4's predictions: C no overflow and no slow jump, its JUMP at N's fast mode: **met**; C later than N on the
silences: **refuted**, it is sooner on both; SCROLL and RETURN within the noise: RETURN **met**, SCROLL **refuted** (C
lower by 471 ms, past the 333 ms floor); B between N and C: **met** in every cell.

**By the rule** (§4): both C and B take the slow share to none and worsen no cell. Both are proposed; C is the one
that never overflows.

## 5 · Verdict, with its scope

**Outcome L** (M): the far jump's slow mode is the link's. A session under the server's default controller (`bbr`)
either crosses its first second without overflowing the relay's 170-packet queue, or overflows it from 0.8 s after the
dial to its end, thousands of the server's datagrams dropped (29 and 27 of 40 sessions here); in such a
session the four frames a jump asks finish together, 0.78 to 0.97 s after the input instead of 0.41 s, and the decoders
and the paint add nothing that matters (+87 and +6 ms). Nothing on the client is in the way; no client change is made.

**The change that removes it exists as a flag**: `--congestion cubic-restart` (the server's default 2026-10-02 to
2026-12-11) took the slow mode to none on this link and made every cell the same or sooner, by 0.25 to 0.8 s on the
scroll and the silences; `bbr-bound` did as well on the jump, a little less elsewhere. **Not changed here**: the
default controller is the transport's open question T1, chosen for BBR's 12× faster fill under 1 % random loss
(`transport-conclusions.md` §1), which these cells, with no random loss, do not test. This page adds a cost to T1's
BBR side: on a lossless 20 Mbit/s link with a 100 ms queue, a far jump twice as slow in about half the sessions.

**For the keep-ahead page** (D): its jumps' slow mode is decided in the session's first second, before any jump, so
the comparison of the K arms on JUMP counted sessions, not keep parts; under `cubic-restart` its JUMP cell would read
the keep part's cost alone (its fast mode's +80 ms). The stop's higher share of slow jumps (keep-ahead §7.1) can only
come from what the stop changes in that first second, not at the jump.

**Scope.** One series, `dbts_b1-q8-g8` (50 frames of 2560×3328, W 15, groups of 8, 23.2 MB); one link through the
relay (20 Mbit/s, 40 ms round trip, a 170-packet tail-drop queue, no random loss; silences as the relay's drop of both
directions); one 4-vCPU cloud container, browsers on three cores and the relay on the fourth, software AV1 decode,
headless Chromium, a fresh browser and empty cache each visit; 12 rounds of the jump, 8 of the five cells. No phone, no
radio, no random loss, no other queue depth. Why some sessions overflow and others never do is not diagnosed (the
controller's start, theory only).

**In plain words, for the owner.** A jump to a far frame sometimes took twice as long (about 1.1 s instead of 0.6 s).
The viewer is not the cause: the server's way of pacing what it sends (BBR, chosen in December because it copes far
better with a lossy radio) sometimes floods this test link from the first second of a connection, about half the
packets get dropped, and the jump's frames then arrive late. With the previous setting (`cubic-restart`) it never
happened here, and scrolling and riding out a network drop were also smoother. That setting is one server flag away;
switching back is your decision, because BBR's advantage is on lossy links this test does not have. Nothing in the
viewer was changed.
