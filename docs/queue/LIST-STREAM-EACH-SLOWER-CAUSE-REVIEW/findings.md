# Review of `docs/queue/LIST-STREAM-EACH-SLOWER-CAUSE/page.md` (ledger ead627c991)

Blind, by a session that wrote none of it, 2026-12-31/2027-01-01. Labels: **read** (from the rows and logs), **measured**.
**Verdict: holds.** No blocker; minors m1–m7 below, to be gathered by the row that collects minors (no fix row for them).

## 1 · Recomputed from the rows, by readers of my own (**read**)

`table.py` (rows), `restart.py` (the relay's queue, drop and up logs, the server's begins), beside this file; inputs the
page's `raw/` and `stream-each.jsonl` at `07213739a6`. FLICK r40 3 %, 21 visits a arm:

| | L (D) | S (DS) | page |
| --- | --- | --- | --- |
| down queue overflowed, gesture to frame 24's end | 5 / 21 | 21 / 21 | same |
| a drop in frame 24's last 300 ms | 4 / 21 | 13 / 21 | same |
| stop over 1590 ms | 3 / 21 | 12 / 21 | same |
| late with a tail drop / late without | 15 / 17, 0 / 25 (pooled) | | same |

Also as written: frame 15 in hand at the stop's list and frame 24 begun next, 292–563 ms after it, in all 24 visits; the
server's packets in the 400 ms after the restart (S 578–858, L 639–854); L's peaks without overflow 213.4–243.9 kB (2 to 23
packets short); up datagrams in those 400 ms (S 87–232, L 56–71; 6 against 2 before); seven S visits overflowing 99–177 ms
after the restart, no L visit before 408 ms; D 7 and D 11's 315 and 260 drops; §4's begins before list 25's read (L 3 of 4
late, S 4 of 4, D 7 at 122 ms on time); Fisher one-sided p 0.285 and 0.207.

## 2 · Reproduced on one visit (**measured**, 2026-12-31 23:55 – 2027-01-01 00:10 UTC)

Rig as the page names: `claude/list-a-stream-each` at `07213739a6` plus `diagnostic.patch`, `--release`,
`against-today.mjs` with `LOSS=3`, one visit an invocation, FLICK r40, rounds 8 (D then DS) and 9 (DS then D), the seed by
round; one 4-core cloud container, Chromium headless; `dbts_b1` padded (`series.mjs`). Raw: [`raw/`](raw/), `visits.py`.

| visit | stop ms | frame 24 ms | sent, 150 ms after restart | overflow (first, drops in 1 s) | drops in frame 24's tail |
| --- | --- | --- | --- | --- | --- |
| D 8 | 1516 | 891 | 381 | none (peak 184 kB) | 0 |
| DS 8 | 1544 | 917 | 425 | 144 ms, 247 | 4, 220–261 ms before the on-time end |
| DS 9 | **1608** | 981 | 424 | 132 ms, 554 | 27, 94–167 ms before it |
| D 9 | 1521 | 891 | 380 | none (peak 187 kB) | 0 |

DS 9 is the page's cause on one visit: the first flight after the idle overflows the 170-packet down queue with a stream
each and not with one, drops land in the stop frame's tail and the stop is 87 ms later than L's. Frame 15 was in hand and
frame 24 begun next in all four. Scope: two rounds, one container, r40 only.

## 3 · Minors

* **m1** "idle ~4 s" (§3, and RESTART-AFTER-IDLE-FIX's brief): the down link's gap before the restart is 2.7–3.2 s in all 24
  raw visits and 3.09 s in mine.
* **m2** "late when and only when a down packet was lost in the stop frame's tail": the rows show *only when* (0 of 25) and
  15 of 17 *when*. The two on time (DS 4, D 10), and my DS 8, had their tail drops 220–272 ms before the frame's on-time end;
  the late ones 0–232 ms. The line wants "only when; in 15 of 17 when".
* **m3** "74 drops in frame 24's first part cost nothing (DS 4) while 2 in its tail cost 90 ms (DS 5, DS 11)": DS 4 had 2
  tail drops too, and DS 11 also 74 in the first part. DS 7 (38 early, 0 in the tail, on time) against DS 5 (2 and 2, 91 ms
  late) makes the point.
* **m4** "the server sent the same in the 400 ms after the restart": true over 400 ms, not over the first 150. There the
  full-window visits sent S 423–428 packets against L 393–418 (mine: 424–425 against 380–381), about the 2–23 packets L
  leaves free. It narrows *why S overflows* to the flight's first 150 ms, which fits the page's hypothesis of the client's
  more frequent acknowledgements; not shown to be the cause. RESTART-AFTER-IDLE-FIX's check (no overflow in the 400 ms
  after the restart) covers it.
* **m5** Option 3's "every S visit read 24 distinct lists at the page's 16 ms spacing": the server read 16 to 20 of the 20
  lists sent after the gesture (gaps 7–155 ms), L 20 of 20. The stop's list was read 20–21 ms after it was sent except DS 6
  (81) and DS 11 (158); L had three such (D 2, D 7, D 10: 132–186). None moved frame 24's begin (frame 15 was still in
  hand), so the conclusion stands; the sentence does not.
* **m6** §4: S's round-2 begin before list 25's read is 16.9 ms by my reader (the page: 13). On the last burst (list 30)
  D 2 and DS 7 were late with the last begin 173 ms before the read, because the older frame 29 was begun 0.7–0.8 ms
  *after* the list's read line; the rule wants "within about a millisecond after, or up to 45 ms before". Both arms alike.
* **m7** §5 "L has the same cost when it overflows (3 of 21)": L overflowed in 5 of 21 and was late in 3. §3's round 8:
  91 drops 491–565 ms after the restart by my reader, the page 94.

## For the owner, in plain words

I checked the explanation for why a lane for each list was sometimes slower on the 20 Mbit/s test link, without having
written it. Every count on the page comes out the same when I count again from its recordings. I also ran the test
again myself, two rounds of each version. In one round the lane-for-each-list version overflowed the link's buffer
right after the pause and lost packets near the end of the picture the reader was waiting for. That picture arrived
about a tenth of a second late, just as the page says. The one-lane version did not overflow in either round. So the
explanation holds. A few sentences on the page overstate or miscount small things, and none of them changes the
conclusion. One thing is worth knowing for the fix that follows: the lane-for-each-list version's burst is slightly
larger in its first 150 milliseconds. That is enough to tip a buffer the one-lane version already fills almost to the
top.
