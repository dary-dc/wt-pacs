# Why a stream for each list was slower with its own list on time

*Decided here:* what a stream for each list (S) costs the reader when its own list is on time, against the list on one
stream (L). *Seen* (`docs/transport/evidence/list-a-stream-each.md` §3 on `claude/list-a-stream-each` at `07213739a6`):
FLICK r40 3 %, S's stop p50 1626 ms against L's 1515 (9 visits each); BURST c725 3 %, 3 of 8 S stops a frame late with no
hold, L 1 of 8. Labels: **read** (from logs or rows), **measured**, **derived**, **theory**. By the row's session,
2026-12-31.

## 1 · Rig, fixtures, what was added

The rig of `list-a-stream-each.md` §1, unchanged: `lab/want-message/against-today.mjs` on `claude/list-a-stream-each` at
`07213739a6`, `--release` server, flags `--congestion bbr-bound --initial-window-bytes 240000 --shallow-send-buffer`, one
relay a visit (`link_impair.py`, loss on the way up alone, `--loss 3`), `dbts_b1`'s 50 frame sizes padded to 2.08–2.20 MB
(`series.mjs`), one 4-core cloud container (server, static host on cores 0–2, relay on 3, Chromium unpinned). Arms `D`
(L, `?list=1`) and `DS` (S, `?list=streams`), one visit per invocation, the order alternated by round (D first on even
rounds), seed by round as the rig gives it. Two diagnostics, **not committed to the branch**
([`diagnostic.patch`](diagnostic.patch)): a `debug!` "frame begun" at each `send_frame` (frame, unsent bytes, cwnd, srtt,
lost so far) under `RUST_LOG=…,series_server::transport::link=debug`, and, with `UP_QUEUE_LOG` set, the relay writing a
line per client→server datagram (time, size). Raw: [`raw/`](raw/) (rows, each visit's begins and list reads, the relay's
drop, up and down-queue logs); readers `c.py`, `d.py`, `restart.py`, `first.py`, `ov.py`, `up2.py` beside this page (they
read `target/cause/` in the tree that ran them).

**Run** (**measured**, 2026-12-31 22:52–23:20 UTC): FLICK r40 3 %, rounds 0–11, D and DS each (24 visits); BURST c725 3 %,
rounds 2, 5, 7, 0, D and DS (8 visits, §4). Together with the 9 + 9 FLICK r40 3 % visits of the first run (rows `stream-each.jsonl`), 21 a arm.

## 2 · The three options, read

1. **Chance in the frame in hand — not the cause on r40** (**read**, 24 visits' begins). In every FLICK r40 visit of
   both arms the server was writing frame 15 when the stop's list (first 24) was read, and began frame 24 next, 292–563
   ms after that list; no visit began another frame first. The stop's frame was the same frame, begun at the same point,
   in both arms. *On BURST c725 it is the cause* (§4).
2. **The older lists' resends — not the cause** (**read**). S's lists were read in order, 16 ms apart, on time
   (`list read` lines); the delay is downstream of the read, in frame 24's delivery (§3).
3. **Chromium's stream credit or the 10 ms retry — not shown** (**read**): every S visit read 24 distinct lists at the
   page's 16 ms spacing, so no open waited a 10 ms retry long enough to move a list; rejected opens were not counted in
   the page (they leave nothing on the wire).

## 3 · The cause on r40: the down queue overflows after the idle, and a drop in the stop frame's tail costs a recovery

**Measured**, 42 visits (21 a arm; FLICK r40 3 %, both runs). The relay's r40 down queue holds 170 packets (246 840 B).
Before the flick the connection is idle ~4 s; the flick's first list restarts it with frame 15, and the server's first
flight then fills the queue: in L's visits that did not overflow, to 213–243 kB of 246.8 (2 to 23 packets short).

| | L (D) | S (DS) |
| --- | --- | --- |
| down queue overflowed between the flick and frame 24's end | 5 / 21 | 21 / 21 |
| a drop in frame 24's last 300 ms | 4 / 21 | 13 / 21 |
| stop over 1590 ms (one frame is 0.84 s; p50 of both ~1516) | 3 / 21 | 12 / 21 |

*A stop was late when and only when a down packet was lost in the stop frame's tail:* 15 of the 17 visits with a drop in
frame 24's last 300 ms were over 1590 ms (80–270 ms late), and none of the 25 without one (**measured**, both arms
pooled). Theory (QUIC loss recovery, RFC 9002 §6.1): a lost packet at a frame's end is declared lost about one srtt
(here 90–135 ms) plus 1/8 after it was sent, and the frame ends with its resend; drops earlier in the frame are repaired
while the rest is still being sent, which is why 74 drops in frame 24's first part cost nothing (DS 4) while 2 in its
tail cost 90 ms (DS 5, DS 11).

