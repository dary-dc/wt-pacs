# The messages between a client and the server: a proposal

**A proposal for the team to discuss; nothing is decided here and nothing built.** Asked by the owner on 2026-12-23: the
messages we work on from now, and the native client's, each justified by something a reader does. Written 2026-12-23,
code read at `claude/release-v0` `f893d7743`. **Amended 2026-12-24** for the owner's questions of that day (§0, §7 to
§10, the summary and the gesture table), the code read again at `claude/release-v0` `8d8f81d40`; *corrected
2026-12-24*: today's opening (PR 774 is in that code, since `f28f488eb`) and which memory is recommended. Labels:
**read** (from the code or a page here), **source** (quoted from outside, dated), **derived** (arithmetic on read or measured numbers),
**theory**, **measured** (a run, named). Nothing on this page was run for it. Today's wire, byte for byte:
[`../WIRE.md`](../WIRE.md).

## The answer in one screen

The owner, 2026-12-24: the server must not become a way to lose a frame; **a frame asked again is sent again**, by any
message; everything is measured and tracked in the first version.

| | today (read) | proposed |
| --- | --- | --- |
| client → server | the opening ask on the address (`?ask=`); `request_frame`, one frame now, also the exact ask on the exact session; `stream_frames`, the list; `end_stream` and `end_session`, sent by no product client; a stop on a media stream; the close | the same, but `end_session` goes |
| server → client | the envelope, one a frame; `frame_error`; the closes and their codes | the same, and **`fill_ended {next, to}`**: a list ended with frames left names the first it did not write (PR 667, built on `claude/fill-written-once`, not in the release) |
| what the server remembers of what it sent | nothing (`planner.rs`) | nothing that changes what it sends; a bit a frame, for its report only |
| how a frame crosses twice | one live cause, the client naming a frame still on its way: a jump during a list, the frames in flight, 1.24–1.29 × frame bytes written for each byte needed (measured, §7); the next list issued before the last one's frames landed, 1.050 ×, is fixed in the release since `f28f488eb` (PR 774): the opening 1.002 × sent for each byte needed (measured) | only if the client names a frame on its way, which `fill_ended` lets it know exactly: a jump during a list 1.00 × (measured, PR 667); the report counts every one |
| how a frame is lost | no way: every frame asked is sent | no way: the same |
| a jump | an ask for its head, then one each time a frame lands; the ask ends a running list | the same asks; the list's frames written before `next` stay owed, those from `next` on are asked again; no message of its own (§8) |
| tracked | the page's visit report: bytes, frames received, the reader's steps; the server's `session path` line | and frames and bytes written, written twice, lists ended early, asks by cause (§9) |

**The recommendation: memory for the reports only, so the server keeps no memory that changes what it sends** (§7). Every message that names a frame
makes the server send it after that message, whatever it sent before; the client alone avoids a second crossing, by not
naming a frame on its way. Both duplicates measured so far are the client mistaking a frame on its way for one that is
not, and neither needs a server memory: one is fixed in the client alone (PR 774, in the release since `f28f488eb`), the
other by the server naming where it ended the list (PR 667, `fill_ended`, still to merge), each measured at 1.00–1.002 ×.
Memory that skips would hide them and adds five ways to lose a frame (§7); memory for the reports only shows them.
A jump stays the same messages (§8); the first version counts what each side sent and why (§9); with one downloader
the exact ask is the one-frame ask, `request_frame` for frame N + i (§10).

*Corrected 2026-12-24:* the 2026-12-23 recommendation, **C, the want on the wire**, is withdrawn. It needs a server that
remembers what it sent and skips it (its "bit a frame sent"), so a frame the device lacks and names again in a `want`
is not sent: the owner's rule fails. Without that memory, a want that replaces the last cannot tell the client which of
the last want's frames are on their way, so it sends some twice or loses others (§7). B, one message stating the
window, has the same memory and the ordering ADR against it. Their analysis, §2 to §6 and the advocates, stays below as
the record; of them, A at its best, its advocate's case, is the nearest to what is now proposed.

### The 2026-12-23 answer, withdrawn 2026-12-24

```
 reader ──gesture──▶ View.show(i) / play / exact ──▶ controller: want order ──▶ downloader ──▶ wire ──▶ server
                                                                                  │
   today (A):  the downloader turns the want into asks, a run when it ascends:  request_frame ×n, stream_frames
               the server serves asks before the run; an ask ENDS the run; the rest goes as asks
   ranges (C): the downloader puts its want on the wire:            want {order, have}
               the server walks the order, skips what it sent; the order stays the client's
   window (B): the downloader states where the reader is:           window {at, dir, count, have}
               the server computes the order itself, skips what it sent or was told is held
```

| | A, today | C, the want as ranges | B, one message stating the window |
| --- | --- | --- | --- |
| client → server kinds | 2 used (`request_frame`, `stream_frames`); `end_stream` and `end_session` sent by no product client | 2: `want`, `request_frame` | 2: `window`, `request_frame` |
| messages for a jump under *nearby* | one `request_frame` a missing frame, 4 in flight at a time, each topped up as one lands (read: `serveWant`; `downloader.test.mjs`: "once the head lands, the run's unsent frames are asked in the want's order") | 1 | 1 |
| bytes up for that jump, 65-frame window | 38 B a missing frame, up to 65 × 38 = 2 470 B (derived) | 74–102 B without `have` with a round-robin step, 320–600 B as plain ranges by direction (derived) | 47–49 B (derived) |
| who orders the frames | the client, by ask order | the client | **the server**, from the client's numbers |
| asks the server holds when the want moves | all served (≤ 4 from the browser, `askDepth`; ≤ 8 in hand, `ASKS_AHEAD`); a run's unwritten rest ends at an ask | not yet written and left out of the new want: never sent, which supersedes the cancel ADR for them (§4); written: arrive | as C |
| a frame sent twice in a session | possible: a jump's new head that a run had in flight (read: `serveWant`); runs are rare under *nearby* | never: the server keeps what it sent | never |
| state the server adds | none | the order, a bit a frame sent | the order's rule (a port of `wantOrder`), a bit a frame sent |

