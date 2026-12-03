# The window: its rules

The window is a few rules the viewer always keeps; every case follows from them. Rewritten 2026-12-03 by row WINDOW-RULES
(Amendment 12: "a few ordered rules the system always keeps, from which each case follows"), from this page as corrected
(`claude/window-v1` `251517885`), [`ask-model.md` §13](../client/evidence/ask-model.md#13--window-v1-a-proposal-for-the-owners-discussion-window-v1-design-2026-12-03),
WINDOW-BLIND-DESIGN, WINDOW-TWO-DESIGNS and SCROLL-UX (`claude/work-ledger` `159952948`), and the release's code at
`claude/eval-release` `c5b811b9b`. **Nothing was built, run or timed for it.** Labels: **measured** (a row timed it), **derived**
(arithmetic on measured inputs), **theory**, **assumed**. The numbers of the page as it stood are kept below the rules.

## The rules

```
 rank 0  the exact frame the reader pressed for        ┐
 rank 1  the frame under the reader                    │  one order, kept in every queue:
 rank 2  the frames around the reader, ahead first     │  the wire, the decoders, the store, the paint
 rank 3  the rest of the series, kept coded for later  ┘
 frame:  0 ........ [tail][c][==== ahead ====][- - - - - kept, coded, not decoded - - - - -] ........ n-1
                     └──── rank 2: decoded ───┘└───────────── rank 3: up to the cost cap ─────────────┘
```

**Who goes first.** The project's earliest order, unchanged:

0. The exact frame the reader asked for, while the reader stays on it.
1. The frame under the reader.
2. The frames around the reader: the way the reader is going first, a short tail behind; at rest, nearest first on both sides.
3. The rest of the series, in the reader's path, kept on the device as coded bytes and not decoded.

A lower rank never starts while a higher one is owed, with one reach for R0: the exact frame holds R3 (the background
download, Amendment 12) and not R1 or R2, which are what the reader sees while it comes. A frame that cannot come is owed no
more (the last *never*). Work already handed over is not called back, and every queue keeps that work small (N-bound).

**What never happens.**

* **Frame bytes past the memory limit** (256 MiB, the owner's line, Amendment 2): decoded frames, coded frames waiting for their
  write to the store, and coded frames kept in memory where the store refused, counted together, at any moment, in memory the
  code owns. The order shares it: R1 and R2's decoded frames first; then the writes waiting, at most one decoded frame's bytes
  (17.0 MB on `dbts_b1`), past which the oldest write goes without waiting for a quiet moment; R3 in memory only in what is left.
* **A frame downloaded twice.** A frame on the device is read from the device. Two exceptions: a kept copy that fails its check,
  asked again once, and a frame the device's store refused to keep. An exact frame that fails its check over the wire is a
  refusal: never asked again.
* **A picture under another slice's number.** Every label names the frame painted, or says the slice is missing.
* **_Lossless_ unchecked.** The mark shows only after the exact frame's digest matched. A kept frame is checked when it is
  read and when it is first decoded (O5, Amendment 12).
* **A slice passed unseen at a reader's pace**: up to 9.4 slices a second, the DBT mean (derived from published sources,
  WINDOW-V1-READER §2; CT and MR readers 5.4 to 9.4). Faster is the fast scroll's case, left to choose.
* **A reader held by a slice that cannot come.** A frame refused, or lost twice (`store.js` `withheld`), is shown missing under
  its own number and the reader passes it.
* **A lower rank holding a higher one longer than the work already handed over.** Each queue takes at most: the wire, what the
  client has handed the transport (a send cap's bytes; the browser shows no congestion window, and the link's own queue is
  beyond any code); the decoders, two frames each; the store, one write. The CPU under them keeps no order: the decoders' count
  is its bound (theory, not measured on a phone).

**What is left to choose.** None of these changes the order:

* **How far rank 3 runs.** Off today; 30 s of the link is proposed (decision 2 below).
* **How the wire keeps its bound.** Either the send cap (a lab flag, measured) or ranked streams (O4, held).
* **How rank 2 splits around a moving reader.** A tail of 6 on `dbts_b1` is recommended (WINDOW-V1-TAIL).
* **What a scroll faster than 9.4 slices a second feels like.** Provisional until it is tried by hand (Amendment 12). SCROLL-UX
  recommends every slice, the hand held to the paint.
* **Whether a thumb drag on the slider is a scroll or a jump** (decision 4).
* **Groups and quantizer by modality** (from 2026-12-05).

## Every case, from the rules

The cases of the three texts (`ask-model.md` §13.2, WINDOW-BLIND-DESIGN §5, WINDOW-TWO-DESIGNS). A far jump is not a case
(Amendments 11 and 12). Rules are cited by rank (R0 to R3) or by their *never* (N-memory, N-twice, N-label, N-lossless,
N-pace, N-missing, N-bound).

| case | what the rules give | rules |
| --- | --- | --- |
| **open** | frame 0 first (R1). Then the decoded window ahead of it (R2). Then the rest, kept (R3). Nothing is shown before the first frame | R1–R3 |
| **read through at a reader's pace** | each slice joins R2 as the reader nears it and is shown in turn. A slice not here yet is waited for, never skipped. Over a slow link the wait is the link's (5.4 slices/s at 20 Mbit/s against a reading pace of 9.4, derived): no order changes it | R1, R2, N-pace |
| **turn** | the tail is already decoded, so the first steps back cost nothing. Each step after the tail is one decode from the device (R3 kept it), never the network | R2, R3 |
| **burst** (8 slices at 25/s, then a 0.4 s rest) | drawn from the decoded frames ahead; the rest refills R2 from the device | R2, R3 |
| **rest** | R1 and R2 are held, so R3 runs. The exact frame comes only on a press | R3, R0 |
| **the exact press during a download** | R0 goes first. Nothing new of R3 is asked until it lands (the pause); R1 and R2 go on, so a press before the slice's view arrives does not delay its first picture. What the wire already holds goes first, within N-bound | R0, N-bound |
| **leaving an exact frame in flight** | it stops being R0. Its bytes on the wire are not called back (one checked codestream; part of one is worth nothing, `ask-model.md` §13.6 idea 9) | R0, N-bound |
| **cine** | a scroll on a clock: R1 is the frame due, R2 the frames ahead in the clock's direction. At the file's rate, within what the device paints, every frame is shown. Faster than the device paints is the fast scroll's case (left to choose) | R1, R2, N-pace |
| **a scroll faster than the device paints** | N-label and N-pace bound it. What is shown in between is provisional (SCROLL-UX's promises: the number is the picture; at a reading pace every slice; when the hand stops, the reader is there; the picture moves with the hand) | N-label, N-pace; left to choose |
| **a kept frame fails its check** | dropped and asked once more, at its rank | N-lossless, N-twice |
| **a slice that cannot come** (refused, or lost twice) | owed no more; shown missing under its number; the reader, held to what is painted, passes it (`controller.js` already paints a withheld frame as nothing) | N-missing, N-label, N-pace |
| **a series larger than memory** (`dbts_b1`, `dbts_c1`) | R2 is bounded by N-memory, less the writes waiting (at most one decoded frame); R3 by the store and the cap, never by memory (Amendment 9) | N-memory, R3 |
| **a series that fits** (`dbts_a1`, the clips) | R2 is the whole series; R3 is empty | R2 |
| **a reader who leaves early** | R3 has cost what it sent, up to the cap | R3; the cap is left to choose |
| **a lost session** | **not answered by the order alone.** Smallest rule to add: *a lost session is reopened and the order served again from what the device holds* (today's reopen, `downloader.js`: "a reopen's opening run asks nothing kept"). A frame cut off mid-way crosses again: a frame downloaded twice in the bytes, not in what is kept | added rule |
| **a full store, or the browser's quota refused** | **not answered by the order alone.** Smallest rule to add: *R3 runs only into room the store grants* (today `cache.room()` in `serveKeep`). Past that, R3 stays in memory only in what N-memory's one limit leaves after R1, R2 and the writes, and a frame that left memory is asked again (N-twice's second exception) | added rule |
| **several series** | **not answered by the order alone.** Smallest rule to add: *the series on screen owns the order; a series left is dropped from it.* Today one series is open at a time (`/?series=`). Fetching the next series in spare link time (WINDOW-BLIND-DESIGN §6) is R3 carried past the series' end: not designed | added rule |
| **the WebSocket client** (`?client=ws`, off) | one ordered byte stream: what is written cannot be overtaken, so N-bound needs the send cap there | N-bound |

## One order, in each queue

Every resource has its own queue. The order holds in each when the next item taken is the highest owed. The bound is
what that queue has already accepted.

| queue | how the order holds | what cannot be called back (the bound) | today |
| --- | --- | --- | --- |
| **the wire** (client asks → server planner → transport → the link's own queue) | the client asks in rank order; the server serves a run in its order; the exact frame has its own connection, so R0 over R1–R3 holds by the client asking nothing lower while it is owed | bytes already written to the transport, plus the link's own queue | up to 6 MiB written ahead on the shared stream, 2.5 s of a 20 Mbit/s link (derived). With the send cap: ~0.94 MB, 0.15 s on LTE and 1.25 s on the lossy link (derived, WINDOW-V1-COMMIT §5). Ranked streams would leave only the link's own queue (theory) |
| **the decoders** | frames are handed over in the want's order; the reader's frame first (§13.4 step 4) | the frame each decoder holds and the one queued behind it: two decode times, ~0.27 s on the phone (derived, 134 ms a frame) | 3 decoders × 2 outstanding (`perDecoder`). The reader's frame first is not built. `?window=v0` handed the whole window at once on a read-back (measured, KEPT-READ) |
| **the store** (the device's file store) | reads are made in the want's order; writes go first-come, each after a quiet moment, or at once past N-memory's bound on the writes waiting | one write in progress | each write waits for `quiet()` (`downloader.js` `isQuiet`: nothing of the decode part owed, no ask queued, every decoder idle), one at a time; nothing bounds the wait (`waitingPeak` reported, not bounded); each read is checked by its XXH3. On the round's phone, coded writes kept up during a fill, 9.9 MB/s (measured, cell S) |
| **memory** (every frame byte, N-memory) | outside the want first, then the farthest; at equal distance it should be the one behind the reader's way | nothing: a frame let go loses its pixels, never its coded bytes | decoded: holds in count, broken in bytes; at equal distance `store.js` `#farthest` lets go the earlier (below); coded: counted apart (below) |
| **the paint** | only the frame under the reader is painted; requests are coalesced | one paint in flight | one in flight, one waiting (`controller.js` `repaint`) |

## Where today's code breaks a rule

| rule | where | the break | its fix |
| --- | --- | --- | --- |
| N-memory | the view's decoded frames, shared buffers | a cine on `dbts_b1-q8-g1` piles uncollected frames: 2.1–2.3 GB of renderer memory after 10 s, 5.0–9.1 GB after 90 s (measured, MEMORY-CHURN-CLOUD, one cloud host) | the ring of slots (FRAME-RING, running). Transferred buffers only if the ring is not reviewed in time (Amendment 12) |
| N-memory, coded bytes | `cache.js`: `pending` waits for `quiet()`, which a read on a link or phone slower than the reader never reaches; `MEMORY_BYTES` keeps coded frames where the store refused | the writes waiting can grow to the series' coded size (23.2 MB view, 107 MB exact on `dbts_b1`, derived; read in code); a full store adds 256 MiB coded **beside** the decoded 256 MiB | one limit for both; past one decoded frame's bytes waiting, the oldest write goes without waiting for quiet |
| N-label | `viewer.js` `status()`: `frame ${view.current + 1}`; `controller.js` sets `current` to the step asked | while the asked frame is not here, the canvas keeps the last frame painted under the asked frame's number (read in code, not seen in a browser) | `ask-model.md` §13.4 step 1 |
| N-pace | `controller.js`: a step sets `current` to the hand's target at once | at a reader's pace on a first pass over a slow link, slices the link has not brought are passed unpainted (derived: 5.4 arrive a second at 20 Mbit/s against 9.4 asked). From the cache the phone keeps up (derived, SCROLL-UX) | the reader held to what is painted (§13.4 step 3b) |
| N-twice | the wire: an ask ends the run, and the client re-asks the rest (`refill: "head"`) | frames already in flight cross again: ~1.5 frames, +0.4 s of fill at DEEP18 (fitted, WINDOW-V1-COMMIT §4); `downloader.js` names "a head that crossed on the run and on its ask" | a run an ask does not end (§13.4 step 7; `--fill-resumes-after-asks`, lab) |
| N-bound, the wire | the shared stream, the browser's credit | up to 6 MiB in front of an ask. Under `?window=v0`, a far jump waited ×3.51 on LTE and ×4.59 on the lossy link (measured, WINDOW-V0-TIMED) | the send cap, or ranked streams (left to choose) |
| R0 over R3 | `serveKeep` checks no exact ask | under `?window=v0` the exact frame shares the link with the kept part, up to about twice as slow (theory). The release's default is untouched: R3 is off | the pause (Amendment 12): `serveKeep` waits while an exact ask is owed |
| R2, ahead first | `wantFrom` at groups of one: `c + d` before `c − d` for every direction | moving backwards, the frame behind the reader's direction is asked and decoded before the one it is going to, at each distance (read in code) | the order takes the direction (§13.4 step 5) |
| R2, ahead first, in memory | `store.js` `#farthest`: at equal distance from the reader, the earlier frame goes first | moving backwards, the frame ahead is let go and the one behind kept (read in code) | at equal distance, let go the one behind the reader's way (`toward`) |
| R2's decoders, reader first | `pump` hands frames in the want's order, the reader's not first | on a read-back the reader's frame waits behind the window (measured, KEPT-READ: 376 against 170 ms with the lab's lever H, `dbts_c1`, one host) | §13.4 step 4 |

The rules hold today for *Lossless* (`controller.js`: the mark only when the exact frame's `exact === true`), for a kept frame
read back (`cache.js` drops a frame whose stored XXH3 does not match) and for the paint.

---

## The numbers, as corrected

The page as WINDOW-ONE-PAGE wrote it and WINDOW-ONE-PAGE-FIX corrected it, from here down. Decisions 3 (O5) and the exact
frame's pause are settled by Amendment 12. Decision 5's tail is the rules' rank-2 split.

Today the release holds the decoded frames around the reader: at today's groups of 8, W 16, two whole groups nearest
first (§13.3); at groups of one, 15, 7 behind and 7 ahead (§13.4 step 5) (N2, WINDOW-ONE-PAGE-FIX). It asks each new frame as the reader
reaches the window's edge, and keeps every coded frame that arrived in the cache. When the window is full the network
sits idle. The proposal adds what sits to the right of the window: the rest of the series, downloaded and kept coded
on the device, never decoded until the reader comes near it.

## The experiences, today and proposed

`dbts_b1`, its AV1 view (50 slices, 0.464 MB a slice coded, 23.2 MB in all; 107 MB exact), a phone that decodes ~22
view slices a second over three decoders and 134 ms for one (measured, one phone). The link's goodput is taken as its
rate (assumed). Today's view is coded in groups of 8; the proposal's in groups of one (Amendment 9, provisional).

| the reader wants | today in the release | the proposal | what delivers it | 20 Mbit/s | 100 Mbit/s | 300 Mbit/s |
| --- | --- | --- | --- | --- | --- | --- |
| **a fast first picture** | one frame asked first | the same | priority on the wire (rank 1) | 0.36 s both (derived) | 0.21 s both | 0.19 s both |
| **a read-through at a reader's pace** (9.4 slices a second, the DBT mean, derived from sources) | the window asks each slice as the reader nears it | the same on a first pass; the kept part runs ahead of the reader at the link's rate | decoded ahead; kept on the device | **~3.9 s of waits** on a first pass from the first picture, both; 1.2 s if the opening window is held first (2.8 s), both; the proposal waits 0 from a start ~4.2 s after the open, today does not (derived; B1, WINDOW-ONE-PAGE-FIX) | 0 both: the phone's decoders, not the link, set the pace | 0 both |
| **turning back** over slices just seen | about half the window decoded behind (7 of 15 at groups of one); in groups of 8 a turn past them waits a group's chain, ~1.1 s (derived) | 6 decoded behind (WINDOW-V1-TAIL), each further one decodes alone, 0.13 s | decoded behind | 0 for the first 6 steps, then the decode rate, every link (theory); not the network: the cache holds what was passed | same | same |
| **a quick burst** (8 slices at 25 a second, a 405 ms pause) | the window's 7 ahead, then each slice from the link | the 8 decoded ahead, refilled from the device during the pause | decoded ahead; kept on the device | today ~0.6–0.8 s a burst (derived); proposal ~0 once the view is held (theory) | ~0 both (decode-bound) | ~0 both |
| **a jump** to a far slice | asked of the wire (a group of 8); the network was idle, so nothing stands in front | read from the device and decoded alone, if kept; else asked at rank 1 | kept on the device; priority on the wire | today, a group of 8 up to the frame: 0.36–1.66 s, 1.01 s on average (derived); proposal 0.36 s from the wire, ~0.14 s from the device once §13.4 step 4 is built (derived; measured below) | today 0.21–1.15 s, 0.68 s; proposal 0.21 s / ~0.14 s | today 0.19–1.12 s, 0.66 s; proposal 0.19 s / ~0.14 s |
| **a second pass without the network** | yes for every slice already passed (the cache, no eviction) | yes for every slice, passed or not, once the kept part has arrived | kept on the device | the whole view held ~9.3 s after the open (derived) | ~2.0 s | ~1.2 s |
| **the exact frame on request** | its own connection, 2.15 MB and one HTJ2K decode | the same (Amendment 9: stays on request) | its own connection (rank 0) | 0.90 s on the wire (derived); up to about twice beside a sending kept part (theory) | 0.21 s | 0.10 s |

The jump row's numbers are the phone's decode on an assumed link; the measured ones are another machine (B2,
WINDOW-ONE-PAGE-FIX). WINDOW-V0-TIMED (measured, `dbts_b1-q8-g8`, a jump to frame 49, one 4-vCPU cloud host with software
decode, a userspace relay): today 0.58 s on emulated LTE (50 Mbit/s, RTT 38 ms) and 1.52 s on the lossy link (20 Mbit/s,
RTT 40 ms) (J1); after the series is held, a frame read back from the cache "was no faster than one asked of the link"
(J2: ×1.06 LTE, ×1.41 LOSS). KEPT-READ (measured, the same host) found why: on `dbts_b1` the frame was never in the cache
(the kept part stopped ~30 frames short) and LOSS's ×1.41 was the kept part still sending; on `dbts_c1`, read back, 376 ms
against 254 ms from the wire, the cost the whole window handed to the decoders at once; with the jumped frame decoded alone first (lab lever H,
§13.4 step 4, not built) 170 ms. So the proposal's ~0.14 s from the device holds only once step 4 is built.

What no window changes: a first pass at a reader's pace over a slow link waits for bytes that are not there yet: at 20
Mbit/s ~3.9 s from the first picture, 1.2 s with the opening window held (derived); §13.4 puts the bar at ~35 Mbit/s
from an empty start (B1, WINDOW-ONE-PAGE-FIX). Only bytes fetched before the reader starts, or fewer bytes, shorten it
(§13.4, *What no window can do*). So the proposal's
gains are on turns, bursts, jumps, a second pass and slow decoders, not on a first pass over 20 Mbit/s.

## How much is sent beyond what memory holds

Memory holds the 15 decoded slices, 7.0 MB of the view's coded bytes (derived). Beyond them:

| | 20 Mbit/s | 100 Mbit/s | 300 Mbit/s |
| --- | --- | --- | --- |
| **today** | nothing at the open; afterwards only the slices the reader passes. A read-through has fetched the whole 23.2 MB by its end; a reader who leaves after 30 s has fetched what they passed | the same | the same |
| **the proposal, the view** | the remaining 16.2 MB (35 slices), right after the opening window, all held ~9.3 s after the open | the same 16.2 MB, held ~2.0 s after the open | the same, ~1.2 s |
| **the proposal, the exact series** (if chosen from the URL) | 75 MB, ~30 s after its opening window | 75 MB, ~6 s | 75 MB, ~2 s |
| **the cap** (30 s of the link, G·T) | 75 MB | 375 MB | 1.1 GB |

All derived. For a DBT volume read through, the bytes are the same as today: only *when* they cross changes, and a
reader passes every slice at least once (two passes on average, sources in READER §2). The cost is the reader who
leaves early: up to the whole view, 16 MB more than today, on every link here. The cap only binds a series larger
than 30 s of the link; it is a cap on what the device's store takes, not on memory, so no rule rests on a series
fitting in memory (Amendment 9). On a 300 Mbit/s link a large series could put 1.1 GB on the device in 30 s; whether
the browser grants that is CACHE-INV-QUOTA's question, unanswered on a phone.

## Why it is built and off today

The kept part is built behind `?window=v0` (PR 468, merged 12-02, off). It was timed against the release before it
was allowed to become the default, and failed by the rule written before the run (WINDOW-V0-TIMED, measured, one cloud
host, emulated links): **a far jump while the kept part downloads waited 0.58 → 2.05 s on emulated LTE (×3.51) and
1.52 → 6.98 s on the lossy link (×4.59).** A near jump got faster (×0.73 and ×0.57), but a regression anywhere fails.

The cause (WINDOW-V1-COMMIT, derived from the rows): the server writes the kept part to the stream before the jump's
ask arrives, and bytes already written go first, up to one group (3.7 MB) in v0 and up to 6 MiB on today's stream.
Two more faults showed in the run: v0 measured the link's speed on arrivals that the decoders paced, so it stopped
about 30 frames short (11 Mbit/s read on a 50 Mbit/s link, derived), and it handed the whole window to the decoders
at once, so a jump decoded at half speed (KEPT-READ, measured). Those two are client fixes (§13.4 steps 4 and 6).

**The wire change that removes the jump's cost**: a stream a frame, ranked as the ladder above, so nothing of the
kept part stands in front of an ask (§13.4 step 8), with a run that an ask does not end, so nothing is sent twice
(step 7). Predicted to bring the jump back within tolerance on LTE and the lossy link (theory, a fit to the rows, not a
run). It is a change to the wire and to the server, so it is yours to approve (O4 below).

## The requests over time

```
 time ──►    open                    reading forward                   a jump to k                 a rest
 rank 1   ▌frame c                   ▌(each slice not yet held)        ▌frame k  (today: ends the run,
 rank 2    ▌▌▌▌▌▌ opening window      ▌ ▌ ▌ one a step, ahead first     ▌▌▌ window rebuilt   the client re-asks;
 rank 3            ▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌ the kept part, to its end or the cap ......  proposal: resumes)
 rank 0                                                                                          ▌exact frame, on request
 today:   ▌frame c ▌▌▌▌▌ window ... idle ... ▌ one slice a step ...  ▌ group of k ...              ▌exact frame, on request
```

At the open the reader's frame goes first, then the decoded window ahead of it, then the kept part in the background.
While reading, each slice entering the window is read from the device if kept, else asked. At a jump the jumped frame
is asked above everything else, and the window is rebuilt around it; the slices skipped over are not fetched for the
jump. At rest nothing new is asked unless the kept part is still arriving; the exact frame comes when the button asks.

## The decisions left, most consequential first

Decided and used here (Amendment 9): one scroll rule for every series, every slice shown (O1 (d)), provisional: "simple,
and good enough for most uses until something shows a kind of series that needs its own" (Amendment 10); no fixed cap on
the scroll's speed; the exact frame on request (O3); DBT views in groups of one, provisional (O2) (N1, WINDOW-ONE-PAGE-FIX).
Since this page was read (Amendment 11, 15:00): every slice is shown "at the paces readers read at", and O1 is open again
for a very fast scroll alone; jumps are out of the window's scope for now, so the jump row and decision 4 inform, they do
not shape the design.

1. **O4, the wire change** (ranked streams, and an ask that does not end the run). Changes: the jump's cost goes, so
   the kept part can become the default; the client's re-ask path goes. Costs: a server planner that resumes a run
   behind an ask and tells a kept run from a decoded one; the one measured try of a stream a frame (PR 473) failed its
   rule, and the account of why is a fit, not a run. **Recommended: yes, as the link work's first step**, the run
   first, then the ranks, the jump retimed. **Held** (Amendment 10): "it would be built now only as part of a beta of the
   window in this release. The beta that exists is `?window=v0`, off by default" (N1, WINDOW-ONE-PAGE-FIX).
2. **Send beyond memory by default** (the kept part on, 30 s of the link). Changes: a second pass, a jump and a burst
   need no network once the series is held; a reader who leaves early has cost up to a view more. **Recommended: yes,
   after O4**, only if the reader cells pass (READER's rule, written before the run); not before, since the jump's
   cost is measured.
3. **O5, a slice kept before its first decode** is stored and checked at that decode. Changes: refusing it decodes
   every kept slice on arrival and drops the picture, ~4.6 s of one phone decoder for `dbts_b1` (derived). **Recommended:
   yes.**
4. **A thumb drag on the phone's slider: a scroll or a jump** (the one question Amendment 9 left). As a scroll every
   slice is shown and the picture trails a fast drag, ~1.1 s behind on a 50-slice drag at 40 a second (derived); as
   today, a drag faster than ~60 slices a second (the screen's events, assumed) moves as a jump. **Recommended: as
   today**, with that cost.
5. **The decoded tail behind the reader** (Amendment 9 asked whether it should follow the reader's speed). WINDOW-V1-TAIL:
   a fixed 6 on `dbts_b1` (4 on a series whose window is 9), not by speed: by speed buys ~0.9 s more burst after a rest on a
   slow link at the cost of a pace clock. §13's 30 % share (5 of 15) is superseded by that answer. **Recommended: 6,
   fixed**, refuted by the turn cell READER names.

## What is not known

Every number for the proposal is derived or theory: nothing of v1 is built. One phone's decode rate; desktops only
as a 4-core cloud host without a GPU. No real link: 20, 100 and 300 Mbit/s are rates assumed as goodput, and loss is
in no number of the table above but the measured jump. No breast ultrasound clip stored without loss: clips here are
held whole by their window, where the kept part is empty and none of this changes them. Whether a browser on a phone
grants the store a large series needs is not measured.

## Fixtures and limits

`dbts_b1` (50 slices, its q 8 view at groups of 8 measured, groups of one by bytes only; 107 MB exact, the largest
fixture), and `dbts_c1` behind the measured jump rows; one 4-vCPU cloud container, headless Chromium with software
decode, a userspace relay emulating LTE and a lossy link; one premium phone on home Wi-Fi for the decode rates;
reading paces from published studies (READER). No Firefox or Safari, no 5G, no multi-gigabyte series.
The rules' sections add one measured input: MEMORY-CHURN-CLOUD's cine memory on `dbts_b1-q8-g1` (one 4-core cloud container,
headless Chromium, renderer PSS). Everything else they say is read in code at `c5b811b9b` or cited from the rows above;
nothing of the rules was built, run or timed.

## In plain words

The window is now four ranks and seven things that never happen.

**The ranks.** The exact frame you asked for comes first. Then the slice you are on. Then the slices around you, ahead
first. Then, in the background, the rest of the series, stored compressed on the phone.

**What never happens.** Memory never goes past its limit, counting the compressed slices waiting to be stored as well as
the pictures. A slice is never fetched twice. A label never names a slice other than the one on screen. *Lossless* never
shows unchecked. A slice is never skipped at a reading pace (up to about 9 a second). A slice that can never arrive never
freezes the reader: it shows as missing and the reader moves on. Something less important never holds up something more
important for longer than the little already handed over.

**The cases.** Opening, reading, turning back, a short burst, resting, pressing for the exact frame, cine and a large
series each follow from these rules in one line (the table above).

**What the rules do not decide.** Three cases need one more rule each: a lost connection, a full phone store and several
series. The table names the smallest rule for each, and today's code already behaves that way in the first two. The rules
also leave a few choices open: how much to download beyond memory, how to keep the network's backlog small, how many slices
to keep behind you, what a very fast flick looks like, and whether dragging the slider is a scroll or a jump.

**Where today's viewer breaks a rule.** It does so in about ten places:

* memory during cine, measured at several gigabytes;
* compressed slices waiting in memory for their write, unbounded on a slow link;
* the slice number while a slice is late;
* skipped slices on a slow first pass;
* a few slices sent twice after each request;
* up to 6 MiB of earlier data in front of a request;
* the exact frame not pausing the background download;
* the direction ignored when moving backwards;
* the slice under you not decoded first;
* the memory clean-up keeping the slice behind instead of the one ahead when reading backwards.

Each break has its fix named, and most of those fixes are already designed rows.

## Review (WINDOW-ONE-PAGE-REVIEW, 2026-12-03)

*Blind: by a session that wrote none of this page or of §13. Read: this page at `562ac5f50`; §13 to §13.18 at the same commit;
`claude/work-ledger` `d8ade7609`: WINDOW-V1-TAIL, -READER, -COMMIT, -KEPT-READ, WINDOW-V0-TIMED, Amendments 9 and 10, and
`numbers.py` run (its output matches the page). Nothing built, run or timed; arithmetic below is derived (D) from the page's own inputs.*

**Verdict: two blockers.** The page agrees with Amendment 9 (O1 (d), no fixed cap, O3 on request, G 1 provisional, nothing
resting on memory) and with WINDOW-V1-TAIL (6 fixed on `dbts_b1`, 4 on a W of 9, not by speed, the ~0.9 s other side, 30 % superseded).
Decision 4 is §13.7's recommendation and costs as fixed. What is not known is said, but for one measured result (B2).

* **B1, the first pass at 20 Mbit/s is stated without its condition.** `numbers.py` computes (n − W) ÷ μ − n ÷ v = 1.2 s, READER's
  model, which READER states "with the opening window held" (`WINDOW-V1-READER/answer.md` §3). The page says "from the open". The
  opening window takes 2.82 s at 20 Mbit/s (`numbers.py`), so a reader who starts at the first picture waits ~3.8 s in all, today and
  proposed (D: 50 frames at 5.4 a second from the open, read at 9.4 from 0.36 s). And the proposal waits 0 if the reader starts
  ~4.1 s after the open (D: when the last slice arrives less the pass's 5.2 s), not ~9 s: ~9.3 s is when the whole view is held. Fix:
  "1.2 s with the opening window held (2.8 s), ~3.8 s from the first picture; proposal 0 from a start ~4 s after the open", and the
  same condition in *What no window changes*, which §13.4's "~35 Mbit/s from an empty start" already states.
* **B2, the jump row sets measured numbers on other links beside derived ones, and leaves out the measured read-back.** "0.58 s on
  emulated LTE" is the relay's LTE at 50 Mbit/s, not 20 (READER §3: CLEAN, LTE, LOSS at 90, 50, 20); only LOSS's 1.52 s is a 20 Mbit/s
  link, and both are a software-decoding cloud host, against the phone's 134 ms in the proposal's 0.36 s and ~0.14 s. Read across,
  the cell shows a ×4 to ×10 gain the page's own model does not give (today at G 8 is one group up to the frame, by the same arithmetic).
  And WINDOW-V0-TIMED measured the case the ~0.14 s claims: "J2, after the series is held: LTE x1.06, LOSS x1.41: the predicted gain
  missed. A frame read back from the cache was no faster than one asked of the link"; KEPT-READ found the cause (the whole window handed
  to the decoders at once) and its lab lever H brought `dbts_c1`'s read-back to 170 ms against 254 ms from the wire (§13.4 step 4, M,
  one host). Fix: today and proposal in the cell by the same derivation at each rate; the measured J1 and J2 in one line under the
  table with their links and host; the ~0.14 s marked as needing step 4, since without it the read-back measured no faster than the wire.

Minors:

* **N1, Amendment 10** (the owner, ~14:05, after this page's ledger read at `0d8252b9f`): "One scroll rule for every series is
  provisional", and "The wire change (O4) is held: it would be built now only as part of a beta of the window in this release."
  The *Decided* line and decision 1 want a clause each.
* **N2, today's window at G 8.** The opening paragraph's "15 decoded frames (7 behind, 7 ahead)" is the G 1 arithmetic (§13.4 step 5);
  today's view at G 8 holds W 16, two whole groups nearest first (§13.3). The turning row already says it right.

*Plain words.* The page does what it was asked: one screen, the experiences first, the bytes sent beyond memory at each link, why
the background download is off, and five decisions with O4 first; it agrees with your window decisions and with the tail's answer.
Two numbers need correcting before you decide from it. On a slow link the first read-through waits about 3.8 s, not 1.2 s, if you
start reading as soon as the first slice shows; 1.2 s is only if you wait for the first 15 slices. And the jump row compares the
release measured on a faster simulated link and a slower decoding machine against the proposal computed for a phone; the one
measurement of jumping to slices already stored found them no faster than fetching them, until a fix that is not yet built.

## Fixed (WINDOW-ONE-PAGE-FIX, 2026-12-03)

*By a session that wrote neither the page nor its review. Read: this page and §Review at `9bc7e87c8`; `claude/work-ledger`
at `3c834afa1` (Amendments 10 and 11, WINDOW-V1-READER §3, WINDOW-V0-TIMED, WINDOW-V1-KEPT-READ). Docs only; nothing run.
New numbers are derived in `numbers.py`'s `FIX` line.*

* **B1**: the read-through row and *What no window changes* now give both conditions: ~3.9 s from the first picture (the
  review's ~3.8 s, plus the last slice's decode), 1.2 s with the opening window (2.8 s) held; the proposal's no-wait start
  is ~4.2 s after the open (the last slice's arrival less a pass of 49 steps at 9.4 a second), not ~9 s.
* **B2**: the jump row is one derivation at each rate for both arms: today a group of 8 sent up to the frame, its chain
  decoded, from the frame at the group's start to its last (0.36–1.66 s at 20 Mbit/s, 1.01 s on average); the proposal 0.36 s
  from the wire, ~0.14 s from the device marked as needing §13.4 step 4. J1, J2 and KEPT-READ stand in one paragraph under
  the table with their series, links and host.
* **N1**: Amendment 10 quoted on the *Decided* line (one scroll rule, provisional) and on decision 1 (O4 held). Amendment 11
  (15:00), later than the review, noted on the same line: O1 open again for a very fast scroll alone; jumps out of scope.
* **N2**: the opening paragraph gives today's window at G 8 (W 16, two whole groups) beside G 1's 15.

## Re-review (WINDOW-ONE-PAGE-FIX-REVIEW, 2026-12-03)

*Blind: by a session that wrote neither the page, its §Review nor its fix. Read: §Review at `c998d9334`; the fix's commits alone,
`f792ae706` (this page, one file) and `claude/work-ledger` `3c0b857a7` (`numbers.py`, the `FIX` line added, nothing above it changed);
`numbers.py` run (its output matches the page); against `claude/work-ledger` `8b8163f41`: WINDOW-V0-TIMED, WINDOW-V1-KEPT-READ and its
`answer.md` §1, WINDOW-V1-READER §3, Amendments 10 and 11; the relay's LTE in `docs/transport/link-profiles.md` (`delay 19ms rate 50mbit`).
Nothing built, run or timed. The page has since grown the rules above §The numbers, as corrected; only the fix's lines are judged here.*

**Verdict: no blocker. B1, B2, N1 and N2 are closed by the fix's commits alone.**

* **B1, closed.** Both conditions stand in the read-through row and in *What no window changes*: ~3.9 s from the first picture, 1.2 s
  with the opening window (2.8 s) held, the proposal's no-wait start ~4.2 s after the open, and today's none. Reproduced (D):
  49 · (1/5.39 − 1/9.4) = 3.88 s; 0.36 + 3.88 = 4.24 s. The 0.1 s over the review's ~3.8 s is the stream counted from the first picture
  (0.36 s, its RTT and one decode) rather than from the open: the fix's model is the stricter one.
* **B2, closed.** Today and the proposal by one derivation at each rate: RTT + one frame's wire + j · max(wire, one decode) + one decode,
  j from 0 to 7 (D): 0.36 / 1.01 / 1.66 s at 20 Mbit/s, 0.21 / 0.68 / 1.15 at 100, 0.19 / 0.66 / 1.12 at 300; the proposal 0.36 s
  from the wire and ~0.14 s from the device, marked as needing §13.4 step 4. Under the table, checked against the sources: J1's
  584 and 1 521 ms (WINDOW-V0-TIMED: "LTE 584 -> 2048 ms", "LOSS 1521 -> 6981 ms"), J2 quoted verbatim ("A frame read back from the
  cache was no faster than one asked of the link"), LTE 50 Mbit/s with a 38 ms RTT, LOSS 20 Mbit/s, the host named (one 4-vCPU
  container, software decode, the relay); `dbts_c1`'s 376 against 254 ms and lever H's 170 ms (KEPT-READ: "P 254 ms, V (cache) 376",
  "H ... 170").
* **N1, closed.** Amendment 10 quoted verbatim on the *Decided* line and on decision 1. The Amendment 11 note on the same line is
  beyond the four findings; it is declared in §Fixed and agrees with the amendment ("at the paces readers read at, every slice is
  shown"; jumps out of scope).
* **N2, closed.** W 16, two whole groups at G 8 beside G 1's 15.

Minors (not blockers; the next edit of this page corrects them in place):

* **M1, "~30 frames short" misreads KEPT-READ.** The source: "the cache held frames 0–39 and nothing past them", and the kept part
  stops at "about 30 frames" *past the decode part*. The jump was to frame 49, so it stopped about 10 frames short, not 30. The
  conclusion stands (the frame was never read from the cache, 0 of 9 visits). The same words were in the page before the fix
  (*Why it is built and off today*: "stopped about 30 frames short"); the fix copied them under the table. Both places.
* **M2, one cause set under "measured".** The paragraph opens "KEPT-READ (measured, the same host)", but KEPT-READ labels LOSS's ×1.41
  as the kept part still sending *derived* ("derived from §12.14's own rows, not re-run"); and `dbts_c1`'s 376 against 254 ms is LTE
  only (J2 on LTE alone), which the sentence does not say.

*Plain words.* The two numbers the review asked to correct are corrected, and the arithmetic behind them redoes to the tenth of a
second. On a slow link a reader who starts at the first picture waits about 3.9 s over the first pass, today and with the proposal;
the proposal only removes that wait for a reader who starts about four seconds after opening. A jump now compares like with like:
today's release, which must decode up to eight frames of a group to reach one, against the proposal's single frame, both computed for
the same phone, with the one measurement from another machine set apart beneath. Two small wordings are off: the download-ahead in that
measurement stopped about ten slices short of the jump, not thirty, and one of the causes quoted is a calculation, not a measurement.
Neither changes what you would decide from the page.

## Review (WINDOW-RULES-REVIEW, 2026-12-03)

*Blind: by a session that wrote none of this page. Read: the rules at `claude/window-v1` `2e9578097` first, alone, for the ten
situations below; then the page's tables; then the code at `claude/eval-release` `c5b811b9b` (`transport/cache.js`, `view/store.js`,
`transport/downloader.js` `serveKeep`, `quiet`, `again`, `view/controller.js` the exact frame). Nothing built, run or timed: every
claim here is **read in code** or **derived** from it. Fixtures: none run; the page's own (`dbts_b1`, 50 slices, the largest).*

**Verdict: two blockers.** The order is sound and the four ranks answer most situations in a line. Two *nevers* do not hold what
they promise: memory counts only decoded frames, and a reading pace has no number and no answer for a frame that never comes.

**Ten situations, from the rules alone.**

| situation | the rules' answer | |
| --- | --- | --- |
| 1. open, a series that fits, fast link | R1 frame 0, R2 the whole series, R3 empty | answered |
| 2. read through on a link slower than the reading pace | R1 waits on the link; N-pace holds the reader | answered, but see B2 |
| 3. the exact press on a slice whose view has not arrived | R0 before R1: the view of that slice is not asked until the exact frame lands | answered; N1 |
| 4. the exact press, the reader stays, frames ahead still owed | literally, R2 waits too ("a lower rank never starts while a higher one is owed") | N1 |
| 5. cine over a link slower than the file's rate | N-pace slows the clock to the link | answered; the coded bytes pile up, B1 |
| 6. a slice the server refuses, or whose decode fails each try | R1 is owed for ever; with the reader held (N-pace's fix) the reader cannot pass it | **open**, B2 |
| 7. the phone's store full (a private window, the quota) | the added rule: R3 stops; R2 alone | answered; memory, B1 |
| 8. a turn after a long read forward | the tail, then one decode a step from the device | answered; code breaks it, N4 |
| 9. a decoder lost mid-read | its frames re-dispatched from their copy or the device, else asked (N-twice's store exception) | answered |
| 10. leaving an exact frame in flight for the next slice's exact frame | the first is not called back; the second waits at most one exact frame | answered |

**Blockers.**

* **B1, N-memory bounds decoded frames only; coded bytes in memory are bounded by no rule.** `cache.js` holds every arriving
  frame in `pending` until its write, and each write first waits for `quiet()`, which `downloader.js` `isQuiet` grants only when no
  frame of the decode part is owed, no ask queued and every decoder idle. On a link or a phone slower than the read (situations 2
  and 5) that moment does not come, so every arrival of the read waits in memory: up to the series' coded size (read in code; the
  peak is reported as `waitingPeak`, not bounded). With the store full, `MEMORY_BYTES` keeps another 256 MiB of coded frames
  **beside** the decoded 256 MiB. Amendment 9 ("No rule may rest on a series fitting in memory") and Amendment 12 ("phones have
  little memory to spare") want the bound on the tab, not on one of its stores. The page's store row also says "writes on arrival";
  the code waits for quiet. Fix: N-memory names every frame byte the tab holds (decoded, coded waiting, coded kept in memory)
  against one limit, or a second limit for the coded ones; the store row says writes wait for quiet and what bounds the wait; one
  more line in *Where today's code breaks a rule*.
* **B2, N-pace has no number, and with its fix a frame that never comes stops the reader.** "A reader's pace" decides where the
  *never* ends and the provisional fast scroll begins (*What is left to choose*); unnamed, the two overlap. The page's own reading
  pace is 9.4 slices a second (derived, READER): say it, or the measure that sets it. And `store.js` `withheld` keeps a refused or
  failed frame "never asked again", so R1 can be owed for ever (situation 6); the fix the page names for N-pace, "the reader held
  to what is painted", would then hold the reader there. Smallest rule: *a frame that cannot come is shown missing under its own
  number, and the reader passes it.*

**Minors.**

* **N1, R0's reach.** As written, an owed exact frame stops R1 and R2 as well, on the wire and at the decoders; Amendment 12 names
  only the background download. Say which is meant. If the literal one, two more breaks: the decoders keep decoding R2 while the
  exact frame is owed (`controller.js` asks it and pauses nothing), and a press before the slice's view arrives delays its first
  picture to the exact frame's.
* **N2, the CPU is a queue the page does not list.** The decoders' bound is per decoder (three view decoders, two frames each) and
  the exact frame decodes on its own worker; on a phone's few cores they and the paint share the CPU, where no order is kept.
  Name it, or say the decoders' count is its bound (theory: not measured on a phone).
* **N3, two bounds no code can keep or no rank needs.** N-bound's "the wire, one congestion window": the browser shows the page no
  congestion window, and the link's own queue is beyond any code; the queue table says so, the *never* should too. The paint's
  "one frame" is never needed as a rank rule: only R1 is painted, so no lower rank can wait there. Keep it as a fact.
* **N4, memory lets go by distance, not by the want.** The memory row says "what the want ranks last is let go first (`store.js`)".
  `#farthest` lets go of frames outside the want first, then the farthest from `near`, and at equal distance **the earlier**:
  moving backwards it drops the frame ahead and keeps the one behind. A break of R2's "ahead first", missing from the table.
* **N5, two *nevers* need their scope.** N-memory's "including memory not yet collected" holds only for memory the code owns (the
  ring's slots); under collected buffers it can be measured, not kept. N-twice's check exception covers a kept copy; an exact
  frame that fails its check over the wire is never asked again (`controller.js`: "a refusal or a failed check is never asked
  again"), which keeps the rule and should be said.

*Plain words.* The four priorities are right and answer almost everything in one line. Two of the promises are not yet promises.
Memory is counted only for decoded pictures, but today the compressed slices waiting to be written to the phone's storage also
sit in memory, and on a link or phone that cannot keep up they can grow to the whole series; with the phone's storage full,
another 256 MiB of compressed slices sits beside the 256 MiB of pictures. The limit should cover both. And "never skip a slice at
a reading pace" needs its number (about 9 slices a second on this page), plus a rule for a slice that can never arrive: without
one, holding the reader until the slice shows would freeze the viewer on it. Smaller points: whether the exact frame pauses only
the background download or everything below it; the processor shared by every decoder; and the memory clean-up keeping the slice
behind instead of the one ahead when reading backwards.

## Fixed (WINDOW-RULES-FIX, 2026-12-03)

*By a session that wrote neither the page nor its review. Read: this page and §Review (WINDOW-RULES-REVIEW) at `b1b754bcb`;
`claude/work-ledger` at `d99a7a30d` (Amendments 2, 9 to 12; WINDOW-V1-READER); the code at `claude/eval-release` `c5b811b9b`
(`transport/cache.js`, `transport/downloader.js` `isQuiet`, `view/store.js` `withheld` and `#farthest`, `view/controller.js` the paint
loop and `#paintable`). Docs only; nothing built, run or timed. Fixtures: none run; the page's own (`dbts_b1`, the largest).*

* **B1**, in the rules: N-memory is now **one limit over every frame byte the tab holds** (decoded, coded waiting for its write,
  coded kept where the store refused), shared in rank order: R1 and R2 decoded first; the writes waiting at most one decoded
  frame's bytes, past which the oldest write goes without waiting for `quiet()`; R3 in memory only in what is left. One limit
  over two because Amendment 12 asks it of the tab ("phones have little memory to spare"), and the bound on the writes keeps a
  slow link from eating the decoded window. The store row says writes wait for `quiet()` and that nothing bounds the wait today;
  the break is a row of *Where today's code breaks a rule*. **What it costs the read** (derived, `dbts_b1`: 15 decoded frames of
  17.0 MB fill 255 of the limit's 268 MB): the decoded window drops from 15 to 14 only while more than ~13 MB of coded writes
  wait, and the phone's coded writes ran at 9.9 MB/s during a fill, one frame behind (measured, cell S), so that backlog is a
  slow-store case; a write forced during a read takes device time from the decoders, unmeasured on a phone (theory). On a full
  store the coded frames kept in memory shrink from 256 MiB to what the decoded window leaves (~13 MB, ~28 view frames, derived),
  so more of a passed series is asked again there, inside N-twice's second exception.
* **B2**, in the rules: N-pace names its number, **9.4 slices a second**, the DBT mean (derived, WINDOW-V1-READER §2), and
  the fast scroll left to choose begins above it. A seventh *never*, N-missing: **a frame that cannot come** (`store.js`
  `withheld`: refused, or lost twice) **is owed no more, shown missing under its own number, and passed**. Checked against the
  held reader: the hold waits for what is paintable, and `controller.js` `#paintable` already counts a withheld frame ("Held, or
  withheld and so painted as nothing"), its paint loop drawing nothing and emitting `withheld`, so the reader is not frozen. N-label
  now reads "names the frame painted, or says the slice is missing", which a blank canvas under frame *i* with its missing
  mark keeps; N-pace stays true, since a missing slice is shown as missing, not passed unseen. A case row says so.
* **N1**: R0 holds R3 only, as Amendment 12 names it; R1 and R2 go on, so a press before the slice's view arrives does not delay
  its first picture. Stated in *Who goes first* and in the exact press's case row.
* **N2**: the CPU is named under N-bound: it keeps no order, and the decoders' count is its bound (theory, not measured on a phone).
* **N3**: N-bound's wire bound is what the client has handed the transport (a send cap's bytes), with why no congestion window;
  the paint's one frame left N-bound and stays a fact in the queue table.
* **N4**: the memory row states `#farthest` as it is (outside the want, then the farthest, at equal distance the earlier), and the
  break, letting go the frame ahead when reading backwards, is a row of the breaks table with its fix (the one behind the reader's way).
* **N5**: N-memory is scoped to memory the code owns (under collected buffers it can be measured, not kept); N-twice says an exact
  frame failing its check over the wire is a refusal, never asked again (`controller.js`).

*Plain words.* The memory promise now covers everything the viewer holds for the slices, not only the pictures: compressed slices
waiting to be saved to the phone count against the same 256 MiB, and once more than one picture's worth of them waits, the oldest is
saved at once instead of waiting for a quiet moment that a slow link never gives. On our largest series that costs at most one
decoded slice of the fifteen, and only while the phone's storage lags. The reading-pace promise now has its number, about 9 slices a
second, the published mean for breast tomosynthesis; above it is the fast flick, still to be tried by hand. And a slice that can never
arrive is shown as missing under its own number and the reader moves past it, which the viewer already does today, so holding the
reader to what is painted can never freeze it. The exact frame pauses only the background download, as Amendment 12 says.

## Re-review (WINDOW-RULES-FIX-REVIEW, 2026-12-03)

*Blind: by a session that wrote neither the page, its review nor its fix. Read: the rules at `claude/window-v1` `a905813ff` first,
then §Review and §Fixed; the code at `claude/eval-release` `c5b811b9b` (`transport/cache.js` `write`, `transport/downloader.js`
`isQuiet`, `serveKeep`, `view/store.js` `withhold`, `view/controller.js` `refused` and `#paintable`, `viewer/viewer.js` `withheld`,
`status`, `fail`); WINDOW-V1-READER's `answer.md` §2 and CACHE-INV-DECODED §2 (`claude/work-ledger`). Docs only; nothing built, run
or timed. Fixtures: none run; the page's own (`dbts_b1`, 50 slices, the largest; one phone's store for the write rates).*

**Verdict: no blocker. B1 and B2 are closed in the rules themselves**, not only below them: N-memory in *What never happens* names
every frame byte the tab holds against one limit, with its share order; N-pace carries its number; N-missing is a *never* of its own,
and *Who goes first* says a frame that cannot come is owed no more. The store row, the breaks row and the case rows agree with them.
The rules still fit about one screen (52 lines with the drawing). Four minors.

**B1: can the code keep the new memory *never*, and what does it cost the read.** Yes, with one clause the page does not have (M1).
The cost the fix derives holds (`dbts_b1`: 15 decoded frames of 17.0 MB are 255 MB of the limit's 268.4 MB, ~13 MB left, derived), but
its wording of who yields disagrees with the share order (M2). A forced write during a read is the read's only new cost: one coded
view frame's write took 14.5 ms on the round's phone (median, measured, cell S), ~0.14 s of writer time a second at 9.4 slices a
second (derived); whether it takes decoder time on a phone is unmeasured (theory, as §Fixed says).

**B2: does the rule for a frame that cannot come leave N-label and N-pace true.** In the rules, yes: the hold waits for what is
paintable, and a withheld frame is paintable as nothing (`controller.js` `#paintable`: "Held, or withheld and so painted as
nothing"), so the reader passes it; a slice shown missing is not passed unseen, so N-pace holds. In the code, N-label holds for
the picture (the canvas is cleared, never the previous slice) but not quite for the words (M4). The number 9.4 is right; its label
is stronger than its source (M3).

**Minors.**

* **M1, the forced write bounds the wait for `quiet()`, not a store slower than the arrivals.** `cache.js` chains every write behind
  the last ("one write at a time") and the fill never waits on it ("never waited on by the fill"); `serveKeep` checks only
  `cache.room()`, which is `Infinity` while the store is on disk. So when frames arrive faster than the store writes them, the
  writes waiting grow past one decoded frame whether or not each waits for quiet. On the round's phone this is far off for the view
  (one coded write at 26-34 MB/s against a view fill of 7.9-10.8 MB/s, measured, cell S); for exact frames, or a faster link, the
  store's rate is unmeasured. Smallest clause: *a write that cannot start within the bound is dropped as the store's refusal*, which
  N-twice's second exception already covers (the frame is asked again if the reader comes back), or R3's asks wait on the writes as
  they wait on `room()`.
* **M2, who yields when the writes reach their bound.** The *never* says R1 and R2's decoded frames come first and the writes take up
  to one decoded frame's bytes; §Fixed says the decoded window drops from 15 to 14 once more than ~13 MB of writes wait. Both cannot
  hold on `dbts_b1` (255 + 17.0 > 268.4 MB). Say which: the writes' bound is what the decoded window leaves (forced at ~13 MB there),
  or the window yields one frame to them.
* **M3, 9.4 slices a second is derived, not a published mean.** WINDOW-V1-READER: "~9.4 on DBT, derived (3.8 slices a 405 ms fixation)",
  and under *Not found*: "a measured scroll rate in slices/s for DBT". The source, quoted there: "On average, radiologists scrolled
  through 3.8 image slices during a single fixation while reading DBT" (Aizenman et al.). The rule's "the DBT mean (derived from
  published sources)" can stay as "derived"; §Fixed's plain words, "the published mean for breast tomosynthesis", should not.
* **M4, a missing slice is named under two numbers, and its page side is unchecked.** On a withheld frame `viewer.js` clears the
  mark and keeps the label `frame ${view.current + 1} of ${n}` (counted from 1), while `controller.js` `refused` emits `failed` with
  `i % n` and the page prints `frame ${i}: ${reason}` (counted from 0): the third slice missing reads "frame 3 of 50" beside "frame 2:
  refused". And `client/README.md`: "The browser side of a withheld frame (the painters' null frame, the page's `withheld` handler)
  has no browser test yet." So §Fixed's "which the viewer already does today" holds for the picture and the reader, not for the
  words: a row for N-label in *Where today's code breaks a rule* (one count in both lines; the words the `frame-integrity` page's).

*Plain words.* The fix did what was asked, inside the rules: one memory limit now covers the compressed slices waiting to be saved
as well as the pictures, the reading pace has its number, and a slice that can never come is shown as missing and passed, so
holding the reader to what is painted cannot freeze the viewer. Four small things remain. Saving the oldest waiting slice at once
caps the wait for a quiet moment, but not a phone whose storage writes slower than the link brings slices in; on the round's phone
that is far off for the view (its storage wrote three times faster than the view arrived), and the simple answer is to drop a save
that cannot start, which the rules already allow. The page says two different things about who gives way when memory is full,
the pictures or the waiting saves. The 9.4 slices a second is worked out from an eye-tracking study, not a published average, and
the plain words should say so. And when a slice is missing, today's page names it under two numbers, one counted from zero and one
from one, and nobody has checked that part in a browser.
