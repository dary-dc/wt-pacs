# Why does the first dial's `ready` miss its 5 s deadline while the server pushes the opening's frames?

*Decides:* what becomes of the list's loss 1 (`list-with-a-bound.md` §8, *The second dial*: at r40, 11 of 62 L, 4 of 36 LR
and 8 of 36 R visits gave up the first dial and dialled again; 0 of 160 in A4, A\*-bound and B). Outcomes: **a cause with
a repair**, which joins the proposal; **a cause in the rig** (the relay, the container), and the loss is withdrawn, dated;
**a cause in the ordering itself**, and the list needs another order or is refused. Written 2026-12-26 on
`claude/list-opening-redials` (from `claude/list-every-gesture` `aedff3378`) by a session that wrote none of the rig, the
arms or the server levers read.

Labels: **source** (quoted), **read** (code read, file named), **measured** (a run here, its rows named), **theory**.

## 1 · What `ready` needs, and where our server puts it (read before any run)

**What the client waits for (source).** draft-ietf-webtrans-http3-17 §3.2: "From the client's perspective, a WebTransport
session is established when the client receives a 2xx response." §4: "On the server side, opening streams and sending
datagrams is possible as soon as the CONNECT request has been received." §4.6: "WebTransport endpoints SHOULD buffer streams
and datagrams until they can be associated with an established session. [...] The same applies to a server, since its
streams and datagrams can reach the client before the 2xx response does." Chromium's QUICHE,
`quiche/quic/core/http/web_transport_http3.cc`, `WebTransportHttp3::HeadersReceived`, on the client: `ready_ = true;`,
`visitor_->OnSessionReady();`, then `session_->ProcessBufferedWebTransportStreamsForSession(this);`. So `ready` waits on one
thing the server sends after the CONNECT: the 200's HEADERS frame on the CONNECT stream (client bidi stream 0). The server's
SETTINGS leave with the handshake (`patches/wtransport-0.7.2-settings-in-handshake.patch`), before the CONNECT arrives.

**At which rank it leaves (read).** wtransport 0.7.2 `SessionRequest::send_response` writes the 200 into the CONNECT stream
and returns; the stream keeps quinn's default priority, 0. quinn-proto 0.11.19 `StreamsState::write_stream_frames` builds
each packet from "the stream of the highest priority that currently has pending data" (`self.pending.pop()`), so a stream
at 0 sends nothing while any stream ranked above 0 has bytes unsent, and a lost packet's bytes go back to their stream's
place in that queue. Our server's media ranks (`server/src/transport/link.rs`, `lab_levers.rs`):

| arm | the opening's frames ranked | above the 200's 0? | second dials (`list-with-a-bound.md` §8) |
| --- | --- | --- | --- |
| A4, A\*-bound, B | a fill from `?ask=fill:` : 0, −1, −2 … (`take_priority`) | no | 0 of 160 |
| L | the walk of `?want=`, served as asks (`Next::Tiles`, `take_ask_priority`): `i32::MAX − n` | yes | 11 of 62 |
| R, LR | `--rank-by-want`: `wants × RANKS_PER_WANT − k`, the first want's above 0 | yes | 4 of 36 (LR), 8 of 36 (R) |

**What that predicts (theory).** The accept writes the 200 and the session's task writes the opening's frames 1–5 ms later.
If quinn's connection driver builds a packet before the first media byte is queued, the 200 leaves first, as in every arm at
0. If not, in the three arms above 0 the 200 waits behind every byte of the opening (8 frames, 17.0 MB, 6.8 s at 20 Mbit/s,
derived), past the page's 5 s deadline: a second dial. A race on the server's two threads, not a property of the link, so
it predicts second dials at r150 as at r40, at some rate, in exactly the arms above 0. The counted rows had none at r150
(their first pictures at r150, 5.0–5.6 s, show no visit that dialled twice): the race's odds by round trip are **not
explained** here.

## 2 · The cell again, with the server's own trace (measured, 2026-12-26)

