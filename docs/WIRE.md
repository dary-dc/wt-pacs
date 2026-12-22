# Wire

What a session carries, byte for byte. Over WebTransport: one bidirectional **control** stream,
which the client opens, carrying FoD messages; and the server's unidirectional **media** streams,
carrying one envelope per frame. Over a WebSocket, the same bytes (§The WebSocket mapping); over
raw QUIC, for the native client, the same streams (§The raw QUIC mapping).

**Media-complete:** a frame is complete when its envelope's last byte arrives; there is no
acknowledgement message. The server's banner prints what a client dials: `wt_url=`,
`cert_sha256=` (the hash a browser pins through `serverCertificateHashes`), and `ws_url=` with
`--websocket`; `stream_mode=` went with the shared stream (the release, 2026-12-11).

The series on disk is SBND, [`FIXTURES.md`](FIXTURES.md). What each client does with these bytes is
[`CLIENTS.md`](CLIENTS.md).

## FoD messages

FoD names the control messages: the client's asks and the server's refusals. On the control stream
each message is `[4B LE len][JSON]` — little-endian, unlike the envelope — tagged by `op`
(`common/fod`, `client/transport/ts/wire.ts`). The server refuses a length of 0 or over 64 KiB
(`MAX_FOD_LEN`) before allocating it; a message it cannot read ends the session. A client's longest message
is 56 B, `stream_frames` with both ends at `u32::MAX`. *Corrected 2026-10-16:* the cap was 4 MiB.

