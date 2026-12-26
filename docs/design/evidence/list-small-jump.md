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

### Results (measured, 2026-12-26)

Rig at `76acc8122` (the stamps), fixture and host as above; A4, B, LR, 8 rounds interleaved, r150 SMALL, the rig under
`taskset -c 0-2`. Rows [`small-jump-stamps.jsonl`](../../../lab/want-message/rows/small-jump-stamps.jsonl), table by
[`jump_line.py`](../../../lab/want-message/jump_line.py). **0 of 24 visits voided** by the relay's lateness rule
(23 of 120 in §9's set, Chromium then free to run on the relay's core): with Chromium off that core the cell is inside
the host's edge (relay lateness p99 0.3–0.4 ms against the rule's 1 ms).

Medians, ms after the gesture, frame 599:

| arm | wait | begun | written | last byte sent once | acked | read by the page | quinn's unsent at the begin | frames begun before it sent once after its write | overtaken | packets the relay dropped meanwhile |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A4 | 862 | 206 | 206 | 216 | 934 | 858 | 2.11 MB | 0 | 44 | 310 |
| B | 874 | 221 | 221 | 268 | 945 | 869 | 1.29 MB | 0 | 20 | 584 |
| LR | 1 172 | 191 | 191 | 1 063 | 1 242 | 1 168 | 1.28 MB | 26 | 0 | 636 |

LR's wait (1 172 against §9's 1 185) and A4's (862 against 794) are §9's again; B ties A4 here (874; 938 in §9).
Every frame of the 24 visits (`jump_line.py --wire`): a frame whose time on the wire met no drop
burst was read 89–97 ms after its last byte left quinn (p10–p90, A4 and B); one that met one, p10 140–162 ms and
for A4 and B a median past 0.89 s (some read only from a later copy, the frames written twice).

**Which line was wrong** (each from the table):

* **H1 refuted.** The acknowledgement comes 74–76 ms after the page's read, one way: the page reads on arrival.
* **H3 refuted.** The stream opens as it is begun, and an ask's last byte leaves quinn 10–50 ms after its write.
* **The loss, not more in flight: the term the line lacked.** A4's and B's frame leaves quinn at once and reaches the
  page 600–640 ms later, against 92 ms for a frame that meets no drop: its packets land in the relay's tail-drop
  bursts (310–580 packets dropped while it is in flight; 4–10 % of a visit's packets are lost) and wait for loss
  recovery, about one to three round trips. That is under `bbr-bound`, whose cwnd reads 1.0–1.3 MB, 3 to 3.5 times
  the path's 0.39 MB, against a 170-packet queue: the controller's overrun, the same in every arm.
* **The rank, as read.** LR's frame waits 872 ms in quinn behind 26 frames begun before it and sent first, and
  overtakes none; its priority sits 26–71 ranks under the newest want's top. Once sent it is read in 105 ms: it
  leaves after the drop bursts.
* **The begin** is 190–220 ms after the gesture in every arm, 115–145 ms past the one way: not explained here.
  *Explained 2026-12-26* ([`list-jump-begin.md`](list-jump-begin.md) §2): the server reads the message one way after
  the gesture and its walk holds it, in a fill frame's stream open waiting for the page's stream credit (A4)
  or in the bound's wait (LR; B not stamped); the bound's is repaired there.

So the list's 1.36 × over today here (1.49 × in §9) is the rank's: LR's head ranked under the frames its want raised.
Today's 862 ms is the loss's: about 550 ms of it is loss recovery under `bbr-bound` that a frame sent on a quiet queue
does not pay.

## 3 · The smallest repair: a frame's rank is its place in the want

*The repair* (`lab_levers.rs`, `Ranks::take`): a want ranks each frame at its place in the want's order, whether it is
raised or begun, and a frame it does not name below every one it names. It replaces the count of frames begun in the
want (`begun_in_want`) with the want's places; it adds no flag. The test that pinned the old order (a raised frame above
the head begun after it) now pins the new one, and fails on the old rule.

*Predictions, pushed before the run* (theory, from §2): the head is sent within about 50 ms of its begin, as an ask is,
and then meets what A4's and B's frame meets. **r150:** LR about A4's 862 ms (within 0.9–1.1 ×), LR ÷ LR-before about
0.73; frames begun before it and sent once after its write: 0. **r40:** cwnd about 0.26 MB, so the rank cost LR-before
about 0.26 MB ÷ 2.5 MB/s ≈ 105 ms, the 248 − 146 of §9; LR about B (within 0.9–1.1 ×). *Refuted* if LR is not under
0.9 × LR-before at either link, or its head still has frames sent ahead of it. *Run:* LR-before (the binary at
`76acc8122`), LR (this tree) and A4 at r150, LR-before, LR and B at r40; 6 rounds interleaved, the rig under
`taskset -c 0-2`, rows `small-jump-repair.jsonl`. *Amended 2026-12-26 19:30, before any ratio was read as a verdict:* r150's interval
after 6 rounds straddled 0.9 (0.59–1.07), so r150 gets 6 more rounds, interleaved the same way; the verdict reads all 12.

