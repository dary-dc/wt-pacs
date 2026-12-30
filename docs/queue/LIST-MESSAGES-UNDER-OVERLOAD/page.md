# The list's messages under overload

2026-12-30, LIST-MESSAGES-UNDER-OVERLOAD. Read on `claude/ordered-list` at `36a13101a6` and `claude/release-v0`; spec `LIST-DESIGN/page.md` draft 5, §3 and §4.
*Question, one:* under overload, what do the list's messages cost against today's, and what is the least rule that keeps that harmless? *Decides:* the spec's §3 *When a list is sent*, and what ORDERED-LIST-LIMITS-BUILD builds.
Labels: **read** (in code), **counted** (from kept rows), **measured** (a probe run here), **derived**, **theory**.

**Answer.** How often the page sends is not the problem, and the page needs no cap. A list commits the server to no work, where each of today's asks commits it to one frame. One fault was found in the server: when more than eight messages are waiting, it writes from a list that is not the newest. **The one rule proposed is for the server: before each write it reads every waiting message and keeps only the newest list.** That is four lines in `planner.rs`, and nothing changes on the wire or in the page.

## 1 · When a message is sent, and what it costs the server (read)

| | today (`claude/release-v0`) | the list (`claude/ordered-list`) |
| --- | --- | --- |
| when | an ask (`request_frame`, 37 B with its 4 B length) per frame wanted and not owed, at most four asks in flight; a new ask waits for one to land. A fill (`stream_frames`) at the opening and for runs | one `want` each time the frames wanted or their order change (`downloader.js` `sendList`: it returns if the list equals the one sent, less what landed). Nothing for a landing. 35 to 139 B, 24 B at most a range |
| what the server does with one | parse it, and it **commits one frame**: one read from disk (a 2 MB frame in `dbts_b1`), and that frame written whole and encrypted. Each ask is served whatever the reader does next (LIST-TWO-GAINS §5) | parse it and replace the list (`planner.rs` `list_frames`: one `Vec<bool>` the length of the series, one `Vec` of its frames). **Nothing is written because of a message** (spec §4, rule 1). No disk, no frame bytes started. Frames are paced by L and the link alone |
| measured cost of one, server CPU | – | **1.0 to 2.0 µs** to decode and expand a 5-range, 38-frame list of a 2 000-frame series, 3 runs of 200 000, release build, this container's 4 cores (`probe.diff` `one_list_costs`). This is a container time: it is quoted only as an order of size |

So the *number of messages* and the *work each one commits* move in opposite directions. The list can send more messages than today, but none of them commits a frame. The frames the server reads and writes per second stay what L and the link allow, whatever the reader does.

## 2 · Messages and bytes per gesture (counted)

From the kept rows `lab/want-message/rows/fixed-tip-{gestures,small,opening}.jsonl` on `claude/list-losses-traced`, field `up` (every client→server message with its bytes), counted from the first step on; script `up.py`, full table `messages.txt`. Fixtures: `dbts_b1`, 50 frames of about 2.1 MB, D = 15; SMALL, 600 frames of 50 000 B. Links r40, r150 (20 Mbit/s, 40 and 150 ms round trip) and c725 (103 Mbit/s, 725 ms buffer). 3 to 6 visits a cell, 9 to 12 for SMALL, 42 to 60 for the opening. The gestures are the rig's own (`run.mjs`), not a finger's. The build is `claude/list-in-the-product`'s fixed tip, and it sends on the same rule as `sendList` (read). T is today, L the list. The counts did not vary between visits: the min–max range is one value in almost every cell.

| gesture | today, messages (bytes) r40 / r150 / c725 | the list, messages (bytes) r40 / r150 / c725 | the list's densest, per 16 ms / 100 ms |
| --- | --- | --- | --- |
| NORMAL, 12 steps | 6 (222) / 5 (185) / 8 (296) | 8 (280) all three | 1 / 1 |
| RUN | 14 (518) / 14 / 20 (740) | 20 (1 012–1 060; 700 on c725) | 1 / 1 |
| FLICK, about 310 ms | 10 (370) / 10 / 16 (592) | **20** (1 128–1 132) | **2 / 7** |
| JUMPS, 3 | 16 (592) / 16 / 20 (740) | **3** (329–385) | 1 / 1 |
| TURN-CLOCK | 9 (333) / 9 / 20 (740) | **27** (1 417–1 457; 20 on c725) | 1 / 1 |
| BURST, 6 | 21 (777) / 21 / 26 (962) | 26 (1 062–1 086) | 1 / 4 |
| SMALL, 16 steps over 600 frames | 493–544 (18.7–21.2 kB) / 542 / 294 | **1** (36 B) | – |
| the opening, a jump | 6 (222) / 6 / 11 (407) | **1** (35 B) | – |

