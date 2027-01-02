# Many small frames: what the model left out, and what the design does with them

*Question* (LIST-SMALL-FRAMES, `docs/queue-list-2026-12-30.md`): 600 frames of 50 KB is where the list won most, and the model did not
reproduce those rows (`LIST-DESIGN/page.md` draft 13 §8.2). What does the model leave out, corrected, and are L, W and the 64 KiB pieces
right for a series of many small frames, and from what frame size not? Written 2027-01-02 by this row's session. **No run:** every
prediction below is checked on the rows on file. Labels: **measured** (rows), **read** (code), **sourced** (quoted), **model**,
**derived**, **theory**.

*Corrected in place 2027-01-02* (LIST-SMALL-FRAMES-REVIEW's m1–m6 and nits, by LIST-SMALL-FRAMES-FIX; rows, model and verdict unchanged,
each changed figure recomputed in [`../LIST-SMALL-FRAMES-FIX/check.py`](../LIST-SMALL-FRAMES-FIX/check.py) → `check.txt`): today's rest at
r40 is 36 ms, not within 4–13 (§1, §2.4, §3); today is within 15 % of the model, not 10 (§1); today idles the link where F < R × RTT ÷ 3,
not ÷ 4 (§1, §4); r150's overflow rests on the timed drops, not on the end-of-visit window, under 621 KB for L6 and L2 (§2.2); today's
frames ahead exceed its window on four links, not r40's alone (§2.3); the per-frame bound is the every-frame time, not a jump's rest (§3);
`frame-store-owner.md`'s "Not timed" is now timed (§2). Was: the sentences as first written, in git at `77f529c162`.

**Rows on file** (measured; SMALL = 600 × 50 000 B, the jump to 599 about 1.05 s after the first frame landed, then 598…584):
the first trial's `lab/want-message/rows/against-today.jsonl` (`claude/ordered-list-trial` `44aaa7deb7`; T, TS, D with W = 2 MiB) and
the lists-only trial's `lists-only-against-today.jsonl` (`claude/ordered-list-only-trial` `382e57a91e`; T, L6, L2). Simulated links
through the Python relay, no loss but its queue's, `bbr-bound`, headless Chromium, one 4-core container, trivially decoded frames, no
phone. f230 and f140 are where the host saturates (that trial's §4) and are left out. Non-VOID visits only; n per cell in `rows.txt`.

**The model** (`lab/want-message/model/` at `claude/list-under-way-limit` `c07d784972`), reran unchanged first: `run.mjs CELLS=SMALL,SMALL-AT-ROWS`
gives LIST-TWO-GAINS §6's figures (r40 T 139, S 162 ms; r150 T 236, S 264). Then two changes, in `model.patch` and `small.mjs` here:
a drop-tail network queue (`link.queue`, the relay's 170 packets at r40 and r150, 725 ms at c725 and c55, 100 ms at f20), and each
arm's congestion window held at the one its server read at the visit's end, from the rows (`path.cwnd`, medians). The model's
controller does not back off on a drop, so where it drops it drops too often; it shows the mechanism, not the rate of drops.

## 1 · What the rows say (measured)

**The jump is the frames ahead of it, at the link's rate, in every arm** (`fit.py` → `fit.txt`, every visit; it pools c725's cubic arms, whose removal leaves the medians at list 6 and today 7 ms,
`check.txt`): jump − (frames landed between
the input and 599) × F ÷ R is a median 4 to 13 ms for the list at r40, c725, c55 and f20, and 7 to 11 ms for today at c725, c55 and f20
but **36 ms at r40** (quartiles 31–46; T 37, TS 34), where 14 of today's 30 visits had drops at the jump against 1 of the list's 29
(`LIST-SMALL-FRAMES-FIX/check.txt`). Where there were no drops at the jump nothing passed 599 and the link did not idle: the wait is
exactly what was under way. At r150 the rest is 86 to 112 ms (quartiles −27 to 202): a loss round (§2).

**"Every frame viewable" is where the list wins most, and the model already gave it.** First frame to last landed, s:

| link | T rows · model | TS rows · model | the list, rows (D or L6, L2) · model |
| --- | --- | --- | --- |
| r40 | 13.2 · 14.4 | 12.3 · 12.2 | 12.2, 12.2, 12.3 · 12.0 |
| r150 | **24.9** · 27.6 | 25.6 · 24.8 | **12.5**, 12.5, 12.5 · 12.3 |
| c725 | 3.6 · 4.0 | 3.8 · 3.6 | 2.4, 2.4, 2.5 · 2.4 |
| c55 | **5.9** · 6.8 | — | **2.6**, 2.5 · 2.5 |
| f20 | 3.3 · 3.7 | 3.3 · 3.2 | 2.5 · 2.4 |

The list is within 0.2 s of the model everywhere, and today within 15 % (c55 +15 %, r150 and f20 +11 %, r40 +9 %, c725 +7 to +11 %). The cause is in the model and was never tabled (earlier pages
compared the jump only): after the jump today's page ends its fill and walks by asks, **four owed at a time** (`downloader.js`
`serveWant`, `cfg.askDepth: 4`, read), so it moves at most 4F per round trip: 4F ÷ (RTT + F ÷ R) (derived). At r150 that is 200 KB ÷ 170 ms =
1.2 MB/s against the link's 2.5: 570 frames take 24 s, the rows' 24.9. The model's T idles the link 11.8 s there (`linkIdleMs`); the
rows' T idles it 11.2 s (the relay's queue log). **Today leaves the link idle wherever F < R × RTT ÷ 3** (derived: 4F < R × (RTT + F ÷ R)): 125 KB at r150, 236 KB
at c55, 1.34 MB at 230 Mbit/s and 140 ms. No cell on file falls between this bound and the ÷ 4 first written here, so no measured figure moves. The list has no such bound: it is promise 2 (a full link), and small frames are where it shows.

