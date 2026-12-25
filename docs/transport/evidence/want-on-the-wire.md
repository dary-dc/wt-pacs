# Is the want on the wire as small in code as the messages proposal says, and what does it cost on the wire?

The messages proposal (`docs/design/protocol.md` on `claude/ideal-protocol`, PR 763) counted its candidate C, the
downloader's want put on the wire as one `want` message the server walks, by reading the code: about −130 / +25 lines in
the client and −90 / +50 in the server (its §5, *derived*, at `f893d7743`). Its §7 then withdrew C: a server that keeps
no memory of what it sent, walking a want that replaces the last, writes again what the last want had written and the
client had not yet received. This page builds C under a lab key and gives the team a count and a measurement in place
of those two derivations.

## The decision

*Decides:* whether C is as small in code as §5 says, and what it costs on the wire against today's messages, so the
team chooses the messages on a count, not a reading.

* **Lines within the margins on both sides, and C's bytes sent per byte needed within the page's bound:** C is as small
  as it says and costs nothing on the wire; the choice between it and today's messages is the team's, on messages up.
* **Lines within the margins, bytes over the bound:** C is small, but without the memory §7 refuses it sends frames
  twice on a moving window; the count stands and §7's withdrawal is confirmed by measurement.
* **Lines over the margins on either side:** C is not as small as §5 says; this count replaces §5's.

## Protocol (pre-registered 2026-12-24, by the session that runs it)

