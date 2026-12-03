# The window, designed blind: the whole path on the device, a small part of it decoded

*Row WINDOW-BLIND-DESIGN, 2026-12-03. A design only: nothing built, run or timed. Written without reading the first
design (§9 says what was met by accident). Labels: **(M)** measured in this repository, **(S)** a published source,
**(D)** arithmetic on those ([`derive.py`](derive.py)), **(T)** theory, **(A)** assumed. Code read at
`claude/eval-release` `c5b811b9b`.*

## 1 · The design, on one screen

```text
frame        0 ............................ c ................................. n-1
on device    ████████████████████████████████████████████░░░░░░░░░░░░░░░░░░░░░░░   coded bytes, kept in the device's store
decoded                          ▒▒▒▒[c]▒▒▒▒▒▒▒▒▒▒                                  a few behind, the rest ahead (256 MiB)
on the wire                                              →→                         the path's next frames, nothing else
order                 3: behind ◄───  1: c  ───► 2: ahead, to the end
shown        the reader's path, one slice after another, each as soon as it is decoded; never a slice skipped
```

**One rule, for every series.** The link's job is to put the whole series on the device once, in the order the reader
will walk it. The decoders' job is to keep the frames around the reader ready. The two are separate: a frame can be on
the device without being decoded.

1. **One list.** Every frame not yet on the device, in this order: the frame the reader is going to; then the frames
   ahead of it in the reader's direction, to the end; then the frames behind, to the start. The list is made again at
   every step, turn or jump.
2. **The link never rests while the list has a frame.** It does not stop when memory is full, and it does not wait for
   the reader to move. The only bound is cost: no more is kept ahead of the reader than the link carries in 30 s.
3. **Every frame that arrives is kept as coded bytes on the device, and never asked again.** After that the network
   has no part in showing it.