**The one visit** that shows it, round 8 (seed shared by the arms): **L** (D 8) sent 843 packets in the 400 ms after the
restart, the queue peaked at 238 kB, nothing dropped, frame 24 took 890 ms, stop 1519 ms. **S** (DS 8) sent 786, the queue
reached 246.8 kB and dropped 94 packets 491–564 ms after the restart and 43 more in frame 24's first part and 39 in its last
300 ms; frame 24 took 1110 ms, stop 1771 ms. Both began frame 24 next after 15 (467 and 487 ms after the stop's list).

*L pays it too:* D 7 and D 11 overflowed (315 and 260 drops after the restart, 31 and 14 in frame 24's tail): stops 1734
and 1787 ms. The cost is the controller's first flight after an idle on a 170-packet queue, which both carriers meet;
S meets it far more often.

**Why S overflows more — not explained** (**read**, what was ruled out): the server sent the same in the 400 ms after the
restart (S 578–858 packets, L 639–854), with the same cwnd/srtt at frame 15's begin (~20 Mbit/s in both, but in visits whose opening had
just lost: cwnd 61–197 kB), and no burstier at 2 ms (the most in any 2 ms: S 15–31, L 17–28). What differs on the wire is the
uplink: S's page sent 87–232 client→server datagrams of 29–42 B in those 400 ms against L's 56–71, and 6 against 2 in the
idle 400 ms before (round 6–11, the up log). That is consistent with the client acknowledging more often while lists open
streams, which changes when the server's window opens; it is not shown to be the cause. Seven S visits overflowed already
99–177 ms after the restart, no L visit before 408 ms.

## 4 · The cause on BURST c725: the frame begun just before the stop's list

**Read**, the begins (rounds 2, 5, 7, 0, both arms): a burst's stop is a frame late (~471 against ~297 ms) when the server
begins the frame after the one in hand a few ms *before* the burst's last list is read: round 2, L began frame 24 0.3 ms
before list 25 was read, S 13 ms before; each then wrote frame 24 whole (0.17 s at 103 Mbit/s) before 25. The begin's time
is set by the frame in hand draining under the shallow send buffer, the list's by the page's 30 ms spacing; which comes
first inside that window is chance, and no list was held. In all 8 visits (**read**): where the last begin before
list 25's read was 0.3–45 ms earlier (frame 23 or 24), the stop was a frame late (469–472 ms; L 3 of 4, S 4 of 4);
where it was 122 ms earlier (L, round 7), frame 25 began 52 ms after the read and the stop took 296 ms. Pooled with the
first run, L 4 of 12 late, S 7 of 12 (Fisher's exact, one-sided, p ≈ 0.21, **derived**); no list of these bursts was
held (`list read` 30 ms apart, as written).

## 5 · Verdict and scope

* **r40:** S's extra cost with its own list on time is **downlink loss at the relay's 170-packet queue**, from the first
  flight after the gesture's idle, when it hits the stop frame's tail; L has the same cost when it overflows (3 of 21), S
  overflowed in 21 of 21. **The carrier's code is not at fault** (it reads every list on time, the frame order is the
  same); it tips a queue that L fills to within 2–23 packets. Why it tips it is not explained (§3).
* **BURST c725:** **chance in the frame in hand** (option 1), the same in both arms; 3/8 against 1/8 was within it
  (Fisher's exact, one-sided, p ≈ 0.28), and the rerun's 4/4 against 3/4 too (pooled p ≈ 0.21, **derived**).
* **No fix on `claude/list-a-stream-each`.** The problem the reader pays is the first flight after an idle overflowing a
  170-packet queue, in either arm: appended as `RESTART-AFTER-IDLE-FIX` with its review (the standing rule).
* *Scope:* one relay in a container, loss up 3 %, r40 (20 Mbit/s, 20 ms one way, 170 packets of queue) and c725; `bbr-bound`
  only; Chromium headless; 21 visits a arm on r40, 8 on BURST. The overflow's share depends on the queue's depth and the
  controller; on c725 (725 ms of queue) none of the first run's 201 visits lost a packet down.

## For the owner, in plain words

You asked why a lane for each list was sometimes slower even when its own list arrived on time.

On the 20 Mbit/s test link, the server sits idle for a few seconds before a flick, then starts the next picture with a
burst that nearly fills the link's buffer: with one lane, within a few packets of full; with a lane for each list, over
it in every visit. Packets that overflow are lost, and if one of them is near the end of the picture the reader is
waiting for, the picture ends one round trip later, about a tenth of a second. That is all the difference was: the lane
for each list read every list on time, and one lane paid the same price in the three visits where it overflowed too.
I could not find why the lanes tip the buffer; the phone side sends more small acknowledgements then, which may be it.

On the cellular test link the slower bursts were luck: the server had just started one more old picture a few
milliseconds before the newest list arrived, in both versions alike.

So the lane for each list is not at fault, and nothing in it changes. The real fix is in the server's sending after a
pause, so it never overfills the buffer whichever lane is used; a row is added for it.