**What is built.** From `claude/release-v0` at `8d8f81d40`, on `claude/want-message-trial`. The server, under its
`lab-levers` feature only: a `want` message whose `order` is a list of inclusive ranges, descending when the first end
is the larger; the server walks it in order and serves every named frame in range, a frame out of range answered with
its own `frame_error`; a `want` replaces the last walk and ends a running list; `request_frame` is unchanged, served
before the walk and always answered with the frame. The server skips nothing it sent: no memory changes what it
sends (the proposal's §7 as MESSAGES-COMPLETE leaves it). The client, under the lab key `wantOnWire`: the downloader
sends the frames of its want that are neither held nor cached, in its order, as one `want`, whenever that list
changes other than by frames landing; the run and ask translation (`serveWant`'s runs and asks, `issueFill`) is not
used. No default changes: without the key and the feature, nothing differs.

**Counted.** Non-blank lines including comments, as §5 counts. *Added*: the diff's lines of product code under the key,
client and server apart, tests apart. *Would go*: the lines of today's run and ask translation that C leaves unused,
named function by function, client and server apart. **Margins**: on each side, C is as small as §5 says if its lines
added are at most 1.5 × §5's (client 37, server 75) and its lines that would go at least 2/3 of §5's (client 87,
server 60).

**The rig.** [`lab/want-message/`](../../../lab/want-message/README.md): the far jump's rig (`lab/far-jump/run.mjs`),
the product's viewer in headless Chromium under its default preset *nearby*, `series-server` built with
`lab-levers`, one `lab/scripts/link_impair.py` relay a visit. Two links, each way 20 Mbit/s, a 100 ms queue
(170 packets), no loss: **r40**, a round trip of 40 ms, and **r150**, 150 ms. Three cells, the far jump's own:
**JUMP** (frame 0 to 49, 0.5 s after the window is held), **RETURN** (the turn back: steps 1 to 30, 100 ms after
each is shown, then back to 3), **SCROLL** (steps 1 to 49 at the same pace). Arms **A** (today's messages) and **C**
(`?opts={"wantOnWire":true}`), interleaved by `lab/order.mjs` in each link and cell; 4 rounds, 48 visits.

**The fixture.** 50 frames at `dbts_b1`'s exact frame sizes (2.08–2.20 MB, `lab/transport-waste/sizes.json`), each a
16×16 HTJ2K codestream padded by COM segments (`lab/want-message/series.mjs`), its metadata stating `dbts_b1`'s
2560×3328 at 10 bits so the view's memory window is `dbts_b1`'s, 15 frames. *What it lacks:* the decode is trivial
and the groups are of one frame (the AV1 view's are 8), so a wait here is the link's and the downloader's, never a
reader's of `dbts_b1`; the cloud container's times are quoted only between interleaved arms.

**Measured, each visit.** The wait of each step (input to its frame shown); messages and bytes up, by kind (the
downloader's tally of what it sent, the 4 B length counted); the server's frames and frame bytes written in the
session and, of them, written more than once (a lab tally in the pipeline, logged at the session's end). **Bytes
sent for each byte needed**, x, is frame bytes written over the bytes of the distinct frames written. *Amended
2026-12-24 before the counted rows, and the amendment withdrawn after them:* it divided by the frame bytes the
downloader took (its `arrivals`), because a smoke visit (A, JUMP) wrote 21 distinct frames of which the downloader took
17. Those four were frames still on their way when the downloader's tally was read, one second after the last step
(at most `askDepth` asks), not frames never taken: the session's tally is read when it ends, later. So x is the
pre-registered ratio again; the other is kept in the summary as *x taken*, high in both arms by those frames.

**Predictions** (*theory*):

| | A, today | C, the want on the wire |
| --- | --- | --- |
| messages up, JUMP | one `request_frame` a missing frame, 4 at a time (about 15) | 1 |
| messages up, RETURN and SCROLL | about one a step past the window | about one a step past the window |
| x, JUMP | 1.00 | 1.00 |
| x, RETURN and SCROLL | at most 1.05 | **the page's bound**: at most 1 + rate × RTT / frame bytes, 1.05 at r40 and 1.17 at r150 (derived: 100 kB and 375 kB over 2.15 MB) (§7: "up to what the server writes in a round trip") |
| step wait, JUMP | | a tie with A, within ±10 % |
| step wait, RETURN and SCROLL | | not shorter than A's |

*What refutes each:* x of C over the bound in a cell's median refutes §7's bound (theory names the send window,
Chromium's credit of about 6 MiB, as what may hold written frames instead: up to about 3 frames a want, x toward 2 or
more); C's JUMP wait outside ±10 % of A's median refutes the tie; C sending more than one message on JUMP, or A
fewer than 8, refutes the message rows.

## Results

### The count (2026-12-24, at `c8e81b695`)

Non-blank lines, comments included, product code only; *added* is what the key's build adds, *would go* what C
leaves unused, named. The lab-only tallies that measure (the downloader's messages sent, +12 with the controller's
pass-through; the server's written tally, +28) are neither.

| | added | would go | §5 said | margins |
| --- | --- | --- | --- | --- |
| **client** | **46**: `sendWant` 16 and `ranges` 10 (`downloader.js`), three switches on the key 3; `want` 12 and the fill's arming split +3 (`frame-session.ts`); the message type 1; the lab key 1 | **142**: `serveWant`'s runs and asks 25, `fillHandlers` 26, `ask`'s hold and release 11, `forgetEnded` 10, `issueFill` 9, `addToFill` 7, `nextRun` 6, `runEnd` 6, `waitedOn` 5, `owes` 1, the state `asksInFlight`, `runs`, `ended` 5, the opening run in `connect` 5, three calls 3; `fillFrames` 17 and `endStream` 4 (`frame-session.ts`); two message types | +25, −130 | added ≤ 37: **over** (46); would go ≥ 87: within |
| **server** | **41**: the walk and its range 20, `Command::Want`, the walk's state, its call and the `want` arm 14 (`planner.rs`); the message 5 (`fod`); its reading 2 (`server.rs`) | **117**: `planner.rs` 88 (`Fill` and its impl 27, `fill_step` 15, `fill_range` 12, the list's handling in `next` 19, the lab lever `fill_resumes` and the fill's state 11, the `Fill` and `EndStream` commands and `Next::Fill` 4); the opening list, the messages read and the lever 11 (`server.rs`); `--fill-resumes-after-asks` 9 (`lab_levers.rs`); `StreamFrames`, `EndStream`, `EndSession` 9 (`fod`) | +50, −90 | added ≤ 75: within; would go ≥ 60: within |
| tests | 6 new (5 of the walk, 1 of the message), 67 lines; each mutated and seen to fail | 12 of `planner.rs`'s 21 tests at `8d8f81d40` built with `lab-levers` (16 without) name a list; 15 lines of `downloader.test.mjs` name `fillFrames`, `stream_frames` or `end_stream` | about 8 planner tests | |

Of the client's 46, the three switches and the key (4) would not be in a product C; 42 is still over 37. **Not built,
so not in the 46** (*read*): the opening want riding the dial (C here sends its first want after the session opens,
where today's first list rides the address); the keep part of the *wider* preset, which C leaves unserved here and
which times the link by a list's frames (`goodput`, set in `fillHandlers`), so it needs another timing; the WASM and
native clients. Of the server's 41, 9 are `cfg` lines a product would not have. **Not in the 117:** the fill reader
(`FillReader`, about 100 lines of `read_path.rs`, and its branch in the pipeline), which could go too if the walk
read every frame by name, as it does here (the tile reader); whether it should is the read path's question.

### The measurement (2026-12-24, the rows at `7fe5090c2`)

48 visits, 4 rounds of each link, cell and arm, at `3f6551917`, interleaved; none failed, none VOID (the relay's own
timing check). Two earlier starts were stopped and their rows set aside, not counted: the server's tally of a session
was read before that session had ended, so it was another visit's (the rig now reads it before the relay goes, up to
90 s). Medians of 4 (*measured*; [`lab/want-message/rows/counted.jsonl`](../../../lab/want-message/rows/counted.jsonl),
`python3 lab/want-message/summary.py lab/want-message/rows/counted.jsonl`):

| link | cell | arm | wait, ms | slowest step, ms | messages up | bytes up | x |
| --- | --- | --- | --- | --- | --- | --- | --- |
| r40 | JUMP | A | 1 460 (899–2 770) | | 6 | 222 | 1.000 |
| r40 | JUMP | C | 899 (896–2 197) | | 1 | 35 | 1.000 |
| r40 | RETURN | A | 12 205 | 1 086 | 20 | 740 | 1.000 |
| r40 | RETURN | C | 25 884 | 5 345 | 27 | 938 | **1.498** (1.461–1.534) |
| r40 | SCROLL | A | 26 524 | 854 | 35 | 1 295 | 1.000 |
| r40 | SCROLL | C | 48 848 | 5 328 | 35 | 1 225 | **1.505** (1.505–1.526) |
| r150 | JUMP | A | 3 466 (3 444–3 557) | | 8 | 296 | 1.000 |
| r150 | JUMP | C | 3 852 (3 252–4 248) | | 1 | 35 | 1.000 |
| r150 | RETURN | A | 13 782 | 2 772 | 20 | 740 | 1.000 |
| r150 | RETURN | C | 27 559 | 5 422 | 27 | 938 | **1.512** (1.461–1.534) |
| r150 | SCROLL | A | 26 922 | 3 270 | 35 | 1 295 | 1.000 |
| r150 | SCROLL | C | 49 939 | 5 558 | 35 | 1 225 | **1.525** (1.505–1.546) |

*Wait*: JUMP the jump's, RETURN and SCROLL the sum of their steps (RETURN's turn back to 3 found its frame held in
both arms, 21–24 ms). *Messages and bytes up*: sent from the first step to one second after the last. In C a RETURN
visit wrote 16–18 frames twice and a SCROLL visit 25–27; in A none, in any cell.

**Against the predictions.** x on JUMP 1.00 in both: holds. A's x on RETURN and SCROLL at most 1.05: holds (1.000).
**C's x within the page's bound (1.05 at r40, 1.17 at r150): refuted**, 1.46–1.55 in every visit on both links,
the same on both: what C writes again is not a round trip's bytes. The rows show it in bursts (*measured*): 66 of
C's 640 steps on RETURN and SCROLL took over 3 s (3.0–6.9 s; A's 10, all at r150, 3.0–3.4 s), and a visit's bytes
written twice over its steps over 3 s is 9.4–13.1 MB, about 5 frames, at both RTTs alike. What holds those frames
written, the server's send window (quinn's 10 MB) or Chromium's credit (about 6 MiB, `link-conditions.md` §9), is
not separated by these rows; the addendum's rerun bounds the first. The JUMP tie within ±10 %:
holds at r40 (C/A 0.62 on medians of a bimodal 899 ms or 2–2.8 s in both arms), misses at r150 (1.11; ranges
overlap, 3 252–4 248 against 3 444–3 557). C not faster on RETURN and SCROLL: holds, it took twice as long (C/A
2.0–2.1 and 1.84–1.86), its slowest step 5.3–5.6 s against A's 0.85–3.3 s. Messages: C sent one on JUMP (holds), but A sent 6 and 8 up to a second
after the jump, not 8 or more (refuted at r40: the rest of the window's asks go later); on RETURN C sent more than A
(27 against 20), on SCROLL the same (35), so C's one message a gesture is one message a step when the window moves.
Bytes up: tens of bytes a message in both (C's want 35 B here, with a few ranges; A's ask 37 B), under 1.3 kB a
visit, against 50–160 MB written.

**Verdict** (scope: this fixture, the two relay links, headless Chromium in one 4-core cloud container, the *nearby*
preset). On the count, C is as small as §5 says in the server (+41, −117) and in what it removes from the client
(−142), but not in what it adds to the client (+46 against at most 37), and it leaves unbuilt the opening want, the
*wider* preset's keep part and the WASM and native clients. On the wire, C as first built writes about half as many
bytes again on every moving window and doubles a scroll's wait. *Corrected 2026-12-24 by the addendum below:* that
was C's build, not its design. With the server's bytes ahead bounded and the frames already arriving left out of the
want (C+, 5 lines more in the client, none in the server), C wrote 1.000–1.010 × the bytes needed (medians; 3 frames
twice in 16 visits) and took A+'s time, within §7's bound in every cell: **the first outcome, and C lost to its
build; §7's withdrawal does not hold for C at its best.** Its cost is the send window's: on r150's scroll, today's
messages under the same window are 14 % slower than at quinn's 10 MB, and so is C+. Nothing in the product changes:
C and C+ are lab-only behind their key and feature.

**For the owner, in plain words.** We built the proposal's "send the whole want in one message" idea for real, behind
a switch nobody else sees, and measured it against what ships. In code it is roughly what the proposal said: it would
delete about 140 lines from the browser's downloader and about 120 from the server, while adding about 45 and 40 —
somewhat more on the browser side than promised, with some pieces still unbuilt. Our first build was clearly worse on
the network: each time the reader moved, the server sent again the images already on their way, so a scroll sent
about one and a half times the data and took about twice as long. That turned out to be our build, not the idea: when
the browser leaves out of each message the images already arriving, and the server is kept from running far ahead
of what the network carries, the idea sent each image once (at most 1 % extra) and was as fast as today's messages
under the same server setting, which costs about a seventh more time on the slower link's scroll. So the proposal's
reason for withdrawing the idea does not hold; whether to adopt it is the team's choice, on its code and on that
setting's cost. Today's messages stay until then.

## Addendum: C at its best (pre-registered 2026-12-24, by the session that runs it, before its runs)

*Decides:* whether C lost to its build, not its design (CLAUDE.md §Measurement: "re-check each loser once for losing to
its implementation"). The review of the run above named two things C at its best would have that this build lacks.

**What is added, nothing else.** Arm **C+** is C with both:

1. *The server's bytes ahead bounded* by the existing lab lever `--send-window-bytes` (`lab_levers.rs`: "the QUIC send
   window per connection, unacknowledged data held; quinn's own is 10 MB"), set per link to the smallest window that
   keeps the link busy: the rate times the round trip plus the peer's largest ack delay, 20 Mbit/s × (RTT + 25 ms):
   **162 500 B on r40, 437 500 B on r150** (*derived*; 25 ms is QUIC's default, RFC 9000 §18.2: "If this value is
   absent, a default of 25 milliseconds is assumed"). *Why this and not the other two levers* (*theory*): a window
   holds written data sent or not, and a fill frame's stream sends after every earlier one (`fill_priority` in
   `link.rs`), so the bytes written and unsent are about the window less what is in flight. Under
   `--send-window-follows-cwnd` that is about two of the largest frames (cwnd + 2 × 2.20 MB), and at one frame plus
   the link's BDP it is about one frame: in both a next frame's head waits written behind the current frame for most of
   its 0.88 s, and a want made then names it again. At rate × (RTT + 25 ms) it is about 25 ms of data.
2. *The client leaving out of the want the frames whose head has arrived*: the session keeps the set of frames whose
   envelope head is read and whose body is not, the downloader leaves them out of the ranges it sends, and the
   session keeps them owed, so they land as before (the server finishes every stream it wrote,
   `docs/adr/stream-shape.md`).

*Amended 2026-12-24 07:55 UTC, before the counted rows: the window on r150.* A smoke visit (SCROLL, r150, one each,
set aside) took A+ 4.2 × A's wait at 437 500 B: the derived window does not keep r150 busy here. One A+ SCROLL visit
a window, set aside ([`calibration.jsonl`](../../../lab/want-message/rows/calibration.jsonl), *measured*; A's
counted median 26.5 s on r40 and 26.9 s on r150): r40 at 162 500 B 27.3 s, 325 000 B 26.9 s, 650 000 B 26.7 s; r150
at 437 500 B 113.9 s, 875 000 B 89.4 s, 1 750 000 B 30.9 s, 2 575 000 B (one frame plus the BDP) 29.9 s. **The
windows run: 162 500 B on r40 (as derived) and 1 750 000 B on r150**, the smallest tried within about 15 % of A; the
cost left on r150 is A+'s to show, and C+ is read against A+. Why r150 needs four times its BDP is not known here.
The prediction for r150 moves with it (*theory*, the same reasoning): (1 750 000 + 187 500) of 2.15 MB, so x of C+
up to about 1.90 on r150, likely over §7's 1.17.

**Arms.** A, C (as above), **C+**, and **A+** (A under the same lever, so C+ is not credited for the lever). Cells
RETURN and SCROLL, links r40 and r150, 4 rounds, 64 visits, interleaved by `lab/order.mjs` in each link and cell; the
same rig, fixture and server build; the lever's arms reach a second server, the same binary with the flag, through the
same relay.

**Predictions** (*theory*):

* *C+'s x.* What C+ writes twice is at most one frame a want, and only a want made while a frame's head is written and
  not arrived: about the lever's bytes ahead plus a one-way delay's, (W + rate × RTT/2) of a 2.15 MB frame, 10 % on r40
  and 29 % on r150 of the wants, one want a step. So x of C+ about 1.00–1.10 on r40 and 1.00–1.30 on r150, against
  §7's bound 1.05 and 1.17; over the bound is possible at r150 by this theory, under it if a head mostly arrives before
  the next want. *Refuted* if C+'s x is over 1.10 on r40 or 1.30 on r150 in a cell's median.
* *A+'s x* 1.000, and A+'s wait within ±10 % of A's: the window keeps the link busy. *Refuted* by A+ slower than A by
  more than 10 % in a cell's median, which makes the lever a cost of its own and C+ is then read against A+.
* *C+'s wait* within ±10 % of A+'s, and its steps over 3 s no more than A+'s; C's as before.
* *Messages up:* C+ as C, one `want` each time the window moves.

**Verdict rule (the brief's).** C+'s x within §7's bound in every cell's median (1.05 on r40, 1.17 on r150): C lost to
its build, and the verdict and plain words above change to say so. Over it in any cell: §7's withdrawal stands, with C
at its best. Reported as above: x, waits, steps over 3 s, messages up; the count of the lines C+ adds over C.

### Results (2026-12-24, the rows at `259c87c85`)

64 visits, 4 rounds, at `6a8288600` (client) on the server build of the run above, interleaved; none failed, none VOID.
A first start was cut by the session after 22 visits: its round 0 is kept (the order of a round does not depend on
the rounds before it), round 1's six visits are set aside in
[`best-cut.jsonl`](../../../lab/want-message/rows/best-cut.jsonl), and rounds 1 to 3 ran again. Medians of 4
(*measured*; [`best.jsonl`](../../../lab/want-message/rows/best.jsonl),
`python3 lab/want-message/summary.py lab/want-message/rows/best.jsonl`); window 162 500 B on r40, 1 750 000 B on r150:

| link | cell | arm | wait, ms | slowest step, ms | steps over 3 s | messages up | x |
| --- | --- | --- | --- | --- | --- | --- | --- |
| r40 | RETURN | A | 12 118 | 1 160 | 0 | 20 | 1.000 |
| r40 | RETURN | A+ | 12 808 | 992 | 0 | 20 | 1.000 |
| r40 | RETURN | C | 25 594 | 5 360 | 3 | 27 | 1.461 (1.461–1.534) |
| r40 | RETURN | **C+** | 12 811 | 995 | 0 | 27 | **1.000** (1.000–1.000) |
| r40 | SCROLL | A | 26 518 | 856 | 0 | 35 | 1.000 |
| r40 | SCROLL | A+ | 27 308 | 990 | 0 | 35 | 1.000 |
| r40 | SCROLL | C | 49 196 | 5 524 | 5 | 35 | 1.515 (1.505–1.526) |
| r40 | SCROLL | **C+** | 27 319 | 996 | 0 | 35 | **1.000** (1.000–1.000) |
| r150 | RETURN | A | 14 150 | 2 734 | 0 | 20 | 1.000 |
| r150 | RETURN | A+ | 14 006 | 1 178 | 0 | 20 | 1.000 |
| r150 | RETURN | C | 27 372 | 5 177 | 3 | 27 | 1.476 (1.421–1.576) |
| r150 | RETURN | **C+** | 14 053 | 1 157 | 0 | 27 | **1.000** (1.000–1.032) |
| r150 | SCROLL | A | 26 792 | 3 114 | 2 | 35 | 1.000 |
| r150 | SCROLL | A+ | 30 670 | 1 230 | 0 | 35 | 1.000 |
| r150 | SCROLL | C | 49 394 | 5 648 | 5 | 35 | 1.515 (1.484–1.526) |
| r150 | SCROLL | **C+** | 32 202 | 1 796 | 0 | 35 | **1.010** (1.000–1.020) |

C+ wrote 3 frames twice in its 16 visits, all on r150 (2.2 MB each); C wrote 15–26 a visit, as in the first run.

**Against the predictions.** C+'s x within 1.10 on r40: holds (1.000). On r150 the amended prediction (up to about
1.90, likely over 1.17) is refuted on the good side: 1.000 and 1.010. By the theory a frame's head waited written
behind the current frame under a 1.75 MB window, and a want then named it again; the rows show almost none, so either
the heads went out sooner than the theory said or the arriving set caught them. The two changes ran together, so
these rows do not say which did the work. A+ within ±10 % of A: holds on three cells (0.99–1.06), refuted on r150's
SCROLL (1.145): there the window costs time of its own, and C+ is read against A+. C+ within ±10 % of A+: holds
(1.000–1.050), with no step over 3 s in any cell (A+ none either). Messages up: C+ as C (27 and 35), holds.

**The count of C+ over C** (non-blank lines, product code): +5 in the client's session (`arriving`, its two updates,
the fill's frames kept owed in `want`), one line changed in the downloader (the ranges left without the arriving
frames under `"lessArriving"`), none in the server; `ranges` lost one line, its direction check, which distinct frames
never reach. So C at its best adds 50 lines to the client (46 + 5 − 1) against §5's 25 and the margin's 37, and the same 41 to the
server.

**Verdict** (scope: as the run above; the window is a lab lever set per link by one calibration visit each, not a
product setting). C+'s x is within §7's bound in every cell's median: by the brief's rule, **C lost to its build**,
and the verdict and plain words above are corrected in place. Today's messages lost nothing here either: C+ ties A+
on every measure and A without the lever on three of four cells. What C at its best needs that the product lacks is a
send window near a round trip's bytes, which costs r150's scroll 14 % here, and why r150 needs four times its BDP is
not known.

**For the owner, in plain words.** The first build of the one-message idea wasted data, but the fault was in how we
built it, not in the idea. Fixed in two small ways, it sent each image once and was as fast as today's messages
under the same server setting. That setting, which keeps the server from running ahead, slowed the slower link's
scroll by about a seventh for both. Nothing changes in the product; the team now chooses between the two message
designs on their code and that setting, not on wasted data.


## Why today's messages land in fours on r150 (pre-registered 2026-12-25, by the session that runs it, before its runs)

*Found* (`docs/design/protocol-metrics.md` §7.4, measured on this page's rows): on r150, unheld (A), RETURN's steps past
the window come as a slow one of 1.5–3.4 s followed by three short ones; held (A+) and on r40 they come one by one. The
code read says the server writes asks one at a time at falling ranks and quinn sends the highest-ranked stream with
data first, so by rank alone they would land one by one.

**The decision.** Whether the cause is ours (the server's writes, the page's runs and asks) or the rig's (the relay's
queue, the browser), and so whether the list of indexes, unheld, inherits it.

* **Ours:** a fix row and its review are appended, the simplest form that gives one-by-one landing.
* **The rig's:** this section says which of the trial's r150 numbers stand.

**What each visit now records** (lab code only, `lab/want-message/run.mjs`; no product change): each frame's last
byte in the page (the downloader's own `stamps.lastByte`, epoch ms, read off each frame it or a decoder hands to the
view); the start of each step (epoch ms); each ask the server began writing, its frame and time (the server's existing
`ask written` debug line, `RUST_LOG=series_server::transport::link=debug`); the server's existing `session path` line
(sent, lost, congestion events, cwnd); every server→client datagram the relay dropped and its time (the relay's existing
`--drop-log`, its `CLOCK_MONOTONIC` made epoch by an anchor taken as the relay starts). The server writes no line at a
frame's last write: a fill's writes are not logged at all.

**Terms.** A *step past the window* is RETURN's step to frame 15–30. A *slow step* is one of them of at least 1.5 s; a
*four* is a slow step whose three next steps are each under 1.5 s. A step's *flight* runs from the server's `ask
written` for its frame (the last before the frame landed) to the frame's last byte in the page; *drops in flight* are
the relay's drops whose time lies in it; *overlap* is the number of other frames whose `ask written` lies in it. A
frame with no `ask written` before it landed was sent as a fill.

**The fours reproduced** (checked before any cause is named): A on r150 has a four in at least 3 of its 4 visits, the
median over its fours of the longest of the three steps after under 600 ms, and A+ on r150 fewer slow steps than A in
all. Otherwise no cause is named and the page says the fours did not come back.

**Candidates, what each predicts, what refutes each** (*theory*):

| | **L**, losses at the relay's 170-packet queue | **F**, the browser's per-stream flow control at 150 ms | **R**, an ask ending a run whose frames sit in quinn at fill rank |
| --- | --- | --- | --- |
| drops | in the flight of at least 80 % of slow steps; A+ fewer per visit than A | not needed: slow steps also in drop-free flights | not needed |
| server's lines | `lost` and `congestion_events` high in A, lower in A+ | `lost` may be 0 | a slow step's frame has no `ask written`: it went as a fill |
| landing | the slow frame lands about with the next three | the same | the same |
| refuted by | more than 20 % of slow steps with no drop in flight | no slow step in a drop-free flight, or at least 80 % of drop-free flights with overlap ≥ 1 under 1.5 s | at least 80 % of slow steps' frames with their own `ask written` |

Under L the queue that drops is the rig's and the rate that overfills it is the server's: L is named **ours** when A+,
whose only difference is the server's send window, has at most half A's drops per visit; otherwise the rig's.

**The run.** `claude/pace-in-fours`, the trial's rig as written (two links, 20 Mbit/s each way, 170-packet queue, no
loss; the 50-frame `dbts_b1`-sized fixture; headless Chromium; `series-server` with `lab-levers`; one cloud container
of 4 vCPUs, the server on cores 0–2, the relay on 3). RETURN only, arms A and A+ interleaved by `lab/order.mjs`, links
r150 and r40 in each round (A on r40 the control; A+ on r40 rides along and decides nothing), 4 rounds, 16 visits:
`ARMS=A,A+ CELLS=RETURN LINKS=r150,r40 RUNS=4 OUT=lab/want-message/rows/fours.jsonl`. Read by
`python3 lab/want-message/fours.py lab/want-message/rows/fours.jsonl`. Two smoke visits (A, A+ on r150) checked the
records and are not counted. *What it lacks*, as the trial's: a trivial decode, one-frame groups, and a cloud
container's times, quoted only between interleaved arms.

### Results (2026-12-25, the rows at `2e77798b4`)

16 visits, 4 rounds, at `6fb61c4c1` (the protocol above pushed before them), interleaved; none failed, none VOID.
[`fours.jsonl`](../../../lab/want-message/rows/fours.jsonl), `python3 lab/want-message/fours.py
lab/want-message/rows/fours.jsonl` (*measured*):

| link | arm | slow steps | fours (visits) | longest of the three after, median | drops a visit, median | `lost`, median | drops a second during the steps |
| --- | --- | --- | --- | --- | --- | --- | --- |
| r150 | A | 8 | 5 (4 of 4) | 651 ms | 67 710 | 67 251 | 2 232–2 585 |
| r150 | A+ | 0 | 0 | | 31 822 | 31 389 | 843–978 |
| r40 | A | 0 | 0 | | 0 | 0 | 0 |
| r40 | A+ | 0 | 0 | | 0 | 0 | 0 |

**The fours reproduced? Two of three tests hold, one misses:** A has a four in each of its 4 visits and A+ no slow
step, but the longest of the three steps after a four is a median 651 ms, over the 600 ms set above (the trial's 314
ms over 16 visits of RETURN and SCROLL; here 5 fours, RETURN only). **By the rule above, no cause is named.** What the
rows show without naming one (*measured*, read from the visits' records):

* **R is refuted on its own test:** each of the 8 slow steps' frames had its own `ask written`, 0.96–0.97 s before
  the step began for frame 15 and 1.3–2.5 s before for the others; none went as a fill.
* **The pattern is not landing out of order.** On every link and arm the frames 15–30 land in their order (one pair
  of 60 reversed, in A on r150), a median 0.89 s apart on A r150 and r40 and 0.97 s on A+ r150. The slow step is the
  first of four frames asked together: in A the downloader's four asks for 15–18 are written within 0.31 s, 0.97 s
  before the step to 15, and frame 15 lands 3.2–3.4 s after its ask, the other three within the next 0.9–1.5 s; in A+
  the same ask lands alone, 1.2–1.6 s after it. Four frames are 3.44 s of the link (derived): **in A the reader's frame
  shares the link with the three asked after it, against their ranks.**
* **L's test holds but cannot separate:** every slow step's flight has drops (8 of 8), as every flight on r150 does:
  A drops 2 200–2 600 datagrams a second during the steps against about 1 700 the link carries (derived: 20 Mbit/s
  over 1 452 B), so about three of five sent are dropped; A+ about 900 a second. A+ has 0.47 of A's drops a visit, the
  half that names L *ours* above.
* **F is not tested:** r150 has no drop-free flight in either arm. On r40, where no datagram drops, all 64 of A's
  flights have four asks in quinn at once and land in order, 0.89 s apart: ranks hold there without loss.

**Theory, not measured here:** with about three in five datagrams dropped, the reader's stream spends most of its
time waiting for its lost data to be declared lost, holding no data to send; quinn then sends the next stream that
has some, the next ask's. Its last packets need several rounds of loss and recovery, so it finishes about when the
three behind it do. The drops are the server's: `bbr` sends about twice what a 150 ms path holds
([`../design.md`](../design.md) §Open, `bbr` against `bbr-bound`). What would separate L from F is the same visit
without the drops: four asks in quinn at once on r150, no datagram dropped.

**Verdict** (scope: the trial's rig, one 4-vCPU cloud container, the 50-frame padded fixture, RETURN, 20 Mbit/s with
a 170-packet tail-drop queue, Chromium headless). The fours came back short of the pre-registered bound, so no cause
is named; R is out; L fits every row and F is untested. What stands of the trial's r150 numbers: its A and A+ waits as
measured under `bbr`'s drops, which A+'s window halves; nothing in them is yet the reader's on a path that drops less.
The list of indexes, unheld, writes asks the same way and would meet the same sharing under the same drops (theory).
Next: the same visits under `--congestion bbr-bound` beside `bbr`, on r150, which takes the drops away without
touching ranks: one-by-one landing there names L and the server's controller as the cause; fours there name F.

**For the owner, in plain words.** On the slower link the viewer asks for four images at once, and the first one,
the one the reader is waiting for, should come first. It does not: it arrives with the other three, about two and a
half seconds late. We ruled out one suspect (the images were all properly asked for). The likely cause is that our
server sends about twice as fast as the test link can carry, so more than half its packets are thrown away, and while
the first image waits for its lost pieces to be resent, the link carries pieces of the other three. On the faster
link, where nothing is thrown away, the images arrive one by one as intended. The test fell just short of the bar we
set in advance for calling the pattern reproduced, so this is not yet a finding; the next run, with the server's
gentler sending setting, would settle it.

## Under `bbr-bound`: do the drops make the fours? (pre-registered 2026-12-25, by the session that runs it, before its runs)

**The decision.** §Why left two causes standing for the fours on r150: **L**, the drops `bbr` makes at the relay's
queue (then the server's controller is the cause, and `--congestion bbr-bound`, already built, removes them with no
new code), and **F**, the browser's per-stream flow control at 150 ms (fours with no drop).

* **L:** this section adds to the owner's open `bbr` against `bbr-bound` question ([`../design.md`](../design.md)
  §Open) the fours `bbr` makes and `bbr-bound` does not; no further row (the default is the owner's).
* **F:** a row is appended reading Chromium's per-stream receive window, and its fix row.

**The arm added** (lab code only, `lab/want-message/run.mjs`): `A-bound`, today's messages unheld (A) served by a
third `series-server`, the same binary, started with `--congestion bbr-bound` and no other flag. A and A+ as before.

**Terms** as §Why's: frames 15–30's steps, a *slow step* at least 1.5 s, a *four* a slow step whose three next steps
are each under 1.5 s, *drops* the relay's server→client drops a visit. SCROLL's steps 15–30 are read by the same terms
(its path passes frames 15–30 one by one as RETURN's does). *The reader's frame lands first* in a visit when its step
to frame 15 is under 1.5 s.

**Gate: the fours reproduced on A under `bbr`**, by §Why's terms: a four on RETURN in at least 3 of A's 4 visits.
The median of the longest of the three steps after a four is reported against 600 ms and does not gate. Not
reproduced: no cause is named.

**Predictions** (*theory*), on r150, each read per cell:

| | `A-bound`'s drops a visit, median | `A-bound`'s fours | the reader's frame |
| --- | --- | --- | --- |
| **L** | under a tenth of A's | a four in at most 1 of 4 visits | lands first in at least 3 of 4 visits |
| **F** | under a tenth of A's | a four in at least 3 of 4 visits | lands with the three after it |

* **L is refuted** when `A-bound`'s drops are under a tenth of A's and it has a four in at least 3 of 4 RETURN visits.
* **F is refuted** when `A-bound`'s drops are under a tenth of A's and it has a four in at most 1 of 4 RETURN visits.
* **Neither is tested** when `A-bound`'s drops are not under a tenth of A's: the page says so and names no cause.
  2 of 4 visits with a four: undecided. RETURN decides; SCROLL is reported beside it and decides nothing.

**The run.** `claude/pace-in-fours-controller`, the trial's rig as written (20 Mbit/s each way, 170-packet tail-drop
queue, no loss; the 50-frame `dbts_b1`-sized fixture; headless Chromium; `series-server` with `lab-levers`; one cloud
container of 4 vCPUs, the servers on cores 0–2, the relay on 3). Arms A, `A-bound`, A+ interleaved by `lab/order.mjs`
(three units: a Williams square with its mirrors, period 6, so 4 rounds are near balance, not at it), cells RETURN
and SCROLL, link r150, 4 rounds, 24 visits: `ARMS=A,A-bound,A+ CELLS=RETURN,SCROLL LINKS=r150 RUNS=4
OUT=lab/want-message/rows/bound.jsonl`. Read by `python3 lab/want-message/fours.py lab/want-message/rows/bound.jsonl`.
Smoke visits are not counted. *What it lacks*, as the trial's: a trivial decode, one-frame groups, a cloud
container's times, quoted only between interleaved arms.

### Results (2026-12-25, the rows at `85ccf93a7`)

24 visits, 4 rounds, at `867effb23` (the protocol above pushed before them), interleaved; none failed. Two VOID by the
relay's self-timing (p99 over 1 ms): A+ RETURN round 0, which holds 11 of A+ RETURN's 12 slow steps (without it: 1 slow
step, the one four, 1 of 3 visits), and A SCROLL round 2, its one visit with the reader's frame first (without it: 0
of 3). Kept in the table; neither is in the comparison that decides (A against `A-bound` on RETURN). [`bound.jsonl`](../../../lab/want-message/rows/bound.jsonl), `python3
lab/want-message/fours.py lab/want-message/rows/bound.jsonl` (*measured*, r150):

| cell | arm | slow steps | fours (visits) | longest of the three after, median | drops a visit, median | reader's frame first (visits) | step to frame 15, ms | steps 15–30 summed, median |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RETURN | A | 10 | 6 (4 of 4) | 973 ms | 91 455 | 0 of 4 | 1 886–2 223 | 13.9 s |
| RETURN | `A-bound` | 0 | 0 (0 of 4) | | 2 855 (0.031 of A's) | 4 of 4 | 4–282 | 12.0 s |
| RETURN | A+ | 12 | 1 (1 of 4) | 957 ms | 41 385 | 4 of 4 | 354–1 173 | 14.6 s |
| SCROLL | A | 8 | 6 (4 of 4) | 704 ms | 148 651 | 1 of 4 | 1 453–2 598 | 13.7 s |
| SCROLL | `A-bound` | 0 | 0 (0 of 4) | | 4 333 (0.029 of A's) | 4 of 4 | 239–418 | 12.2 s |
| SCROLL | A+ | 1 | 1 (1 of 4) | 1 016 ms | 59 679 | 4 of 4 | 369–833 | 14.2 s |

* **The gate holds:** A has a four on RETURN in 4 of 4 visits. The median of the longest step after a four is 973 ms,
  over 600 ms (reported, not gating).
* **L holds, F is refuted, on RETURN:** `A-bound`'s drops are 0.031 of A's (under a tenth), it has no four in any
  visit, and the reader's frame lands first in 4 of 4: frame 15's flight, from its ask written to its last byte, 966–1 246
  ms against A's 2 848–3 187. Of `A-bound`'s 64 RETURN flights, the 4 with no drop and another ask in quinn all land
  under 1.5 s. SCROLL agrees (decides nothing).
* A+ halves A's drops and lands the reader's frame first; its slow steps, each with drops in its flight, sit almost
  all in its VOID visit. `A-bound` has none. Its fills match A's (14.2–14.3 s against 14.3–14.4 s, A+ 18.9–19.7 s).

**Verdict** (scope: the trial's rig, one 4-vCPU cloud container, the 50-frame padded fixture, RETURN and SCROLL,
r150 only, 20 Mbit/s with a 170-packet tail-drop queue, no random loss, Chromium headless; times quoted only between
these interleaved arms). **The fours are `bbr`'s drops (L), the server's controller, not the browser (F refuted):**
served by `bbr-bound`, the same messages, the same ranks and the same browser land the reader's frame first, with
about a thirtieth of the drops and the steps past the window 14 % shorter summed. What this adds to `bbr` against
`bbr-bound` ([`../design.md`](../design.md) §Open): on r150, `bbr`'s excess also costs the reader the frame they
asked for, 2–3 s late in every visit; `bbr-bound` removes it with no new code. Not shown: any link but r150, any
loss but the queue's, a phone, real decode. The choice stays the owner's; no further row.

**For the owner, in plain words.** We asked why, on the slower test link, the image the reader asked for arrives
together with the next three instead of first. We ran the same visits with the server's gentler sending setting
(`bbr-bound`) beside today's. With today's setting the server throws away about ninety thousand packets a visit and
the asked-for image is two to three seconds late every time; with the gentler one it loses about three thousand, and
the asked-for image comes first every time, in about a second. So the cause is our server sending too fast, not the
browser. The fix already exists: it is the `bbr-bound` choice you have open. This is one more reason for it, measured
on one test link in a cloud machine, not on a phone or a real network.