### Results (measured, 2026-12-26)

Rig at `03eded9a5` (the repair built at `f256c7a9d`; LR-before the binary of `76acc8122`), fixture and host as above,
the rig under `taskset -c 0-2`; r150 12 rounds, r40 6. Rows
[`small-jump-repair.jsonl`](../../../lab/want-message/rows/small-jump-repair.jsonl); `jump_line.py --ratio`.
**0 of 54 visits voided** (relay lateness p99 at most 0.87 ms).

| link | arm | n | jump, median ms | head begun → sent once | sent ahead of it | slowest step back | every frame viewable |
| --- | --- | --- | --- | --- | --- | --- | --- |
| r150 | A4 | 12 | 787 | 11 | 0 | 126 | 26.0 s |
| r150 | LR-before | 12 | 1 134 | 829 | 26 | 5.5 | 13.5 s |
| r150 | **LR** | 12 | **884** | 22 | 0 | 5.5 | 13.5 s |
| r40 | B | 6 | 156 | 25 | 0 | 36 | 12.6 s |
| r40 | LR-before | 6 | 265 | 133 | 6 | 5.0 | 19.1 s |
| r40 | **LR** | 6 | **144** | 22 | 0 | 5.5 | 19.1 s |

Ratios of medians (95 %, 20 000 resampled medians, seed 1): **r150 LR ÷ LR-before 0.780 (0.677–0.930)**, LR ÷ A4
1.124 (0.830–1.542); **r40 LR ÷ LR-before 0.542 (0.480–0.702)**, LR ÷ B 0.917 (0.831–1.173). At r40, 9 of the 12 LR and
LR-before visits re-dialled their opening (first picture 7.4–13.6 s; the list's loss 1, the other cause row's), so
their jump ran on the second session and their fill reads 19 s; B none. The re-dial is the same in both LR arms and
the repair does not touch it.

**Against the predictions.** *Held:* the head is sent 22 ms after its begin with nothing sent ahead of it, at both
links; the r40 gain, 121 ms, is the rank's derived 105 ms; LR ties B at r40; the steps back and the fill do not move.
*Partly held:* r150 LR ÷ LR-before 0.78 against 0.73 predicted, its interval's top at 0.93; LR ÷ A4 1.12 against
0.9–1.1, its interval 0.83–1.54 wide enough to hold both. The loss recovery the head now meets is A4's and B's.

## Verdict, and its scope

**Where the jumped frame waited** (measured, this container, headless Chromium, the userspace relay at 20 Mbit/s with a
170-packet queue, no loss on the link, `bbr-bound`, 600 frames of 50 kB, r150 and r40): under the list, in quinn,
behind the frames its want had raised, because the lab's rank was taken in the order raised and begun, not in the
want's order; that was the list's loss over today, and **ranking each frame at its place in the want repairs it**
(r150 1.13 → 0.88 s, r40 0.27 → 0.14 s). It is not the unsent bytes as such: with the head on top, `U` near cwnd costs
it nothing. In every arm about half a second of the r150 jump is **loss recovery**: the frame's packets meet the
relay's tail-drop bursts under `bbr-bound`, whose cwnd is 3 to 3.5 times the path's; that is the controller's against
this queue, not the list's, and the release's controller (`cubic-restart`) changes it. *Not explained here:* at r150 the begin,
150–280 ms after the gesture in every arm (medians), 75–205 ms past the one way; *explained since*: the walk holds the
message ([`list-jump-begin.md`](list-jump-begin.md)). *Not run:* BURST, JUMP on `dbts_b1`, the turn; the
proposed server rule that raises nothing (this repair changes only the order of what LR raises); a phone.

**What follows.** The repair is in the lab server on this branch; the proposal's server is to rank by place, and its
step 3 test is LIST-UNDER-CUBIC's. The loss recovery is that row's to show under `cubic-restart`, with these stamps
(`jump_line.py`). The rig runs under `taskset -c 0-2` from here: it removed the relay's voided visits.

## For the owner, in plain words

When you jumped to the end of a series of small images, the list made you wait longer than today because of a
mistake in how our test server ordered its outgoing images: it put the images it was already sending ahead of the
one you had just jumped to. Ordering images by where they stand in what you want fixed it: the jump now takes about
what it takes today (0.88 s against 0.79 s, a difference the runs cannot tell apart) on the slow link, and half as long
as before on the fast one (0.14 s). Much of the remaining wait on the slow link is not the list's at all: the
network controller we tested with sends faster than the test link can carry, packets are dropped and sent again,
and every design pays that. The release uses a different controller, and the next test runs under it.