The rig of `list-every-gesture.md` §10 (`lab/want-message/run.mjs`, one 4-core cloud container, headless Chromium, the
userspace relay at 20 Mbit/s each way, no loss, `dbts_b1`'s 50 padded frames, 2.08–2.20 MB), cell JUMP, with
`SERVER_LOG` adding quinn's per-frame `STREAM` trace and wtransport's driver log; `lab/want-message/redials.py` reads, for
each session, when its CONNECT came, when the 200 (client bidi stream 0, 9 B) was first put in a packet, and the media
bytes packed before it. Rows: `rows/redial-trace.jsonl` (r40: L, R, A4, 14 visits), `rows/redial-trace-r150.jsonl` (r150: R
and W on the binary before the repair, 6 visits); each session: `rows/redial-trace-sessions.txt`. Every visit is VOID by the
relay's lateness rule (the trace's cost on the container): these visits show the order of events, and no time or rate from
them is counted.

* **Every second dial followed a first session whose 200 was never sent:** R at r40, 3 first sessions with 15.7–16.0 MB of
  media packed and the 200 not once before the page closed them; R at r150, 3 with 16.2–17.2 MB, one visit never reaching
  a picture in 180 s.
* **Where the 200 left first, nothing re-dialled:** L (4 visits), A4 (5), W at r150 (3): 200 packed at +0 to +3 ms, no
  media byte before it.
* **The re-dials' own sessions waited too:** 89 kB to 2.9 MB of media packed before their 200 (+20 to +935 ms).
* **r150 is not spared:** the fault came in 2 of 3 R visits there under the trace. The cause is the same at both round trips;
  only its odds differ (§1).

**Cause (measured, its scope the rig).** The 200 that `ready` waits for sits at rank 0 behind the opening's frames ranked
above it, and quinn sends no byte of it until they are sent. It is the server's order, not the relay or the container, and
not the list's message: it comes with any order that ranks a frame above the session's own stream.

## 3 · The repair, and the run that checks it (pre-registered 2026-12-26, before any counted row)

**The repair** (`patches/wtransport-0.7.2-response-first.patch`, 3 lines): the CONNECT stream is set to `i32::MAX`, quinn's
highest, before the 200 is written, so the session's stream is never ranked under a media stream; a tie with the first ask's
`i32::MAX` leaves first, queued first. It removes the race rather than shortening it, adds no lever, and leaves every media
rank as it is. **The mutant** is the binary built without the patch, `target/before/series-server` (the arms `-before`).

**Does the shipped server have a path to the same fault? (read)** Its opening is a fill from 0 down, at or under the 200's 0;
its asks rank `i32::MAX − n` but leave only after `ready`, and its exact asks rank under 0. So no shipped path ranks a frame
above the 200 before the page has it (**read**, not run). The patch is in the shipped build all the same: it costs nothing
there and closes the race for any later rank.

**Run.** `run.mjs` as above, without the trace (the visits must pass the lateness rule), cell JUMP, links r40 and r150; each
visit's `dials` is the server log's sessions begun in it (`wtransport::driver::worker: Started`), one when nothing
re-dialled. Arms interleaved by `lab/order.mjs`:
1. `ARMS=W,R,W-before,R-before RUNS=20 LINKS=r40,r150` → `rows/redial-fix.jsonl` (160 visits).
2. `ARMS=W RUNS=40 LINKS=r40,r150` → `rows/redial-fix-w.jsonl` (80), so W has 60 visits a link.