**The jump, rows against the model with the queue and the rows' windows** (ms, medians; frames ahead in brackets):

| link | T | TS | the list: D · L6 · L2 |
| --- | --- | --- | --- |
| r40 | **1 140 (55)** · 171 (8) | 151 (6) · 173 (8) | 175 (8), 171 (8), 176 (8) · 172, 152, 172 |
| r150 | 823 (40) · 549 | 461 (14) · 532 | 754 (30), 778 (30), 611 (25) · **880 (37), 304, 284** |
| c725 | 250 (63) · 109 (27) | 96 (23) · 75 | 91 (22), 129 (31), 130 (32) · 99, 168, 141 |
| c55 | 310 (77) · 146 (37) | — | 224 (56), 152 (37) · 236, 166 |
| f20 | 210 (51) · 75 (17) | 107 (24) · 55 | 104 (25) · 91 |

(T, TS and D from the first trial, L6 and L2 from the second; `rows.txt`, `small-q1.jsonl`.)

## 2 · What the model left out, each term against the rows

1. **The controller's window at the jump** (corrected). The model started SMALL's links from the gestures' windows. What is ahead of a
   small frame is the window's bytes: frames ahead ≈ (min(C, W) + L + F) ÷ F (theory; LIST-W-CAUSE's rule, reviewed). With each arm's
   own C from its rows the model gives the list's jump within 20 ms at r40, c725 (D), c55 and f20, and its frames ahead within 5.