4. **Decoded frames are a small moving set** (256 MiB). Reader still: half each side. Reader moving: behind, only the
   frames the reader would cross while the decoders turn around (two decode times at the reader's speed, plus one);
   everything else ahead. A frame that leaves the set loses its pixels, never its coded bytes.
5. **What is shown is the path.** A step, a drag or cine never skips: the picture follows the reader's target one
   slice at a time, as fast as slices are ready. A jump (slider tap, Home, End) shows only where it lands. The label
   always names the frame on screen; the slider shows how far the device holds the series.
6. **The reader outranks reading ahead.** A jump or a turn into frames not yet fetched goes to the front of the list.
   The exact frame, on the reader's press, pauses the list until it lands.

**What it needs.** Client: one order in place of two, the kept part fetched in the same run as the decoded part, the
decoded set shaped by speed, the picture following a target. Server, for jumps and turns only: write no more than the
congestion window ahead, keep a fill running when an ask arrives, and recite a fill downward. A first pass from the
open needs no server change: it is today's opening fill, left alone.

**What it gives** (D, `dbts_b1` view on the one phone measured, 0.464 MB a frame, 50 frames):

| link | the series is on the device after | first pass at a reader's 9.4 slices/s | every later step, turn, pass, jump |
| --- | --- | --- | --- |
| 20 Mbit/s | 9.3 s | arrives at 5.4 slices/s: 4.0 s waited if begun at the open, none after 4 s of looking | the phone's decode alone |
| 100 Mbit/s | 1.9 s | no wait | the phone's decode alone |
| 300 Mbit/s | 0.6 s | no wait | the phone's decode alone |

**What it does not give.** At 20 Mbit/s this view arrives slower than a reader reads. No order of asking changes that;
only fewer bytes a frame would (§6).

---

## 2 · The experience wanted, and what each part of it is bound by

Designed backwards from these. Sources as `WINDOW-V1-READER/answer.md` quotes them.

| the reader | wants | bound by |
| --- | --- | --- |
| opens a series | the first picture at once (`README.md` §Purpose) | round trips, one frame's bytes, one decode |
| reads through it at 9.4 slices/s, in bursts of ~8 slices at 25 with 0.4 s rests (S) | every slice, none skipped (S, IHE), no wait | the first time: the link, then the decode. Later: the decode |
| turns back, rocks, passes twice (S) | no wait, and nothing that depends on the network (Amendment 9) | the decode, if the bytes stayed on the device |
| plays cine at 9, 14 or 25 frames/s (S) | no stall | as the read-through |
| jumps far | the frame soon; a guard, not a goal (no source measures one) | what is in flight ahead of the ask, then one decode |
| presses for the exact frame | the original, checked (Purpose) | its bytes on the link, its decode |
| leaves early | few bytes wasted | how far ahead the link ran |

Two facts shape everything (D):

* **A reader spends most of the time on a volume not scrolling.** A pass of 50 slices at 9.4 slices/s is 5.3 s; a
  reader spends 24 to 44 s on a volume (S). The link can work through all of that time, or only through the scrolling.
* **The decoded frames are few, the coded ones are small.** `dbts_b1` decodes to ~17 MB a frame (M), so 256 MiB holds
  15 of its 50; coded, the whole view is 23.2 MB (M). Memory cannot hold the series; the device's store can.

## 3 · Three designs

They differ in **what the link does while the reader is still**.

**A · The whole path, once.** The link keeps fetching the series in path order until it is all on the device. Coded
frames are kept; a few are decoded. *For:* every second the reader looks is a second of fetching, so the first pass
waits only where the link is slower than reading from the very start; every later move is local. *Against:* a reader
who leaves early has made the link carry the series (23.2 MB for `dbts_b1`); and while the fetch runs, a far jump waits
behind what is in flight.

**B · Just ahead of the reader.** The link fetches only a short stretch ahead, sized from the reader's speed, and rests
when that stretch is held. It is today's window with a speed in it. *For:* the fewest wasted bytes; a jump finds the
link idle; no server change. *Against:* the rest is the cost. On a slow link the stretch is all the reader has when
the scroll starts, and a slow link is where it matters. It needs a guess of the reader's speed to size what it fetches;
A needs none for fetching.

**C · Spread first.** The link first fetches frames spread over the series (ends, middle, every k-th), then fills in
around the reader. *For:* a far jump lands on or near a held frame at once. *Against:* it serves the one move no
source shows readers making, and pays with the one they do make: the frames next to the reader arrive later. Slices
may not be skipped (S, IHE), so a spread frame cannot stand in for the path.

| | first pass after looking | first pass at once, slow link | turn, second pass | far jump while fetching | bytes if the reader leaves | server change |
| --- | --- | --- | --- | --- | --- | --- |
| A | **no wait** once the series is in | the link's bound | local | behind what is in flight | the series, within 30 s of link | for jumps only |
| B | waits: only the stretch is held | the link's bound | local | **soonest** | **fewest** | none |
| C | waits longer near the start | worse than the bound at the start | local | soonest to a neighbour | the series | none |

**Chosen: A.** The goal cells are read-throughs and passes (the reader's answer weighs them 3, 3, 2, 1, 1); the jump
and the bytes are guards. A is the only one of the three that reaches the link's bound whenever the reader starts, and
the only one where "later steps do not depend on the network" (Amendment 9) is true by construction. It takes from B
one idea, as rule 6 and the first server change: what is in flight is kept short, so that the jump guard holds.

## 4 · The rules, with their reasons

**Rule 1, the order.** Ahead first because a reader mostly goes on; behind next because a turn is the second most
common move (S: sawtooth, two passes). On a first pass from frame 0 nothing is behind, and what was passed is already
kept, so the list is one ascending run: the opening fill. After a jump into the middle, with no direction yet, the list
alternates ahead and behind until two steps agree (the code's own rule for a direction).

**Rule 2, the bound.** Thirty seconds is the reader's time on a volume (D, the reader's answer §5). At 20, 100 and
300 Mbit/s it is 75, 375 and 1 125 MB (D), so no DBT view here is cut by it, and a series of gigabytes is. It is a cap
on cost, not a speed: nothing in the design fixes how fast the reader may scroll (Amendment 9).

**Rule 3, kept on the device.** The cache of coded frames exists and never evicts (built, PR 458; `ARCHITECTURE.md`). Where the device
refuses the store and the cache is memory (256 MiB), the list stops when that is full, and the design falls back to
B with that much reach. **No rule rests on the series fitting in memory**: the decoded set is sized by the budget, the
kept set by the store.

**Rule 4, what is decoded.** A turn must show the frame behind at once. After a turn the decoders need up to two
decode times to turn around (one frame in work, then the new one; `perDecoder` is 2), and the reader crosses
2 · d · v slices meanwhile. On the phone, `dbts_b1` (d = 135 ms a frame a decoder, M, three decoders, one phone):

| reader's speed | decoded behind | decoded ahead (of 15) |
| --- | --- | --- |
| still | 7 | 7 |
| 6 slices/s | 3 | 11 |
| 9.4 slices/s | 4 | 10 |
| 25 slices/s | 7 | 7 |

All (D). The frames ahead cover the bursts: three decoders give 22 frames/s (M), a burst of 8 slices at 25 takes 8
from the frames ahead, and the 0.4 s rest gives back 9. So Amendment 9's question, decoded frames behind by speed, is
answered yes, and the number is small.

**Rule 5, what is shown.** The reader's input sets a **target**; the picture walks to it through every slice. Where
the frames are decoded, that is instant. Where they are kept, it runs at the decode's rate. Where they are still on
the link, it runs at the link's rate: on `dbts_b1` at 20 Mbit/s, 5.4 slices/s, which is the slowest pace a reading
study measured (S, scroll wheel 5.4). The reader sees a slower scroll, not a frozen one. Cine is the same rule with a
clock for a hand: the clock waits for the frame, so cine slows and never skips. Reversing the input moves the target
back at once; the picture never runs on to an old target.

**Rule 6, the reader first.** The list is the client's; the server serves it in order (the standing ADR). What makes a
change of order take effect quickly is how little is already written ahead: see §7.

**Groups.** With frames in groups, the unit of rules 1 and 4 is the group. On a series whose decoded set holds fewer
than three groups, a turn at a group's edge waits for the whole group behind: 8 × 135 ms = 1.08 s on `dbts_b1` at
G = 8, and a backward pass runs at 7.4 slices/s at most (D). So this design agrees with Amendment 9's provisional
choice, every frame alone, for large frames.

## 5 · What the reader sees, moment by moment

| moment | on screen |
| --- | --- |
| the open | the first frame as soon as it decodes; the slider's kept mark starts to grow |
| looking, not moving | the frame; the kept mark grows to the end; nothing else changes |
| scrolling inside the decoded set | each slice at once |
| scrolling past it, frames kept | each slice at the decode's rate; the picture trails the hand and catches up |
| scrolling past the kept mark | each slice as it arrives; the label says it is loading and names the frame shown |
| a turn | the frames behind at once (rule 4), then at the decode's rate |
| a jump | the old frame, labelled as itself, until the target is painted |
| the exact press | as today: *fetching lossless…*, then the checked frame |
| never | a skipped slice in a scroll or cine; a blank; a frame under another frame's label |

## 6 · What it does at 20, 100 and 300 Mbit/s

All (D) from: `dbts_b1` view, 23.2 MB over 50 frames (M); `dbts_c1` view, 0.090 MB a frame, 69 frames (M); the exact
frame, 2.148 MB (M); the phone's 22 frames/s on `dbts_b1` (M, one phone, three decoders); a link at its nominal rate
from the first byte. Round trips, slow start and loss are left out and named where they matter. `dbts_c1`'s decode on
the phone is not measured.

| experience | 20 Mbit/s | 100 Mbit/s | 300 Mbit/s |
| --- | --- | --- | --- |
| frames arrive, `dbts_b1` | 5.4 /s | 26.9 /s | 80.8 /s |
| the series is on the device | 9.3 s | 1.9 s | 0.6 s |
| first pass at 6 slices/s, begun at the open | 0.9 s waited | 0 | 0 |
| at 9.4 | 4.0 s | 0 | 0 |
| drilling (8 at 25, rest 0.4 s) | 4.7 s | 0 | 0 |
| at 25 | 7.3 s | 0: the decode's 22 /s is covered by the frames ahead | 0, the same |
| the same passes after the reader looked for t seconds | each wait less t; none after 0.9, 4.0, 4.7, 7.3 s | 0 | 0 |
| turn, second pass, rock | decode only | decode only | decode only |
| cine 25 from the device | 22 frames/s shown, every frame (the phone's decode) | the same | the same |
| far jump once the series is in | one read (0.53 ms, M) and one or two decodes: 0.14–0.27 s | the same | the same |
| far jump while fetching, today's server | up to 2.5 s behind 6 MiB in flight | 0.5 s | 0.17 s |
| far jump while fetching, writes held to the window (T) | one loaded round trip + one frame's 0.19 s | one loaded round trip + 0.04 s | one loaded round trip + 0.01 s |
| exact frame, list paused | 0.86 s on the wire, + round trips and its decode | 0.17 s + | 0.06 s + |
| bytes if the reader leaves at 30 s | 23.2 MB | 23.2 MB | 23.2 MB |
| `dbts_c1`: on the device after | 2.5 s (27.8 frames/s) | 0.5 s | 0.2 s |

**Against today** (the reader's answer §3, D there): on a pass begun the moment today's window is full, the two tie at
20 Mbit/s, both at the link's bound (about 1 s waited at 9.4 slices/s). The gain is the time the reader is still:
today the link stops when 15 frames are held; here it goes on at 5.4 frames a second. After 4 s of looking, today
still waits about 1 s on the pass and this design waits none. At 100 and 300 Mbit/s today's window already keeps up
with the first pass; here the series is in after 2 s and the link is free.

**The honest limit.** A reader who scrolls `dbts_b1` from the first second on 20 Mbit/s waits about 4 s in total, in
any design that sends this view along the path. Two things remove it, neither a rule of the window: fewer bytes a
frame (`dbts_b1` at Q 24 G 8 is 1.6 MB whole against 22.7 MB, M, one run; Amendment 10 has that shown beside), and
**starting earlier**: once this series is in, the link is free, and in the 24 to 44 s a reader spends on a volume a
20 Mbit/s link carries 60 to 110 MB (D), which is the next two to four views of the study. Fetching the next series,
kept and not decoded, is rule 2 carried past the series' end. It needs a second session and is outside this row; it is
named because it is the only way found to make the first pass of a slow link wait nothing.

## 7 · What must change

**The wire must be able to do four things; it does the first today.**

1. Carry the path in order without a message a frame: `stream_frames`, today.
2. **Keep little in flight**, so a new order acts within about a round trip. Today a fill writes ahead as far as the
   browser's 6 MiB of credit, 2.5 s of a 20 Mbit/s link (D). The server has the lever, lab only:
   `--send-window-follows-cwnd` (M: the ask at ×0.32–0.90 in 25 of 28 cells, the fill + 14 to + 45 ms in two;
   `WIRE.md`). It becomes the default, and is allowed under `--root`.
3. **An ask does not end the fill.** The planner has this, lab only (`fill_resumes`): the asked frame goes first, the
   fill goes on and skips it. Then a jump costs no second ask and no frame crosses twice.
4. **A fill can run downward** (`stream_frames` with `from` above `to`), for the frames behind after a jump. New, and
   small: the planner's fill counts down.

No new message, envelope or stream. One session a series, as today; the exact series keeps its own.

**Client.**

| where | change |
| --- | --- |
| `controller.js` | one order function for `wantFrom` and `windowOrder`; the decoded count split by speed (rule 4), from the step times and the decode times it already has; a target beside the frame shown (rule 5); cine's clock waits for the frame |
| `store.js` | nothing: it already lets go what the want ranks last |
| `downloader.js` | the kept part rides the same run as the decoded part, not a run of its own after it; a frame not for decoding is written to the cache on arrival; the 10 s becomes 30 s; the list pauses while an exact ask is owed; with 3 above, the re-ask after an ask and its bookkeeping go |
| `viewer.js` | the kept mark on the slider; the label names the frame shown |

**Order of work.** The client's part alone gives the first pass, the turns and the second pass. The server's three
changes are for the jump guard and can follow, each timed interleaved against its parent.

## 8 · What would prove it wrong

* **The looking time is not there.** If readers start scrolling within a second of the first picture, A ties today on
  the first pass and only costs bytes. Test: the reader's cells R1 and R3 begun at the first picture and begun 5 s
  after it, on 20 Mbit/s; the design claims a gain only in the second.
* **The jump guard fails.** A far jump during the fetch, with writes held to the window, still waits beyond its
  tolerance at 20 Mbit/s (a deep queue on the link holds the bytes instead of the server). Then the fetch must leave
  room on the link, and B's rest comes back in part.
* **The device cannot keep up with the link.** Writing coded frames to the store at 37.5 MB/s (300 Mbit/s), beside
  three decoders, is not measured on the phone in what was read. If writes slow the decode, the fetch is paced to the
  store.
* **The turn waits.** A turn at 9.4 slices/s with 4 frames behind waits over 100 ms: then the two-decode-times model
  of rule 4 is wrong and more must stay behind.
* **Memory.** 256 MiB decoded, plus a memory cache where the store is refused, ends the tab on a phone.
* **Readers jump.** A study showing far jumps as a common move (for instance from a synthetic 2D view to its slice)
  makes C's order, or the in-flight rule, matter more than the path.
* **Readers leave.** If most opened series are left before one pass, the 23.2 MB is mostly waste and 30 s is too long.
* **The slowed scroll is worse than a skip** in a reader's judgement. The rule follows IHE; it is still a judgement.

## 9 · What was read, and what was met of the first design

Read: `README.md` §Purpose; `docs/ARCHITECTURE.md` §The system; `docs/WIRE.md`; `docs/transport/link-profiles.md`;
`docs/phone-rows/README.md`; the two evidence pages named in the brief; `WINDOW-V1-READER/answer.md`; Amendments 9 and
10; `client/view/controller.js`, `store.js`, parts of `client/transport/downloader.js`, `server/src/transport/planner.rs`.
`docs/CLIENTS.md` was read by its headings only.

**Met by accident, inside the allowed inputs.** The code holds `?window=v0` (`windowOrder`, the downloader's keep
part, `KEEP_MS`): frames past the memory window fetched and kept coded, a group a run, 10 s of link. Its comments
point at the excluded pages; those were not opened. So design A's core (keep coded past memory) was seen in the code
before it was chosen here, and its agreement with the first design on that point is not independent. The reader's
answer also quotes three results of the excluded sections (a scroll cell at 3.3 slices/s, T = 10 s, the dry points).
Amendment 9 names options O1 to O4 and "the ladder" without their text; they were not looked up.

## 10 · Fixtures and limits

One series decides most numbers: `dbts_b1` Q 8 G 8, 50 frames, the largest of three DBT volumes; `dbts_c1` beside it.
One phone's decode, one evening, three decoders at once. The links are nominal rates: no slow start, no loss, no
queue; the cells at 20, 100 and 300 Mbit/s are arithmetic, not runs. No ultrasound clip's bytes were read, so clips
are covered by the rule and by no number. No laptop decode time was found in what was read. The reader's paces come
from one DBT eye-tracking study and CT and MR studies. Nothing here was run.

## 11 · In plain words

A radiologist looks far longer than they scroll. Today the viewer fetches about fifteen frames around the reader and
then lets the link rest, because fifteen decoded frames fill the memory it allows itself. This design separates the
two: the link keeps bringing the whole series, in the order the reader will walk it, and stores it compressed on the
device, where it is small; only the few frames around the reader are decoded, more of them ahead than behind. On a
fast link the series is on the phone within two seconds and the network no longer matters. On a slow mobile link it
takes about nine seconds, and a reader who has looked at the first image for four of them never waits; one who scrolls
at once sees the scroll slow to the link's pace, every slice shown, none skipped. Going back, the second pass and
jumps then cost only the phone's own decoding. The server needs three small changes, all so that a jump made while
the fetch is running is not stuck behind it.