**The recommendation to discuss: C**, the client's want on the wire, with `request_frame` kept for one frame now.
It removes the downloader's translation of a want into asks and runs and the server's end of a run on an ask (§5),
keeps the order where the state it needs lives (§4, *the two refusals*), and is one message a gesture; a step or a
steady scroll is one message under A too (a `request_frame`, 38 B against C's 74–102 B), so the gain is on a jump and a
turn back. By replacing the last want, C (and B) drop frames the server holds and has not written: that supersedes the
cancel ADR for those frames, judged in §4: with the server writing no more than `askDepth` frames ahead, the stale
frames a jump are bounded alike under all three, and C and B save over A only the asks A's server holds unwritten, about
the frame being read on today's server (theory). **B** is the
team's choice only if it wants one order for both clients and builds it once, shared by the server and the browser;
with two copies of the order, the ordering ADR's objection stands. **A at its best** (its advocate's three changes,
§Advocates) is the conservative path. None is shown faster: the one measurement of a server that keeps its run through an
ask ([`../client/evidence/ask-during-a-fill.md`](../client/evidence/ask-during-a-fill.md), its first candidate,
measured 2026-10-16) gave the ask a tie or worse alone, its gain the send window's. What would refute each is in §6.
This recommendation changed after the advocates read the first draft, which put B first (§Advocates).

## 0 · Every message, today and proposed