* **The list sends at most one message per step of the reader, and at most two per painted frame** (counted). The number follows the reader's hand, never the link or the server. Today's asks follow the frames: on small frames today sends about 500 messages where the list sends one.
* **Upstream bytes stay small** (derived). The worst case is a flick: 1.1 kB in 310 ms, about 3.6 kB/s. At 20 Mbit/s downstream, the ACKs alone, at one for each two 1 200 B packets of about 50 B, are about 50 kB/s. So the lists add under a tenth of what the uplink already carries for the ACKs (theory: the ACK rate is QUIC's default, not counted here).

## 3 · Under each overload: what waits behind what, and is a stale list ever acted on?

**A server short of CPU (theory, read).** Messages wait in the session's channel (`server.rs`, capacity `ASKS_AHEAD` = 8) and then in the control stream. Each one costs about a microsecond (§1), and a newer list makes every older one useless. Today's asks each cost a frame of encryption: theory says about 1 to 2 ms for 2 MB at 1 to 2 GB/s per core. That is about a thousand lists' worth. A server short of CPU is relieved by the list, not loaded by it.

**A server short of disk: one fault (read, then measured).** `Planner::decide` reads waiting messages only while `asks_ahead() < ASKS_AHEAD`, and `asks_ahead` counts a list as an ask. It then writes the first unwritten frame of the last list it read. While `pipeline.serve` awaits a slow disk read, the lists keep arriving. With more than eight waiting, the next write comes from a list that is not the newest. **Probe** (`probe.diff` `twenty_lists_waiting`): twenty lists waiting, list k naming frames 5k to 5k+4. The first three writes are frames **35, 75, 95**: lists 8 and 16, then the newest. Each stale write puts one whole frame ahead of the wanted one. For a 2 MB frame that is about 0.84 s at 20 Mbit/s (derived). It happens when a serve takes longer than eight list gaps, about 125 ms during the rig's flick (16 ms apart). That means reading 2 MB at under about 17 MB/s, which is plausible for a disk shared by many sessions (theory, not measured on a disk). Under the shallow buffer, while the loop waits for room it takes every message into hand (`steps`, `select!`), so the fault needs a slow serve, not a slow link (read).
**With the fix** (same probe, `planner.rs`: a list is not counted in `asks_ahead`, and a list taken into hand drops any list already there), the first write is **95**, from the newest list. All 222 of the server's library tests pass (measured).

**Many sessions at once (derived).** The lists scale with readers' hands: at most about 65 a second per session during a flick (20 in 310 ms), and that only while a finger moves. A thousand sessions all flicking at once would be 65 000 lists a second, about 0.07 to 0.13 of one core at §1's cost. The same thousand sessions today keep up to four frames each committed in flight.

**A congested or lossy uplink (theory).** All messages share one reliable, ordered control stream, today's asks too. If a packet carrying list k is lost, every later list waits for its recovery: about 9/8 of a round trip when later packets are acknowledged, or a probe timeout when not. Meanwhile the server goes on from the older list it holds. Under the shallow buffer, that is at most the frame being written plus L, one frame at 20 Mbit/s with 2 MB frames. Today has the same wait for the same loss, and four committed asks besides. The list adds no new wait, and it sends more messages only on flicks and turns (20 against 10, 27 against 9), when a loss among them is a little more likely to fall in the last round trip.

**A long round trip (theory).** Nothing on the page waits for an answer. A list in flight older than the newest is replaced when the newest arrives, and the server never acts on a list it has not received yet. The only staleness is the one-way delay itself, the same for today's asks.

**Is a stale list ever acted on?** Yes, in two cases. The first is the fault above, which the fix removes. The second is any list overtaken in the network, which no rule removes: the server can act only on what has reached it.

## 4 · The ways, side by side

The delay is the most it adds at a jump, which falls on the gesture's last list. Round trips: r40 40 ms, r150 150 ms. On c725, 26 ms empty and 0.52 to 0.62 s with Cubic filling its buffer (the pilot of `list-under-cubic.md`).

| way | messages in the rig's flick (r40 / r150 / c725) | delay added at a jump, r40 / r150 / c725 | needs back from the server | code | fixes §3's fault |
| --- | --- | --- | --- | --- | --- |
| **nothing** (as built) | 20 / 20 / 20 | 0 | nothing | 0 | no |
| **one list in flight**, the newest replacing the one waiting | about 8 / 3 / 1–2 (one per round trip, derived) | up to one round trip: **40 / 150 / 520–620 ms** | **a new message**: the page has no acknowledgement of its stream bytes to read (`frame-session.ts` reads none; that the WebTransport API offers none is theory, not sourced here). So "in flight" needs the server to answer each list | page: a slot and a waiting list; server and `ts/`: a new message; the WebSocket too | yes, by starving the server of lists |
| **a cap of k in flight** | 20 for k ≥ 7 on r40; fewer at r150 and c725 | 0 below k per round trip; above it, as one in flight | the same new message | as above, plus k | partly |
| **at most one per painted frame** (16 ms) | about 18 (the 2-per-16 ms pairs merged) | up to 16 ms | nothing | a timer in `sendList`, about 5 lines | no: 8 lists still arrive in 133 ms |
| **at most one per t** (say 100 ms) | about 4 | up to t, at **every** jump on every link | nothing | a timer, about 5 lines | only for serves under 8·t |
| **only when the server would act** | – | – | the page does not know what the server has written, so it would have to be told (a new message). Sending only when the head changes leaves the server with an old order for the rest, which breaks promise 1 | – | – |
| **a datagram a list** | 20 | 0 if it arrives. **A list lost is never repeated**: if the gesture's last list is lost, the server works from the one before until the reader moves again, however long that is | a sequence number (a new field), since datagrams arrive out of order; a resend rule or an acknowledgement for the last one; none on the WebSocket | page, `ts/`, server, and a second path for the WebSocket | yes |
| **a stream a list** | 20 | 0; a loss delays only its own list | a sequence number (a new field), since streams overtake each other | page, `ts/`, server: the newest-by-number kept | yes |
| **the server reads all waiting messages first, keeping the newest list** (found here) | 20 / 20 / 20 | **0** | nothing | `planner.rs`, 4 lines (`probe.diff`), and a test | **yes** (measured, probe) |

Every way that sends fewer lists does it by holding back the newest one, and so adds delay at the very jump the list exists to speed up. On c725 that is up to six tenths of a second. Those ways also defend against a cost that does not exist: an extra list loads the server by a microsecond and commits it to nothing. The two carriers (a datagram or a stream per list) each need a new field and new code. They buy back only the loss wait that today's asks pay as well. The fault in §3 comes from the server reading a list as if it were an ask, and it is mended there.

## 5 · Verdict and the rule proposed

**Not a problem on the page; one rule on the server.** The spec's §3 *When a list is sent* would read: *"The page sends each list as it changes, with no cap. A list commits the server to nothing, so a list waiting is only replaced. The server reads every waiting message before each write and keeps the newest list. A list does not count among the eight asks it holds (`ASKS_AHEAD`)."*
**ORDERED-LIST-LIMITS-BUILD builds:** in `planner.rs`, `asks_ahead` leaves out `Command::List`, and `push` of a list drops any list already in hand (`probe.diff`, its first hunk). Also a test: twenty lists waiting, and the next write comes from the newest. Mutate it by counting lists again: it must fail, as the probe's first run shows (35, not 95).
**Scope.** The counts are from the rig's gestures on three relayed links, with one 50-frame fixture and the 600-frame SMALL. The fault and its fix are shown at the planner, without QUIC or a disk. No time here is a reader's. The disk speed at which the fault starts is derived, not measured. Uplink loss was not run: the rows' links lose nothing on the way up.

## For the owner, in plain words

You were right to ask. A list sent at every gesture does mean more messages than today on flicks and turns: 20 where today sends 10, 27 where today sends 9. But on jumps, small frames and the opening it sends far fewer: 3 against 16, 1 against about 500, 1 against 6. And more messages is not more load. Each of today's asks makes the server read a frame from disk and send it. A list makes it do nothing but remember what you want, which takes about a microsecond. How much the server sends is set by its own limits, not by how many lists arrive. So a slow server or a slow network gets *less* work from the list than from today's four asks, not more.

A cap such as one list in flight would make things worse. To know a list has arrived, the page needs the server to answer, which is a new message. And holding the newest list back is a delay at exactly the moment you stop scrolling and want your picture: up to a whole round trip, which is more than half a second on the cellular test link.

I did find one real flaw, and it is in the server. When more than eight lists are waiting, for example while a slow disk holds it up during a flick, it acted on an old list. That can cost almost a second per wrong frame on a 20 Mbit/s link. The fix is four lines: the server reads every waiting list and keeps only the newest. I checked it in a probe (wrong frames 35 and 75 before, the right frame 95 after), and every server test still passes. That fix is what ORDERED-LIST-LIMITS-BUILD should build. Nothing changes on the page.
