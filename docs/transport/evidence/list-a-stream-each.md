# A stream for each list, on an uplink that loses packets

*Question:* on a real QUIC connection with loss on the uplink, how much later is the stop's frame with one ordered
stream than with a stream for each list, against today's asks? *Decides:* whether the list's carrier changes.
Protocol and predictions by the row's session, 2026-12-31 18:40 UTC, pushed before any counted run
(`claude/work-ledger` at `da55d5ff6b`, `docs/queue/LIST-A-STREAM-EACH/page.md` §0–§2); amended once at 20:16, before
the rest of the runs (§2, *Seed*). The theory it tests: `claude/work-ledger:docs/queue/LIST-ON-A-LOSSY-UPLINK/page.md`.
Labels: **read**, **theory**, **derived**, **measured**.

## 1 · Arms, rig, fixtures

| arm | page | carrier of `want` |
| --- | --- | --- |
| **A**, today's asks | as served | – (`request_frame` and `stream_frames` on the control stream) |
| **L**, the list on one stream | `?list=1` | the control stream, with every other message |
| **S**, a stream for each list | `?list=streams` | a unidirectional stream each (`docs/WIRE.md` §A stream for each list) |

One `series-server` tree and binary for all three (this branch, `--release`, default features), flags `--congestion
bbr-bound --initial-window-bytes 240000 --shallow-send-buffer`: only the page's carrier differs. **Rig:**
[`against-today.mjs`](../../../lab/want-message/against-today.mjs) (the trial's, `claude/ordered-list-trial` at
`a92015196f`, with a loss and a carrier arm), run by [`stream-each.sh`](../../../lab/want-message/stream-each.sh) and read
by [`stream_each.py`](../../../lab/want-message/stream_each.py). One relay a visit
([`link_impair.py`](../../../lab/scripts/link_impair.py)) with loss **on the way up alone** (`--loss-only up`), each up
drop logged; arms interleaved by `lab/order.mjs`'s Williams rows seeded by round. One 4-core cloud container: node,
headless Chromium (Playwright's) and the server on cores 0–2, the relay on core 3. **Links:** r40, r150 (20 Mbit/s each
way, one way 20 / 75 ms, 170 packets of queue), c725 (103 Mbit/s, one way 13 ms, 725 ms of queue). **Fixtures:**
`dbts_b1`'s 50 frame sizes padded to 2.08–2.20 MB (a frame is 0.84 s at 20 Mbit/s, 0.16 s at 103), and 600 frames of
50 000 B; the decode is trivial. **Gestures:** as the trial's (`FLICK`: 24 steps 16 ms apart, the wait taken at the
last; `BURST`: six bursts of five, 30 ms apart; `TURN-CLOCK`, `JUMPS`), and `TWO`, two lists 20 ms apart.

**Measures, per visit:** the stop's wait, input to its frame shown; the **last list's lateness up**, the server's read of
the stop's list (its `list read` line) less the page's write of it (matched by the list's first frame; both epoch ms on
one clock), **late** when over the link's one-way delay by more than 30 ms (every 0 % cell's median was the one-way
delay to 1 ms); the relay's up drops. For A there is no list, so its lateness up is not read.

**Seed** (amended 20:16): the relay seeds its loss with 1 unless told, so block 1 (FLICK c725 and r150 at 0 and 3 %) and
block 2's first round put the same drop sequence, by packet index, on every visit; gestures fell on different parts of
it only as each visit's packets before them moved (131–191 up drops a visit at 3 %). Every later round, cell and link
has its own seed, the same for its three arms (`seed` in the row); FLICK c725 3 % was run again under it (block 3).

## 2 · Checks

* **Loss up alone** (**measured**, the relay's counts over every visit): RESULTS_LOSS. Nothing lost on the way down but
  the queue's overflow. At a nominal 3 % the relay took 3.3 % of up datagrams under the one seed (its sequence, not the
  rate); `link_impair_check.sh`'s new count, 5 % one way over 4 000 echoes, read 3 780 delivered (3 760–3 840 wanted).
* **A lost list holds the next on one stream, not on a stream each** (**measured**, `TWO`, r40, 3 rounds, the first list's
  packet dropped by hand with `drop-up 60`; rows `stream-each-two.jsonl`): the datagram dropped left with the first list,
  1–4 ms after its write, 64 bytes (the second list's, in the earlier probe, was 120). **L:** the second list read 131, 154 and 158 ms after its write
  (one way is 20), together with the first's resend, so held 111–138 ms; **S:** the second read 20 ms after its write
  each time, the first's resend dropped as older. The stop: L 999 / 1023 / 1063 ms, S 912 / 1031 / 913 ms.

## 3 · Results

RESULTS_TABLE

## 4 · Against the theory

RESULTS_THEORY

## 5 · Verdict

RESULTS_VERDICT

## 6 · Limits

A relay in a container, no phone, no radio: loss on the way up is the relay's, independent per packet or in short
bursts by packet count (Gilbert–Elliott, p 1.03 %, r 33 %), not a radio's. Headless Chromium as Playwright ships it;
its QUIC stack's loss recovery is read only in `LIST-ON-A-LOSSY-UPLINK` §1 (quiche `main`). One fixture's frame sizes,
and one of 50 kB frames whose flick ran from memory (no list in its window). The server under `bbr-bound` only. 8 to 12
visits a cell: shares carry wide intervals (Wilson 95 %, given). Times only between arms interleaved on this machine;
the 4-core host held the browser, server and relay together, and the pre-existing relay checks that fail here fail on
the base as well (six of `link_impair_check.sh`'s timing checks). Not run, of the brief's grid: 0.1 %, bursts on r40 and
r150, NORMAL, RUN, the 50 kB fixture on c725 and r40, today's asks' lateness up.

## For the owner, in plain words

RESULTS_PLAIN
