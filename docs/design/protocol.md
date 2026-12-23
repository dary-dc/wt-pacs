# The messages between a client and the server: a proposal

**A proposal for the team to discuss; nothing is decided here and nothing built.** Asked by the owner on 2026-12-23: the
messages we work on from now, and the native client's, each justified by something a reader does. Written 2026-12-23,
code read at `claude/release-v0` `f893d7743`. Labels: **read** (from the code or a page here), **source** (quoted
from outside, dated), **derived** (arithmetic on read or measured numbers), **theory**, **measured** (a run, named).
Nothing on this page was run for it. Today's wire, byte for byte: [`../WIRE.md`](../WIRE.md).

## The answer in one screen

```
 reader ──gesture──▶ View.show(i) / play / exact ──▶ controller: want order ──▶ downloader ──▶ wire ──▶ server
                                                                                  │
   today (A):  the downloader turns the want into asks and runs:   request_frame ×≤4, stream_frames, end_stream
               the server serves asks before the run; an ask ENDS the run; the client re-asks the rest
   window (B): the downloader states where the reader is:          window {at, ahead, behind, dir}
               the server orders the frames itself, skips what it sent or was told is held
   ranges (C): the downloader puts its want on the wire:           want {ranges in order}
               the server walks the list, skips what it sent; the order stays the client's
```

| | A, today | B, one message stating the window | C, a list of ranges |
| --- | --- | --- | --- |
| client → server kinds | 3 used (`request_frame`, `stream_frames`, `end_stream`) + `end_session`, sent by no client | 2: `window`, `request_frame` | 2: `want`, `request_frame` |
| messages for a jump during the fill | up to 5: 4 `request_frame`, then `stream_frames` for the rest (read) | 1 | 1 |
| bytes up for that jump | 4 × 38 + 45 = 197 B (derived) | 58–59 B (derived) | 320–358 B at a 65-frame window (derived) |
| who orders the frames | the client, by ask order, asks ranked above the run | **the server**, from the client's four numbers | the client |
| a frame sent twice in a session | possible: the new head, if the ended run had it in flight (read: `downloader.js` `serveWant`) | never: the server keeps what it sent | never: the server keeps what it sent |
| x sent for each byte needed, protocol's own waste | 1 + f/F per jump that lands on a frame in flight (derived; f the frame, F the frames kept); not measured | 1.00 within a session (derived) | 1.00 within a session (derived) |
| state the server adds | none | the window, a bit a frame sent | the list, a bit a frame sent |

**The recommendation to discuss: B**, with C as its fallback if the team keeps the order on the client. Each removes the
downloader's translation of a want into asks and runs, and the server's end of a run on an ask (§5). Neither is shown
faster: under *nearby* the time a reader waits is the link's, and the one measurement of a server that keeps its run
through an ask ([`../client/evidence/ask-during-a-fill.md`](../client/evidence/ask-during-a-fill.md), queue row 249's
candidate 1, measured 2026-10-16) gave the ask a tie or worse alone. What they buy is one message a gesture, no frame
sent twice, a server the native client can use with four numbers, and fewer lines (§5). What would refute each is in §6.

## 1 · What a reader does, and the least the server must be told

Under *nearby*, today's default (`client/view/presets.js`): the frames of the want order around the reader that fit in
the memory window, decoded and held, nothing kept past them (read). The memory window is 256 MiB of decoded frames
(`controller.js` `memoryWindow`); for `dbts_a1` (56 frames of 1142 × 1785 at 16 bits) it holds 65 frames, more than
the series, so *nearby* asks for the whole of it (derived). On a larger series it is 65 frames of that size around
the reader, three ahead for each one behind once two steps agree on a direction (`wantOrder`, read).

