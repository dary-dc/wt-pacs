# How much should the server have written ahead, and in what order?

*Decides:* the design of the server's write-ahead (what it begins, in which rank, what it lets go), and with it whether
the page keeps an ask depth. Written 2026-12-25 on `claude/server-write-ahead` (from `claude/list-bounded` at
`65689270a`). **Theory only: nothing here was built or timed.** Sections 1–6 and the items of §7 follow the question's numbered parts. Labels: **read** (code or a page here, at this
branch), **source** (quoted from outside, fetched 2026-12-25), **derived** (arithmetic shown, or
[`lab/write-ahead/table.py`](../../../lab/write-ahead/table.py)), **theory**. quinn is read at the repository's
versions as patched: quinn-proto 0.11.19, quinn 0.11.11 (`scripts/patch_crate.sh`). Fixtures named: `dbts_b1`'s 2.15 MB
frames as padded HTJ2K, and frames of 20 kB and 250 kB; links from [`../link-conditions.md`](../link-conditions.md)
and the lab's r40 and r150 (20 Mbit/s, 40 and 150 ms). Nothing here is a phone's time. **Corrected 2026-12-25** after a
blind review found the rank did not reach quinn's queue for a new stream (§1): the branch now holds `claude/release-v0`
at `f238db911`, whose quinn-proto patch makes the rank take effect; §§ answer, 1–4, 7 (items 8, 9, 11, 13), 9 and 10
are corrected in place.

**The answer, short (theory).** On QUIC, rank does the jump and the buffer does not: a new want's frame given a rank
above everything begun is sent after the bytes already in flight and nothing else, however much is unsent, **with
quinn-proto as the release patches it** (`requeue-on-priority`, §1); without that patch the header wtransport writes
first queues every new stream at rank 0, behind every paused frame ranked above it. So the
bound on what is written ahead is for memory, and for the window that would otherwise block the new frame's write; it
need not be dynamic for the jump's sake. Today a jump waits behind its own rank (asks served earliest first) and the
page holds its new ask back while four are owed; the server's buffer and its loop add nothing at depth 4. The design
that removes both is (c): **rank by want, newest want first; begin the newest want's next frame while its unsent bytes
are under cwnd; let go a frame begun for a past want while no byte of it has left, and a paused one only when memory
asks.** It needs the page to send a new want's head at once and to take a reset stream as a frame not landed.
Pausing a begun frame is the owner's to allow; without it, (c) is the bounded list (L), which loses the begun frame's
rest, about half a frame time, at each jump.

## 1 · Where a byte can still be overtaken

A frame's bytes wait in five places (**read**; **corrected 2026-12-25**: the place between the read and QUIC, P0r, was
missing, and the asks' channel and the page's queues were not named; `claude/order-claims-check`
`docs/transport/evidence/ask-order.md`):

| place | what holds it | overtaken by a later frame? | let go, and at what cost? |
| --- | --- | --- | --- |
| P0 not begun | the page's unsent asks (`downloader.js` `serveWant`), the asks' channel and the server's `in_hand` (`server.rs` `mpsc::channel(ASKS_AHEAD)`, `planner.rs` `Planner::next`, FIFO; 8 names each, no bytes) or the want's walk | in the page, yes; in `in_hand`, no: asks are served in arrival order | free: nothing read, nothing written |
| P0r read, not handed to QUIC | the read path's buffers (`read_path.rs`, by `pread` into pooled buffers, `frame_store.rs`; no mapping, `docs/adr/disk-access.md`): a fill's next frame, read while the one before is written (`FillReader`, 1 frame); an ask's next names, up to `TILE_SLOTS` − 1 = 3 frames (`TileReader`); and the frame being written, whose rest waits in the loop while `write_all_chunks` waits for send-window room (≤ 1 frame). At 2.15 MB a frame: ≤ 4.3 MB behind a fill, ≤ 8.6 MB behind asks | no: the loop writes in the planner's order, and reads a new ask only between frames (`steps`), so a new ask waits for the frame being written | an ask ends the fill, and the fill's read-ahead is abandoned (`FillReader::settle`), its buffer reused: a disk read lost, no network byte. Nothing else here is let go today |
| P1 in quinn, unsent | the stream's send buffer, counted in quinn's 10 MB send window (`config/transport.rs`: `send_window: (8 * STREAM_RWND)`, `STREAM_RWND` = 12 500 × 100 = 1.25 MB) | **yes, at packet granularity**: `write_stream_frames` pops "the stream of the highest priority that currently has pending data" for every STREAM frame, and with `send_fairness` at its default `true` a stream still pending is pushed back by its priority, so a higher one goes first even mid-frame | a reset: `SendStream::reset` gives back `stream.pending.buffered()`, the unacknowledged bytes and the unsent alike, to the window and sends RESET_STREAM; a reset stream writes no STREAM frame again (`write_stream_frames`: "should not generate STREAM frames"). No image byte is lost if none had left |
| P2 in flight | the kernel's UDP send buffer (its bound not read here), then the network: the path's round trip and the bottleneck's queue (cwnd − BDP) | no | no; a lost range comes back to P1 at its stream's priority (`StreamsState::retransmit` → `push_pending(id, stream.priority)`) |
| P3 in the page | the browser's stream buffer (as much as its flow control grants; not read), then `pumpFramedStream`, then the downloader's queues before a decoder (`queue.ask`, `queue.fill`) | in the queues, yes: `enqueue` and `serveKept` sort them by the want's place | the page can stop a stream it has seen; a stream with no byte arrived does not exist for it yet; a queued frame no longer near leaves for the cache (`unqueue`) |