**Predictions and what refutes them.** (a) W and R with the repair: no visit with `dials` over 1, and none whose 200 waits
(the proposal's bar, `docs/queue/LIST-PROPOSAL/page.md` §6: "any second dial in 60 visits a link"). *Refuted* by one such
visit. (b) The mutants bring it back: some `R-before` or `W-before` visit with `dials` over 1 on a link. *Not shown* if
none: the repair is then unproven on this rig, whatever (a) gives. (c) First picture with the repair within 5 % of A4's at
the same link in the rows of `list-with-a-bound.md` (1.9 s at r40): a check, not a bar. VOID visits are kept and reported,
not counted.

**Limits, said.** One container, a userspace relay, headless Chromium, one series of 2 MB frames, no loss: a lost 200 is
argued (its bytes keep the stream's rank, `i32::MAX`), not run. No time here is a phone's.

## 4 · Results (2026-12-26), the verdict, its scope

Run as §3 pre-registered (`ee72bcbd3`, before any counted row), on `claude/list-opening-redials`; the repaired binary
built from that commit, the mutant (`-before`) from `aedff3378`, the same tree without the patch. Rows:
[`redial-fix.jsonl`](../../../lab/want-message/rows/redial-fix.jsonl) (set 1, 159 of 160 visits: the last, R at r150 in
round 19, was cut by the session's job limit, named) and [`redial-fix-w.jsonl`](../../../lab/want-message/rows/redial-fix-w.jsonl)
(set 2, 80 visits). Each visit's `dials` and `firstPicture` give every number below. One visit VOID (W-before, r150; it dialled once),
not counted. **Measured.**

| arm, link | visits | second dials | first picture, median (range), ms, one dial |
| --- | ---: | ---: | --- |
| W, the repair, r40 | 20 | **0** | 1 929 (1 895–1 995) |
| W, the repair, r150 | 20 | **0** | 5 437 (4 923–5 495) |
| W, the repair, sets 1 and 2, r40 | 60 | **0** | 1 933 (1 890–2 024) |
| W, the repair, sets 1 and 2, r150 | 60 | **0** | 5 413 (4 846–5 590) |
| R, the repair, r40 | 20 | **0** | 1 923 (1 888–2 001) |
| R, the repair, r150 | 19 | **0** | 5 348 (5 088–5 585) |
| W-before, the mutant, r40 | 20 | **5** (8.4–8.5 s to the first picture) | 1 922 (1 900–1 978) |
| W-before, the mutant, r150 | 19 | **3** (11.7–12.0 s) | 5 228 (4 876–5 483) |
| R-before, the mutant, r40 | 20 | **7** (8.3–8.5 s) | 1 923 (1 890–2 008) |
| R-before, the mutant, r150 | 20 | **4** (11.5–12.1 s) | 5 298 (5 104–5 463) |

**Predictions.** (a) holds: no second dial with the repair in 159 visits, W's 60 a link (the proposal's bar) and R's 39. (b) holds: the mutants dialled twice in
19 of 79, at both links. (c) holds: with the repair, one dial's first picture is within 1.4 % of A4's at r40 (median 1 906,
`rows/bounded-second.jsonl`) and 1.7 % at r150 (5 323), W's 60 a link against A4. If the repair did nothing, 159 visits with none at the mutants'
rate of 24 % has a chance of about 10⁻¹⁹ (derived, 0.76¹⁵⁹).

**The test.** `under_ranked_frames_the_session_is_answered_first` (`server/src/transport/server.rs`, lab levers): a relay at
2 Mbit/s towards the client loses the server's sends for 50 ms after the CONNECT, so the 200 is resent beside 1.3 MB of
frames ranked above 0; the session must be answered within 2 s, three dials. With the repair, 5 runs of 5 pass; built
without the patch (the mutant), it fails at the first dial (2.0 s).

**r150, corrected.** `list-with-a-bound.md` §8 found no second dial at r150; here the mutants dialled twice there 7 times
in 39. The cause is one (§2); why those rows had none at r150 is not shown (the arms there were the same flags; no row
records the race's sides).

**Verdict, its scope.** The cause is **the server's order, not the rig and not the list**: the 200 that `ready` waits for
queued at quinn's 0 behind the opening's frames ranked above it. Ranking the session's own stream first repairs it: no
second dial with the repair, in either list arm, at either round trip, against one visit in four without it. Loss 1 is
**repaired**, and the repair joins the proposal. Scope: one container, a userspace relay at 20 Mbit/s without loss,
headless Chromium, one series of 2 MB frames, cell JUMP (the fault is at the opening, before any gesture); a lost 200
is argued, not run.

## 5 · For the owner

When the viewer opens a study, the browser waits for one short reply from the server, "yes, you are connected", before
it shows anything. In the new ordering we were trying, the server sent the images it was asked for with a higher
priority than that reply, and the network library always sends the highest priority first. So, about one time in four,
the reply sat behind 17 MB of images; the browser gave up after 5 seconds and connected again, and the first image
came at 8 to 12 seconds instead of 2 to 5. The fix is three lines: the reply now always goes first. With it, 159 openings
showed no second connection; without it, 19 of 79 did. What ships today never ranked an image above that reply, so it was
not affected; the fix is in its build anyway, at no cost.