Read at `claude/release-v0` `8d8f81d40`: `common/fod/src/lib.rs` (the messages), `common/frame-envelope/src/lib.rs`
(the frame's header), `server/src/transport/server.rs` (`forward`, `parse_opening_ask`, the closes),
`server/src/transport/planner.rs` (what is served), `client/transport/ts/frame-session.ts` and `session.ts`,
`client/transport/downloader.js` (who sends what, when), `client/native/src/transport.rs`,
`client/transport/wasm/src/session.rs`. A FoD message is `[4B LE length][JSON]` on the control stream, and the JSON
alone as one text message over a WebSocket; the bytes below count the 4 B length (derived, `json.dumps` of each body).

**Client → server.**

| message | bytes | who sends it, and when (today) | what answers it (today) | proposed |
| --- | --- | --- | --- | --- |
| the opening ask, `?ask=frame:N` or `?ask=fill:A-B` on the session's address | 12 B of the URL for `?ask=frame:0`, 14 for `?ask=fill:0-55` | the TypeScript client's `connect(url, hash, { fill })` (`openingAskUrl`); the downloader when, before the session opens, one list covers the whole want (`serveWant`, `whole`) | served at once behind the accept; malformed or out of range, ignored and never refused (`parse_opening_ask`) | unchanged |
| **one frame now**, `{"op":"request_frame","frame":N}` | 36 B at one digit, 38 at three | the downloader's `ask`: up to `askDepth` (4) owed, topped up as each lands; `askFor`, the frame the view needs now; `reaskOwed` after a resume or recycle. The session refuses a second ask of a frame still owed ("already requested", `armWaiter`); the native and WASM clients the same message | the frame's envelope on a stream of its own, ranked above every list frame; out of range, a `frame_error`. **Ends a running list** (`Planner::next`) | unchanged, and a list it ends is answered by `fill_ended` |
| **the exact ask** (the lossless frame) | the same `request_frame`, 36–38 B | the viewer, when the reader asks for the exact frame (`View.exact()`), on a second session to the exact series (`View.connectExact`), its own downloader | the exact frame's envelope | unchanged; with one downloader, §10 |
| **the list**, `{"op":"stream_frames","from":A,"to":B}` | 26 B (`{}`, the whole series) to 60 B; 43 B for `0`–`55` | the downloader's `issueFill`, when nothing is owed, no ended list is still owed, and the want's head starts an ascending run of at least `askDepth` frames (`serveWant`); the native client's `Session::fill` (`client/native/src/transport.rs`) | each frame of `A..=B` in order, a stream each; outside the series one `frame_error` at `A`; **ended by any later message**, with no answer | unchanged, but a list ended with frames left is answered by `fill_ended` |
| **end of stream**, `{"op":"end_stream"}` | 23 B | no product caller: the TypeScript session's `endStream` and the WASM session's `end_stream` exist, no downloader calls them | the list ends at the next frame boundary; no answer | kept, answered by `fill_ended` like any message that ends a list: the one way to end a list without asking a frame |
| **end of session**, `{"op":"end_session"}` | 24 B | no client (`../WIRE.md` §FoD messages, "No client sends `end_session`") | the session ends | **removed**: the close says it, and a message no one sends is a second thing to keep true |
| a stop on a media stream (QUIC `STOP_SENDING`) | one QUIC frame | the TypeScript and WASM sessions, on a stream whose envelope they cannot read (`invalid frame length N`, truncated): `cancel()` on its reader | the server drops that frame's rest and counts it served, so a list goes on; the session goes on; the client asks again if it still wants it | unchanged |
| the close: `close()`, a FIN or a stop on the control stream, a WebSocket Close 1000 | QUIC's or the socket's | a page that leaves; a retired session (`retire`, at a resume or a recycle); the native client closes with code 0 `done` | the session ends at the next frame, logged `session closed by peer` at INFO; up to 2 s for finishes outstanding | unchanged |
| a `frame_error` from a client | — | none | ignored (`forward`) | unchanged |

**Server → client.**

| message | bytes | when | what the client does | proposed |
| --- | --- | --- | --- | --- |
| **the frame's own header**, `[4B BE envelope_len][4B BE index]` then the coded frame | 8 B a frame | each frame served: one unidirectional stream a frame, finished after it; over a WebSocket binary messages, the codestream split every 64 KiB | complete at its last byte, no acknowledgement; a length under 4 or over 64 MiB fails the frame and stops its stream | unchanged |
| **the refusal**, `{"op":"frame_error","frame_index":N,"reason":"…"}` | 85 B for `frame index 99 out of range (56)` | a frame out of range; a list outside the series (at `from`); an empty series | the waiter fails; the downloader `fail`s the frame | unchanged |
| `{"op":"fill_ended","next":N,"to":B}` | 41 B for `next` 17, `to` 55 | **new**: a message ends a running list with frames left; written before the next frame | the frames of the list before `N` stay owed until they land; `N..=B` are asked again if still wanted | **added** (PR 667) |
| **closes and their codes**, a series refused (under `--root`, after the accept) | the close | 1 `bad series name`, 2 `series not found`, 3 `series changed`, 4 `series unreadable`, 5 `server busy`; over a WebSocket 4000 + the code | `session closed (code N): reason`; over WebTransport the page sees no code ("Connection lost.", measured 2026-10-26) | unchanged |
| a refused origin | HTTP 403 on the CONNECT or the upgrade | an `Origin` not admitted | the page sees "Opening handshake failed." or 1006 | unchanged |
| admission | quinn's `CONNECTION_REFUSED`, or a Retry once half the bound is taken | past `--max-sessions` or `--max-sessions-per-address` | the page sees the handshake fail | unchanged |
| a QUIC client offering neither ALPN | `no_application_protocol`, 0x178 | at the handshake | — | unchanged |
| the server stopping | 0x100 `server stopping` | at a deploy's stop, every session | the downloader re-dials | unchanged |

Over raw QUIC (`wt-pacs/1`, the native client) the same messages on the same streams, without WebTransport's headers.
**The changes, then:** one message added (`fill_ended`, server → client), one removed (`end_session`), and none of what
the server sends depends on what it sent before.

## The table the team will see

Under *nearby*, a series larger than the memory window (a dial's `?ask=` aside). The methods are `View`'s
(`client/view/view.js`); what they do is read from `controller.js`.

| gesture | `View` method, and what it does | today (A) | proposed | the want on the wire (C, 12-23, withdrawn) |
| --- | --- | --- | --- | --- |
| open | `View.dial`, `connect`: dials, sends the opening want (frame 0's order) | `stream_frames` for the opening run, or up to 4 `request_frame` | `stream_frames` for the opening list, or up to 4 `request_frame` (as today) | `want {order, have}`: `have` the frames the device's cache holds |
| rest | — | nothing; asks topped up to 4 as frames land | nothing | nothing |
| step | `show(i ± 1)`: moves the frame shown, sets the direction once two steps agree, re-wants | a `request_frame` for each frame the new window misses | a `request_frame` for each frame the new window misses | one `want`, if the window misses a frame |
| scroll steadily | `show` each step | as a step, each step | as a step, each step | one `want` a step, coalesced to one an animation frame |
| turn back | `show` against the direction: the frames behind come first, held groups kept | `request_frame`s in the new order | `request_frame`s in the new order | one `want` |
| jump | `show(j)`: a new order around `j` | a `request_frame` a missing frame, 4 at a time; a run in progress ends | a `request_frame` for its head, then 4 at a time; a running list ends at it and is answered by `fill_ended`, its frames written before `next` still owed | one `want`; the server re-orders what it has not written |
| cine | `play(fps)`, `pause()`: `show` at a pace | as scrolling | as scrolling | as scrolling |
| ask for exact | `exact()`: the frame shown, from the exact session | `request_frame` on the exact session | `request_frame` on the exact session (one downloader: frame N + i on the one session, §10) | `request_frame` on the exact session |
| leave | the page closes | the session's close | the session's close | the session's close |
| network change | none: the downloader re-dials | `request_frame`s for every frame it is owed | `request_frame`s for every frame it is owed | one `want` with `have` |
| a frame fails | none: the downloader | `request_frame` | `request_frame`, always sent | `request_frame` |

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
at least `askDepth` (4) frames, sends the run as `stream_frames`; otherwise up to 4 `request_frame`s, each topped up as
one lands (`serveWant`, read). Under *nearby* the order alternates sides, so runs come only where the want ascends: the
dial, the whole series, the keep part (`serveKeep`). A `request_frame` during a run **ends** it on the server
(`planner.rs` `next`); after a jump the rest goes as asks, and only an explicit ask (`askFor`) re-issues the run on its
frame's envelope head. No product client sends `end_session` or `end_stream` (`../design/api-v0.md` §3: "the
transport's `endStream` has no product caller left").

### C · The want as a list of ranges

`{"op":"want","order":[[100,100],[101,101],[99,99],{"mix":[[102,148],[98,84]],"take":[3,1]}],"have":[[0,9]]}`
replaces the last. Each step is a range, inclusive, descending when its first end is the larger; a `mix` takes `take[k]`
frames from lane k in turn, a lane that ends giving its turns to the others (`wantOrder`'s own rule: "a side that ends
giving its share to the other"). The server walks the order, skipping frames it has sent in this session or that
`have` names; a frame out of range gets its own `frame_error` and the walk goes on. This is the downloader's own `want`
(glossary: "one `want` message that replaces the last") put on the wire. Without `mix`, the interleaving makes it 33 to
65 plain ranges at a 65-frame window, 320–600 B by direction; with it, 74–102 B without `have` (the example above is
96 B without its `have`, 111 B with it, the 4 B length counted; derived), checked against `wantOrder` at `g` 1
for each direction (derived, by its advocate; the still order with held groups not checked, it falls back to plain
ranges). Groups of G need none: whole groups are already ranges (7–9 at `g` 8).

### B · One message that states the window

`{"op":"window","at":N,"dir":-1|0|1,"count":K,"have":[[a,b],…]}` replaces the last. `dir` is the controller's
direction, set once two steps agree; `count` is frames, the decoded part plus the keep part the client converts from
its preset's time (*wider* is 10 s of the link's goodput, `downloader.js`: `Math.floor((goodput * cfg.keepMs) /
frameBytes)`); `have` adds to the server's skip set. The server computes `wantOrder(at, n, g, dir, held)`, cuts it to
`count` in whole groups, and sends that in order. It needs the same `held` rule (the groups of the last cut, used on a
one-step turn), so it must see every step. On a level series the level pictures go first, as `want()` orders them.

In both, `request_frame` stays: one frame now, sent before or not, for the exact frame, a truncated frame, a frame
lost with its decoder, or one the device let go (the in-memory cache drops a frame once full, `cache.js`: `if (inMemory
+ bytes.length > MEMORY_BYTES) return;`). So "the server sent it" is not "the device holds it", and that one message
covers the gap.

### Others, and why they are not finalists

* **D · Today with the run kept through an ask** (`ask-during-a-fill.md`'s first candidate, a lab lever `fill_resumes`, read in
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
  processing by applying only the cumulative result." And on frames already sent, §9.5.1: "When a subscriber narrows their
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

| | A, today | C, ranges | B, window |
| --- | --- | --- | --- |
| messages a gesture | inside a held window: 0; a step or jump with frames missing: one `request_frame` a missing frame, 4 at a time | 0 while the window is held; else 1, at most one an animation frame if coalesced (theory) | as C, but every step, for the `held` rule |
| bytes up a message | 38 (`request_frame` 120), 45 (`stream_frames` 46–199) | 74–102 with `mix`, without `have`; a whole series as one range | 47–49 (48 at `dir` −1, 49 at a four-digit `at`); 63–65 with `have` `[[0,55]]` (derived: §2's form, the 4 B length counted) |
| frames on their way when the window moves | arrive; the run ends; a head the run had in flight crosses twice | arrive; the server re-orders only what it has not written to the transport, up to Chromium's 6 MiB of credit behind it (`../WIRE.md` §Proposed), and never sends what the new want leaves out (*the two refusals*) | as C |
| a lost or late message | the control stream is reliable and ordered on all three wires: no loss inside a session; late, the server serves the old asks for that time | late: the old order for that time; no loss | as C |
| order against priority | asks above the run, each in ask order (`../WIRE.md` §Media streams) | one order, the client's; each stream ranked by its place | one order, the server's |
| a second quality | a second session to the exact series, its own downloader (`View.connectExact`, read) | the same; the exact session sends `request_frame` only | the same; a `quality` field to one session is the one-downloader design's question, not this page's |
| a resume after a reconnect | the downloader re-asks what it is owed by its records | one `want` with `have` | one `window` with `have` |
| a frame sent but not held | asked again by its records | `request_frame` | `request_frame` |
| state the client keeps | the want, the records, the run's frames, the ended set, asks in flight, asks on the wire, the epoch, the group chains | the want, the records, the epoch, the group chains | the same as C, and the last window, and still the order for its decodes and cache reads |
| state the server keeps | ≤ 8 asks in hand, the run's position | the order, a bit a frame sent, a position | the same, and the order's rule |
| WebTransport streams | a stream a frame, asks above the run | a stream a frame, ranked by its place | as C |
| a WebSocket | one ordered stream: send order | the same: send order is the order | as C |
| raw QUIC (`wt-pacs/1`) | the same bytes as WebTransport | the same | the same |

**The two refusals, read again.**

* [`reject-server-cancel.md`](../adr/reject-server-cancel.md) ruled on *latency*: does dropping asks the server still
  holds bring the wanted frame sooner? Measured no, but at `D ≈ 1` and three unique frames, which the ADR itself calls
  "not a strong null"; the ordering ADR now carries it. **A keeps the refusal**: its server serves every ask in hand
  whatever the client wants next (`planner.rs` `next`, read), and only a run's unwritten rest ends at an ask. **C and B
  supersede it** for frames the server holds and has not written: a new want replaces the last, the server walks the
  new order, and a frame of the old order that the new one leaves out is never sent. Written frames, up to Chromium's
  6 MiB of credit (`../WIRE.md` §Proposed), arrive under every candidate. Judged again (theory, derived where marked):
  * *Bytes sent for each byte needed* (the owner, 12-23). A frame the new want leaves out is not needed (§5's
    "needed"); sent, it raises the ratio; not sent and wanted later, it crosses once then. So dropping never adds a
    byte. C's and B's server holds the whole order, so it would write as far as the credit lets it, and what it has
    written crosses; unless it keeps no more than `askDepth` frames written and unsent, as today's browser keeps asks,
    C and B can send *more* stale bytes after a jump than A, not fewer (theory). That cap is part of C and B here, and
    under it the upper bound is **equal**: at most `askDepth` = 4 stale frames a jump under A, B and C, up to
    1 + 4/65 ≈ 1.06 at a 65-frame window of equal frames (derived; 1.00 under all three on `dbts_a1`, whose window
    holds the whole series). What C and B save over A is only the stale asks A's server still holds unwritten when the
    jump lands. Today's server serves an ask as read, then write (`../../server/README.md` §The loop), and the write
    returns once the transport takes the bytes, up to the receiver's 6 MiB of credit (`link.rs`
    `write_all_chunks(…).await`), so asks for frames that fit in the credit are written as fast as they are read:
    about the one frame being read, near zero on today's server, and zero when the link is the bottleneck and the
    credit is full of written frames (theory, read; not measured).
  * *Latency*, the ADRs' bound. Under A the wanted frame waits behind the old asks not yet written; under C and B it passes them: at most `(D − 1) · Tf`,
    `D` = `askDepth` 4, `Tf` a frame's time on the link, and nothing behind the credit. Bounded as the ordering ADR
    says; no candidate is argued on it, and §6's timed run decides.
* [`reject-server-ordering.md`](../adr/reject-server-ordering.md) ruled on three arguments. "Last-ask-wins is the wrong
  rule": no candidate uses ask recency. C and B key on the want, which is the ADR's "Keying on window *generation*
  instead of ask recency fixes that inversion. It does not save the idea."; what does not save it is the other two
  arguments, read below: the bound holds on latency, and the ADR's second argument (FIFO already orders by priority, so server ordering is "a **second, competing**" scheme) holds against B, not C. "The saving is
  bounded by one frame time": a latency bound, and no candidate is argued on latency. The third decides: "only the client knows the cursor position, the direction of travel, what is
  already cached, and the reader's speed". **It still rules against B.** B's numbers carry the cursor and the
  direction, but the order also rests on what the client alone holds: the groups the last want decoded (`held`, used on
  a one-step turn), where a group under decode starts, the decoded and kept parts, the level pictures, frames withheld.
  The client keeps ordering its decodes and cache reads by the same order (`store.want(this.want(), …)`), so B makes
  two copies of the order. One implementation shared by the server and the browser (the browser already runs WASM)
  would answer it; short of that, the objection stands. **C agrees with the ADR**: "The client encodes priority as
  ask order" becomes one statement of that order that replaces the last. It does undo the ADR's §5 "the server keeps
  no ask queue": C's server holds the order and a set of frames sent.

## 5 · What changes in the code, counted, and a frame sent twice

Counted by reading at `f893d7743`, lines including comments; not built, so a build's count will differ.

| | C | B |
| --- | --- | --- |
| client, goes (`downloader.js`) | the run and ask translation: `serveWant` 33 → about 10, `forgetEnded` 9, `waitedOn` 4, `nextRun` 5, `runEnd` 5, `fillHandlers` 25, `issueFill` 9, `addToFill` 7, `ask`'s hold and release in 26, and the state `wanted`, `ended`, `runs`, `asksInFlight`: about −130 | the same, about −130 |
| client, goes (`frame-session.ts`, `ws-session.ts`) | `fillFrames`, `endStream` and the run's bookkeeping | the same |
| client, added | the want to ranges and `mix`: about +25 | the window's numbers, `have`: about +20; the order stays (it orders decodes) |
| server, goes (`planner.rs`, `common/fod`) | the run (`Fill`, `fill_step`, `fill_range`, the lab lever `fill_resumes`), `EndStream`, `EndSession`: about −90 | the same, about −90 |
| server, added | the order's walk, `mix`, a bit a frame sent: about +50; the cap of `askDepth` frames written ahead (§4), uncounted | `wantOrder` and `decodedCount` in Rust (about 30 lines in JS), the level rule, a bit a frame sent: about +70, or one shared implementation |
| message kinds, client → server | 4 → 2 | 4 → 2 |
| the native client | puts its own order on the wire (`client/native/src/view.rs` `want`, nearest first, no direction, no groups) | sends numbers; the server's order replaces its own on the wire |
| tests that go | `planner.rs`'s run tests (about 8), the downloader's run and re-ask tests | the same |
| the lab | 23 lab files name `request_frame` or `stream_frames`, 59 with `requestFrame`, `fillFrames`, `end_stream` or `endStream` (`git grep -l` at `f893d7743` `-- lab`); `request_frame` stays, the runs' callers change | the same |
| changes, uncounted | the WASM client's fill and `end_stream` (`client/transport/wasm/src/session.rs`, `lib.rs`); the message types (`client/transport/ts/wire.ts`) and the built `ts/dist/session.js`; the contract (`client/contract/clauses.ts`, whose `cancellable` clause checks "end_stream was sent", `dispatch-rig.ts`, `downloader-rig.ts`, `ring.ts`, `ask-during-fill.html`); the tests `client/transport/ts/test/run.ts`, `client/view/window.test.mjs`, `server/src/transport/server.rs`'s three wire tests (`stream_frames_range_arrives_whole_and_alone`, `empty_stream_frames_is_the_whole_series`, `end_stream_stops_a_fill_on_the_wire`) and `pipeline.rs`'s refusal test; `client/telemetry/` (`parse.ts`, `report.ts`, `session-telemetry.ts`, `wrap-session.ts`, `test/run.ts`); `scripts/perf_counts.mjs`; `server/README.md`. From `git grep -l "fillFrames\|stream_frames\|end_stream\|endStream\|EndStream" f893d7743 -- ':!docs' ':!lab'`; the viewer's `fillFrames` (`viewer.js`, `telemetry.js`) is a telemetry count, not the message | the same |

**A frame sent twice** (derived, not measured). Today, a jump whose new head a run had in flight sends that frame again
(`serveWant`: "The head is asked at once, so a head the ended run had in flight crosses twice"). With F the bytes of the
frames kept and f the head's, that is **1 + f/F sent for each byte needed** a jump: for `dbts_a1`, a frame of 56, about
**1.018** for a jump that lands on a frame a run has in flight, and 1.00 for every other gesture. Under *nearby* runs
are rare (§2 A), so this is a minority case, its frequency not measured. *Corrected 2026-12-24:* not the head alone, and not
rare. On a jump during a fill the server wrote every frame the fill had in flight at the ask again, 1.24–1.29 × frames
written for each byte needed on every QUIC arm and form (measured, `docs/transport/evidence/the-window-from-the-delivered-rate.md` at `56e6a4ddd`
§9 on `claude/sent-bytes-fix`, `dbts_b1`); a next list issued when the last one's final frame
landed sent that list's frame still on its way again, 1.050 × (measured, PR 774; fixed in the release since `f28f488eb`). §7 gives both causes and their fixes. B and C keep a bit a frame sent and send none
twice in a session: **1.00**. Across a reconnect all three resend a frame cut mid-way (its bytes so far are lost); `have`
and today's records keep every held frame from crossing again. A frame sent but dropped by a full in-memory cache is
asked again under every candidate. "Needed" is a frame the preset keeps; what the preset fetches and the reader never
sees is the preset's cost, the same under each candidate.

## 6 · What decides, and what would refute each

* **The reader's wait, C or B against A**: theory says a tie under *nearby* where the frame, not the round trip,
  dominates (the ordering ADR's bound), and the reordering reaches only what is not yet written to the transport.
  Refuted if a jump during a fill waits longer than under A with the send-window lever, beyond the A/A spread
  (×0.980–1.008, `ask-during-a-fill.md`), interleaved, on that page's cells. The candidate is refused as the default then.
* **C against B, where the order lives**: the team's call. B needs one shared order (or a golden table both suites
  check) and a server deploy for each change to a preset or the 3:1 rule; C keeps both clients' orders their own and
  their policy client-only.
* **Worth changing the wire at all**: refuted, and A at its best kept, if a trace of today's product under *nearby*
  shows a frame sent twice under 1 % of bytes and few jumps during a run, **and** a built C does not come out lower in
  lines once the downloader's and the lab's tests are ported.

## 7 · A frame asked again is sent again (2026-12-24)

**The rule.** Every message that names a frame (the opening ask, `request_frame`, a list) makes the server send that
frame after the message, whether or not it sent it before in the session. The server never leaves a named frame out on
its own memory. A second crossing is avoided by the client alone: it does not name a frame **on its way**, which is
exactly a frame it named that has neither landed, nor failed (a `frame_error`, a stream it stopped, the session lost),
nor been named unwritten by a `fill_ended`. Today's server holds the rule (read: `planner.rs` keeps no set of frames
sent; the lab lever `fill_resumes` alone keeps one, inside a list, of frames an ask served, each already sent after
its ask). What today's wire lacks is the last clause: when an ask ends a list, the client cannot tell a frame the list
wrote, still on its way, from one it never wrote (PR 667's reading: "an unwritten frame and an unarrived one look the
same: no stream, no bytes").

**Whether the server should remember what it sent, simplest first.** `D` = `askDepth` 4, `W` the window's frames, all
frames taken equal; x is sent for each byte needed.

| | no memory | memory for the reports only (**recommended**) | memory that skips |
| --- | --- | --- | --- |
| the server keeps | nothing past the running list | a bit a frame written in the session, and counts | a bit a frame sent; a named frame whose bit is set is not sent |
| a frame named again | sent | sent, and counted as sent twice | not sent, unless a message is made to pass the memory |
| **lost with its decoder** (a decoder lost with frames in hand, `lose`, `downloader.js`) | asked again, sent | the same | skipped: missing unless asked by the passing message |
| **let go by the cache** (`cache.js` evicts nothing, but past 256 MiB in memory, where OPFS refuses, keeps no new frame, and drops one failing its digest on read; the view's store trims to a budget, `controller.js`) and wanted again | asked again, sent | the same | skipped: the reader waits for it to the stall (PR 667's reason to rule it out) |
| **cut by a stop** (the client stopped a stream it could not read; the server counts that frame served) | asked again, sent | the same | skipped, unless a stop clears its bit, which races the ask |
| **timed out** (no byte for 15 s, `FRAME_TIMEOUT_MS`) and landing late, when the session drops it (no waiter, `deliver`) | asked again, sent: crosses twice, counted | the same | skipped: the late copy was dropped, so it is missing |
| **a reconnect** (a resume or a recycle) | a new session: what the client lacks is asked; a frame cut mid-way crosses again | the same | the new session's memory is empty: the same |
| a page loaded before the change | as today | as today | forgets an ended list's frames, re-asks them and is skipped (PR 667) |
| ways to lose a frame | **none** | **none** | **five**, each closed only by the client choosing the message that passes the memory |
| sent twice | only if the client names a frame on its way | the same, and the report shows it | never |
| x on a jump during a list | 1.00 with `fill_ended` (measured, PR 667: `dbts_b1` frames 0–15 and 40, the relay, 20 Mbit/s, 40 and 150 ms); 1.24–1.29 today without it (measured, `the-window-from-the-delivered-rate.md` §9 on `claude/sent-bytes-fix`) | the same | 1.00 (theory), the same frames saved |
| x on the opening list | 1.002 today, PR 774's fix in the release since `f28f488eb`; 1.050 before it (measured, `dbts_b1-q8-g8`, an LTE stand-in) | the same | 1.00 (theory) |
| frames sent and not needed at a jump, under every column | up to `D` − 1 asks the server holds, served (§8); the list's frames written before the ask reached it; at most 1 + (`D` − 1)/`W` for the asks, 1.05 at a 65-frame window, 1.00 on `dbts_a1`, whose window holds the series (derived) | the same | the same: what the server wrote it cannot unsend |
| server state | the list's position | + `n` bits a session (7 B at 56 frames, 125 B at 1 000) | the same bits, and every message checked against them |
| client state | what it named and has not had: today's records | the same | the same, and which message to use to pass the memory |

**So memory that skips buys nothing the client's bookkeeping does not already need** (theory, read): the client must
know what it lacks under every column, and under memory that skips it must also know when the server would skip, which
is the five rows above. Its one gain is to hide a client that names a frame on its way, and the two such defects found
(the list ended by an ask, the next list issued before the last one's frames landed) were found by counting what the
server wrote twice: memory that skips would have hidden them, memory for the reports shows them. **Recommended: memory
for the reports only, no memory that changes what is sent: the server's counts of what it wrote (§9).** The numbers do
not argue for the memory that skips: with both fixes the measured x is 1.00 and 1.002, the cases measured; PR 774's
is in the release.

**A want that replaces the last, without the memory** (theory). C's server walks the newest want and drops what it
has not written of the last. The client builds each want before it knows what the server wrote of the last, so it
either names again the frames of the last want not yet landed, and the server, keeping no memory, writes again those it
had written (up to what the server writes in a round trip, on every want, a steady scroll's every step), or leaves
them out, and loses those the server had dropped. Lossless and sent once needs the server to answer each want with
where it stopped the last: `fill_ended` on every gesture, which is today's list with its answer, plus the dropping of
held asks, at most `D` − 1 = 3 frames a jump (§8). So the want on the wire adds nothing the proposal lacks but that drop.

## 8 · A jump: the same message, or one of its own (2026-12-24)

Under the proposal (§0), read in `serveWant` and `Planner::next`; `D` = `askDepth` 4, `Tf` a frame's time on the link.

| the jump lands | with the same messages | with a message of its own, `{"op":"jump","frame":J}` |
| --- | --- | --- |
| at rest, nothing owed | `request_frame` J, then asks topped up to `D`; nothing sent for nothing | the same, one message in place of the first ask |
| with asks owed (at most `D`) | J is asked once one lands (`askDepth − owed`), and the server serves the asks it holds first: J waits behind at most `D` frames, which arrive and are not needed if the jump left them (theory) | the server drops the asks it holds and has not started, answering each, else the client cannot tell them from frames on their way (§7); J goes next |
| during a list | the ask for J ends the list; `fill_ended` names `next`; the list's frames before it land and stay owed, those from it on are asked again if still wanted | the same, and the asks held dropped |
| on frames already held | nothing sent | nothing sent |
| over a WebSocket | the same; the socket is ordered, so what the server wrote is behind J whatever is sent | the same: a written frame cannot be dropped |

**Lines** (estimated by reading, not built): the same messages, 0. A message of its own: in the server, the drop of the
asks held and their answer (a new message kind, or a `frame_error` reason the client must tell from a refusal), about
+20 in `planner.rs`, `fod` and the pipeline; in the client, sending it in place of the first ask and owing the dropped
frames again, about +15 in `downloader.js` and each session; two clients more (WASM, native) to teach it.

**What either cannot say.** The same messages cannot say "the asks you hold are no longer wanted": at most `D` − 1 = 3
frames held past the one being read cross for nothing, x up to 1 + 3/`W`, 1.05 at a 65-frame window and 1.00 on
`dbts_a1` (derived), and J waits behind them, at most (`D` − 1)·`Tf`, the bound the cancel ADR measured as a null at
`D` ≈ 1 and itself called "not a strong null". A message of its own cannot say more than its head: the window after J
goes as asks or a list either way, and it cannot unsend what the server wrote.

**Recommended: the same messages.** A message of its own is worth its two message kinds only if the first version's
counts (§9) show the asks held at a jump costing more than the jump's own A/A spread in wait, or 1 % of the bytes.

## 9 · What the first version tracks (2026-12-24)

What is kept today (read): the page's visit report (`client/viewer/telemetry.js`, `docs/adr/telemetry-in-production.md`
§8) carries `view.bytes` and `view.linkFrames` (the downloader's `arrivals`, counted in `arrived`), `frames.received`,
the reader's `steps` (each step's frame and the ms until its picture), errors by code; the server logs one `session
path` line a session (MTU, RTT, window, packets sent and lost, `report_path`). Not kept: what the server wrote, frames
written twice, a frame that lands with nothing owed (dropped by the session's `deliver` and counted nowhere), why a
frame was asked again.

| tracked | by | it answers |
| --- | --- | --- |
| frames and frame bytes written, and of them written more than once, a session | the server, on its `session path` line, from the bit a frame of §7 | x sent for each byte needed, from the server's side; whether any frame crossed twice |
| lists started, ended with frames left, and the frames `fill_ended` named unwritten | the server, the same line | how often a jump lands during a list, and what it cost |
| asks served and refused | the server, the same line | the depth the client kept, and any refusal |
| frames named, landed, landed again, landed with nothing owed, and **owed when the session ended** | the page, in the visit report | x as the reader's device saw it; a frame named and never landed nor failed is a lost frame, and must be 0 |
| frames asked again, by cause: a stop, a timeout, a decoder lost, the cache let go, a resume or recycle | the page, the same report | how often each repair of §7 runs, and whether one dominates |
| the wait of each jump, the asks owed when it landed | the page: the `steps` already give the wait; the asks owed is a field added | whether a jump message of its own (§8) is worth building |

Each count is an integer the page or the server already computes in passing (theory: no new timer, no new
message). Where the server's report is written, its log or the page's report, is the design of the report's place
(`docs/adr/telemetry-in-production.md` §10, proposed on `claude/reports-in-server`, PR 783), not this page's.

## 10 · With one downloader (2026-12-24)

If the team chooses one downloader for both series (`docs/client/evidence/exact-frames-as-further-indexes.md` at `a2eb29d45` on
`claude/one-downloader-trial`, PR 771, E: the exact frames as entries `N..2N−1` of the view's series on one session),
the exact ask is the one-frame ask. Only these rows of §0 change:

| message | two downloaders, today | one downloader |
| --- | --- | --- |
| the exact ask | `request_frame {frame: i}` on the exact session | `request_frame {frame: N + i}` on the one session, ranked in its own band above the view's asks (E's lab key `--exact-from N`) |
| the list | `stream_frames` on each session | the view's lists stop at `N − 1`; an exact frame is never in a list |
| the opening ask, a close, a refusal | one each per session, two a page | one a page; one admission place, not two |
| `fill_ended` | on the view session | the same for a view ask; an exact ask keeps the running view list (E's build: "an ask `≥ N` keeps the fill"), so none follows it |
| over a WebSocket | a socket a series | a socket a series stays: one ordered socket would put the exact frame behind every fill byte written (the trial page's §1) |

The rule of §7 holds unchanged: an exact frame named again is sent again. Measured there, E sent nothing twice
(PR 771's readings, `dbts_b1`, the link relay, one container); its jump soon after the press passes on DEEP18 and LTE
since its fix `e13999f2f`, and its loss form's tail is being traced.

## Advocates

Each a fresh subagent of the session that wrote this page, given none of its text to write, reading the first draft (`68f929564`) and the code, 2026-12-23. Their
corrections are taken above; what stays is their case.

**For A, today's messages.** *Corrections taken:* two kinds used, not three; a jump goes as asks, not a run; runs are
rare under *nearby*; "kept" depends on the cache. *A at its best*, three changes and no new state: (1) remove
`end_stream` and `end_session`, which no client sends, as the ordering ADR says of an ignored message ("an ignored
message is worse than no message"); (2) a `request_frame` for a frame the server is still writing rides that stream,
so the head never crosses twice, with no client change (`deliver` resolves a waiter by index whatever stream carries
it); (3) the send-window lever, where the measured gain came from. *Its case:* the closest thing to B and C, a run kept
through an ask, lost alone (read); a server that cannot reorder cannot order wrongly (read, the ADR); the client knows
what four numbers cannot say (read); the bytes up are under 0.1 % of a DBT frame's (derived); 23 lab files (59 with the
client's method names, §5) and every past measurement speak today's wire (read). *Would change its mind:* a trace where jumps during a run are common and
twice-sent bytes exceed about 1 %; a built B or C that is lower in lines with the tests ported.

**For C, the want as ranges.** *Corrections taken:* the plain range counts by direction; the native client already has
its own order; B's numbers lose client state, so the ordering ADR still applies to B; C does touch the ADR's §5; a
client that lets a frame go needs `request_frame`. *Its case:* the order needs decoder and cache state only the client
has (read); C's server only executes the order it is given (read, the ADR); policy changes never touch the server
(derived); both clients already make an order and C puts it on the wire unchanged (read); `mix` costs 25–55 B over B
(derived). *Its weaknesses:* `mix` is about 10 lines of server logic; the still order with held groups is unchecked;
each client keeps its own order code. *Would change its mind:* B carrying that state in a few fields, shown by a test
that diffs the two orders; the team choosing one order for both clients.

**For B, the window.** *Corrections taken:* `wantOrder` takes no counts, so the message is `at`, `dir`, `count`, not
`ahead` and `behind`; *wider* is time converted on the client; the cache's in-memory part drops a frame once full; the
order does not leave the client; 47–49 B. *Its case:* one message a gesture (read); the server knows the whole order,
so its disk reader can plan further than `ASKS_AHEAD` (8) (derived; the disk gain theory); the native client sends a
few numbers (read). *Its weaknesses:* two copies of the order unless one implementation is shared; each change to the
order needs a server deploy; reordering reaches only what is not written to the transport; the `held` rule needs every
step on the wire. *Would change its mind:* the order not shareable as one implementation, or a shared table drifting
in a test; the team wanting to tune the order on the client without a deploy.

## For the owner, in plain words

*Rewritten 2026-12-24.* Today the browser decides what to fetch and asks the server for it one image at a time, four
at once, or, when the images it wants run upward, as a batch. The server keeps no memory of what it sent, so anything
asked again is sent again, and no image can be lost there. What wasted bytes was the browser asking again for an
image already on its way: after a jump in the middle of a batch, about a quarter more image bytes than were needed, and
about 5 % at the opening, both measured. The opening's fix, in the browser alone, is already in the release: nothing
was sent twice with it. The jump's fix, one short new message from the server saying where it stopped the batch, is
built and measured on its own branch and still to merge; with it, nothing was sent twice.
So the proposal keeps today's messages, adds that one message, drops one that no program sends, and gives the server
no memory that could leave an image out: it remembers what it sent only to count it, so that a repeat shows in the reports
instead of being hidden. A jump needs no message of its own: one could save at most three images a jump, and the counts
will say whether that ever matters. If the two downloaders become one, the lossless image is asked with the same
one-image message. The earlier proposal, sending the browser's whole wish list, is withdrawn: it needed the server to
remember what it had sent, and that memory is how an image gets lost.
