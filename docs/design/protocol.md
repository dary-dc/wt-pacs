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

## The table the team will see

Under *nearby*, a series larger than the memory window (a dial's `?ask=` aside). The methods are `View`'s
(`client/view/view.js`); what they do is read from `controller.js`.

| gesture | `View` method, and what it does | today (A) | proposed (C) |
| --- | --- | --- | --- |
| open | `View.dial`, `connect`: dials, sends the opening want (frame 0's order) | `stream_frames` for the opening run, or up to 4 `request_frame` | `want {order, have}`: `have` the frames the device's cache holds |
| rest | — | nothing; asks topped up to 4 as frames land | nothing |
| step | `show(i ± 1)`: moves the frame shown, sets the direction once two steps agree, re-wants | a `request_frame` for each frame the new window misses | one `want`, if the window misses a frame |
| scroll steadily | `show` each step | as a step, each step | one `want` a step, coalesced to one an animation frame |
| turn back | `show` against the direction: the frames behind come first, held groups kept | `request_frame`s in the new order | one `want` |
| jump | `show(j)`: a new order around `j` | a `request_frame` a missing frame, 4 at a time; a run in progress ends | one `want`; the server re-orders what it has not written |
| cine | `play(fps)`, `pause()`: `show` at a pace | as scrolling | as scrolling |
| ask for exact | `exact()`: the frame shown, from the exact session | `request_frame` on the exact session | `request_frame` on the exact session |
| leave | the page closes | the session's close | the session's close |
| network change | none: the downloader re-dials | `request_frame`s for every frame it is owed | one `want` with `have` |
| a frame fails | none: the downloader | `request_frame` | `request_frame` |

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
are rare (§2 A), so this is a minority case, its frequency not measured. B and C keep a bit a frame sent and send none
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

Today the browser decides what to fetch and tells the server one frame at a time, four at once, or, when the frames it
wants run upward, as a run. After a jump that is one message per missing frame, up to 65 for a large series, and a
frame a run had already sent can be sent a second time. The proposal is that the browser send its whole list of
wanted frames, in its order, as one short message that replaces the last; the server walks that list, remembers what
it has sent and never sends a frame twice. A single message, "this frame now", stays for the exact frame and for a
frame that went wrong. That is one message a gesture, about 130 lines fewer in the browser and roughly even on the
server; a single step or a steady scroll is already one short message today, so the gain is on a jump or a turn back.
Unlike today, when the reader moves away the server also drops frames it holds but has not started sending, which
reverses an earlier decision against cancelling. It saves little: today's server sends the frames asked as fast as it reads them, so at most about the one
frame it is reading, and only if the server sends no further ahead than the browser asks today; with that limit, the
frames sent for nothing after a jump are bounded the same under every option. The other option, the browser saying only where the reader is and which way they go, is shorter on the wire,
but the server would then have to repeat the browser's ordering rule, which depends on what the browser has decoded;
it is worth it only if the team wants one ordering for the browser and the native app, built once. Neither option is
shown to be faster: on today's links the wait is the link's, and the one comparable measurement was a tie. Nothing
changes until the team chooses and a timed comparison passes.
