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
is a `want`, at most 24 B a range. *Corrected 2026-10-16:* the cap was 4 MiB.

**A goodbye is not an error.** A session ends with the client closing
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
clients alike. So a server framing bug shows on the client, as that frame failed, and not in the server's
log, where the stop is a DEBUG line. *Corrected 2026-12-12, a wire change (the owner's call):* "A stream
stop is a goodbye whatever its code", on any stream, so the WASM client's stop on an envelope it could not
decode ended its session as a side effect, while the TypeScript client stopped nothing and stayed. A page
loaded before the change still holds a session its stop used to end, until the page closes it. Over a
WebSocket the Close excuses only a failure on the socket: a read from disk that fails is a WARN even
when the client's Close, or its echo of the server's, arrives first. *Corrected 2026-10-03:* every
ordinary session used to end as a WARN, and skipped the per-frame grace below. *Corrected
2026-10-04:* a client walking away mid-fill still did, in 8 of 30 sessions — those where its
stream's stop reached the server before its close, so the write failed as stopped. *Corrected
2026-12-22:* an `end_session` message also ended a session; no client sent it, and it is now refused by
name (its error reads "unknown variant `end_session`"), a malformed message, so the session ends at WARN.

| Message | Direction | What the server does |
| --- | --- | --- |
| `{"op":"want","order":[[A,B],…],"resend":[F,…]}` | client → server | the page's list, the only message that asks for frames: inclusive ranges, either way, in its order; `resend`, left out when empty, names frames the page had and needs again. Replaces the last list (§The list) |
| `{"op":"frame_error","frame_index":N,"reason":"…"}` | server → client | a refusal. Ignored if a client sends one |

**Refusals.** A list naming a frame past the series, in its order or its `resend`, or longer than the series, is
refused whole with one `frame_error`: at the frame past the series (`frame index N out of range (count)`), or at the
list's first frame (`list of N frames longer than the series (M)`); the list before it stays. A refusal takes no
media stream.

*Corrected 2026-12-31, on `claude/ordered-list-only`:* `request_frame`, `stream_frames` and `end_stream` left the
wire, and with them the planner's eight asks in hand (`ASKS_AHEAD`), its read-ahead of named asks and the per-index
refusals; each is now refused as an unknown variant, a malformed message. Their rules are in this file's history at
`claude/ordered-list` `2b7c5af0da`.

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
Every frame is length-prefixed, in every stream shape the server has had. `common/frame-envelope` is the one definition:
the server streams its `frame_head` before the codestream, clients `unwrap`, and
`the_head_is_the_envelope_length_then_the_index_big_endian` pins the bytes. A frame is
identified by its index, never by the stream it came on. Clients fail the frame and stop a stream whose
`envelope_len` is under 4 or over 64 MiB (`MAX_FRAME_LEN`, checked by the crate's `envelope_len` in the
Rust clients and the harness; `wire.ts` holds the TypeScript copy), and a series holding a larger frame
fails to open ([`FIXTURES.md`](FIXTURES.md#sbnd-series-bundle)). Clients name a frame whose stream ends
before `envelope_len` bytes ([`CLIENTS.md`](CLIENTS.md#a-truncated-frame-is-a-failure)).

## Media streams

One uni stream a frame, finished after it; the session waits up to 2 s for outstanding finishes when it ends,
however it ends. Each frame's stream ranks one below the frame written before it (§The list), so a lost frame's
retransmit goes before newer frames' data.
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

*Removed 2026-12-31, on `claude/ordered-list-only`:* there is no fill and no ask by name; a new list replaces the
last (§The list). The section, its measurements and row 249's proposal are in this file's history at
`claude/ordered-list` `2b7c5af0da`.

## The list

On `claude/ordered-list-only` (2026-12-31) the list is the only message that asks for frames, and the page and the
server ship together. The spec is `claude/work-ledger:docs/queue/LIST-DESIGN/page.md` §4; what the server remembers and
what a frame lost on the page costs are `claude/work-ledger:docs/queue/LIST-NEVER-TWICE/page.md` §5 **A**, kept in
`newest_list.rs` and the page's `hadHere` alone, so that they can be taken out.

* **The page** sends its whole list as one `want` each time the reader moves, the window changes, or a new connection
  opens; never for a landing. The list is the frames asked by name (an exact frame, a press, a frame a lost decoder or a
  refused kept copy needs again), then the want's, none held or kept on the device. A frame that landed on this
  connection, or failed on its way on it, since `resend` last named it, is named in the `resend` of the first list
  that names it again, once; a list unchanged but for a non-empty `resend` is sent. It takes any frame that comes,
  listed or not. A frame a newer list leaves out before it is written never comes: the page ends the wait of the step
  that asked it as passed, not failed (`view/store.js`), and keeps the frame if it comes after all.
* **Why `resend`:** a frame is written once a connection, so the page names a frame this connection brought and the
  device no longer has in any form; a frame the view let go but the coded copy keeps is read there and never named.
  The cases are in the table below.
* **The server** keeps one place for the newest list and one bit a frame, *written on this connection*. A list
  replaces the one in the place as it arrives, its `resend` clearing the bits it names then, never when the loop
  reads; nothing is written because of a list, and a list never waits behind another message. The loop writes the
  list's first frame whose bit is clear, whole, naming the next for the read path, and sets the bit. A goodbye, or a
  reader that stops, ends the session at the next frame.
* **First written, first sent.** A frame's stream ranks one below the last frame written (`link.rs`
  `written_priority`): the last frame of an old list ends before the new list's first begins. An exact entry (§Naming
  the series) ranks in a band of its own, over every view frame.
* **The shallow QUIC send buffer:** another frame is written only while the connection's stream bytes written and not
  yet sent are under L, 64 KiB (`patches/quinn*-unsent-stream-bytes.patch`), read every millisecond while waiting; a
  list arriving is taken in the meantime. So at a jump up to one frame and L are ahead of the new frame.
* **What is under way:** bytes written and not yet acknowledged, held to quinn's send window, W, 4 MiB (`tuning.rs`
  `UNDER_WAY`, the setting; the lab's `--send-window-bytes` sets another). quinn frees a written chunk only once it is
  acknowledged whole, so each frame's body is handed over in 64 KiB pieces (`link.rs` `pieces`). So under a controller
  that fills a long network queue, the window, not the controller, bounds what is ahead of a new frame. Why 4 MiB:
  `claude/work-ledger:docs/queue/LIST-LIMIT-AND-CONTROLLER/page.md`.
* **The WebSocket** takes the same `want` and keeps the same bits. Its socket holds what is written and not yet sent
  under 2 L, 128 KiB (`TCP_NOTSENT_LOWAT`, `websocket.rs` `UNSENT_LIMIT`): a write waits there, and a list arriving is
  taken in the meantime. So at a jump up to one 64 KiB piece and 2 L are ahead of the new frame, not TCP's send buffer
  (up to `tcp_wmem[2]`, 4 MiB by default). What is under way stays TCP's own, inside that buffer. Why:
  `claude/work-ledger:docs/queue/LIST-ON-A-WEBSOCKET/page.md`.

The cases of `resend` (read at `27eebeff2a`; frequencies derived or not known, none measured:
`claude/work-ledger:docs/queue/RESEND-HOW-OFTEN/page.md`, and for series of several GB
`claude/work-ledger:docs/queue/RESEND-FINAL-EVALUATION/page.md`). Without a second copy the listed frame stays owed
and the downloader re-dials after 3 s with no byte: the reader waits at least 3 s on that frame, never a missing one.
*Page* marks a case the page could remove by itself.

| case | what happened | how often |
| --- | --- | --- |
| no coded copy past 256 MiB | no store (Firefox and Safari private windows, ephemeral web views) or a store full, and the reader goes back to a frame decoded after the memory copy filled | 0 on every repository series; on a series of several GB without a store, most of it on each pass back |
| no coded copy at all (*page*) | the copy's hasher failed to load | not known |
| a decoder lost (*page*) | a decoder crashed, hung or was refused while it held frames | not known; at most 2 frames a loss, more without a copy |
| the exact decoder lost (*page*) | the same, holding lossless frames | not known |
| a kept copy refused | a file lost or corrupt during the connection that brought it | not known; theory, rare |
| a write fails, not full (*page*) | a store write failed for a reason other than space | not known; theory, rare |
| failed on its way, wanted later | a frame cut or unreadable on arrival, no longer wanted then | a framing fault of ours; not expected |
| a failed lossless frame pressed again (*page*) | its decode or its check failed, or the server refused it | not known |

## The opening ask

Always read (`--opening-ask false`, which turned it off, removed 2026-12-25). The session URL may carry
`?ask=list:A-B`, a first list of one range either way, which the server reads before accepting the session and
serves at once, behind the accept rather than behind the control stream (`?ask=fill:A-B` until 2026-12-31, now
ignored). A malformed value is ignored and the session proceeds as without it; a well-formed one is checked as
every list is, against the view's and the exact file's entries together, and an out-of-range one is refused as any
list is, its `frame_error` waiting for the control stream. *Corrected 2026-12-31:* this said an out-of-range value
was ignored, so an opening ask was never refused; it was checked against the view's frames alone, and so an opening
list naming an exact entry was dropped and the page waited for a re-dial.
*Corrected 2026-12-22:* `?ask=frame:N` was read too; no client built it, and it is now ignored, logged by
name at INFO ("opening ask ignored: `frame:N` is retired, ask `fill:N-N`"); `fill:N-N` asks the one frame.
*Corrected 2026-12-25:* the INFO line is gone, and so is the loopback relay's `frame:N`, which still turned it into a
`request_frame`. The form is defined once, `fod::ask_in_address` and `fod::address_with_ask` beside `Want`
(`common/fod`), and read by the server and the relay, written by the WASM client and the lab's harnesses;
`openingAskUrl` in `client/transport/ts/wire.ts` is its TypeScript copy. The TypeScript client sends it for
`connect(url, hash, { list })` and arms that list without sending a `want`. Why:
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

The query may carry `?digest=`, the bundle's digest from the metadata the page holds; the server reads only `ask`,
`digest` and `exact`. A v1 bundle has no digest, so a session naming one is refused "series changed" before the series is opened. Why each of these:
[`adr/serving-by-uid.md`](adr/serving-by-uid.md).

`?exact=<Series>` names, under `--root`, the exact series beside the view in the view's study folder, by its coded UID
(a static host's `/id/` segment is the exact series id's bytes in hex, as the view's is). With N the view's frame count
and M the exact series', the session then serves N + M entries: entry `N + i` of a list is the exact file's entry `i`,
written in its place in the list and ranked over every frame of the view. A name that is not a coded UID, or a file not
found, serves the view alone, and a list naming an entry `≥ N` is refused out of range. `--series` and the raw QUIC session read no `exact`.
[`client/evidence/exact-frames-as-further-indexes.md`](client/evidence/exact-frames-as-further-indexes.md).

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
| 3 | `series changed` | any `?digest=`: every bundle is v1 and carries none, so it is refused before the series is opened | refetch the metadata, dial again |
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

The admission bound: `--max-sessions` (256) open at once over both carriers, and, once half of that is open,
`--max-sessions-per-address` (16) from one client address, an IPv6 one counted by its /64. Both numbers are **guesses**, not measured: the owner's quarter
(2026-12-15) of the first guesses, 1024 for the thousand stalled sessions `transport/transport-conclusions.md` §9 item 9
asks to fit and 64 to leave a household or an office behind one NAT room for many pages, each a session a series
(*corrected 2026-12-16*: 1024 and 64 until then). **The per-address bound applies only once half of the bound in all is
established**, a place counting there once its peer has answered: a QUIC session's handshake, or a WebTransport one's
CONNECT, has arrived, or a WebSocket's TCP connection is accepted (*corrected 2026-12-25*: until then it applied always,
so an uncrowded server refused the 17th page from readers who share one public address, a hospital's or an office's,
one page holding one session a series; *corrected 2026-12-26*: until then every place taken counted, so Initials from
forged addresses that never answer, about 4 a second at the defaults, brought the per-address bound back, *derived*). It is kept, not
removed: the retry below proves an address, it does not count one, so without it one host whose address is proved could
take every place left once the server is crowded; with it, one address holds at most half of the places while the
server is uncrowded (128 by default) and none past its own 16 once it is crowded (*derived* from `admission.rs`). The
address is the one the socket sees:
a port forward that rewrites it (rootless podman's, for UDP) makes every client one
([`transport/evidence/admission.md`](transport/evidence/admission.md) §2026-12-08). Under `--websocket-behind-proxy` a WebSocket's address is the
one its proxy names in `X-Real-IP`, and its place is taken at its upgrade request, after TLS
([`../deploy/README.md`](../deploy/README.md) §The WebSocket on 443).

A dial past the bound that applies is refused before the server spends a handshake on it. Over QUIC the accept loop calls quinn's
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
from unproved addresses hold at most half the places. **Crowded counts every place, established or not**: counted by
established places alone, Initials that never answer would never be retried and could take every place. A WebSocket needs none of this: its TCP handshake has proved the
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
| media streams | one uni a frame, each ranked below the last written | one ordered stream |
| opening ask | `?ask=` | the same `?ask=` on the upgrade's URL: served right behind the 101 |

A binary message from the client, or any message or frame over 64 KiB (`MAX_FOD_LEN`), ends the
session; an over-long frame ends it at its header, before its payload is buffered. *Corrected 2026-10-16:* this
said 4 MiB a message, but the frame cap was tungstenite's 16 MiB default, so one unfragmented message could hold
16 MiB before it was refused. The library
answers pings. Not on this path: the QUIC knobs (`--congestion`, the windows — TCP's are the
kernel's), the per-session `session path` line, and telemetry rows. The idle-session behaviour of
[`adr/transport-idle-sessions.md`](adr/transport-idle-sessions.md) is QUIC's and does not
transfer; nothing here measures TCP's.

**A peer that vanishes ends its session.** Every accepted socket has `TCP_USER_TIMEOUT` at 30 s,
QUIC's idle timeout, set on the listener and inherited by each socket it accepts (Linux's
`sock_copy` copies the listener's whole socket, `inet_connection_sock` with it; nothing on the
accept path resets `icsk_user_timeout`), and TCP keep-alive: after 20 s with nothing received,
probes 5 s apart. A peer that answers neither the server's data nor a probe for 30 s fails the
session's read or write, whether the server was writing to it or not (*theory*, Linux's
`tcp_timer.c`: the retransmission timer and the keep-alive timer both end the connection on the
user timeout; *measured*, 16 of 16 vanished peers dropped in 30.7–31.0 s, 6 of 6 rounds, one CI runner,
`docs/server/evidence/load-by-transport.md` §7.1 at bd9fa1ced on `claude/ws-dead-reader-run`), and the session ends as any failed read does, a WARN; a live tab's kernel answers
the probes, so an idle page keeps its session, as on QUIC. Before the user timeout, a peer that
vanished while the server wrote to it held its place until `tcp_retries2` (about 15 minutes by
default): all 16 of 16 still held at 120 s, 6 rounds of 6 (`docs/server/evidence/load-by-transport.md` §7 at a5e352555 on
`claude/native-load-run`). Tests read the options back (`an_accepted_socket_probes_a_silent_peer`,
`an_accepted_websocket_socket_carries_the_user_timeout`). Behind nginx ([`../deploy/README.md`](../deploy/README.md) §The WebSocket on 443) the server's peer is nginx, which stays: an idle reader that
vanishes is ended by nginx's keep-alive on 443, which closes the tunnel, and the server reads the close (**measured**:
11.7–12.5 s after the drop, held past 180 s without it; `docs/server/evidence/load-by-transport.md` §7.T at e33aee614 on
`claude/ws-tunnel-dead-reader-run`).
An accept that fails, as when the process is out of descriptors, is retried after 100 ms, not at
once (`a_failing_websocket_accept_is_retried_at_a_pace`). *Shown 2026-10-16, row 272:*
`prlimit --nofile=64 series-server --websocket …`, 80 TCP connections held open, then the
`WebSocket accept failed` WARNs (`Too many open files`) timestamped in one second: 10 with the
pause, 462 816–475 514 without it (before this change), 457 474–533 246 with the pause removed;
three interleaved rounds each, release builds, 4-core host.

**A Close is read between two frames.** The session's reader and its writer share the socket through
`futures_util`'s split lock, on two tasks, and a writer the kernel never makes wait does not leave the runtime's
thread; so the writer yields once a frame (`send_frame`). *Measured 2026-12-22,* loopback: a reader's `close()` was on
the client's socket within 1.6 ms in each of 7 traced sessions, and in the 3 where the fill ran on, the server's first
read of it came 10–13 ms later, its writes running meanwhile. Why the woken reader waits that long is theory: behind
the lock, then in the writer's thread's next-task slot, until the socket is full or tokio's budget of 128 socket
writes is spent ([`transport/evidence/websocket-close-mid-fill.md`](transport/evidence/websocket-close-mid-fill.md),
with the counts before and after). Test: `a_websocket_close_mid_fill_is_read_within_a_frame` (one thread: 41 of 120
frames started after the Close without the yield, 5 of 5 runs; 1 with it, 13 of 13).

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
| FoD, envelope, media streams, priorities | above | the same bytes, the same rules |
| the opening ask | `?ask=` in the CONNECT's path | dropped: the client's first FoD message rides its first 1-RTT flight, the flight a WebTransport client's CONNECT rides, so it reaches the server when `?ask=` does: a cold fill's first frame ties (+0.6 and +1.1 ms at 20 and 50 Mbit, inside the A/A; [`client/evidence/native-client-wire-parity.md`](client/evidence/native-client-wire-parity.md), the lab check of [`native/README.md`](native/README.md) §8.5, run 2026-10-28 on `claude/native-step1-check`). *Corrected 2026-11-14:* this said read, not measured, the check not run |
| datagrams | negotiated, unused by the server | the same: both sides' quinn defaults offer them (read from quinn-proto 0.11.18, not observed). *Corrected 2026-10-27:* the design said not negotiated |
| goodbye | `CLOSE_WEBTRANSPORT_SESSION` capsule, or the connection's close | the connection's application close; the server's stop is `STOPPING`, 0x100, defined by this ALPN |
| certificate | pinned by SHA-256, ≤ 14 days (the browser's rule) | the same pin and rule, through wtransport's `ServerHashVerification` (`tls.rs:785–795`), so one certificate serves both |

Tests: `the_native_client_gets_webtransports_bytes` (in both stream modes until 2026-12-11, in the one shape since, a fill and asks reach the native client
exactly as they reach a WebTransport client of the same server, each frame the bundle's) and
`an_unknown_alpn_is_refused_in_the_handshake`, both in `client/native`; `the_default_server_refuses_the_native_alpn`
(`server.rs`), the same refusal without the flag; `a_raw_session_closed_before_its_control_stream_ends_cleanly`
(`server.rs`), a goodbye on this path too.
