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
sent for each byte needed**, x, is frame bytes written over the frame bytes the downloader took (its `arrivals`:
each frame once, a copy that lands after it is dropped). *Amended 2026-12-24 before the counted rows:* the protocol
first divided by the distinct frames written; a smoke visit (A, JUMP) wrote 21 distinct frames of which the
downloader took 17, so that ratio would hide frames written and never taken.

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

*Not run yet.*
