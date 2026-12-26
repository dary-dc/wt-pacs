# Where does a jump on small frames wait, under the list?

*Decides:* the repair of the list's loss 2 (`claude/work-ledger:docs/queue/LIST-PROPOSAL/page.md` §4): 600 frames of
50 000 B at r150, a jump waits 1 185 ms under the whole list (LR), 938 ms under the bound alone (B) and 794 ms today
(A4) (**measured**, [`list-with-a-bound.md`](list-with-a-bound.md) §9). *Leads to:* the unsent bytes ahead, so the bound
is taken from the round trip and the delivery rate, not from cwnd; or the rank, so what holds it is repaired; or the
ask's own way (the message, the server's walk), so that is repaired. Written 2026-12-26 by LIST-SMALL-JUMP-CAUSE on
`claude/list-small-jump` (from `claude/list-every-gesture` `aedff3378`). Labels: **read** (code at that commit),
**measured** (rows), **derived** (arithmetic shown), **theory**.

**Fixtures and limits.** One 4-core cloud container, headless Chromium, the TS client with `?view=worker`,
`series-server` with `lab-levers` under `--congestion bbr-bound`, one userspace relay a visit (`lab/scripts/link_impair.py`)
at 20 Mbit/s each way, 170-packet queue, no loss; 600 frames of 50 000 B; r150 (one way 75 ms) and r40. The cell is
SMALL: from 1 s after the first picture, while the series still arrives, a jump to frame 599, then 15 steps back.
No time here is a phone's.

## 1 · One line of time for the jumped frame, before any run

r150: 20 Mbit/s is 2.5 MB/s, so a 50 kB frame is 20 ms on the wire; the path holds one way's 187 kB and the relay's
queue up to 170 packets, about 204 kB or 82 ms (**derived**). What each place holds (**read**):

* **The message up.** The ask (A4, B) or the want (LR) leaves at the gesture; the upstream is idle: 75 ms.
* **The walk.** A4: the ask joins `in_hand`, served in arrival order behind the asks owed; nothing bounds the begin.
  B: the same, each begin waiting while quinn's unsent bytes `U` reach cwnd (`lab_levers.rs` `begin_after`, re-read each
  1 ms). LR: the walk begins the want's head while the newest want's `U` is under cwnd.
* **The queue in quinn.** quinn sends the highest priority with pending data first (`write-ahead.md` §1, with the
  requeue patch). A4 and B: an ask ranks `i32::MAX − n`, above every fill (`link.rs` `take_ask_priority`), so nothing
  unsent is ahead of it. L: a want's frames take `take_priority`, every later frame strictly below every earlier one
  (`fill_priority`), so **every byte begun before the jumped frame and unsent is ahead of it**. LR: a new want raises
  each begun frame it names to the new want, taking ranks in the order raised, before the head is begun
  (`WantRanks::new_want` → `Ranks::raise` → `take`); the head, begun after, takes the next rank, **below every frame
  raised**. So LR's rank does not lift the head: it ranks it as L does (**read**; the "why the rank did not lift it" of
  §9).
* **The relay and the wire.** The bytes in flight ahead (the queue, then one way) and the frame's own 20 ms.
* **The page.** The last byte read by the downloader to the shown event: 3–5 ms (**measured**, §9's rows).

| term, r150 | A4 (today) | B (the bound alone) | LR (the list) |
| --- | --- | --- | --- |
| message up | 75 | 75 | 75 |
| the walk, to the begin | ≈ 0 | ≤ 4 asks × 20 = 80 | ≈ 0–20 |
| quinn, ahead of it | 0 | 0 | `U` ≈ cwnd ≈ 1.25 MB: 500 |
| relay queue + one way + itself | 15–60 + 75 + 20 | as A4 | as A4 |
| page | 4 | 4 | 4 |
| **sum (theory)** | **≈ 190–235** | **≈ 270–315** | **≈ 690–750** |
| measured, median | 794 | 938 | 1 185 |

**The sum does not give the three waits** (**derived**): it orders them rightly and misses by about 560, 620 and 435 ms.
The kept rows (`lab/want-message/rows/bounded-small.jsonl`; their `begins`, `landed` and `stepAt`) place the miss
(**measured**, medians, r150; ms after the gesture):

| arm | n | frame 599 begun | its last byte read | frames begun before it and read after it began | of those, overtaken by it |
| --- | --- | --- | --- | --- | --- |
| A4 | 8 | 138 | 790 | 70 (49 when the begin was late) | 28–52 |
| B | 10 | 252 | 935 | 62 | 4–46 |
| L | 10 | 242 | 1 178 | 60 | 0 (3–8 in the 3 visits with cwnd 0.84 MB) |
| LR | 7 | 221 | 1 181 | 61 | 0 in every visit |

Two terms are wrong. (a) **The begin is 60–170 ms later than the walk predicts** in every arm. (b) **From the begin to
its last byte read, a frame ranked first still waits 530–680 ms** (A4, B), while the path holds about 390 kB (8 frames):
27–42 frames, 1.4–2.1 MB, are read ahead of it. For L and LR the strict order (none overtaken) is
the read rank, as predicted; what is left is the same unexplained ≈ 450 ms as (b). So the list's loss over today is
(**derived**) its rank, ≈ 500 ms at `U` ≈ cwnd; under a top rank it would wait as B does.

**The hypotheses for (a) and (b), each with what the stamps would show** (theory):

* **H1, the page reads late**: the bytes reach Chromium's QUIC stack long before the downloader reads them. Then the
  server sees frame 599 acknowledged (its stream `stopped`) 300–450 ms before the page's last byte.
* **H2, more is in flight than the path holds** (the relay's queue, retransmissions ahead): 599's bytes leave quinn
  within a few ms of its write, and its acknowledgement comes one way after the page's last byte.
* **H3, the server holds it**: `open_uni` waits (the peer's stream credit) or its bytes wait in quinn. Then the
  stream's open comes late after the begin, or its last byte is sent once late after its write.

## 2 · Stamps, one cell, the three arms interleaved

*Protocol, pushed before the first counted run.* Per frame, the server's debug lines (lab only) at: the begin (exists),
the stream open and its rank, the write into quinn done, the last byte sent once (quinn's per-stream unsent bytes read
each 1 ms), the stream acknowledged whole; with the page's last byte read and shown, and the relay's queued bytes at
each begin (`QUEUED=1`). Arms A4, B, LR in `lab/order.mjs`'s order; r150 SMALL; 8 rounds; the rig run under
`taskset -c 0-2` so that Chromium is off the relay's core (the first suspicion for the 23 of 120 visits the relay's
lateness rule voided); a voided visit is reported, not counted. *What decides:* whichever of H1–H3 puts 599's time
where the stamps are; the read rank of L and LR stands if 599 is sent once only after every frame begun before it.