2. **The network queue's drops** (corrected). The model's queue had no end. Every r150 visit of both trials, in every cell and arm,
   overflowed the relay's 170-packet queue (289 of 289 SMALL and gesture visits in the first, 296 of 296 in the second; 8 to 9 % of SMALL's
   downlink packets under the list), and 40 of 59 of r40's SMALL visits, those in the opening (measured, `relayTally`). At r150 the
   rows' timed drops put an overflow episode between 200 ms before the input and 599's landing in **60 of 60** SMALL visits
   (`LIST-SMALL-FRAMES-REVIEW/review.txt`, measured): the window at the jump was over what the path holds, R × m + the queue = 375 +
   246 = 621 KB. The window read at the visit's end is not that window: it is 0.76 MB for D but 0.60 for L6 and 0.55 for L2, under
   621 KB, and the model given those end-of-visit windows drops only for D (L6 304, L2 284 ms against the rows' 778 and 611). With a finite queue the model shows a cliff
   (a scan of C, `scan.mjs` → `scan.txt`): C 600 KB, jump 284 ms and no drop; 650 KB, 852 ms. The lost bytes of frames already
   written are sent again first (first written, first sent; `link.rs` `fill_priority`, read), and 599 waits a loss round as well. The
   rows' r150 jumps, 293–841 ms under the list, sit on both sides of it. The list's r150 gap is therefore the controller's, not the design's.
3. **Today's ask passing nothing** (not found). In today's rows nothing passes the asked frame, and not at r40 alone: today's frames
   ahead exceed its own window on every link but r150 (T, medians: r40 56 frames, 2.8 MB, against C 0.46 MB; c725 47, 2.35 against
   1.03; c55 77, 3.85 against 1.80; f20 50, 2.52 against 0.85; `check.txt`), and the model given the rows' C gives 109, 146 and 75 ms at
   c725, c55 and f20 against the rows' 189–250, 310 and 210. At r40 the jump is 52–57 frames' time in
   17 of 19 visits (1.06–1.19 s) and 5–6 in 2 (148, 162 ms). In the slow visits the fill had written through frame 105–107 before the
   input, in the fast ones through 55. The model lets an ask pass the fill's unsent bytes, as `take_ask_priority` ranks it, so it gives
   the fast mode only. The rows alone cannot show why 599 was written after those frames. The candidates, read and not decided: the
   stream's open waits for the browser's stream credit (`link.rs:171` `open_uni().await`; the server's own tests raise their client's to
   10 000, `server.rs:2935`), or the loop is held in a write. A server log of each ask's read and write times would decide it. It is
   today's path, which lists only removes: the list's r40 jump is 171–176 ms with 8 ahead. It is not the slow mode of
   `docs/client/evidence/far-jump-two-modes.md` (`claude/release-v0`), where under `bbr` every slow jump had drops at the same
   170-packet queue and none of the fast ones did: here, under `bbr-bound`, 5 of r40's 17 slow T visits had no drop at the jump, and
   c725 and c55 had no drop in any visit.
4. **Per-frame costs, acknowledgements, pacing, the page's own time** (checked, left out). The rest after the frames ahead is 4 to
   13 ms for the list and 7 to 11 ms for today, r40's 36 apart, on the links without drops at the jump (§1). That is the upper bound on per-frame server and page time, acknowledgement delay and pacing
   together at these rates, and none is needed to give the list's rows. At 230 Mbit/s (1.7 ms a frame) the host saturates, so nothing is claimed.

**Corrected in this page:** LIST-TWO-GAINS §6's "still lacks r40 T's slow mode … r150's jump": r150's jump is the queue's drops
(point 2), and the slow mode is today's and not explained (point 3), and not r40's alone: today's frames ahead exceed its window on
r40, c725, c55 and f20, with or without drops (point 3, distinguished there from `far-jump-two-modes.md`'s drop-bound slow mode). LIST-LOSSES-TRACED's "the model does not reproduce today's SMALL" was
true of the jump. With the rows' windows and a queue the model gives the list's SMALL rows, and today's every-frame time.
Nothing in `docs/app`, `docs/native` or `docs/client` gives a SMALL figure or rests on one (grepped on `claude/release-v0`), but
`docs/client/evidence/frame-store-owner.md`, whose "**Not timed:** a fill whose want stops ascending … runs at that depth" (`askDepth`
4) this page times (§1: 24.9 against 12.5 s at r150, 5.9 against 2.6 at c55); corrected there on `claude/small-frames-fix`.

## 3 · The design for a series of many small frames (theory, checked on §1's rows)

What is ahead of a wanted frame: (min(C, W) + L + F) ÷ R, and a loss round where C is over what the path holds. Only the last two terms
depend on the frame, and at 50 KB both are small (L + F = 115.5 KB: 46 ms at 20 Mbit/s, 9 ms at 103).

* **L = 64 KB is right at every frame size.** A wait is in time, not frames. With F under L the buffer holds up to L ÷ F + 1 frames
  (2.3 of 50 KB, 14 of 5 KB) but still under (L + F) ÷ R. L's lower bound, 1.25 R × t_r, does not depend on F (LIST-FINISH-OR-CANCEL).
  What does depend on F is the loop's own time: it must write a frame every F ÷ R, so below F = R × t_f (t_f the server's time for
  one frame, **not measured**) the link idles whatever L is. The list's every-frame time bounds the loop's time per frame: 20.4 to 20.9 ms a frame at 20 Mbit/s and 4.0 to 4.3 ms at
  103 Mbit/s (first frame to last ÷ 599; 2 to 10 % over 600 F ÷ R, `check.txt`), where frames of 50 KB come every 20 and 3.9 ms. So a 50 KB frame is above that floor there. At 230 Mbit/s the host saturated.
* **W = 6 MiB is as right for small frames as for large,** because it bounds bytes: at c55 W = 2 MiB cut the jump from 224 to
  152 ms (measured) exactly as LIST-W-CAUSE says for 2 MB frames. One bound is specific to small frames. Each frame is a stream, so what is under way is
  also at most S frames, S the browser's stream credit. The stack Chromium builds on gives 100 by default, **sourced** (quiche `main`,
  fetched 2027-01-02, `quic_constants.h`): "inline constexpr size_t kDefaultMaxStreamsPerConnection = 100;". It refills only once fewer
  than half remain open to the peer (`quic_stream_id_manager.cc` `MaybeSendMaxStreamsFrame`): "if ((incoming_advertised_max_streams_ -
  incoming_stream_count_) > (incoming_initial_max_open_streams_ / divisor)) { // window too large, no advertisement return; }".
  Whether Chromium's WebTransport session uses that value is **not read**. If it does, streams bind before W wherever 100 F < min(C, W).
  For that F or below: 6.3 MB ÷ 100 = 63 KB where C reaches W, 29 KB at c55's C of 2.9 MB (derived). That wait is shorter, and the
  rate is capped at 100 F ÷ (m + a): 10 KB frames at 55 ms, 145 Mbit/s (derived). On file no cell reaches it: 50 KB × 100 = 5 MB is
  above every `bbr-bound` C measured but f140's, where the host saturated (c725 T under cubic read 8.1 MB).
* **The 64 KiB pieces are right below 64 KiB:** such a frame is one piece. quinn frees a piece only once all of it is acknowledged
  (LIST-UNDER-WAY-LIMIT §7, read), so the window's count runs ahead of the bytes by at most the frames being acknowledged, one or two.
  Above 64 KiB nothing changes from that page.
* **So the design needs nothing for small frames.** Its wait after a jump is the controller's window, and its every-frame time is
  the link's (§1). No setting here changes with the frame size within 50 KB to 2 MB. The two limits that would are both outside the server's
  rules: the loop's time per frame (**not measured**, a floor at R × t_f) and the browser's stream credit (**not read**, at 100 F).
  Neither binds on any claimed row.

**What would refute this** (for LIST-W-ARMS or any later run with SMALL): a list arm's SMALL jump more than 20 ms over (frames ahead) ×
F ÷ R on a link without drops at the jump, or a list arm whose every-frame time exceeds 600 F ÷ R by more than the opening's time.

## 4 · Actions

* **The r150 drops** (a waste the network and the reader pay, every arm): a controller's question, appended as BBR-OVER-A-SHORT-QUEUE
  and its review. Does quinn's BBR under `bbr-bound` (and with PR 1108's C = 2 R × m = 750 KB, still over r150's 621 KB, derived) keep
  a window over what a path with a queue shorter than its round trip holds, and what is the simplest fix, or why none.
* **Today's slow ask** (point 3): nothing to be done here. It is today's path, and lists only removes it (measured above). A later run of
  today that needs the cause logs each ask's read and write times.
* **Proposed line for `LIST-DESIGN/page.md` §8.2** (not edited there): "**Small frames** (LIST-SMALL-FRAMES, theory and the rows on file):
  the list's jump is what the controller keeps under way, and its every frame is the link's time. Today's four owed asks idle the link where a frame
  is under R × RTT ÷ 3, the list's gain there. L, W and the 64 KiB pieces are right from 50 KB up; below, the loop's time per frame
  (not measured) and the browser's stream credit (100 in quiche, Chromium's not read) may bind first."

Commands: `python3 -I rows.py A.jsonl B.jsonl > rows.txt`; `python3 fit.py A.jsonl B.jsonl > fit.txt`; in `claude/list-under-way-limit`
with `model.patch` applied, `node lab/want-message/model/small.mjs QUEUE=0|1 > small-q0|1.jsonl` and `node lab/want-message/model/scan.mjs > scan.txt` (both copied into the model's folder).

## For the owner, in plain words

A series of many small images is where the new design helped most. The earlier simulation seemed not to explain why, but it did. The
earlier pages compared only the first picture after a jump, never how long the whole series took. Today, after a jump, the viewer asks
for four images at a time and waits for them, so on a far server it loads a series of small images at half the connection's speed
(25 s against 12.5 s). The design asks once and the server keeps the connection full. What the simulation really missed was two things
about the test links: how much the network was holding at the jump, and that the slower test link's small buffer overflowed in every
visit, in every version. Both are the network's and the congestion control's, not the design's. The settings need no change for small
images. Two limits could matter below about 30 to 60 KB an image, the server's own time per image and how many streams the browser
allows at once, and neither is measured yet. The overflow is queued as its own question for the congestion control.