**A goodbye is not an error.** No client sends `end_session`: a session ends with the client closing
it, a FIN on the control stream between messages, a stop on the control stream (`STOP_SENDING`, as
dropping its receive half does), or a WebSocket Close. A client that leaves calls `close()`. Each is a normal end, logged
`session closed by peer` at INFO, and a send it interrupts is part of it; a malformed message, a
timeout or a protocol abort is a WARN. On QUIC the peer's close is read from quinn's close reason, the
peer's application close or wtransport's local close answering its `CLOSE_WEBTRANSPORT_SESSION`, so
an HTTP/3 violation by the peer, which wtransport also answers with a local close, reads as one too.
**A stop on a media stream ends that stream only**, whatever its code, as QUIC scopes the frame: "STOP_SENDING
requests that a peer cease transmission on a stream", its Stream ID field "carrying the stream ID of the
stream being ignored" (RFC 9000 §19.5). The server drops the rest of that frame, counts it served (a fill
goes on past it), and serves the session on; a client that still wants the frame asks again. A client
stops a media stream when it cannot read an envelope there: it fails that frame with the reason (`invalid
frame length N`, or truncated), cancels the stream's reader, and stays connected, the TypeScript and WASM
clients alike. The TypeScript client also stops the stream of a fill frame that a new want dropped, so the asked
frame does not wait behind it ([`transport/evidence/a-jump-during-a-fill.md`](transport/evidence/a-jump-during-a-fill.md));
the WASM client does not. So a server framing bug shows on the client, as that frame failed, and not in the server's
log, where the stop is a DEBUG line. *Corrected 2026-12-12, a wire change (the owner's call):* "A stream
stop is a goodbye whatever its code", on any stream, so the WASM client's stop on an envelope it could not
decode ended its session as a side effect, while the TypeScript client stopped nothing and stayed. A page
loaded before the change still holds a session its stop used to end, until the page closes it. Over a
WebSocket the Close excuses only a failure on the socket: a read from disk that fails is a WARN even
when the client's Close, or its echo of the server's, arrives first. *Corrected 2026-10-03:* every
ordinary session used to end as a WARN, and skipped the per-frame grace below. *Corrected
2026-10-04:* a client walking away mid-fill still did, in 8 of 30 sessions — those where its
stream's stop reached the server before its close, so the write failed as stopped.

| Message | Direction | What the server does |
| --- | --- | --- |
| `{"op":"request_frame","frame":N}` | client → server | one `Command::Frame`; served with any asks already in hand named as upcoming |
| `{"op":"stream_frames","from":A,"to":B}` | client → server | a fill of `A..=B`; either end may be omitted (`from` → 0, `to` → the last frame), `{}` is the whole series. Recited until done, until `end_stream`, or until any other message arrives (§An ask during a fill) |
| `{"op":"end_stream"}` | client → server | ends a running fill at the next frame boundary; the session goes on. Without a fill, nothing |
| `{"op":"end_session"}` | client → server | ends the session |
| `{"op":"frame_error","frame_index":N,"reason":"…"}` | server → client | a refusal. Ignored if a client sends one |

**Refusals.** A frame out of range is refused with `frame index N out of range (count)`; a fill
range outside the series with one `frame_error` at `from` (0 when omitted), reason `StreamFrames
A..=B outside 0..=last`; an empty series with `series is empty`. A refusal takes no media stream.

**Depth is the client's.** The real-time path is one `request_frame` per message, and the client's
window ([`adr/client-window-depth.md`](adr/client-window-depth.md)) is how many it keeps
outstanding. An ask-reader task owns the control stream and feeds a planner, which keeps up to
`ASKS_AHEAD` (8) asks in hand and names what follows the current frame, so the tile reader can
start up to `TILE_SLOTS` (4) reads at once
([`adr/frame-framing-and-loop-shape.md`](adr/frame-framing-and-loop-shape.md) §6d). A run from
start to end without naming every index is `stream_frames`, not a large batch (§6c there).

**A group ask is G pipelined `request_frame`s.** `request_frames` left the wire on 2026-10-03
(`202644d`); the server had already turned it into one `Command::Frame` per index, so G
`request_frame`s in a row give the planner the same input, order and per-index refusals. A fill of
whole groups is `stream_frames {from: k, …}`. Not measured: with pipelined asks the first frame may
be planned before the rest are parsed, so its read-ahead can name fewer upcoming frames; the bytes
are identical.

`CancelFrames`, `generation` and `RequestPath` were removed:
[`adr/reject-server-cancel.md`](adr/reject-server-cancel.md),
[`adr/reject-server-ordering.md`](adr/reject-server-ordering.md).

## The envelope

```text
[4B BE envelope_len][4B BE display_index][coded frame …]
envelope_len = 4 + coded frame bytes
```

The coded frame is the bundle's entry as stored, whatever its codec: an HTJ2K codestream or an AV1 payload
([`av1/payload-format.md`](av1/payload-format.md)); the series' metadata names the codec, not the envelope.
Every frame is length-prefixed in every stream mode. `common/frame-envelope` is the one definition:
the server streams its `frame_head` before the codestream, clients `unwrap`, and
`the_head_is_the_envelope_length_then_the_index_big_endian` pins the bytes. A frame is
identified by its index, never by the stream it came on. Clients fail the frame and stop a stream whose
`envelope_len` is under 4 or over 64 MiB (`MAX_FRAME_LEN`, checked by the crate's `envelope_len` in the
Rust clients and the harness; `wire.ts` holds the TypeScript copy), and a series holding a larger frame
fails to open ([`FIXTURES.md`](FIXTURES.md#sbnd-series-bundle)). Clients name a frame whose stream ends
before `envelope_len` bytes ([`CLIENTS.md`](CLIENTS.md#a-truncated-frame-is-a-failure)).

## Media streams

One uni stream a frame, finished after it; the session waits up to 2 s for outstanding finishes when it ends,
however it ends. Every frame asked by name ranks above every frame a fill recites, each kind in ask order, so an
ask during a fill is not queued behind the fill and a lost frame's retransmit goes before newer frames' data.
Clients read every uni stream the server opens as a sequence of envelopes, so a client that reads one stream of
many frames (the shapes before 2026-12-02) reads these too.

Why, and the shared stream it replaced (the release's default to 2026-12-11, `--stream-mode`, its last commit `5d0d454cc`):
[`adr/stream-shape.md`](adr/stream-shape.md) §Asks first.

## The send path

Each frame is written as two chunks: the 8-byte head, then the whole codestream as `Bytes` over a
buffer from the server's frame pool (`server/src/media/frame_pool.rs`). quinn holds that buffer
until the peer acknowledges it and the pool gets it back, so a frame is copied once — page cache
into the buffer — and never into quinn's send buffer. The bytes are process-private; `server/`
has no memory mapping ([`adr/disk-access.md`](adr/disk-access.md)).

*Corrected 2026-09-26, in place:* this section said the codestream was written in 64 KiB
`READ_WINDOW` pieces through `write_all(&[u8])`, leaving one full-frame copy into quinn's send
buffer. That was the send path before whole frames were handed to quinn over pooled buffers; the
code today is `link.rs` `write_frame`. The copy-cost knee sweep once listed as open against
that copy (link rate against memcpy time) was never run and now has no copy to price. Over the
WebSocket the codestream is still split, every 64 KiB (§The WebSocket mapping).

## An ask during a fill

**An ask does not wait for the fill, because the fill stops.** It does not overtake a running
fill; it replaces it. While a fill runs, the planner checks for new messages between frames, and
any message in hand ends the fill — a `request_frame`, a batch, a new `stream_frames`, an
`end_stream` (which is then consumed), an `end_session`. There is no saved position: the fill does
not resume. The asked frame is served next, and a client that still wants the rest of the run asks
for it again; the downloader does so by itself. That re-ask is this shape's cost ([`client/evidence/re-asking-the-fill-after-an-ask.md`](client/evidence/re-asking-the-fill-after-an-ask.md)), which row 229 only
shortens; queue row 249 proposes a server that keeps the fill and moves the asked frame to its front.
Tests: `a_data_request_during_a_fill_ends_it_and_is_served_next` (`planner.rs`) and `request_frame_during_fill_switches_to_on_demand` (`server.rs`, "fill kept
reciting after the mode switch").

```
client                                   server: planner                   media stream
  │ stream_frames 0..199  ───────────────►  fill 0, 1, 2, …   ───────────►  0 1 2 … 40 41 42 43 44
  │ request_frame 120     ───────────────►  between two frames: a message
  │                                          in hand ends the fill
  │                                          serve 120 next    ───────────►  … 45 (in flight) 120
  │ stream_frames 46..199 ───────────────►  a new fill, if the client still wants the rest
```

*The shared stream's, to 2026-12-11 in the release; since then the asked frame's stream outranks every fill stream (§Media
streams), so it no longer waits behind the fill already written.* So a fill and an ask never share the connection,
and there is nothing for a stream priority to order: the fill's stream has stopped being fed. What the ask waits
behind is **what of the fill is already in flight** — written into the send window and not yet delivered. Ask-order
priority (`per-frame`) does not shorten that: the fill frames already written were asked first, so they outrank the
ask's frame.

**What it costs.** `lab/window-harness/src/bin/ask_during_fill.rs`, browser-free, against
`series-server` in `shared` mode over a synthetic 200-frame series of 250 KB frames, measured in
the container, one client, no shaping. Each round a fresh session: start the fill, send
`request_frame` for a frame the fill has not reached, stop the clock on that frame's last byte.
Nine rounds per position, positions interleaved and their order rotated:

| ask arrives at | n | ask → last byte (ms) | frames in flight | fill frames delivered after |
| --- | ---: | ---: | ---: | ---: |
| 10 % of the fill | 9 | **2.79** [1.69 … 5.33] | 5 | 6 |
| 50 % of the fill | 9 | **3.40** [3.09 … 4.93] | 5 | 6 |
| 90 % of the fill | 9 | **2.82** [1.65 … 4.66] | 4 | 5 |

Where in the fill the ask lands makes no difference: the ask waits behind the four or five frames
in flight, about 1.1 MB, and not behind any of the fill still to come. **What the fill pays is the
rest of itself**: across all 27 rounds 3 to 8 more frames arrived after the ask, then nothing — at
10 %, 180 frames of stated intent discarded. That is a protocol cost, not a delay.

The number to carry is **"the ask waits for the send window to drain"**, not "3 ms". Loopback is
CPU-bound where a link is congestion-bound: on a link with a large bandwidth-delay product the
window holds more, and the ask waits behind more of it. Over the WebSocket the same holds with the
TCP socket buffer in place of the send window; the two are not the same size, and neither link
case is measured. Seen from the client, against the real server with a 2 MB send window:
[`CLIENTS.md`](CLIENTS.md) §The contract suite. A client's `endStream()` is a different thing
and is not measured here.

### Proposed: one queue, an ask moves its frame to the front (row 249)

*Proposed 2026-10-15 (queue row 249, the owner's idea). Nothing changes before the owner's yes.*

**The problem.** An ask and a fill compete: the ask ends the fill (above) and the client rebuilds it. Two costs
follow, each measured on its own:

* **The fill pays for the re-ask.** The wire idles from the ask until the client's new `stream_frames` arrives. Row
  229 moved the re-ask to the asked frame's envelope head, and the 10 % fill gained up to 256 ms
  ([`transport/link-conditions.md`](transport/link-conditions.md) §Re-measured, *ASKTHENFILL*). That is a measure of
  the gap, which stays.
* **The ask waits behind the fill already written to quinn**, up to the receiver's 6 MiB of credit in Chromium
  (link-conditions.md item 9): 3.1 s at 18 Mbit/s in row 211's `shared` arm
  ([`native/quic-compared.md`](native/quic-compared.md) §9.7).

The client carries the rebuild: with row 229 in, `asksInFlight` and its gate on the fill, the hold-and-release in
`ask()`, three `refill` modes (two removed 2026-12-01; the head re-ask is the one behaviour), and a head callback
through `requestFrame`.

**Candidate 1, one queue (the owner's).** The server holds what the client wants as one ordered queue. A fill
appends its run, and an ask moves its frame to the front, or puts it there if the fill did not hold it. An ask never
ends the fill, so nothing is asked again. The order stays the client's: asks before fill frames, the rule the
downloader already uses for its decoders ([`ARCHITECTURE.md`](ARCHITECTURE.md) §The downloader). So
[`adr/reject-server-ordering.md`](adr/reject-server-ordering.md), which rejected a server ordering asks by a rule of
its own, does not apply.

* **On the wire:** a `request_frame` during a fill is served next and the fill resumes behind it, skipping a frame
  already sent. `stream_frames` still replaces a fill and `end_stream` still ends one. A client that re-asks the
  remainder still works: its `stream_frames` replaces the fill with the same frames.
* **What it removes** (read from the code, not built): the client code listed above, and in the planner the end of
  the fill on a data request.
* **What it adds:** the planner keeps the fill's position across the asks it serves, and the frames served ahead of
  it. After each ask the fill's reader starts its read-ahead again; that cost is not measured.
* **Its limit:** the queue reorders only what the server still holds. Fill already written to quinn goes first, so
  on its own the ask still waits as above. Paired with `--send-window-follows-cwnd` (cwnd + M written ahead,
  link-conditions.md item 9), most of the fill stays in the queue. That lever alone, in row 211: the ask ×0.25–0.83
  of `shared` in all nine cells, the fill within `shared`'s spread in each (§9.7). In row 180 its fill was +5.0 % at
  103 Mbit/s behind 20 ms (§9.5).

**Candidate 2, asks ranked above fill at the transport** (`--stream-mode per-frame-asks-first`, lab only; *the
product's one shape since 2026-12-02*, §Media streams). Row 211:
the ask ×0.10–0.92 of `shared` (row 180: ×1.05 at 103 Mbit/s behind 360 ms), but the fill above `shared`'s spread at
103/360 (+11 %) and 18/800, and +2–44 % under a 6 MiB send window (§9.5, §9.7). It keeps the end of the fill on an ask, so the re-ask and its client
code stay.

**Candidate 3, today with row 229's head re-issue.** The baseline.

**What decides** (a protocol for a separate session; the rule is fixed before the data; *corrected 2026-11-14:* this
read as unmeasured, but it ran on 2026-10-16, see the end of this section):

* **Arms:** 3; 3 again (the A/A arm); 1; 1 with `--send-window-follows-cwnd`; 3 with `--send-window-follows-cwnd`,
  which separates the window's share from the queue's.
* **Cells:** row 229's (18 and 103 Mbit/s, 46 and 92 ms, FIFO 20 and CoDel, 18 Mbit/s at 300 ms), and row 211's
  deep FIFOs; the ask at 10 % and at 50 % of the fill.
* **Measured:** ask → last byte and the fill's issue → last frame, every frame exact by SHA-256; rounds
  Williams-ordered.
* **Rule:** the better of the two arms of candidate 1 becomes the default if neither its asks nor its fills are worse
  than 3's beyond the A/A spread in any cell. A tie adopts it, because it removes code. Worse in any cell makes it a
  trade-off for the owner, with those cells as its cost.

**Measured, 2026-10-16 and 2026-10-22: a trade-off for the owner; nothing changed, the flags stay off.** Candidate 1
alone moved the ask ×0.988–1.267 (a tie, or worse in four 10 % cells); with the send window it was ×0.320–0.900, better
in 25 of 28 cells, at a fill +45 ms (strict +54) at 103 Mbit/s / 92 ms FIFO 20 and +14 ms at 103/46 CoDel, both at 50 %;
the window alone gave the same asks, so the gain is the window's. A rerun beside an ask stream of its own kept the
queue with the window as the candidate, its one fill cost +31 ms at 103/92 CoDel, the strict reading undecided on that
host. Fixtures, saturation and every cell: [`client/evidence/ask-during-a-fill.md`](client/evidence/ask-during-a-fill.md).

### Proposed: the server names what an ended fill did not write (2026-12-22)

*Proposed 2026-12-22, a wire change; built behind its tests on `claude/fill-written-once` once this text is pushed.*

**The defect (measured).** On a jump during a fill the server writes the frames in flight at the ask twice: frames
written ÷ needed 1.24–1.29 on every QUIC arm and form, 1.00 over the WebSocket
([`transport/evidence/the-window-from-the-delivered-rate.md`](transport/evidence/the-window-from-the-delivered-rate.md) §9).
**The cause (read):** the downloader re-issues the rest of the run on the asked frame's envelope head, and on a want
that moves it forgets the ended run's frames when the ask lands, "what the run wrote is here by then". Both held on the
shared stream; with the asked frame's stream ranked above the fill's (§Media streams) the ask comes first, the re-ask
names frames the run already wrote, and the server writes them again.

**Why the client cannot fix it alone (read).** The client must tell a frame the ended fill wrote, still on its way, from
one it never wrote. With one stream a frame, an unwritten frame and an unarrived one look the same: no stream, no
bytes. Waiting for quiet costs a round trip or more on every jump; re-asking costs the duplicate. So the server says.

**The options.**

* **(a) The server skips frames it already wrote** in the session and was not asked to stop; an ask is always served.
  Ruled out: the view's store trims to a budget (`client/view/controller.js`), so a frame received, evicted and
  wanted again rides a fill the server would skip, and the client waits for it until its stall; a page loaded before
  the change forgets the ended run's frames, drops their late copies, re-asks them and is skipped the same way. The
  server would also keep a set per session.
* **(b) The server names where it ended the fill. Proposed.** A message that ends a running fill with frames left
  (a `request_frame`, a `stream_frames`, an `end_stream`) is answered on the control stream, before the next frame is
  written, by `{"op":"fill_ended","next":N,"to":B}`: the fill wrote what it wrote before `N`, and wrote none of
  `N..=B` but the frames an ask had served (`fill_resumes`, lab only). No state is kept past the message; a fill that
  ran to its end, or ended with nothing left, sends none.

**The client under (b).** An ask during a fill re-issues nothing on the asked frame's head: the run's frames stay owed
until each lands or a `fill_ended` names it unwritten, which asks it again at once; a run whose every frame landed, or
whose last frame an ask took, has ended without one. A run the want's head left is kept the same way. A frame the want dropped is forgotten as today
(its stream stopped if its head is in, its late copy dropped otherwise). The session's loss forgets every ended frame,
as the replacement wrote none.

**Against the other clauses.**

* **A refusal.** A `stream_frames` outside the series is refused with one `frame_error`; the fill it ended, if one ran,
  gets its `fill_ended` first. A refused range starts no fill, so none follows.
* **A resumed or recycled session.** A new session wrote nothing; the client forgets the ended frames on the old one's
  retirement and asks them on the new, as it asks its owed asks.
* **A stopped stream.** A stopped frame counts served on the server (§FoD messages), so it lies before `N`; the client
  stopped it itself and no longer owes it, or the want still holds it and the client asks it again as today.
* **The WebSocket.** The same message; the socket is ordered, so it arrives after every frame the fill wrote.
* **A late `fill_ended`** (theory, not seen in any row): one that reaches the client after it issued a later run, every
  frame of the ended one having landed or been asked meanwhile. The session hands it to the running fill, which acts
  on its run only when the message names it (`to` the run's last frame, `next` within the run); otherwise it asks
  again only the frames of an ended run it names unwritten, and the later run goes on. An earlier version of this
  clause had the later run end, its frames in flight written twice; corrected 2026-12-22 by review.
* **A client built before the change.** The TypeScript client ignores an op it does not know and pays the duplicate, as
  today. The WASM client's control reader fails to decode the op and stops: after its first jump mid-fill it reads no
  `frame_error`, so a refused ask waits for its timeout. The native client ends its session on it. All three read it
  from this change on. An earlier version of this clause said every page loaded before the change ignores the message;
  that holds for the TypeScript client only (corrected 2026-12-22 by review). Whether a server sending it may meet the
  older WASM and native clients is open for the owner.

**Checked by:** a planner test (an ask mid-fill yields the ended range before the ask is served) and a downloader
test (a late frame of an ended run is kept, and only the frames named unwritten are asked again), each failing
without the change; the contract suites; the sent-bytes rig's jump kind, today against the change, interleaved,
`c40` and `c150`: the jump's unshown share from 0.24–0.29 to under 0.02, J and F `tie` or `better`
(`aa_rule.py --bar 0.05`).

## The opening ask

On by default; `series-server --opening-ask false` turns it off. The session URL may carry
`?ask=frame:N` or `?ask=fill:A-B`, which the server reads before accepting the session and serves
at once, behind the accept rather than behind the control stream. A malformed or out-of-range
value is ignored and the session proceeds as without it, so an opening ask is never refused (this
said until 2026-10-04 that a refusal of one waits for the control stream: that case cannot occur).
The TypeScript client sends it for
`connect(url, hash, { fill })` and arms the fill without sending `stream_frames`. Why:
[`ARCHITECTURE.md`](ARCHITECTURE.md), session open.

## Naming the series

`series-server --series x.sbnd` serves that one series and never reads the URL's path. `series-server --root DIR`
serves many: a session's URL is `https://host:port/<Study>/<Series>`, each segment a **coded UID**, the study's and
the series' UID in the coding of [`ingest/contract.md`](ingest/contract.md) (§The layout, *The coding*): the alphabet
`0-9 A-Z _ a-z ~`, an even length from 2 to 44 (a 64-character UID codes to 44). Anything else is refused before any
file is touched; no segment can spell `.`, `/` or `%`. The series is the file `DIR/<Study>/<Series>.sbnd`
(`series_path`, the one function that knows the layout; provisional, since the disk layout is not decided:
[`disk-layout/target.md`](disk-layout/target.md), #152). The two flags are exclusive, and `--root` takes neither
`--send-window-follows-cwnd` nor `--force-pool-reads`, which size or set one store at start. A static host that serves
named series rather than DICOM ones (fixtures) lays each under the study segment `id` and the series segment
of its **series id**'s bytes in hex (`scripts/series-root.sh`; [`glossary.md`](glossary.md)).

The query may carry `?digest=`, the bundle's digest from the metadata the page holds; the server reads only `ask`
and `digest`. A v1 bundle has no digest, so a session naming one is refused "series changed". Why each of these:
[`adr/serving-by-uid.md`](adr/serving-by-uid.md).

## Which pages may dial

Neither wire is guarded by the browser: a page on any site can open a WebTransport session or a WebSocket to
this server, and the browser tells the server which page did so in the `Origin` header. The server admits a
session before it reads the series:

| `Origin` | default | with `--allow-origin ORIGIN` (repeatable) |
| --- | --- | --- |
| absent: not a browser (the native client, the lab's clients, `curl`) | admitted | admitted |
| a page on the host the session dialled, any port or scheme (`https://h` dialling `h:4433`) | admitted | admitted only if listed |
| a listed origin, compared whole and ignoring case | — | admitted |
| anything else, `null` included | 403 | 403 |

The host compared is the request's `:authority` over WebTransport and its `Host` over a WebSocket, so the
deployment needs no setting: its page, `https://DOMAIN`, dials `DOMAIN:4433`. A list is written as a browser
serializes an origin, with no path and the scheme's default port left out (`--allow-origin https://h:443` is
refused at start). A refusal is logged at WARN as `session refused: origin not allowed` with the origin and the
authority. A page served on one host that dials another is the one case that needs a list: README §Demo's phone
over `adb reverse` loads `http://127.0.0.1:8765` and dials the laptop's address, so `scripts/demo-pair.sh` lists
`http://${BIND}:8765`, `http://127.0.0.1:8765` and `http://localhost:8765` whenever `DIAL` differs from `BIND`.

The sources, quoted. draft-ietf-webtrans-http3-17 (2 November 2026) §3.2: "If the WebTransport session is coming
from a browser client, an Origin header [RFC6454] MUST be provided within the request. Otherwise, the header is
OPTIONAL." and "When the request contains the Origin header, the WebTransport server MUST verify the Origin header
to ensure that the specified origin is allowed to access the server in question. If the verification fails, the
WebTransport server SHOULD reply with status code 403". RFC 6455 §4.2.2, `/origin/`: "If the server does not
validate the origin, it will accept connections from anywhere. If the server does not wish to accept this
connection, it MUST return an appropriate HTTP error code (e.g., 403 Forbidden) and abort the WebSocket handshake";
§4.2.1: "A connection attempt lacking this header field SHOULD NOT be interpreted as coming from a browser client."

**The page cannot name this refusal**, unlike a series' (§Refusing a series). Over WebTransport the W3C
specification (Candidate Recommendation Snapshot, 30 July 2026) turns a failed establishment into a
`WebTransportError` whose source is "session" and carries no status; a close code does not reach the page
either with this `wtransport`, as measured on 2026-10-26 below. Over a WebSocket a page could read 4000 + a code
only if the upgrade were accepted first, which RFC 6455 forbids for an origin the server refuses. So the
server's log names it, and the deploy's checks (`deploy/README.md`) find a misconfigured name.

**Measured 2026-12-06, headless Chromium 158** (`lab/origin/probe.cjs`, its rows in `lab/origin/results-2026-12-06/`;
one host, loopback, the smoke series, one dial per page and wire): a page on `http://127.0.0.1:8799` and one on
`http://localhost:8799` each dial `127.0.0.1`. By default the first opens on both wires and the second is refused,
seen by the page as `WebTransportError` source `session`, "Opening handshake failed.", and as a WebSocket close
with code 1006 and no reason; the server logged one WARN for each. *Corrected 2026-12-09*: since the WebSocket's
`refused` flag went (V0 simplification S2), a refused WebSocket page logs two, the refusal and the session's end
(measured, curl on loopback, the smoke series, one dial each at the parent and the child). With `--allow-origin http://localhost:8799` the
two swap. The parent commit, `972b5fe3b`, opened all four. This shows Chromium sends the `Origin` and `:authority`
the rule reads; no other browser was run.

**What this does not do.** `Origin` keeps other sites' pages from using a visitor's browser against the server.
It is not authentication: any program that is not a browser can send whatever `Origin` it likes, or none.
Who may open a series is a separate question (`docs/adr/serving-by-uid.md` §9 item 6).
With a hash-pinned certificate, which the browser checks by hash and not by name, a page can rebind a name of its own to
the server and pass the default rule: [`transport/evidence/origin-rebinding.md`](transport/evidence/origin-rebinding.md).

## Refusing a series

Under `--root` a session the server will not serve is accepted, then closed with a code and a reason, never
answered with an HTTP status, which a page cannot read:

| code | reason | when | the client should |
| ---: | --- | --- | --- |
| 1 | `bad series name` | a segment is not a coded UID, or the path is not two segments | not retry |
| 2 | `series not found` | no file at the name, or no study folder; a `.partial` is never opened | not retry |
| 3 | `series changed` | `?digest=` is not the bundle's, after one reopen; any digest against a v1 bundle | refetch the metadata, dial again |
| 4 | `series unreadable` | the file is not a bundle this server reads, or open fails otherwise | not retry |
| 5 | `server busy` | out of descriptors or memory at open | retry with a backoff |

Over QUIC the code is the application close code and the reason its reason bytes. Over a WebSocket it is a Close
with 4000 + the code (RFC 6455 §7.4.2's private range) and the reason. Both clients report either as
`session closed (code N): reason`, from `connect` when the close lands before the control stream opens, else from
each ask; a contract-suite clause holds every implementation to it (`aRefusedSeriesIsNamedByItsCode`). 1, 2 and 3 are
logged at INFO, 4 and 5 at WARN.

**Measured 2026-10-26, headless Chromium 153: the QUIC close code does not reach the page.** `wtransport` 0.7
closes the whole QUIC connection; the browser rejects `closed` with a `WebTransportError` "Connection lost." and no
code, so over WebTransport a page sees `session closed: Connection lost.`. A page sees `closeCode` only from a
`CLOSE_WEBTRANSPORT_SESSION` capsule on the CONNECT stream, which this `wtransport` cannot send; that is a crate
patch, proposed in [`adr/serving-by-uid.md`](adr/serving-by-uid.md) §6 and not built. The same run over a WebSocket
showed 4001, 4002 and 4003 with their reasons.

## How many sessions a server admits

The admission bound: `--max-sessions` (256) open at once over both carriers, and `--max-sessions-per-address` (16)
from one client address, an IPv6 one counted by its /64. Both numbers are **guesses**, not measured: the owner's quarter
(2026-12-15) of the first guesses, 1024 for the thousand stalled sessions `transport/transport-conclusions.md` §9 item 9
asks to fit and 64 to leave a household or an office behind one NAT room for many pages, each a session a series
(*corrected 2026-12-16*: 1024 and 64 until then). The address is the one the socket sees:
a port forward that rewrites it (rootless podman's, for UDP) makes every client one
([`transport/evidence/admission.md`](transport/evidence/admission.md) §2026-12-08).

A dial past either is refused before the server spends a handshake on it. Over QUIC the accept loop calls quinn's
`Incoming::refuse`, documented as "Reject this incoming connection attempt" and built as an Initial
`CONNECTION_CLOSE` with `CONNECTION_REFUSED` (quinn-proto 0.11.18 `endpoint.rs`, read 2026-12-06); `Incoming::ignore`,
"Ignore this incoming connection attempt, not sending any packet in response", would leave a page waiting for its
timeout. Over a WebSocket the TCP connection is closed before TLS. A session's place is taken at its first packet,
held through its handshake (to the idle timeout, 30 s by default, for a dial that never answers) and given back when it ends.

**A dial must prove its address once the server is crowded.** A QUIC Initial can carry any source address, so places
taken for addresses nobody has proved would let a sender who never connects fill the bound and lock readers out (RFC
9000 §8: "a packet is sent to a server with spoofed source address information that identifies a victim"). Once half
of either bound is taken, a dial whose address quinn has not validated is answered with `Incoming::retry`, "Respond
with a retry packet, requiring the client to retry with address validation" (quinn 0.11.11 `src/incoming.rs`); its
retried Initial carries the token, is validated, and only then takes a place. quinn guarantees the retry is legal for
such a dial: "If `self.remote_address_validated()` is false, `self.may_retry()` is guaranteed to be true." The token's
key is random per server (`ServerConfig::with_crypto`, "Uses a randomized handshake token key"), so nothing is
configured. An uncrowded server keeps one round trip to a session; a crowded one costs a new dial one more; Initials
from unproved addresses hold at most half the places. A WebSocket needs none of this: its TCP handshake has proved the
address before it is counted.

**What no in-all bound prevents.** A client that holds many addresses reaches the bound in all from under the bound
per address: a subscriber delegated an IPv6 /56 holds 256 /64s, and 16 of them hold 256 sessions
(*derived*). The bound keeps a host up; it does not keep one determined client from filling it. A refusal is logged at
`info`, and only a dial whose address is proved is refused, so each line cost its sender a round trip; a retry, the
answer to an address nobody has proved, logs nothing.

**Measured 2026-12-06, headless Chromium 158 on loopback, one place an address** (`lab/admission/probe.cjs`,
`lab/admission/results-2026-12-06/`): the second WebTransport's `ready` rejects in about 10 ms with
`WebTransportError` source `session`, "Opening handshake failed."; a WebSocket closes with 1006 and no reason, and the
browser dialled it twice; once the first session closed, the next dial opened. The page cannot tell this from a
server that is down. The downloader's first dial fails at once with that error, and a re-dial after a lost session
tries five times a second apart (`client/transport/downloader.js`, `deadlines`; read, not run against a bound).

## The WebSocket mapping

Off by default; `series-server --websocket` also serves one WebSocket per session beside QUIC. The
frame path, the store and the planner are the QUIC path's; one process serves both.

| | QUIC | WebSocket |
| --- | --- | --- |
| port | UDP `--port` | TCP, the same number, so `https://h:p/` dials `wss://h:p/`; a transport file's `ws_url` names another, a proxy's ([`../deploy/README.md`](../deploy/README.md) §The WebSocket on 443) |
| TLS | QUIC's | rustls, the same certificate, ALPN `http/1.1`, `TCP_NODELAY` |
| certificate | pinned by hash | the browser's trust store: a real certificate in deployment; a test certificate through Chromium's `--ignore-certificate-errors-spki-list` |
| FoD, both ways | the control stream, `[4B LE len][JSON]` | one text message per FoD message, the JSON alone |
| media | uni streams, one envelope per frame | binary messages whose bytes, joined, are the frames' envelopes in send order: the 8-byte head, then the codestream split every 64 KiB — the grain at which a browser, which hands a message over only whole, sees a frame's bytes move |
| refusals | the control stream | a text message, through the same writer as the frames |
| media streams | one uni a frame, asks ranked first | one ordered stream |
| opening ask | `?ask=` with `--opening-ask` | the same `?ask=` on the upgrade's URL, with the same flag: served right behind the 101 |

A binary message from the client, or any message or frame over 64 KiB (`MAX_FOD_LEN`), ends the
session; an over-long frame ends it at its header, before its payload is buffered. *Corrected 2026-10-16:* this
said 4 MiB a message, but the frame cap was tungstenite's 16 MiB default, so one unfragmented message could hold
16 MiB before it was refused. The library
answers pings. Not on this path: the QUIC knobs (`--congestion`, the windows — TCP's are the
kernel's), the per-session `session path` line, and telemetry rows. The idle-session behaviour of
[`adr/transport-idle-sessions.md`](adr/transport-idle-sessions.md) is QUIC's and does not
transfer; nothing here measures TCP's.

**A peer that vanishes ends its session.** Every accepted socket has TCP keep-alive: after 20 s
with nothing received, four probes 5 s apart. A peer that answers none, a laptop asleep or a NAT
that forgot it, fails the session's read at about 40 s, and the session ends as any failed read
does, a WARN; a live tab's kernel answers the probes, so an idle page keeps its session, as on
QUIC. A test reads the options back (`an_accepted_socket_probes_a_silent_peer`); the kernel's
expiry is not observed. A peer that vanishes while the server is writing to it is not probed: the
kernel's retransmissions end it, after `tcp_retries2` (about 15 minutes by default), not measured.
An accept that fails, as when the process is out of descriptors, is retried after 100 ms, not at
once (`a_failing_websocket_accept_is_retried_at_a_pace`). *Shown 2026-10-16, row 272:*
`prlimit --nofile=64 series-server --websocket …`, 80 TCP connections held open, then the
`WebSocket accept failed` WARNs (`Too many open files`) timestamped in one second: 10 with the
pause, 462 816–475 514 without it (before this change), 457 474–533 246 with the pause removed;
three interleaved rounds each, release builds, 4-core host.

One ordered byte stream gives up what QUIC's streams give: a slow or lost frame holds every frame
behind it, and a retransmit stalls everything. The contract suite reports the independent-
delivery clauses as not applicable rather than passing
([`CLIENTS.md`](CLIENTS.md#the-contract-suite)).

## The raw QUIC mapping

Off by default, for the paused native client: `--raw-quic` turns it on (2026-12-05: a second protocol path no
shipped client uses, [`native/README.md`](native/README.md) §8.1; the native tests and the gate's native window pass it). With it,
the server's one QUIC endpoint offers two ALPNs, `h3` first and `wt-pacs/1`, and routes each connection
by the one TLS chose ([`native/README.md`](native/README.md) §8.1): a browser offers only `h3` and is answered as
before, and a client offering neither is refused in the handshake with `no_application_protocol`, 0x178. From the
first FoD message on, a raw session is served by the WebTransport path's code: the planner, the store, the send path,
the transport configuration and the lab levers. The native client, `client/native`, speaks it; its `native-fill`
prints each frame's last-byte time and checks each frame against the bundle.

| | WebTransport | `wt-pacs/1` |
| --- | --- | --- |
| session open | HTTP/3 SETTINGS on a control uni, QPACK streams, an extended CONNECT on a request bidi and its 200 | the QUIC handshake alone |
| session id | the CONNECT stream's id, written into every stream's header | none: one connection, one session |
| control stream | client bidi, prefixed `0x41` + session id (`wtransport-proto` `frame.rs:464`) | client bidi, from byte 0 |
| media streams | server uni, prefixed `0x54` + session id (`stream_header.rs:331`) | server uni, from byte 0 |
| FoD, envelope, stream modes, priorities | above | the same bytes, the same rules |
| the opening ask | `?ask=` in the CONNECT's path | dropped: the client's first FoD message rides its first 1-RTT flight, the flight a WebTransport client's CONNECT rides, so it reaches the server when `?ask=` does: a cold fill's first frame ties (+0.6 and +1.1 ms at 20 and 50 Mbit, inside the A/A; [`client/evidence/native-client-wire-parity.md`](client/evidence/native-client-wire-parity.md), the lab check of [`native/README.md`](native/README.md) §8.5, run 2026-10-28 on `claude/native-step1-check`). *Corrected 2026-11-14:* this said read, not measured, the check not run |
| datagrams | negotiated, unused by the server | the same: both sides' quinn defaults offer them (read from quinn-proto 0.11.18, not observed). *Corrected 2026-10-27:* the design said not negotiated |
| goodbye | `CLOSE_WEBTRANSPORT_SESSION` capsule, or the connection's close | the connection's application close; the server's stop is `STOPPING`, 0x100, defined by this ALPN |
| certificate | pinned by SHA-256, ≤ 14 days (the browser's rule) | the same pin and rule, through wtransport's `ServerHashVerification` (`tls.rs:785–795`), so one certificate serves both |

Tests: `the_native_client_gets_webtransports_bytes` (in both stream modes, a fill and asks reach the native client
exactly as they reach a WebTransport client of the same server, each frame the bundle's) and
`an_unknown_alpn_is_refused_in_the_handshake`, both in `client/native`; `the_default_server_refuses_the_native_alpn`
(`server.rs`), the same refusal without the flag; `a_raw_session_closed_before_its_control_stream_ends_cleanly`
(`server.rs`), a goodbye on this path too.
