# The window: what the reader gets, and what is sent for it

One page to decide the window from. The full proposal, its sources and its reviews are
[`ask-model.md` §13](../client/evidence/ask-model.md#13--window-v1-a-proposal-for-the-owners-discussion-window-v1-design-2026-12-03);
nothing of it is repeated here but what a decision needs. Written 2026-12-03 by row WINDOW-ONE-PAGE from `claude/window-v1`
`3c9b25302` (§13 to §13.17) and `claude/work-ledger` `0d8252b9f` (WINDOW-V1-TAIL, -READER, -COMMIT, -KEPT-READ, WINDOW-V0-TIMED,
Amendment 9). **Nothing was built, run or timed for it.** Labels: **measured** (a row timed it), **derived** (arithmetic on
measured inputs, [`numbers.py`](https://github.com/dary-dc/wt-pacs/blob/claude/work-ledger/docs/queue/WINDOW-ONE-PAGE/numbers.py)),
**theory** (a model, untested), **assumed** (chosen where nothing gives a value). Fixtures and limits close the page.

## The proposal on one screen

```
 the reader's frame c, moving right
 frame: 0 ......... [tail 6][c][== ahead 8 ==][- - - - - kept on the device, coded, not decoded - - - - -] ... n-1
                     └──── decoded: W = 15 (256 MiB) ───┘└──────────── up to 30 s of the link (G·T) ───────────────┘
                              in memory                              in the browser's file store (the cache)

 the wire, one ladder (top first):  0 the exact frame, on request (its own connection)
                                    1 the frame under the reader, or a jump's
                                    2 the decoded part, ahead first
                                    3 the kept part
 today on the wire:                 the exact frame on its own connection; one stream, the first 4 frames of a want
                                    first, an ask ends the run and the client re-asks the rest
```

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

## In plain words

Today the viewer keeps the 15 slices around you ready to show, fetches each new one as you reach it, and lets the
network rest when those 15 are in. The proposal keeps the same 15 ready, and in the background fetches the rest of the
series onto the device, compressed, so that going back, jumping, or reading a second time needs nothing from the
network. For one tomosynthesis view that is about 16 MB more, sent in the first 1 to 9 seconds depending on the link;
a reader who reads the whole stack would fetch it anyway. It is already built, switched off, because when it was
tested a jump made while it was still downloading waited three to five times longer: the background data already sent
was in the way. Putting the jump on a faster lane than the background data is a change to how the server sends, and
that change is the first decision for you. On a first read over a slow link nothing helps but fewer bytes or an
earlier start; the gains are on everything after.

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