| a reader | `View` (the scroll API) | what changes | the least the server must know |
| --- | --- | --- | --- |
| opens a series | `View.dial`, `connect` | nothing held | which series (the URL), where the reader starts, how many frames around them, what this device already holds (the cache keeps coded frames between visits) |
| rests | — | nothing | nothing: the window fills |
| steps one frame | `show(i ± 1)` | the frame shown moves by one | where the reader is, once its window holds a frame not yet here |
| scrolls steadily | `show` each step | the frame shown and the direction | the same, and the direction |
| turns back | `show` against the direction | the direction | the direction; the frames behind now come first |
| jumps | `show(j)` | the frame shown, far | where the reader is now: everything of the old window not yet sent is less wanted |
| cine | `play(fps)`, `pause` | the frame shown at a pace, a direction | as scrolling; the pace is not needed while the window outruns it |
| asks for exact | `exact()` | the same frame at the other quality | this frame, exact, before anything else |
| leaves | the page closes | everything | that it is over (the session's close already says it) |
| the network changes | none: the downloader re-dials | the session | where the reader is and what this device holds: a new session starts with nothing |

So, theory: under *nearby* every gesture is said by **where the reader is, the direction, how many frames around them,
which quality, and what is held**. Today's wire says none of that; it says *which frames*, one at a time or as a run,
and the client turns each gesture into that.

## 2 · The candidates

### A · Today's

`request_frame {frame}`, `stream_frames {from, to}`, `end_stream`, `end_session`, `frame_error` (`common/fod`, read). The
view's downloader receives the want order and, when nothing is owed and the order's head starts an ascending run of
at least `askDepth` (4) frames, sends the run as `stream_frames`; otherwise up to 4 `request_frame`s (`serveWant`, read).
A `request_frame` during a run **ends** it on the server (`planner.rs` `next`); the client re-asks the rest on the
asked frame's envelope head (`ask`, `issueFill`). No product client sends `end_session` or `end_stream`
(`../design/api-v0.md` §3: "the transport's `endStream` has no product caller left").

### B · One message that states the window

`{"op":"window","at":120,"ahead":48,"behind":16,"dir":1}` replaces the last; `{"op":"request_frame","frame":N}` stays
for one frame now, sent or not (the exact frame, a frame that failed). The server computes the want order the client
computes today (`wantOrder`, 23 lines), sends its frames in that order, one stream each, skipping every frame it has sent
in this session. The opening `window` may carry `have`, ranges of frames this device already holds; after it, the server
knows. `ahead` and `behind` are counts the client derives from its memory window and preset; *wider* and *whole series*
are larger counts, *on demand* is `ahead 0, behind 0`.

### C · A list of ranges

`{"op":"want","ranges":[[30,31],[29,29],[32,34],…]}` replaces the last: the client's want order, compressed to runs,
in its order. The server walks it, skipping frames sent in this session. `request_frame` stays as in B. This is the
downloader's own `want` (glossary: "one `want` message that replaces the last") put on the wire. The interleaving of
three ahead for one behind makes it 33–39 ranges at a 65-frame window (derived, `wantOrder` at `n` 56 and 200).

### Others, and why they are not finalists

* **D · Today with the run kept through an ask** (queue row 249's candidate 1, a lab lever `fill_resumes`, read in
  `planner.rs`). Measured: the ask tied or lost alone; with the send window lever, better in 25 of 28 cells, the gain
  the window's (`../WIRE.md` §Proposed). It removes the re-ask but keeps three message kinds and the client's run logic.
  B and C contain it.
* **E · A request a frame, as DICOMweb and plain HTTP/3** (`GET …/frames/{n}`, priorities by RFC 9218). One request a
  frame is today's `request_frame` with HTTP around it; its cost is in [`../transport/delivery-prior-art.md`](../transport/delivery-prior-art.md) §8.
* **F · MoQ's subscribe and fetch**: §3. Its *subscribe* to a range with *update* is C with a request id and an answer
  to each update; its *fetch* is a run. More messages than C for the same knowledge.

## 3 · How others do it, quoted

* **HTTP ranges**, RFC 9110 (June 2022) §14.2: "A server MAY ignore the Range header field." §15.3.7.2: "When multiple
  ranges are requested, a server MAY coalesce any of the ranges that overlap, or that are separated by a gap that is
  smaller than the overhead of sending multiple parts, regardless of the order in which the corresponding range-spec
  appeared in the received Range header field." So a list of ranges is a set, not an order, in HTTP.
* **HTTP priorities**, RFC 9218 (June 2022) §4.1: "The urgency (u) parameter value is Integer …, between 0 and 7
  inclusive, in descending order of priority." §7: "A PRIORITY_UPDATE frame communicates a complete set of all priority
  parameters in the Priority Field Value field." The client ranks, the server is free to follow; a whole new statement
  replaces the last, as B and C do.
* **Media over QUIC**, draft-ietf-moq-transport-23 (2 November 2026). §9.11: "A subscriber sends FETCH as the first
  message on a new bidi stream to a publisher to request a range of already published objects within a track." §9.5:
  "The sender of a request (SUBSCRIBE, PUBLISH, FETCH, …) can later send a REQUEST_UPDATE on the same bidi stream as
  the request to modify it." and "A receiver of multiple REQUEST_UPDATE messages on the same stream MAY coalesce their
  processing by applying only the cumulative result." And on frames already sent: "When a subscriber narrows their
  subscription …, it might still receive Objects outside the new range if the publisher sent them before the update was
  processed." §5.1: "MOQT priorities allow a subscriber and original publisher to influence the transmission order of
  Objects within a session in the presence of congestion." So MoQ states a range and updates it in place, and accepts
  that what was in flight arrives: B's and C's rule.
* **DICOMweb**, PS3.18 2026e §10.1: "{frames} a comma-separated list of Frame numbers, in ascending order, contained
  within an Instance." §8.6.1.1: "Single part payloads may be requested with an HTTP Range Request [RFC9110] Section 14."
  An ascending list, no order of need: the order is the client's, by which requests it makes first.
* **JPIP** (ITU-T T.808, read in `../transport/delivery-prior-art.md` §4, not re-read): "a stateful server keeps a model
  of the client's cache and sends only what it lacks; a stateless request carries the client's cache contents instead".
  B's and C's sent set is the first; their opening `have` is the second.

Fetched 2026-12-23: RFC 9110, RFC 9218 and the MoQ draft from rfc-editor.org and ietf.org, PS3.18 from dicom.nema.org.

## 4 · Each candidate against the questions

| | A, today | B, window | C, ranges |
| --- | --- | --- | --- |
| messages a gesture | a step inside a filled window: 0; a step or jump that moves the head off the run: ≤ 4 asks, then a run | 0 while the window is filled; else 1, at most one an animation frame if coalesced (theory) | as B |
| bytes up a message | 38 (`request_frame` 120), 45 (`stream_frames` 46–199) | 58–59 | 320–358 at 65 frames; a whole 1000-frame series as one range |
| frames on their way when the window moves | arrive and are kept (the cache evicts nothing); the run ends; the head may cross twice | arrive and are kept; the server re-orders what it has not written | as B |
| a lost or late message | the control stream is reliable and ordered on all three wires: no loss inside a session; late, the server serves the old asks for that time | late: the old window's order for that time, frames still kept; no loss | as B |
| order against priority | asks above the run, each in ask order (`../WIRE.md` §Media streams) | one order, the server's; each stream ranked by its place | one order, the client's |
| a second quality | a second session to the exact series, its own downloader (read: `View.connectExact`) | the same, one window a session; or a `quality` field to one session (the one-downloader design's question, not this page's) | the same |
| a resume after a reconnect | the downloader re-asks what it is owed by its records | one `window` with `have`: the server's state is rebuilt from it | one `want`; held frames left out of it by the client |
| state the client keeps | the want, the run's frames, the ended set, asks in flight, asks on the wire, the epoch | the last window sent | the last want sent |
| state the server keeps | ≤ 8 asks in hand, the run's position | the window, a bit a frame sent, a position | the list, a bit a frame sent, a position |
| WebTransport streams | a stream a frame, asks above the run | a stream a frame, ranked by its place in the order | as B |
| a WebSocket | one ordered stream: the frames in send order | the same: send order is the server's order | as B |
| raw QUIC (`wt-pacs/1`) | the same bytes as WebTransport | the same | the same |

**The two refusals, read again.**

* [`reject-server-cancel.md`](../adr/reject-server-cancel.md) ruled on *latency*: does dropping asks the server still
  holds bring the wanted frame sooner? Measured no, but at `D ≈ 1` and three unique frames, which the ADR itself calls
  "not a strong null". Today's goal adds bytes. Under B and C a frame in flight when the window moves is still kept by
  the cache, so dropping it saves no byte the reader would not use on a turn back. **The refusal stands, for a new
  reason**: nothing in flight is waste while the cache keeps it (theory). It would not stand for a client that keeps
  nothing.
* [`reject-server-ordering.md`](../adr/reject-server-ordering.md) ruled on three arguments. "Last-ask-wins is the wrong
  rule": B uses no ask recency, it states one window. "A second, competing scheme … only the client knows the cursor
  position, the direction of travel, what is already cached, and the reader's speed": B sends the cursor, the direction
  and what is held, so the server's order is the only one, not a second; the reader's speed it does not get, and today's
  want order does not use it either (`wantOrder`'s arguments, read). "The saving is bounded by one frame time": that
  bound is on latency and still holds. **The refusal does not rule on B**: B is not argued on latency. C keeps the order
  on the client and does not touch the ADR at all.

## 5 · What changes in the code, counted, and a frame sent twice

Counted by reading at `f893d7743`, lines including comments; not built, so a build's count will differ.

| | B | C |
| --- | --- | --- |
| client, goes (`downloader.js`) | the run and ask translation: `serveWant` 33 → about 10, `forgetEnded` 9, `waitedOn` 4, `nextRun` 5, `runEnd` 5, `fillHandlers` 25, `issueFill` 9, `addToFill` 7, `ask`'s hold and release in 26, and the state `wanted`, `ended`, `runs`, `asksInFlight`: about −130 | the same, about −130 |
| client, goes (`frame-session.ts`, `ws-session.ts`) | `fillFrames`, `endStream` and the run's bookkeeping | the same |
| client, added | the window's four numbers from the controller, `have` from the cache: about +20 | ranges from the want: about +10 |
| server, goes (`planner.rs`, `common/fod`) | the run (`Fill`, `fill_step`, `fill_range`, the lab lever `fill_resumes`), `EndStream`, `EndSession`: about −90 | the same, about −90 |
| server, added | the want order in Rust (`wantOrder` is 23 lines in JS), a bit a frame sent, `have`: about +60 | a range list cursor and a bit a frame: about +40 |
| message kinds, client → server | 4 → 2 | 4 → 2 |
| the native client | sends four numbers; reuses the server's order | must carry the want order itself, as the browser client does |
| tests that go | `planner.rs`'s run tests (about 8), the downloader's run and re-ask tests | the same |

**A frame sent twice** (derived, not measured). Today, a jump whose new head the ended run had in flight sends that
frame again (`serveWant`: "The head is asked at once, so a head the ended run had in flight crosses twice"). With F the
bytes of the frames kept and f the head's, that is **1 + f/F sent for each byte needed** a jump: for `dbts_a1`, a
frame of 56, about **1.018** a jump that lands on a frame in flight, and 1.00 for every other gesture. B and C keep a
bit a frame sent and so send none twice in a session: **1.00**. Across a reconnect all three resend a frame cut mid-way
(its bytes so far are lost, the cut part's share); B's `have` and today's records keep every held frame from crossing
again. "Needed" here is a frame the preset keeps; what the preset fetches and the reader never sees is the preset's
cost, not the wire's, and is the same under each candidate.

## 6 · What decides, and what would refute each

* **A against B or C, the reader's wait**: theory says a tie under *nearby* on a link where the frame, not the round
  trip, dominates (the ordering ADR's bound); refuted if a jump during the fill waits longer under B than A beyond the
  A/A spread, interleaved, on row 249's cells. B is refused as the default then.
* **B against C, where the order lives**: decided by the team, not by a run: B puts one order in the server for both
  clients and loses nothing the client knows today; C keeps it on the client and touches no ADR. A measurement cannot
  tell them apart unless their orders differ.
* **The bytes**: refuted if a trace of today's product shows no frame sent twice over a reading session (the head case
  may be rare); then B's and C's gain is code alone.

## Advocates

*To come: an advocate for today's messages and one for each finalist, each from a session that wrote none of this page.*

## For the owner, in plain words

Today the browser decides, frame by frame, what to fetch, and tells the server in two kinds of message: "this frame"
and "this run of frames". A jump while frames are arriving makes the server stop the run, so the browser asks again for
the rest, and can be sent a frame twice. The proposal is that the browser says, in one short message, where the reader
is, which way they are going and how many frames around them it wants; the server works out the order, remembers what
it has sent and never sends a frame twice. That is one message per gesture in place of up to five, about 130 lines fewer
in the browser and roughly even on the server, and the native client gets the same order for four numbers. It is not
shown to be faster: on today's links the wait is the link's, and the one comparable measurement was a tie. If the team
prefers the browser to keep deciding the order, the second option sends the browser's whole list instead, with the same
gains in lines and repeats. Nothing changes until the team chooses and a timed comparison passes.
