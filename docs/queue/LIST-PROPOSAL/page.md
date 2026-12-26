# The ordered list, with the server's order, against what ships: one proposal to adopt or refuse

**First line. Not proven, and not without losses.** The bounded trial's pre-registered rule refuted the list (r150 JUMP,
the list ÷ today's link-sized asks 0.950 against a 0.90 bar, every arm tied at about 1.0 s) and its outcome is *today's
messages stay*; "proven" is that trial's to grant, and it did not grant it. Three gestures are worse under the list than
today: (1) **the opening on a server that orders by the want**: at r40, 11 of 62 L visits, 4 of 36 LR and 8 of 36 R
gave up their first dial and dialled again, first picture 8.3–8.6 s against 1.9 s (**measured**, 0 of 160 in A4's,
A\*-bound's and B's); R opened today's way, so keeping today's opening is no repair: **unrepaired, its cause open**;
(2) **a jump on small frames at r150**: 1 185 ms (the whole list; 1 182 less arriving) against today's 794 ms (1.49 ×,
**measured**, not explained); (3) **a burst back at a 4 Tf round trip**: 4 Tf against
3 (**theory**, a model, not run). Nothing timed shows a scroll inside held frames, a turn or the next series worse. Where
it wins it wins large: the stop of a run, a flick or a short jump 2.2–3.1 × sooner with a fifth to a third of the bytes
sent for each byte shown (**measured**, the gestures' trial). Each loss below is repaired, accepted or left standing by name, and
each is a stopping test of the step that needs it.

*LIST-PROPOSAL, 2026-12-26, on `claude/work-ledger`. Nothing here is newly timed: every number is cited from a reviewed
row's page or rows, or **derived** from those rows by [`xrange.py`](xrange.py) (output [`xrange.out`](xrange.out)).
Labels: **measured** (the rig's rows), **model** (the order of frames on the page's real code, a server rule written, no
time), **derived** (arithmetic shown), **theory** (argued, not run), **read** (code read). Sources, all reviewed and ready
to merge: `docs/design/evidence/list-with-a-bound.md` §§3, 6, 8, 9 and `docs/design/evidence/list-every-gesture.md` §§1,
3, 5, 6, 10, 11 on `claude/list-every-gesture` `aedff3378` (PR 951 into `claude/list-bounded`, PR 891);
`docs/queue/ORDER-CLAIMS-CHECK/page.md` §2 at `f8707e842` (the fix's table; PR 936 at `65e9177d2`); the product at
`claude/release-v0` `2c2fc1849`.*

*Corrected 2026-12-26 (LIST-PROPOSAL-FIX, from LIST-PROPOSAL-REVIEW's findings B1, B2, m1–m5).* Loss 1's repair read
"keep today's opening ... then the opening is today's, byte for byte", and §7 "a fault in how the test started": R
re-dialled as often with today's opening, so loss 1 now stands, its cause open. The bounded cells' *list* column quoted
L (less arriving) as the whole list: it now quotes LR, with L beside it; §1 read "every measured list number below ran on
the trial's server, which raised and reset": L ran neither. Passed stops read "up to 7" ticks: 8–13 at the bound's
operating point. The page's net read about −92 lines: −77. The 142 / 117 lines are now named an earlier base's count. x
and step 3's test against step 1 are said.

**Fixtures and limits of every measured number.** One 4-core cloud container, headless Chromium, the TS client, a
userspace relay at 20 Mbit/s each way, 170-packet queue, no loss; `dbts_b1`'s 50 frames padded to 2.08–2.20 MB (Tf about
0.86 s), and for the small-frame cells 600 frames of 50 000 B; links r40 and r150 (round trips 40 and 150 ms), one with
256 kbit/s up; one viewer; 4 visits a cell in the gestures' trial (a ratio near 1 is a tie), 10–16 rounds in the bounded
trial. The host's edge: the relay's lateness rule voided 23 of 120 small-frame visits, so those cells hold 3–10 visits
an arm. **No time here is a phone's**; no loss, no WebSocket, no 4 Tf round trip was run. The models: a 120-frame series,
a 24-frame window, D_min 4, no loss.

## 1 · The messages and the server's rule

```
 today (ships)                                  the list
 ─────────────                                  ────────
 page                     server                page                       server
 ask(i)   ──────────────▶ serve each ask        want [ranges, in the  ───▶ keep the newest list only;
  … at most 4 owed        on arrival            want's order], whole:      serve it in its order;
 run(a..b) ─────────────▶ a fill between asks   every frame wanted and     a frame it no longer names:
                          (dial-borne opening)  not held, arriving too;    let go if unwritten,
                          quinn holds up to     at most one a painted      else ranked last;
                          10 MB unsent          step, again whole on a     never write a frame twice;
                                                new session                begin the next frame only
                                                                           while unsent U < cwnd
                                                                           (a begun frame finishes)

 newest-ask-first (the owner's rule, ORDER-CLAIMS-CHECK's form): today's asks, the server serves the newest
 ask first, drops what is not written, lowers what is.
```

The list's server rule (**read**, `list-every-gesture.md` §1, `list-with-a-bound.md` §3): serve the newest list first, in
its order; a frame not named is let go if none of it is written, else ranked last; nothing written twice (a frame being
written or delivered under a round trip ago is skipped); the bound `U < cwnd`, with `U` quinn's unsent stream bytes
(a patch to quinn and quinn-proto). **Proposed with one change from the trial's server: a begun frame is not raised**
(it keeps the rank it was written at; §4, loss 3). Which server ran what (**read**, `list-with-a-bound.md` §5's arm
table; `list-every-gesture.md` §1): the gestures' trial's whole list ran on a server that raised a begun frame
(`--rank-by-want`); the bounded trial's **LR** is the whole list on a server that ranks by the want, pauses and raises a
begun frame and resets a frame with no byte sent; its **L** is *less arriving* (the whole less the frames whose bytes have
begun to land) on the walk, a begun frame finishing, neither raised nor reset. So the proposed server rule **was measured**,
on JUMP, BURST and SMALL, but under the less-arriving message; the whole list on it is **model** only until step 3's
test. Less arriving is not proposed: it loses the turn on the clock (`list-every-gesture.md` §11, r150 1 558 ms against
4.0). The reset is not proposed: with the bound almost nothing it could reset was begun (§9, not counted); LR ÷ L
(0.996–1.040) does not isolate it, since the two arms differ in the message and the rank as well.

## 2 · What of today's code goes, what comes (lines, non-blank)

| part | goes | comes |
| --- | --- | --- |
| page, `client/transport/downloader.js` (1 047 lines at `2c2fc1849`) | 142: asks, runs, ended runs, `runEnd`, `fillHandlers`, `issueFill` (**read**, `list-with-a-bound.md` §6) | about 50: the list (`sendWant`; the lab form, beside asks, is +66 / −6 in the trial's diff, **read**), the re-send of a frame dropped and renamed within a round trip about 15 (**theory**, not built) |
| server, `server/src/transport/` | 117: the ask and run paths (**read**, the same §6 count) | 41 for `want`, about 20 for the walk past open and delivered frames (the lab's +60 in `planner.rs`), about 15 for the bound (**theory**); `Ranks::raise`, `WantRanks::step` and their two calls not carried (the no-raise rule removes them, **read**) |
| quinn | — | `unsent_stream_bytes()`, 14 + 42 patch lines, already in the trial (`patches/*-unsent-stream-bytes.patch`) |
| old pages | asks and runs stay in the server until no page sends them (§5, step 4) | — |

Net, once old pages are gone: about −77 on the page (−142 + 50 + 15) and −41 on the server (−117 + 41 + 20 + 15;
**derived** from the counts above, the theory's items included); until then the server carries both. The 142 and 117
are C+'s count on an earlier base (`docs/design/protocol-metrics.md` §5, through `list-with-a-bound.md` §6), not
recounted at `2c2fc1849`.

## 3 · Gesture by gesture, link class by link class

Waits are at the gesture's stop. *ships* is today as built; *newest* the owner's rule with today's asks; *list* the whole
list: the gestures' trial's whole arm, and in the bounded trial's cells (JUMP, BURST, SMALL, the opening) LR, with L (less
arriving, the proposed no-raise server) beside it where it differs. "x" is the bytes landed for each byte shown, within
the gesture's span (**derived** from the gestures' rows by `xrange.py`; a frame landed ahead of the span, which the window
wants next, is not counted either way). x counts a landed frame the gesture passed as bytes for nothing *in that
gesture*; under ships those frames stay in the store, and TURN-CLOCK, where they would count, ties (5.0 / 4.0 against
4.5 / 4.0 ms). So x is bytes the reader did not see in that gesture, not bytes no later gesture uses: a cost on a metered
link, a choice on an unmetered one.
Memory is the server's: what it remembers and what it has begun ahead. The page keeps the same window and store in
all three (**theory**: the list changes what is sent up, not what is held).

| gesture | link class | ships | newest (ticks, model) | list | label |
| --- | --- | --- | --- | --- | --- |
| **opening fill** | r40 / r150, large frames | first picture within one RTT of each other (r40 2 026, r150 5 448 ms, A4) | 0: no ask, the fill rides the dial | within one RTT of today; **but at r40 4 of 36 LR visits and 11 of 62 L re-dial, 8.3–8.6 s**; R, with today's opening, 8 of 36 (§4, loss 1) | measured |
| | r40 / r150, 600 small frames | fill 13 484 / 25 645 ms, x 1.08 / 1.07 | — | fill 12 504 / 13 500 ms (0.93 / 0.53 ×; L 12 524 / 13 534), x 1.000 | measured |
| | model, 0.25 · 4 Tf round trip | 1.25 · 5 Tf | same as today | 1.25 · 5 Tf | model |
| **scroll inside what is held** | r40 / r150 (NORMAL) | 4.5 / 4.0 ms | 0 | 4.5 / 4.0 ms; bytes up 280 B against 148–204 | measured |
| | r40 / r150 (SCROLL, RETURN, bounded trial) | slowest step ties: 0.925–1.075 × the better of today's, sums 1.000–1.013 | — | tie; r40 RETURN 1.075 (1.001–1.152) straddles its 1.10 bar | measured |
| **a fast run's stop** | r40 / r150 (RUN) | 4 027 / 3 955 ms, x 2.25 / 7.49 | last stop 1 against ships' 4; passed stops 1, but 3 nearest frames starve (45 ticks late) | **1 427 / 1 784 ms**, x 1.50 / 1.67 | measured; newest model |
| | 4 Tf round trip | run-to-19 6 Tf | — | 5.25 Tf | model |
| **a flick's stop** | r40 / r150 (FLICK, 60 Hz) | 4 242 / 6 091 ms, x 4.99 | — | **1 395 / 1 990 ms**, x 1.00 | measured |
| | r40 with 256 kbit/s up | 4 600 ms, x 4.99; overflowed the upstream queue in 3 of 4 visits | — | 1 455 ms (1.01 × its r40), x 1.00; no overflow; at most 24 kbit/s up | measured; rate derived |
| **a turn back** | r40 / r150, all turning at the same moment (TURN-CLOCK) | 5.0 / 4.0 ms, x 1.45 / 3.00 | — | 4.5 / 4.0 ms, x 1.20 / 1.23 | measured |
| | r40 / r150, first input to 18 shown (TURN) | 10 169 / 10 717 ms | — | 7 487 / 9 281 ms | measured |
| **the next series** | any | a new view, downloader and session | same | the same: the old session's list goes with it | theory, read (`client/view/view.js`) |
| **a short jump** | r40 / r150 (JUMPS, back to 25 · on to 35) | 4 213 · 4 345 / 3 629 · 3 994 ms, x 3.69 / 3.85 | — | **1 677 · 1 774 / 1 676 · 1 481 ms**, x 1.33 | measured |
| **a jump, four asks owed** | model | 5 ticks | 2 ticks | 2 ticks | model |
| **a jump from rest** | model | 1 tick | **24 ticks** | 1 tick | model |
| | r40 / r150, large frames (JUMP, after the fill) | 898 / 1 034 ms (A4), 897 / 1 064 (link-sized asks) | — | 899 / 1 010 ms (L 898 / 1 011): tie; this is the refuting cell | measured |
| | r40 / r150, small frames | 1 144 / **794** ms | — | 248 / **1 185** ms (L 251 / 1 182): wins r40 against today, but 1.7 × the bound alone's 146 ms (B, step 1); **loses r150 (1.49 ×)** | measured |
| **a burst (passed within 30 ms)** | r40 / r150 (BURST) | 4 294 / 4 236 ms (A4); its 6–9 passed frames all land | — | **1 616 / 1 882 ms** (0.38 / 0.71 × the better of today's; L 1 622 / 1 810, 0.38 / 0.68 ×); none of them lands | measured |
| **a burst back** | model, 0.25 · 4 Tf | 0 · 3 Tf | — | 0.25 · **4** Tf as the trial raised a begun frame; 0 · 3 not raised (proposed) | model |
| **any gesture** | WebSocket | what is written cannot be overtaken | — | run-to-19 6 against 6 Tf; short jump 6 against 7 (4 Tf); not run (the rig's WebSocket pilot reached no session) | model |
| **server memory** | — | the asks in hand and the fill's ends (5 frames' worth of state); quinn's window up to 10 MB unsent (four owed 2.15 MB frames, 8.6 MB, fit) | as ships | the newest list (≤ the window, 24) and frames written or delivered under a round trip: ≤ 31 entries; unsent ≤ cwnd plus the frame begun: measured unbounded 7.0–9.6 MB against cwnd 232–758 kB, the bound holding it under cwnd | derived; unsent measured (one visit a link) |

Newest's column (ORDER-CLAIMS-CHECK-FIX's table, **model** server, **measured** page, ticks with 4 frames written ahead):
at the fast scroll's passed stops the list and a want's number wait 7 ticks with 4 frames written ahead, 13 and 8 with 2
and 1, where ships waits 4. On the large frames the proposed bound leaves about one frame begun ahead (2.08–2.20 MB frames
against cwnd 232–758 kB), so its operating point is the bracketed columns: passed stops 8–13 ticks, the last stop 4 → 2
(**model**). Newest waits 1 (2, 2) but leaves 3 never held. From rest — the common jump (**theory**: a reader who stops to read leaves nothing owed) —
newest makes the head wait 24 ticks against 1, since the page sends four asks at once and newest-first serves them
backwards. So the owner's rule with today's asks is not a candidate; with each request naming its view it becomes the
list's order.

Bytes up (**derived**, `list-every-gesture.md` §5): about 77 kbit/s at 60 Hz for a 24-frame window, about a fifth of the ACKs
of 20 Mbit/s down; a 512-frame window while it fills about 1 Mbit/s.

## 4 · Each loss: repaired or accepted, by name

1. **The opening re-dials (measured, r40: L 11 of 62, LR 4 of 36, R 8 of 36; A4, A\*-bound and B 0 of 160; no arm at
   r150).** The first dial's `ready` missed the page's 5 s deadline while the server pushed the opening's frames behind
   the accept (8 frames, 17.0 MB). L and LR sent the list on the dial (`?want=`); R opened today's way (its page key
   `{"askDepth": 1|2, "uncountPastAsks": true}`; `downloader.js` at `aedff3378` sends `openingWant()` only under
   `wantOnWire`, **read**) and re-dialled as often. So keeping today's opening is no repair. **Unrepaired, its cause
   open.** What the three arms share and A4, A\*-bound and B lack is a server that orders by the want (R and LR rank its
   streams above 0, the session's own streams' priority; L walks the want); the proposed server keeps that order, so
   the candidate the rows leave is the order, not the message (**theory**, untested). It **stands in the way** until a
   run explains it. Stopping test: step 2's and step 3's "any second dial in 60 visits a link".
2. **The small-frame jump at r150 (measured, 1.49 ×).** The bound alone under today's asks is slower too (938 ms, 1.18 ×), so
   it is the bound's: under `bbr-bound` cwnd read about 1.3 MB, 3.5 × the path's BDP, so about 0.5 s of unsent bytes wait
   ahead of the jumped frame (**theory**, `list-with-a-bound.md` §9; why the rank did not lift it is not explained).
   Not repaired here. It **stands in the way** until a run explains it or the owner accepts it; the controller the
   release takes (§5) changes cwnd and so this cell, which must be rerun under it. Candidate repair, untested: bound `U`
   by rtt × delivery rate rather than cwnd.
3. **The burst back at 4 Tf (model).** The trial's server raised a begun frame to each newer list's place. **Repair:** do
   not raise it (§1): it ties today in all 46 modelled configurations and removes code; it costs one more frame for nothing
   in a turn (0 → 1, 3 → 4, model). This answers the owner's open question *may a begun frame pause* with **no**, as the
   proposal's default (**model**: finishing or not raising ties or beats pausing in every case).
4. **Bytes up at a scroll inside held frames (measured, 280 B against 148–204).** **Accepted:** no wait moved (4.0–4.5 ms
   both), and on a 256 kbit/s upstream the list's flick costs 1.01 × (measured). If a phone's touch rate shows a cost: a list
   at most every 50 ms and always the last at the stop.
5. **Passed stops wait longer (model, 8–13 ticks against 4 at the bound's one or two frames ahead; 7 at four).**
   **Accepted:** a stop the reader passes is one the reader did not stay on; the last stop gains 4 → 2 (4 → 1 at four
   ahead).
6. **A frame dropped and renamed within a round trip (theory).** The server's skip of a frame delivered under a round trip
   ago would leave it owed. **Repair:** the re-send rule, about 15 lines, not built; a test pins it before step 3.
7. **The WebSocket (model, not run).** Ties at 4 Tf; no loss claimed. **Accepted** as a tie; the rig's WebSocket mode is owed.

## 5 · What it still depends on

* **The controller** (CONTROLLER-DECISION recommends `cubic-restart` for the release; the owner's call). Every list
  number above ran under `bbr-bound`, and the bound reads its cwnd. Under Cubic cwnd differs, so the deciding cells
  (r150 small-frame jump, BURST, RUN, FLICK) are owed a rerun under the controller the release takes; today's arm under
  `bbr` (S) and under `bbr-bound` (A4) tie within 0.84–1.00 × but r150 FLICK (1.36 ×), so the list's gains are not the
  controller's (**measured**).
* **Whether a begun frame may pause** (the owner's): the proposal says no (§4, loss 3); a "yes" brings back the raise
  and its loss.
* **The WebSocket path**: model only (§4, loss 7).
* **Old pages against a new server**: the server keeps `frame` and `stream_frames` beside `want`, so an old page is
  served as today (**theory**, read). **A new page against an old server**: `want` is a lab lever today
  (`planner.rs`, `#[cfg(feature = "lab-levers")]`), so the page must learn that the server takes it, else ask.
* **A phone**: every wait above as a reader's (the radio's round trip and idle promotion, paint, decode) and the list's
  rate at a phone's touch rate.

## 6 · Steps to adopt, each revertible, and the test that stops it

1. **The bound alone, under today's asks** (server only; quinn patch). Revert: one commit. *Stops it:* any of the
   bounded trial's cells over 1.10 × today under the release's controller; the r150 small-frame jump over today's.
2. **The server takes `want` beside asks and runs, out of the lab levers, and says so at the accept** (old pages
   unchanged). Revert: one commit; pages keep asking. *Stops it:* `ask-order.test.mjs` and the server's tests changed in
   any expectation; an old page's trace not identical to today's; any second dial in 60 visits a link (R re-dialled
   with today's page on a server ordering by the want: §4, loss 1).
3. **The page sends the whole list where the server says it takes one; the opening stays the dial's** (no repair of
   loss 1, whose cause is open: §4; the re-send rule, loss 6). Revert: the page's one switch, back to asks. *Stops it:* any second dial in 60 visits a link;
   the first picture over one RTT later than today's; a stop of RUN, FLICK or JUMPS not under 0.90 × today's; NORMAL
   or TURN-CLOCK over 1.05 × and 17 ms; a frame written twice; the same on a phone before it is the default there.
4. **Remove asks and runs** from page and server once no page in use sends them (§2's −142 / −117). Revert: one commit.
   *Stops it:* a page in use that still asks (a count of asks by session at the server, to be added with step 2).

Each step's test is read against the step before as well as against today: the r40 small-frame jump under the list (LR
248 ms) is 1.7 × the bound alone's (B 146 ms), a regression from step 1 that a test against today (1 144 ms) would pass.

LIST-IN-THE-PRODUCT-BRANCH builds only if this page, as its review leaves it, has no common gesture worse than today
and every loss repaired or accepted. As written, **losses 1 and 2 stand**, both unexplained:
that row should build steps 1–3 with loss 1's and loss 2's cells as its first tests, or wait for the owner to accept them.

## 7 · For the owner, in plain words

You asked whether the list has proven itself. By the rule we wrote before the race, it has not: on the one jump the rule
was decided by, every way of asking took the same second, and the list needed to be 10 % faster. Where readers outrun
the line — running, flicking, short jumps — the list showed the image you stop on about three times sooner and
downloaded far less you never saw; scrolling through images already loaded and turning back are unchanged. Your rule of
serving the newest request first, with today's requests, makes the usual jump wait 24 image-times instead of 1, so it
is only good when each request names the whole view, which is the list. Three things are worse with the list as tested:
on the short line about one opening in six restarted its connection, and as often in a test arm that already opened
today's way, so the cause is open: more likely the server's new ordering by the request, which the proposal keeps, than
how the test started; on the slow line a jump through small images took 1.2 s instead of 0.8 s, which comes from the
leash on what the server starts and is not yet explained; and, in a model only, a quick burst back on a very slow line
costs a frame, which not letting the server reshuffle an image it has started fixes and simplifies the code. The
proposal: adopt in four steps you can each undo, starting with the leash alone and ending with today's requests
removed, each stopped by a named test; the restarted openings and the small-image jump must each be explained, or accepted by
you, before the list is the default. On the short line most of the small-image gain is the leash's alone, which needs no
new messages, and with the list it is 1.7 times slower than with the leash alone; images the reader skims past wait a
little longer than first stated. None of this was on a phone, and the controller you choose for the release must be raced under it again.
