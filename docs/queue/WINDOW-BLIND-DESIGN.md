state: done
started: 2026-12-03 14:16 UTC
heartbeat: 2026-12-03 14:23 UTC
by: 01BSzJmw
outputs: docs/queue/WINDOW-BLIND-DESIGN/design.md and derive.py (claude/work-ledger)
## Resume
Done. Nothing left: the design and its arithmetic are pushed; WINDOW-TWO-DESIGNS takes them. `docs/lines/client.md` was
**not** read or updated: it may hold the first design, which this row may not open; the comparing row owns that update.
## Result
* **Chosen: the whole path, once.** The link fetches the whole series in the reader's order (target, ahead to the end,
  then behind) and never rests while a frame is missing; every frame is kept coded on the device; only a small set is
  decoded (256 MiB): a few behind, sized by speed (two decode times at the reader's pace, plus one), the rest ahead.
  The picture follows the reader's target one slice at a time, never skipping; a jump shows only its target.
* **Two others written first** (design.md §3): just ahead of the reader (today's window with a speed; fewest bytes, but
  the link rests while the reader looks) and spread first (serves the far jump, which no source shows readers making).
* **Numbers, all derived** (derive.py; `dbts_b1` view 23.2 MB, 50 frames, the one phone's 22 frames/s): on the device
  after 9.3, 1.9 and 0.6 s at 20, 100 and 300 Mbit/s. First pass at 9.4 slices/s: no wait at 100 and 300; at 20, 4.0 s
  waited if begun at the open, none after 4 s of looking (today: about 1 s whenever begun, the reader's answer §3).
  Every later step, turn, pass and jump is decode only (0.14-0.27 s a far jump). `dbts_c1`: in after 2.5 s at 20.
* **The limit, said plainly**: begun at once on 20 Mbit/s, the pass ties today's; both sit at the link's bound. Only
  fewer bytes a frame, or fetching the next series while this one is read, removes that; neither is a window rule.
* **Needs**: client, one order for two, the kept part in the same run, the decoded set by speed, a target beside the
  frame shown. Server, for jumps only: writes held to the congestion window (the lab lever, made default), an ask that
  does not end the fill (`fill_resumes`, lab today), a fill that can run downward (new). No new message.
* **Refuted by**: readers who scroll within a second of the first picture; a far jump during the fetch beyond its
  tolerance with writes held; the phone's store slower than the link beside the decoders; a turn at 9.4 slices/s
  waiting over 100 ms with 4 frames behind; far jumps or early leaving shown to be common.
* **Not independent on one point**: the code read holds `?window=v0` (frames kept coded past memory), so the core idea
  was seen before it was chosen (design.md §9). The excluded pages and branch were not opened.
* Fixtures and limits: `dbts_b1` Q 8 G 8 and `dbts_c1`; one phone's decode; nominal link rates (no slow start, loss or
  queue); no clip's bytes and no laptop decode read. Nothing built, run or timed.

*For the owner:* a radiologist looks far longer than they scroll, and today the link rests once fifteen frames are
held. Here the link keeps bringing the whole series in reading order and the phone stores it compressed; only the
frames around the reader are decoded, more ahead than behind. On a fast link the series is on the phone in two seconds
and the network stops mattering. On a slow one it takes nine, and a reader who looked at the first image for four of
them never waits; one who scrolls at once sees the scroll slow to the link's pace, every slice shown. Going back, the
second pass and jumps cost only the phone's decoding.