On the WebSocket a written frame is in one TCP stream, the writer's then the kernel's send buffer: nothing overtakes
it past the write, and only closing lets it go.

quinn's `set_priority`: "Locally buffered data from streams with higher priority will be transmitted before data from
streams with lower priority" (**source**, docs.rs, quinn 0.11.11); its next sentence: "Changing the priority of a stream
with pending data may only take effect after that data has been transmitted." **Corrected 2026-12-25.** Unpatched,
quinn-proto's `set_priority` writes `stream.priority` only, and the pending heap keeps the entry a stream was pushed
with until it is popped. wtransport writes a stream's WebTransport header in `open_uni`, before `Media::send` can call
`set_priority`, so every new stream is queued at quinn's default 0 and its frame's rank never reaches the heap: a
new want's frame would wait behind every paused frame ranked above 0 (the blind review's unit test,
`claude/work-ledger:docs/queue/SERVER-WRITE-AHEAD-MODEL-REVIEW/`). **As built now (read):** the release's
`patches/quinn-proto-0.11.19-requeue-on-priority.patch` (`4e83253ee1`, [`ask-behind-fill-headers.md`](ask-behind-fill-headers.md))
makes `set_priority` move a stream already queued to its new rank, behind the streams queued there. So the header's
0-entry moves when the stream is ranked, and **a paused stream raised goes first at the next STREAM frame**. Between
the header's write and the rank, quinn can send only the 2 B header, and only ahead of streams ranked below 0
(derived). **Measured** (a quinn-proto 0.11.19 unit test as patched, `streams/state.rs`, kept as
`claude/work-ledger:docs/queue/SERVER-WRITE-AHEAD-MODEL-FIX/rank_reaches_the_queue.rs`): an old stream at rank 5 with 5 000 B unsent;
a new one at rank 10. Its first STREAM frame is the new stream's whether the rank is set after its 2 B head
(wtransport's order) or before, and also when the new stream was begun at rank 1 and then raised to 10. With the
patch's requeue taken out, the head-first and the raise cases both send the old stream first.

**Today's jump, from the code** (r150, 2.15 MB, Tf = 0.86 s, four asks owed; **derived** from the reads):

* *Our own rank.* `take_ask_priority` gives each ask `i32::MAX − n`, earlier asks above later ones, all above fills.
  The jump's ask is the fifth and goes behind the three owed asks not yet sent and the rest of the one being sent:
  **3 Tf + the rest ≈ 2.6–3.4 s**, nearly all of the measured 3.54 s.
* *The page.* `serveWant` sends `unsent.slice(0, askDepth − owed)` (4 in the release, which reverted PR 839's depth by
  the link on 2026-12-25, `9ac4bb5df`) and `owedAsks()` counts every ask still on the
  wire, wanted or not ("A want replaces the order and nothing else: what is owed stays owed"). At four owed the jump's
  ask **is not sent** until the oldest lands, f·Tf later (f the share of it left, 0–1). Under today's rank this wait
  is **hidden**: the link spends it finishing that frame, which the new ask would have waited behind anyway. Its share
  of the 3.5 s is **0** today; it becomes the page's own term, f·Tf ≤ 0.86 s, as soon as the server re-ranks (item 8).
* *The buffer.* All four owed frames (8.6 MB) fit quinn's 10 MB window, so the new ask's write does not wait for room:
  **0**. It would at five owed (10.75 MB), or behind a fill.
* *The loop.* `steps` awaits `pipeline.serve` (read, then `write_all_chunks`) before `Planner::next` polls the asks
  channel again. With the four asks written the loop is waiting on `asks.recv()` and reads the new ask on arrival:
  **0**. Behind a fill whose writes wait for window room, the ask is read only once the frame being written fits:
  up to one Tf.
* *The network.* RTT, plus the queue ahead under a controller that fills it: 0.15 s on r150 under `bbr-bound`.

So the sum is 0.15 + (f + 3) Tf + Tf = 3.59 + 0.86 f s, 3.6–4.5 s at f = 0–1 (**derived**; corrected 12-25: it
was given as 3.54 at f ≈ 0.1, which does not compute). The measured 3.54 s is just under the formula's floor, and §4's
A at r150 2.15 MB (3 870, f = 0.5) is 9 % above it, the one measured cell it can be checked against. The rank is the
cost; the page's wait is behind it.

## 2 · The designs and their join

| design | rank | bound | the page | what can stand ahead of a jump's frame |
| --- | --- | --- | --- | --- |
| **(d) = A**, as shipped (depth 4; PR 839's by the link was reverted) | asks earliest first, above fills | quinn's 10 MB window | asks up to `askDepth` owed, withholds the new head | the owed asks, f + D − 1 frames |
| **(a)** a bound, no re-rank | as A | begin while `U < cwnd` (`U` the connection's unsent stream bytes) | as A | the same frames: they wait in `in_hand` instead of quinn, still FIFO |
| **L** = (a) + the list | the want's order; a begun frame finishes | `U < cwnd` | one `want`, replacing the last | the begun frame's rest, and a next one if it was begun (`U` had fallen under cwnd) |
| **(b)** re-rank by want, no bound | newest want above every frame begun before it; a begun frame **pauses** | the window | sends a new want's head at once | in flight only, until the window is full of paused bytes |
| **(c)** = (b) + a bound + letting go | as (b) | begin the newest want's next frame while **its own** unsent bytes are under cwnd | as (b), and a reset stream is a frame not landed | in flight only |

*The join.* (a) alone changes nothing at a jump while the page owes asks, because the owed asks still go first from
P0: the bound only moves them from quinn to `in_hand`. The bound earns its keep only with something that drops or
re-orders P0: the list's replacement (L) or a rank (c). And a rank alone (b) is undone by memory (item 10). So the
designs that win are L (without pausing) and (c) (with it); they differ by the begun frame's rest.

**The earlier rejections, by name.** `../../adr/reject-server-ordering.md` §2: (1) "Last-ask-wins is the wrong rule"
— agreed, and (c) does not rank by ask: it ranks by **want**, and a want's own frames keep the page's order (item 9);
the ADR itself notes that keying on generation "fixes that inversion". (2) "FIFO is priority-preserving" — it
preserves the page's order **within** one want; across a jump the page's own priority is the new want, and FIFO
serves the old one first. (3) "The saving is bounded by one frame time" — it is bounded by `(D − 1)·Tf` at the link's
minimum depth; what ships is 4 (PR 839's floor, and the release's fixed depth since its revert), so on 2.15 MB frames the bound is 3 Tf ≈
2.6 s at r150, not one frame. (4) "only fires on a cache miss" — true, and §5's *nearby* says how rare. 
`../../adr/reject-server-cancel.md`: its sweep ran at `D ≈ 1` and three unique frames, which its own banner says is
"not a strong null"; (c) lets go only what has not left (P1, never a byte on the wire), so the cancel ADR's mechanism,
bytes committed before the cancel lands, is the case (c) leaves alone.

## 3 · The formula, and when each reading is wrong

**With the rank, the jump does not need a formula** (theory; the rank reaches quinn's queue by the requeue patch, §1):
the new frame's bytes go first out of P1, so the jump
waits RTT + the network's queue + Tf however large P1 is. The bound then has two jobs: keep memory near a round trip's
bytes, and never let the link go idle. **The rule: begin the newest want's next frame while that want's unsent bytes
`U_new` < cwnd**, waking on the next want or after `(U_new − cwnd) ÷ (cwnd ÷ rtt)`, at least 1 ms (as
`../../design/evidence/list-with-a-bound.md` §3, but counting the newest want's bytes only: §10 shows why).

**Why cwnd and not a constant (derived).** The link drains P1 at the send rate, cwnd ÷ RTT, so `U_new` under cwnd
leaves the server **one round trip** to refill whatever the rate, the phase or the link: the slack is RTT, not bytes.
A constant C leaves C ÷ rate, which is long on a slow link (memory) and short on a fast one (idle). Each reading wrong:

| reading wrong | effect on the rule | safe? |
| --- | --- | --- |
| cwnd inflated by a controller that overfills the queue (Cubic on a bloated cellular buffer: 0.7–0.8 s median, ~2 s p90 under load, `link-conditions.md`) | P1 holds up to a loaded round trip; under (c) that costs memory, not the jump; under (a) and L it **is** the jump's cost (`U` ÷ rate ≈ the queue's delay again) | (c) yes; L no: there the controller (`bbr-bound`) is the cure, not the bound |
| a radio whose rate moves tenfold in a second | the send rate is cwnd ÷ RTT until the controller grows cwnd, so `U_new` drains at the old rate; one RTT of slack still holds | yes |
| an RTT holding the queue's own delay | used only in the timer; a late wake costs at most one timer step | yes |
| an idle session | `U_new` = 0, the first frame is begun at once and written whole | yes |
| the first seconds (initial window 12 000 B, slow start) | cwnd small but the rate is cwnd ÷ RTT: the slack is still one RTT; a 2.15 MB frame is written whole regardless | yes |
| the refill slower than one RTT: a disk miss on a near link (wired, RTT 5–10 ms) or 100 sessions queuing on one disk | the link idles for refill − RTT | **no single formula**: there `max(cwnd, rate × refill)` is safe; refill times are not measured here |
| the reader's flow control (a stream's or the connection's credit) | bytes wait in P1 for credit; `U_new` stays high and nothing new begins, which is right | yes |
| **WebSocket** (one TCP stream, no cwnd from quinn) | no rank exists inside a byte stream, and a WebSocket message cannot be interleaved with another: only (a) is possible. Linux: "`sendmsg()` will also not add new buffers if the limit is hit" (**source**, ip-sysctl, `tcp_notsent_lowat`); `tcp_info` gives the socket's cwnd and its unsent bytes. A lowat near cwnd bounds what a new ask waits behind to the frame being written plus a round trip | yes, but behind nginx the bytes queue in nginx's socket, not ours, and our bound bounds nothing there (h2o's thresholds are chosen so "the optimization will come into action for mobile and long-distance networks but not when a proxy exists") |

## 4 · The table (derived, `lab/write-ahead/table.py`; each cell's formula there)

A jump while the reader is ahead of the link, the server serving the old want (f = 0.5). RTT_e = RTT + the queue a
saturating fill holds (the loaded round trip of `link-conditions.md`; 0 where the controller holds it,
`bbr-bound`, *theory*). D: PR 839's depth from RTT_e and Tf (the release reverted it to 4 on 12-25: of the cells
with D > 4 only cellular p50 2.15 MB moves, A 1 118 → 1 058 ms by `cells`' formula at D = 4, and L there is then +16 %). Waits in ms; idle: the link's share idle while asks alone
serve a window (depth 4 / D); unwanted: bytes sent at a jump for frames the reader left. A *step* (one frame, already
held under *nearby*) waits 0 in every design; a step at the link's pace waits Tf in every design: no row.

| link | frame | Tf | D | A = (a) = (d) | L | (b) alone | (c) | idle 4 / D | unwanted kB: A, L, (c) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cellular p50 (100 Mbit/s, 50 ms, queue 0.75 s) | 20 kB | 2 | 16 | 802 | 804 | 802 | 802 | 0.99 / 0.97 | 310, 30, 0 |
| | 250 kB | 20 | 16 | 830 | 850 | 820 | 820 | 0.90 / 0.61 | 3 875, 375, 0 |
| | 2.15 MB | 172 | 6 | 1 118 | **1 230** | **1 376** | 972 | 0.29 / 0 | 11 825, 3 225, 0 |
| cellular slow (18 Mbit/s, queue 1.8 s) | 20 kB | 9 | 16 | 1 863 | 1 872 | 1 859 | 1 859 | 0.98 / 0.92 | 310, 30, 0 |
| | 250 kB | 111 | 16 | 2 017 | **2 128** | 1 961 | 1 961 | 0.77 / 0.09 | 3 875, 375, 0 |
| | 2.15 MB | 956 | 4 | 4 300 | 4 239 | 3 139 | 2 806 | 0 / 0 | 7 525, 3 225, 0 |
| cellular p50, queue held | 20 kB | 2 | 16 | 52 | 54 | 52 | 52 | 0.88 / 0.50 | 310, 30, 0 |
| | 250 kB | 20 | 4 | 90 | **100** | 70 | 70 | 0 / 0 | 875, 375, 0 |
| | 2.15 MB | 172 | 4 | 774 | 358 | 282 | 222 | 0 / 0 | 7 525, 1 700, 0 |
| Wi-Fi p50 (200 Mbit/s, 30 ms, queue 0.22 s) | 20 kB | 1 | 16 | 251 | 252 | 251 | 251 | 0.99 / 0.95 | 310, 30, 0 |
| | 250 kB | 10 | 16 | 265 | **275** | 260 | 260 | 0.85 / 0.38 | 3 875, 375, 0 |
| | 2.15 MB | 86 | 4 | 387 | **465** | 366 | 336 | 0 / 0 | 7 525, 3 225, 0 |
| far, one stream (27 Mbit/s, 150 ms) | 20 kB | 6 | 16 | 159 | 165 | 156 | 156 | 0.85 / 0.39 | 310, 30, 0 |
| | 250 kB | 74 | 4 | 333 | 335 | 224 | 224 | 0 / 0 | 875, 375, 0 |
| | 2.15 MB | 637 | 4 | 2 867 | 1 256 | 1 009 | 787 | 0 / 0 | 7 525, 1 581, 0 |
| wired, near (300 Mbit/s, 10 ms) | 20 kB | 1 | 16 | 11 | 11 | 11 | 11 | 0.80 / 0.19 | 310, 30, 0 |
| | 250 kB | 7 | 4 | 30 | 27 | 17 | 17 | 0 / 0 | 875, 375, 0 |
| | 2.15 MB | 57 | 4 | 258 | 106 | 87 | 67 | 0 / 0 | 7 525, 1 450, 0 |
| lab r150 | 20 kB | 8 | 16 | 162 | 170 | 158 | 158 | 0.80 / 0.19 | 310, 30, 0 |
| | 250 kB | 100 | 4 | 450 | 400 | 250 | 250 | 0 / 0 | 875, 375, 0 |
| | 2.15 MB | 860 | 4 | 3 870 | 1 590 | 1 310 | 1 010 | 0 / 0 | 7 525, 1 450, 0 |
| lab r40 | 20 kB | 8 | 6 | 52 | 60 | 48 | 48 | 0.33 / 0 | 110, 30, 0 |
| | 250 kB | 100 | 4 | 450 | 230 | 140 | 140 | 0 / 0 | 875, 225, 0 |
| | 2.15 MB | 860 | 4 | 3 870 | 1 370 | 1 200 | 900 | 0 / 0 | 7 525, 1 175, 0 |

**Cells worse than what ships** (bold): **L** on large frames wherever the queue is deep and D small (cellular p50
2.15 MB, +10 %; Wi-Fi 2.15 MB, +20 %; cellular slow 250 kB, +6 %; Wi-Fi 250 kB, +4 %; the held queue 250 kB, +11 %):
its begun frame's rest, and the next frame begun when `U` dipped under an inflated cwnd, are more than D's frames,
which sit mostly in the network's queue in any design. **(b) alone** on cellular p50 2.15 MB (+23 %): six owed frames
fill quinn's window and the new write waits for room. **(c)** is nowhere worse (it removes a term from A's sum and
adds none). Groups of 8 (theory, not tabled): a group's frames are begun in order and a decoder needs the group whole,
so leaving a group mid-way under (c) pauses or lets go its rest; a group's frames are one want's, so within it nothing
changes; the jump's own group waits its key frame's Tf, in every design. Two limits of this table: the queue is assumed
the same in every design (A's deeper asks may fill it more, which would favour (c) further); every row assumes four asks owed at the jump, the reader ahead of the link: where nothing is owed, as in the last
trial's r40 JUMP (A drop-free 0.90 s, **measured**, `list-with-a-bound.md` §1), A is RTT + Tf and every design ties; and `x` (bytes written
for each distinct frame) is 1.000 in every design but (c)'s reset-and-ask-again path (item 11). Three more (added
12-25): the queue term is one connection's, but `rate × RTT_e` reaches quinn's 10 MB window on cellular p50 (exactly
10 MB) and passes it on links of the kind (the cellular p90 queue, 72.7 MB; mmWave's idle BDP, 10.3 MB), which one
session cannot fill alone, so those cells assume other traffic fills the queue; the frames stop at 2.15 MB, not the
2.5 MB asked (each design's wait grows with Tf, so their order at 2.15 MB is expected to hold there: not tabled); the
idle share is given for A only, and bytes sent for each byte needed only at 2.15 MB.

**Bytes sent for each byte needed** (derived, one jump then a window of 8 needed frames): A at 2.15 MB, (8 + 3.5) ÷ 8
= **1.44**; L (8 + 0.5 + cwnd ÷ F) ÷ 8 = 1.08–1.19; (c) **1.00** when the paused frame is let go before it is finished,
1.06 when it is finished later (its rest, 0.5 F, sent for no one), up to (8 + 0.5) ÷ 8 if it is reset after half was
sent and the reader asks it again. Measured for A: 1.13–1.17 at a jump during a fill
(`../../client/evidence/ask-depth-by-link.md`).

## 5 · Resources

| | today (A) | (c) |
| --- | --- | --- |
| server memory a session | up to quinn's 10 MB written and unacknowledged; measured 9–17 MB held (`../design.md` §Open, *The memory a session holds*) | ≤ cwnd unsent + cwnd in flight + the paused frames (≤ one a quick jump, at most what the window holds before a reset): r150 2.15 MB, 0.375 + 0.375 + 2.15 ≈ **2.9 MB** (derived) |
| 100 readers | up to 1 GB of pinned frame buffers (the bodies are the pool's, uncopied: `link.rs`) | about 0.3 GB at 2.15 MB frames on r150 (derived) |
| wakeups and CPU a second | one write a frame; `write_all` wakes as acknowledgements free the window when it is full | one write a frame and about one timer wake a frame begun (theory): at 20 kB frames and 300 Mbit/s, 1 875 frames a second, so about 2–4 k wakes a second against about 1.9 k; on 2.15 MB frames, a few a second; on a 1.5 Gbit/s link (5G mmWave) 20 kB frames are about 9 200 a second a session, so twice that in wakes (unmeasured) |
| disk reads thrown away | none read for nothing, but the owed frames are sent for nothing (7.5 MB a jump at 2.15 MB) | at most the one frame begun and let go before a byte left (read, not sent) |
| streams open at once, on the phone | the owed asks plus a fill's frames in the window: ≤ 5 at 2.15 MB; up to 500 at 20 kB by the window, capped by the browser's stream credit (not read here) | the newest want's ≤ cwnd ÷ F + 2, plus the paused (each holds stream credit until it ends or is reset): about 500 at 20 kB on 5G mmWave, against a browser stream credit not read (unmeasured) |
| half frames held on the phone | the frames on the wire, all finishing | the paused ones, ≤ one a quick jump; a reset one freed at its RESET_STREAM |
| radio on time | the unwanted bytes, 7.5 MB a jump at 2.15 MB: 3 s at 20 Mbit/s | the paused frame's rest only if it is finished later |

***Nearby*.** The default preset holds the frames of the want that fit 256 MiB decoded (`client/view/presets.js`,
`controller.js` `memoryWindow`; the advocate counts 65 of `dbts_a1`'s, more than its 56), so once the opening fill is
done every jump in such a series is held and waits for no design. The write-ahead acts **during the opening fill**
(56 frames of 2.15 MB: 48 s at r150, 9.6 s at 100 Mbit/s, 4.8 s on Wi-Fi p50; derived) and on series larger than the
window. There (c) costs nothing on a fill or at a step: one want, no new rank, nothing paused, nothing reset; its only
cost is the bound's wakes and the near-link refill case of §3. How often readers jump during the opening fill is
**not known** (no reading trace here): the design's value scales with it.

## 6 · How others do it (sources)

* **h2o, HTTP/2** (`configure/http2_directives.html`, *Latency Optimization*): "it is desirable for a server to switch
  to sending the response of the high-priority requests as soon as it observes the requests. In order to do so, send
  buffer of the TCP/IP stack should be kept empty except for the packets in-flight"; "the server will try to keep the
  size of HTTP/2 frames unsent as small as possible so that it can switch to sending a higher-priority response.
  Benchmarks suggest that users can expect in average 1 RTT reduction"; it reads "the observed RTT, CWND", and
  "The downside is that obeying the requirement increases the interaction between the server process and kernel, which
  result in consumption of more CPU cycles". On TCP, where no rank reaches inside the socket, a prioritised server
  bounds unsent bytes by cwnd: (a) and §3's WebSocket row.
* **Linux** (`ip-sysctl`, `tcp_notsent_lowat`): "A TCP socket can control the amount of unsent bytes in its write
  queue, thanks to TCP_NOTSENT_LOWAT socket option"; "Default: UINT_MAX".
* **RFC 9218** §10: "It is RECOMMENDED that, when possible, servers respect the urgency parameter"; §12: "Endpoints
  SHOULD prioritize retransmission of data over sending new data". quinn requeues a lost range at its stream's rank
  (§1), so under (c) a paused frame's lost bytes wait behind the newer want: no harm to the reader, but each hole holds
  the browser's connection credit for the bytes behind it until it is filled (theory), one more reason to let paused
  frames go.
* **Media over QUIC**, draft-ietf-moq-transport-23 (2 November 2026), §5.1.1: Group Order "can be either 'Ascending'
  (groups with lower group ID are sent first), 'Descending' (groups with higher group ID are sent first)"; §5.1.2:
  "the one with the highest subscriber priority is scheduled to be sent first"; §5.2: a sender past its delivery
  timeout "MUST reset the underlying transport stream", and data handed down too early "can no longer be timed out,
  potentially leading to transmission of expired data". The newest first by a declared rank, a stream reset to let go,
  and little handed to the transport: (c)'s three parts. (The tool reading the draft returned quotes of at most 125
  characters; each above is whole as returned.)

## 7 · Items 7–13

**7 · The bounded list's trial, amended** before its first counted row: two arms (R, the rank alone; LR, (c) on the
list), B's prediction corrected, and refutations for each: [`list-with-a-bound.md`](../../design/evidence/list-with-a-bound.md) §5, *Amended 2026-12-25*.

**8 · The page's own wait** (checked, read): confirmed: `serveWant` sends nothing new at four owed, and owed counts
asks of past wants. Its share of today's 3.5 s is 0 (hidden behind the rank, §1); under a server re-rank alone it is
f·Tf, 0–0.86 s at r150, about a third of what is left (derived: (b) without the page's change, 0.15 + 0.43 + 0.86 ≈
1.4 s at f = 0.5, against 1.0 with it). So the page must change with the server: either asks of a past want stop
counting against the depth, or the list.

**9 · The least the server must be told.** Ranked by arrival the scroll's farthest frame goes first (the ADR's
inversion). The server needs to know only **which ask begins a new want**: one bit on the ask, or, with the list, nothing
at all — the server derives it: a want whose head is neither open (begun, not acknowledged) nor next in the walk starts
a new rank; any other want, a step, keeps the rank, so a step never pauses the frame it still wants and needs no
raise (quinn as patched honours one, §1, but none is needed here). **The mark has no life of its own if the list is adopted.**

**10 · The memory under re-ranking** (derived, r150, 2.15 MB, cwnd ≈ 0.375 MB, the window W = 10 MB, quick jumps 0.3 s
apart, each finding one frame half sent):

| after jump | (b), today's depth 4 | (b), the list, no bound | (c), bound on all unsent | (c), bound on the newest want's |
| --- | --- | --- | --- | --- |
| 1 | 8.6 MB owed + 2.15 new > W: the new write waits ~0.3 s for room; order kept after | the walk wrote to W: the new write waits for room, **order lost** (the unheld list's 3.6 s) | paused rest 1.1 MB > cwnd: **nothing new begins**, order lost | paused 1.1 + new ≤ 0.375 + one frame: 3.6 MB |
| 2 | the page still owes four, two paused: 10 MB, waits again | lost | lost | 4.7 MB + in flight |
| 3 | lost | lost | lost | 5.8 MB |
| 4 | lost | lost | lost | 6.9 MB |
| 7 | lost | lost | lost | 10.1 MB > W: the new frame's write would wait, so the oldest paused frame is reset (item 11) |

So a bound counting every unsent byte defeats the rank at the first jump; it must count the newest want's only. And
without letting go, paused frames fill the window after about (W − cwnd − F) ÷ (F ÷ 2) ≈ 6 quick jumps of half frames,
or 3 of whole ones (counting the newest frame and the in-flight bytes, 6 half frames fit: the table's row 7).

**11 · Letting go, by what a frame has cost** (read for quinn, theory for the page):

1. *In the list or `in_hand`, not written:* dropped, free.
2. *Written, no byte sent:* `reset` gives the window back and sends RESET_STREAM; no image byte is lost (read, §1).
   With the bound such frames are at most cwnd's worth, so this is rare and cheap: **always, at the new want.**
3. *Partly sent:* pause and finish later (costs its rest if never wanted again; pays if the reader returns, RETURN), or
   reset (wastes the share sent; asked again costs it whole). **Pause; reset the oldest paused frame no longer wanted
   only when the newest frame's write would wait for the window**, or when stream credit runs out.

That is the simple rule proposed with the question, with one change: the bound counts the newest want's bytes only. **What the
page does with half a frame that never ends** (read, `frame-session.ts` `pumpFramedStream`): a reset makes the read
throw; the catch drops the stream's bytes and leaves the frame's waiter armed, so the frame stays owed (it holds the
depth and can trip the 3 s silence re-dial). Built, a reset stream must fail its waiter as *not landed, not lost*, so
the downloader asks it again only if still wanted (theory: a few lines). Returning to a paused frame (RETURN)
raises it (corrected 12-25): quinn as patched moves a raised stream at once (§1, measured in the unit test), so the
returned frame's rest goes next, behind the bytes in flight, and nothing is sent twice. A frame the new want still
wants that was begun under an older rank is raised the same way.

**12 · Does the bound cost throughput?** Under `U_new < cwnd` the server has one RTT to refill (§3, derived), from its
own memory or disk, not across the link: in slow start, yes (the rate is cwnd ÷ RTT); after a tenfold jump of the
radio's rate, yes (cwnd lags the rate); on a disk miss, only where the miss is longer than the RTT (near links:
not measured); at 100 sessions, only if the server's own queueing makes a refill longer than the RTT (not measured).
**How rough may it be:** with the rank, any bound between rate × refill (no idle) and the memory budget gives the same
jump; one constant is enough on QUIC where the memory budget is generous, and cwnd adapts it down on slow links for
free. Without the rank (WebSocket, L), the bound is the jump's cost and must track cwnd.

**13 · With the list, is any depth left in the page?** None: the server's bound replaces it. Thrown away with today's
messages if the list were adopted (read): `askDepth` (PR 839's `runGaps` and `headMs` are already gone, reverted); asks, runs and ended runs
(`issueFill`, `runEnd`, `ended`, `addToFill`); `request_frame`, `stream_frames`, `end_stream`; the planner's `Fill` and
`in_hand` FIFO; `take_ask_priority` against `take_priority`. Nothing is proposed for them.

## 8 · The advocate against ("nearby already hides it; do nothing")

A session given the code and pages and none of this text (2026-12-25), its report kept here in its own labels, cut to
its claims:

> *Case.* [R] *nearby* is the default and holds every frame of the want that fits 256 MiB: 65 of `dbts_a1`'s, more
> than its 56. [D] On a series that fits, every jump after the opening fill is already held. [R] An ask already ranks
> above every fill. [D] For 250 kB at 103 Mbit/s and 46 ms, D = 4 and the saving is at most 3 × 19 ≈ 58 ms. [R] Only the
> client knows the cursor; a second ranking competes with it.
> *Conceded.* A series bigger than the window; a jump before the opening fill finishes; large frames on a slow link —
> `askDepth` never goes below 4 and the client never stops a stale ask: 2.85 MB at 10 Mbit/s, three stale asks ahead
> ≈ 6.8 s; the loaded cellular round trip pushes D to 16, up to 15 × 19 ≈ 290 ms; RTT above about 100 ms.
> *Costs.* Per-session state on what is unsent (lab-only today); re-ranking live streams; discarded begun frames sent
> again; a bound on bytes ahead measured as a trade-off (the ask 34–67 % faster, the fill 0.7–11 % slower); the old
> server queue was 209 of 562 lines and earned nothing measurable.
> *Concedes if*, interleaved, on the product client under *nearby*: a reading trace shows ≥ 5 % of jumps outside the
> held frames or during the opening fill; on those jumps the server arm cuts the median jump-to-paint by ≥ 20 % in a
> short-queue cell at idle RTT ≤ 100 ms; the fill within its spread and bytes per byte needed not above today's; and it
> beats stopping stale asks with `askDepth` 1 for large frames.

**Taken in.** §5 now scopes the gain to the opening fill and series past the window, and names the missing trace. The
measured trade-off was the send window that follows cwnd, which counts in-flight bytes too (`../design.md` §Decided);
(c)'s bound counts unsent bytes of one want and leaves the in-flight to the controller. **Not taken:** "a second
ranking competes" — (c) takes its rank from the page's own want (item 9); "stop the stale asks" — an owed ask whose
frame has not begun has no stream the page can stop, so it would need a cancel message, which is P0's free drop by
another name; `askDepth` 1 on 2.15 MB frames leaves the link idle RTT ÷ (RTT + Tf), 15 % at r150 (derived). The
advocate's bars go to the trial (`../../design/evidence/list-with-a-bound.md` §5, amended 2026-12-25).

## 9 · Verdict and its scope

**Theory, not decided:** (c) for QUIC, on every link of §4 no worse than what ships and 1.5–4.3 × faster on 2.15 MB frames
when four asks are owed at the jump (cellular slow to r40; derived), a tie where nothing is owed; (a) with `TCP_NOTSENT_LOWAT` near cwnd for the
WebSocket, safe only without a proxy's buffer between. If the owner does not allow pausing, L (the bounded list) is the
design, and it loses to what ships in five cells of §4 (large frames on deep queues). Scope: arithmetic on medians of
others' link measurements, a constant queue, one jump with the frame ahead half sent, no loss; quinn read, and its
send order run in one unit test (§1). (b) and (c) rest on quinn-proto's requeue patch (in the release since PR 854):
without it a new want's frame waits behind every paused frame ranked above 0, and (c) at r150 2.15 MB comes near L
(about 1.44 s, the review's derivation). The send order is quinn's; the order a browser accepts streams in is not
read here (`ask-behind-fill-headers.md`, *Not measured*).
Owed: the trial, amended (`list-with-a-bound.md` §5); a reading trace for how often a jump lands outside what is held.
How it serves the value statement: a reader who jumps during a load sees the image they asked for after one round trip
and its own transfer, not after the images they left behind.

## 10 · For the owner, in plain words

Today, when you jump to a new image while others are still on their way, the server finishes those first: it serves
requests in the order they came, and the page does not even send the new request until one of the old four lands. On
the slow test link with large images that is about 3.5 seconds, nearly all of it the old images. How much the server
has handed to the network library does not matter much there; the order does.

The network library can already send one stream ahead of another, packet by packet. So the fix is to rank the new
image above everything begun for where you were. A begun image then pauses; it is not cut. Then the new image waits
only for the bytes already travelling and its own transfer: about 1 second instead of 3.5 on that link. Ranking the
newest request first is not the same as ranking the newest *jump* first: while you scroll, the newest request is
the farthest image ahead, so the server ranks by jump, and it can tell a jump from the want itself.

Your doubt about memory is right. If paused images are never let go, after three to six quick jumps the library's
10 MB fills with them and the order is lost again. So: write ahead only about one round trip of the newest jump's bytes;
an image handed over but not yet started on the wire is dropped at once, at no cost; a half-sent one is dropped only
when memory runs short, oldest first. The page has to change in two small ways: send the new request at once, and
treat a dropped image as not arrived. On the WebSocket nothing can be reordered, so there the server keeps only about
a round trip unsent, the way prioritised web servers do. With *nearby*, a series that fits in memory is held whole
once loaded, so all this helps only during the first seconds of a load and on larger series; we do not know how often
readers jump then.

One jump on the slow link (150 ms, 2.15 MB images, 0.86 s each; a mark ≈ 0.1 s; derived):

```
today          page waits|rest of 1|===== 2 =====|===== 3 =====|===== 4 =====|=== jumped ===|  ≈ 3.5–3.9 s
(a) bound only page waits|rest of 1|===== 2 =====|===== 3 =====|===== 4 =====|=== jumped ===|  the same
L, the list    up|rest of 1|(=== next, if begun ===)|=== jumped ===|                            ≈ 1.4–2.3 s
(b) rank only  up|wait for room|=== jumped ===|  first jump ≈ 1.3 s; lost after a few quick jumps
(c) rank+bound up|=== jumped ===|                                                              ≈ 1.0 s
```

(b) and (c) are drawn as they run with the release's quinn patch; without it the jumped image would wait behind every
paused one (≈ 1.4 s for (c) on that link).

*Amended 2026-12-25.* A review found one thing this rests on was not true as built: the network library files each new
image's stream at its default rank before our server can rank it, so the new image would have queued behind the
paused ones. The release already carries a small patch to the library (made for a related delay of asks behind the
background load) that moves a stream to its new rank the moment it is ranked. With it, a test shows the new image's
stream sent first, and also an image begun earlier and then raised; without it, both go behind the old one. So the
design above stands as written, and one limit falls: returning to an image that was paused simply raises it again, and
its rest goes next. The bounded list's trial must start from the release's current code to have that patch, which
also takes out the page's link-dependent number of images asked at once (the release went back to four).
