# The exact frame behind the fill: why it waits, and the options

Row EXACT-BEHIND-FILL (`claude/work-ledger:docs/queue-2026-12-09.md`), written 2026-12-12 from `claude/release-v0` at
`ec48c80dd`. **Options and theory only: nothing built, nothing run.** Labels: **measured** (a row timed it, named),
**read** (code read at `ec48c80dd` unless another commit is named), **derived** (computed here from measured or read
inputs), **theory** (argued, untested here), **source** (quoted verbatim, §6). Words are the [glossary](../glossary.md)'s.
*Corrected 2026-12-12 by EXACT-BEHIND-FILL-FIX* (the review, `claude/work-ledger:docs/queue/EXACT-BEHIND-FILL-REVIEW.md`):
a pause does not pull back the fill's bytes already handed to quinn (§2, P's row, the new reset row R, §4, §5); C's lossy cost
was measured under Cubic (C's row, §5); each correction is marked where it stands.
*Corrected again 2026-12-12 by EXACT-BEHIND-FILL-FIX-3* (`claude/work-ledger:docs/queue/EXACT-BEHIND-FILL-FIX-2-REVIEW.md`,
B1 and §The owner's call): R's client route was written "no wire change"; it changes what a stream stop means, and is the
route the owner chose (§8).

```mermaid
flowchart LR
  subgraph S["server side"]
    V["view server<br/>fill: a run of frames,<br/>a stream each, ranked by order"]
    X["exact server<br/>one exact frame, 2.15 MB"]
  end
  V -- "connection 1, its own BBR<br/>(window grown by the fill)" --> Q
  X -- "connection 2, its own BBR<br/>(idle until the press)" --> Q
  Q[["the bottleneck's one FIFO queue<br/>(the phone's radio, the relay)"]] --> B["browser"]
  B -- "press: the ask, on connection 2" --> X
```

The press asks the exact frame on a connection of its own (`View.connectExact`, `client/view/view-worker.js:104`, read).
The fill's bytes are already in the one queue in front of it, and the fill's connection keeps sending beside it. No rank
the view server gives a stream reaches the other connection: priority is per connection (§6, S1, S6).

## 1 · What was measured

* **The wait** (measured, LINK-CEILING, `claude/link-ceiling:docs/transport/link-ceiling.md` (`708615b98`) §3 item 1, as corrected by
  LINK-CEILING-FIX): an exact frame asked while the window's fill runs waits **1.3-1.7 s** more than its floor, **×2.3-2.8**
  of it on LOSS and DEEP18 (2 624 and 2 318 ms against 931 and 1 001); the same ask with no fill running is ×1.3-1.45.
  Under read-ahead, ×2.2-4.8 on every form. *The brief quotes LINK-CEILING's first figures, 1.2-1.6 s and ×2.1-2.6, which
  its fix corrected against BBR's floor; the corrected ones are used here.*
* **The press under read-ahead** (measured, READ-AHEAD-O1, `docs/queue/READ-AHEAD-O1.md` item 3): the lossless press takes
  ×2.58 [1.89-3.29] of window's on CLEAN and ×2.01 [1.76-2.34] on LTE; nothing paused the keep part.
* **A pause, built once and measured** (measured, EXACT-LEVERS, `claude/exact-levers` `2e5918039`
  `lab/exact-levers/README.md` §Results, the release of 12-03, Cubic, before ranked streams): the first press during a
  download, **−2 308 ms [−2 336, −2 270]** behind an 800 ms queue at 18 Mbit/s, −24 ms [−277, +286] (not resolved) behind
  20 ms; the view's refill held back **at least +932 ms** (20 ms queue) and +369 ms (800 ms). Never merged; never measured
  under BBR, ranked streams or read-ahead.

## 2 · Why it waits

Three causes add up; the first two are the size of the wait (theory, from the sources and the measured ratios above).

1. **The queue in front** (theory, S1, S6). The bottleneck holds one FIFO for both connections. Every byte the fill's
   connection put there before the press is served before the ask's answer. BBR keeps up to about one round trip of data
   standing in the queue (its cwnd gain of 2 over the bandwidth-delay product: theory; measured standing queues of 27-294 ms,
   `docs/transport/transport-conclusions.md` §1, the congestion controller row); a deep buffer (DEEP18's 0.8 s) holds more.
   LINK-CEILING names this cause; how much of the 1.3-1.7 s it makes, against cause 2, is not separated by any row.
2. **The share beside it** (theory, S2, S5). While the fill runs, two controllers compete for one link; neither knows the
   other is the same reader. The exact frame gets about half the rate until the fill's run ends (EXACT-PATH-OPTIONS' floors:
   2.10 s during against 1.10 s at rest at 18 Mbit/s, 20 ms queue, derived there). *Corrected (B1)*: "ends" means until the
   fill's connection has nothing left to send, which is later than the planner's last frame: see the last paragraph.
3. **The idle start** (read, measured). The exact connection has sent nothing before the press, so it starts its window
   from the controller's initial value (S2): BBR's ~240 kB here (LINK-CEILING §2), Cubic's 12 000 B before 12-11. With BBR
   this cause is small for a 2.15 MB frame (about three round trips of growth, derived) and is the same at rest, so it is
   not part of the *behind the fill* excess.

What the server holds unsent counts too (read): quinn's default send window is `8 * STREAM_RWND` = 10 000 000 B a
connection (S4; `server/src/transport/tuning.rs` sets none by default), so bytes of a fill run already written can wait in
the view server's buffer and go out after the press, ahead of nothing but competing with the exact connection for the link.
*Corrected (B1)*: **a pause does not take them back** (read). `end_stream` ends a fill "at the next frame boundary"
(`docs/WIRE.md`, its table and §An ask during a fill; `planner.rs` `end_stream_stops_a_fill_before_the_next_frame`) and
resets no stream: nothing in `server/src/transport` calls `reset` or `stop` (*corrected (N1)*: quinn itself resets a finished
stream once the client stops it, R's row below; a pause sends no stop). `write_frame` returns once `write_all_chunks`
has buffered the frame (`link.rs:217`), so the planner runs frames ahead of the wire, up to the send window, and each frame's
stream is finished right after (`link.rs:139`). Those bytes still go out on the view's connection after a pause, beside the
exact frame: cause 2 lasts while they drain. How much that is, two figures: EXACT-LEVERS' own correction, about
1.9 MB of a jump's four asks "already on the wire when the press comes; the pause stops the asks after them, not them"
(`claude/exact-levers:lab/exact-levers/README.md` at `2e5918039`, 12-04; *derived* there, four asked frames' sizes in its
`floors.py 2148202 6574218 1878348` arithmetic, not measured), and 5.1 MB written ahead under T and Q, the arms without the
window lever ([`../client/evidence/ask-during-a-fill.md`](../client/evidence/ask-during-a-fill.md): "Q, the queue alone, is T
wherever T's fill is already written ahead of the ask. … with the same 5.1 MB written ahead"; TW and QW cut it to cwnd + M).
*Corrected (n2, m5)*: first written "measured twice", and the 5.1 MB as TW's. That page's verdict is this
cause measured on one connection: "the ask's wait is B, and every gain came from shrinking it", B being "the fill's bytes
already handed to quinn"; its TW arm, the send window alone, "has QW's asks within ±0.04, so **the ask's gain is the
window's**" (measured, 2026-10, asks on the fill's own connection; here the ask is on another connection, so it bounds B's
effect only by theory).

## 3 · The options, surveyed first

Searched: the W3C WebTransport draft (S3), the WebTransport over HTTP/3 draft (S5), RFC 9000 and 9002 (S1, S2), RFC 6817
(LEDBAT, S7), RFC 8085 (S8), quinn 0.11.11 and quinn-proto 0.11.19 (S4, S6), and this repository's rows (EXACT-PATH-OPTIONS,
EXACT-LEVERS, READ-AHEAD-O1, LINK-CEILING, `docs/design/api-v0.md` §6). Each option: its mechanism, what it costs the
fill and the jump, the wire, the code, and the measurement that decides it.

| | option | mechanism | the exact frame (theory) | the fill | a jump | the wire | code | settled points |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **P** | **pause the fill while an exact frame is owed** (Amendment 12; EXACT-LEVERS' `pause`) | the view's downloader asks no new run and ends the running one (`end_stream`, at the next frame boundary); the frames it had not yet started are owed again; resumed when the exact frame is in. *Corrected (B1)*: first written "its frames on the wire are dropped"; they are not: every frame already handed to quinn still goes out (§2, last paragraph) | removes cause 2 only once the fill's bytes already handed to quinn have drained (about 1.9 MB derived by EXACT-LEVERS, four asked frames' sizes; *corrected (n2)*, first written "measured"; up to the 10 MB send window, read); the queue already standing (cause 1) still drains in front | waits for the exact frame; the dropped frames are fetched again (bytes spent twice: not measured) | as built, the paused downloader also holds a jump's ask: must be changed to pause the fill only (read, `claude/exact-levers` `downloader.js:442, 587`) | none: `end_stream` exists | client: `controller.js` `#fetchExact`, `consumer.js`, `downloader.js` (~20 lines on `claude/exact-levers`, read) | keeps all four; the owner's own word (Amendment 12) |
| **P′** | **pause only the keep part** (READ-AHEAD-O1's recommendation) | as P, under read-ahead only, the decode part left running | removes the keep part's share; window's fill still competes | the keep part waits; the decode part does not | untouched | none | client, as P, one condition more | keeps all four; window's press unchanged |
| **B** | **bound the fill's bytes in flight** | the view server's send window follows cwnd (`--send-window-follows-cwnd`, a lab lever today, read `server/src/transport/link.rs:78`), so little waits unsent; or a smaller run asked at a time | trims the unsent part (§2's last paragraph); the queue standing in the network is cwnd's, unchanged | a trade-off on the view's own asks (ASKAHEAD, as EXACT-PATH-OPTIONS §4 reads it); on one connection the window alone cost the fill +13 to +108 ms in six 103 Mbit/s cells (`ask-during-a-fill.md`, TW, measured) | may help: less unsent fill in front of the jump's ranked stream | none | server: the flag moved out of `lab_levers.rs` into the product's options, since the default build refuses it today (`main.rs` `the_default_build_refuses_every_lab_lever`; `server/scripts/check_telemetry_absent.sh` fails on its name); *corrected (m1)*, first written "a flag's default" | keeps all four; bounds what P leaves to drain |
| **R** | **reset the fill's streams at the pause** (added by the fix, B1) | with P, the fill's streams not yet fully delivered are reset: the server calls quinn's `reset` on them (S6′), which drops their locally buffered data and stops retransmitting it (S1 §19.4). Or the client's route: cancelling each fill stream's reader (S3: `readable.cancel(error)` "aborts receiving") sends STOP_SENDING (S1 §3.5), and today's server already answers it with a reset (read, not run: no test sends STOP_SENDING). Each finished frame's stream waits in a task on `stopped()` (`link.rs:139-140`); the STOP_SENDING wakes it (quinn 0.11.11 `connection.rs:1152-1153`), the task ends and drops the stream, and quinn's `SendStream::drop` (`send_stream.rs:344-363`) calls `finish()`, which returns `Stopped` once the stop is recorded (quinn-proto 0.11.19 `streams/send.rs:44-45`), then `reset(reason)`, which drops the buffered bytes (`streams/mod.rs:347`); wtransport 0.7.2 adds no `Drop` of its own. The client can cancel only a stream it has seen; one whose first bytes are still in the server's buffer is cancelled when it arrives (theory). *Corrected (N1)*: first written "quinn-proto … resets a stream only if the application calls `reset` or drops a stream it has not finished … so STOP_SENDING alone resets nothing (read)"; the drop of a stopped finished stream resets it | removes what P leaves to drain, the part not yet sent; bytes already in the network's queue (cause 1) still arrive and are discarded | the reset frames are fetched again whole: bytes spent twice, up to what was buffered (not measured) | untouched if only the fill's streams are reset (an ask's stream ranks apart, `take_ask_priority`) | the server's side needs a signal: a new message or a new meaning of `end_stream` (WIRE.md change); the client's route needs no new message and no server `reset` call (*corrected (N1)*, first written "but the server must answer a stop with `reset`"), but **is a wire change**: today a stop on a stream the server is writing is a goodbye that ends the session (`docs/WIRE.md` §FoD messages: "A stream stop is a goodbye whatever its code"), and R makes it end that stream only, as QUIC scopes STOP_SENDING (S1 §3.5, §19.5); the WASM client's stop on an envelope it cannot read (`client/transport/wasm/src/session.rs:294`, after its read loop, read) then no longer ends its session, where the TS client already stays connected (*corrected (B1 of FIX-2's review)*, first written "the client's route needs none: no wire change") | the client's route: `downloader.js` cancels the fill's stream readers at the pause; the server stops ending the session on a stop: today a STOP_SENDING that lands while a frame is being written fails `write_frame` with `WriteError::Stopped`, which leaves `steps` (`server.rs:510`) and ends the session as a goodbye (`closed_by_peer`, `server.rs:415, 439-441`, read); under R it ends that stream only, and `docs/WIRE.md`'s goodbye paragraph and the WASM client's stop on an unreadable envelope change with it (*corrected (B1 of FIX-2's review)*, first written "only stops treating a stopped stream mid-write as an error"). The server's route instead keeps each fill stream's handle until delivered and `reset`s it on the signal (`link.rs` `Media::send`). *Corrected (N1)*: first written as a server change in both routes | keeps all four; P's own word, done more fully; the client's route changes a stop's meaning on the wire, the owner's call (§8) |
| **C** | **the exact frame on the view's session, ranked first** (`docs/design/api-v0.md` §6, D4) | one connection, one controller; the exact stream ranked above the fill's | removes causes 2 and 3; the standing queue stays in front | ranked below the exact frame: waits only for it | unchanged | the series named in the wire; a session holding several stores | server, wire and client: structural (read, EXACT-PATH-OPTIONS §2) | breaks *no structural change without a strong reason*; measured −39 to −50 % clean, **+28 to +61 % under 1 % random loss** (`api-v0.md` §6): A kept for V0. *Corrected (M1)*: that run was under Cubic ("The servers' controller is CUBIC", `lab/exact-race/README.md` at `6941f78f6`, 12-06), and `api-v0.md` §6 explains C's loss cost by the one-connection Mathis bound, a loss-driven window. The release runs BBR since 12-11 (`tuning.rs`, `#[default] Bbr`), whose window a random loss does not cut that way (theory), so **the lossy cost is not known to stand under BBR**; C is left here for the structural reason alone |
| **S** | **the fill as a scavenger** (LEDBAT, S7) | the view's connection runs a delay-based controller that yields when a competing flow builds a queue | would hand the exact connection the rate while it sends | slower whenever anything else shares the link, every page, not only at a press | slower beside other traffic | none on the wire; a new controller | server: a controller quinn does not have (read: quinn-proto 0.11.19 ships Cubic, NewReno and BBR) | changes the product's speed everywhere for one case: against `README.md` §Purpose |
| **H** | **the browser's hints**: `congestionControl: "low-latency"`, `sendOrder` | — | **none**: both act on what the browser *sends* (S3), and the frames are the server's | — | — | — | — | not an option (source) |
| **J** | **pooling the two sessions** (`allowPooling`) | both sessions on one connection, so one controller | would remove cause 2 if both sessions were one origin | — | — | — | — | **not possible**: the two servers are two origins, and `serverCertificateHashes` "cannot be used with allowPooling" (S3); and S5: no priority between sessions |

Considered and left: a client that stops reading the fill's streams to push back through flow control (S1 §4) only slows
the fill after the receive windows fill up, seconds at these sizes, and leaves the queue in front as it is (theory).
*Corrected (B1)*: this line first read "cancelling the fill's streams with STOP_SENDING (S1 §19.5) is what P's `end_stream`
already achieves for unsent bytes". That was wrong: `end_stream` stops the planner, not the bytes quinn already holds (§2,
last paragraph). Cancelling the streams is now option R above.

## 4 · What each would change, in numbers (theory)

At 18 Mbit/s behind an 800 ms queue, the cell where the wait is largest (EXACT-PATH-OPTIONS §3, derived there, Cubic):
A during the download 7.32 s, at rest 1.10 s, C ranked 1.80 s. EXACT-LEVERS measured P at −2.3 s of a 4.4 s base there.
Under BBR the base is smaller (LINK-CEILING: 2.3-2.6 s) and the standing queue is BBR's, so **P's gain under BBR is not
known**; by §2 it is at most the 1.3-1.7 s excess, less whatever the queue standing at the press holds (theory, a bound,
not an estimate). *Corrected (B1)*: less also the time the fill's bytes already handed to quinn take to drain beside the
exact frame. At 18 Mbit/s EXACT-LEVERS' 1.9 MB take about 0.84 s alone on the link, and a full 10 MB send window about
4.4 s (derived: bytes × 8 ÷ rate); EXACT-LEVERS' corrected floor gave P 6 % in that cell (derived there, beside the −2.3 s
it measured under Cubic, whose idle restart the floor does not model). So P alone may gain little of the
excess; **R** (the reset) or **B** (a send window that follows cwnd) is what takes that part away, R by dropping it, B by
never buffering it (theory).

## 5 · The measurement that decides

**P first** (the owner's word, Amendment 12; the cheapest; no wire change), changed so a jump's ask is never paused, under
both presets; **B** as a second arm, alone and with P; **R** with P as a third, since by §4 P alone leaves the buffered fill to
drain (*added (B1)*). *Re-read (N1)*: R's client route is a client change and one server error path made benign, so it costs less than first
written (read). *Corrected (B1 of FIX-2's review)*: that re-read also said "no wire change, so it costs … less than B's flag
move"; it is a wire change (a stop ends one stream, not the session; R's row), not cheaper than B on that account, and the
owner chose it (§8). The arms' order stands, since it follows what each removes, not its cost. C is not re-opened here: it breaks *no structural change*; *corrected (M1)*, first written "its lossy
cost was measured", which was under Cubic and is not known to stand under BBR; a C arm under BBR is EXACT-RACE re-run, owed
to the owner as a trade-off if the arms below leave the press slow. S and H are out by their sources.

* **Cells**: X during the fill (the window preset) and X during the keep part (read-ahead), as LINK-CEILING and READ-AHEAD-O1
  ran them: LOSS, DEEP18, LTE, CLEAN on the relay; the host path (one row at a time, HOST-LOCK).
* **Arms**: the release; P; B; P with B; P with R; and, in the read-ahead cells only, P′. Under read-ahead, **P pauses the
  whole fill (the decode part and the keep part) and P′ the keep part only** (*corrected (m2)*: first left unnamed). Interleaved
  in a Williams order, 10 rounds a cell, as EXACT-LEVERS (with an odd number of arms a Williams design needs both its
  sequences, so the rounds are a multiple of two).
* **Readings**: the press to *✓ Lossless*; the view's refill end after the press (the fill's cost); a J1 jump asked during
  the pause (the jump's cost: must tie); bytes the view server sent twice (P's data cost); the opening's first picture
  (must tie: the overlap kept).
* **Rule, before any row**: P is adopted if the press improves beyond its interval on at least two of LOSS, DEEP18, LTE
  under window, no cell's J1 or first picture is slower beyond its interval, and the view's refill cost is reported, not
  ruled on (the owner weighs it). B, and R, are adopted only if each adds to P on the same terms; P′ against P on the
  read-ahead cells the same way. *The interval (m3)*: each arm's Δ against the release of the same round, cell and press,
  round-paired; its median and 95 % bootstrap interval over rounds, as EXACT-LEVERS' `summary.mjs`; "beyond its interval"
  means the interval excludes zero. **The per-cell predictions are not written here**: they are the protocol row's, written
  by a session that will not run it (the measurement rule, `claude/work-ledger:docs/queue-2026-11-24.md` §Standing rules, rule 2).
* **Fixtures and limits to name**: `dbts_b1` with its view `dbts_b1-q8-g8`; headless Chromium, software decode, one 4-vCPU
  container; no phone, no radio (the relay's one queue is the model of a phone's radio queue, theory); the host's ~53 Mbit/s
  ceiling.

## 6 · Sources

Fetched 2026-12-12 into the session's scratch space; quotes checked word for word against those copies.

* **S1**, RFC 9000, <https://www.rfc-editor.org/rfc/rfc9000.txt>, §2.3: "QUIC does not provide a mechanism for exchanging
  prioritization information. Instead, it relies on receiving priority information from the application." §4.1: "QUIC
  employs a limit-based flow control scheme where a receiver advertises the limit of total bytes it is prepared to receive
  on a given stream or for the entire connection." §19.5: "An endpoint uses a STOP_SENDING frame (type=0x05) to communicate
  that incoming data is being discarded on receipt per application request."
* **S2**, RFC 9002, <https://www.rfc-editor.org/rfc/rfc9002.txt>, §7: "The congestion controller is per path"; §7.2: "QUIC
  begins every connection in slow start with the congestion window set to an initial value." *Corrected (n1)*: §7's
  sentence goes on "so packets sent on other paths do not alter the current path's congestion controller": it is about
  paths within one connection. That two connections have two controllers follows from §7.2's "every connection" starting
  its own window (theory from the source), and from the code: quinn-proto 0.11.19 builds a controller into each connection's
  path state from the factory `tuning.rs` sets (`connection/paths.rs`, read).
* **S1, added by the fix**, the same RFC 9000: §3.5: "A STOP_SENDING frame requests that the receiving endpoint send a
  RESET_STREAM frame. An endpoint that receives a STOP_SENDING frame MUST send a RESET_STREAM frame if the stream is in the
  "Ready" or "Send" state. If the stream is in the "Data Sent" state, the endpoint MAY defer sending the RESET_STREAM frame
  until the packets containing outstanding data are acknowledged or declared lost." §19.4: "After sending a RESET_STREAM, an
  endpoint ceases transmission and retransmission of STREAM frames on the identified stream." §3.1: "After the application
  indicates that all stream data has been sent and a STREAM frame containing the FIN bit is sent, the sending part of the
  stream enters the "Data Sent" state." So a frame the product has finished but quinn still buffers is in "Send", where
  the MUST applies; quinn-proto's `DataSent` at `finish()` (`send.rs:46-50`) is not the RFC's state. *Corrected (m4)*: first
  written "A finished stream is in "Data Sent", so the deferral is allowed for every frame the product has buffered and
  finished".
* **S3, added by the fix**, the same draft, its table of API to HTTP/3 protocol: `readable.cancel(error)` "aborts receiving
  on STREAM with httpErrorCode" (its spacing normalised from the HTML).
* **S3**, W3C WebTransport, Editor's Draft 4 December 2026, <https://w3c.github.io/webtransport/>: `congestionControl`
  "Optionally specifies an application’s preference for a congestion control algorithm tuned for either throughput or
  low-latency to be used when sending data over this connection. This is a hint to the user agent." `sendOrder`: "Note: This
  is sender-side data prioritization which does not guarantee reception order." `serverCertificateHashes`: "This cannot be
  used with allowPooling."
* **S4**, quinn-proto 0.11.19, `src/config/transport.rs`, the defaults: `send_window: (8 * STREAM_RWND).into()`, with
  `STREAM_RWND = MAX_STREAM_BANDWIDTH / 1000 * EXPECTED_RTT`, `MAX_STREAM_BANDWIDTH: u32 = 12500 * 1000`,
  `EXPECTED_RTT: u32 = 100`.
* **S5**, draft-ietf-webtrans-http3, <https://datatracker.ietf.org/doc/html/draft-ietf-webtrans-http3>, as quoted by
  EXACT-PATH-OPTIONS §5 (not re-fetched here): "WebTransport does not provide any priority signaling mechanism for streams
  and datagrams within a WebTransport session".
* **S6**, quinn 0.11.11, `src/send_stream.rs`, `set_priority`: "Locally buffered data from streams with higher priority will
  be transmitted before data from streams with lower priority." — buffered on that connection; nothing else.
* **S6′**, the same file, `reset`, fetched 2026-12-12 from crates.io by the fix: "Close the send stream immediately. No new
  data can be written after calling this method. Locally buffered data is dropped, and previously transmitted data will no
  longer be retransmitted if lost. If an attempt has already been made to finish the stream, the peer may still receive all
  written data." quinn-proto 0.11.19 `connection/streams/mod.rs` `reset` subtracts the stream's buffered bytes from the
  connection's (read).
* **S7**, RFC 6817, <https://www.rfc-editor.org/rfc/rfc6817.txt>, Abstract: "LEDBAT is designed for use by background
  bulk-transfer applications to be no more aggressive than standard TCP congestion control (as specified in RFC 5681) and
  to yield in the presence of competing flows, thus limiting interference with the network performance of competing flows."
* **S8**, RFC 8085, as quoted by EXACT-PATH-OPTIONS §5: "an application SHOULD perform congestion control over all UDP
  traffic it sends to a destination, independently from how it generates this traffic." Two connections from one server
  host to one reader are the case it names.

## 7 · For the owner

When you press *Lossless* while the view is still downloading, the exact picture comes over a second connection, and the
view's download is already queued in the network in front of it and keeps sending beside it. So the press takes 2.3-2.8
times as long as it could on the slow test links (about 1.3-1.7 s more), and up to about five times under read-ahead. You
already decided the fix in principle: the download pauses while the exact frame is on its way. It was built once in the lab
(it saved 2.3 s on the slowest link, on the old release) but never put in the product. *Corrected after review*: a pause
alone does less than this page first said. When the download is told to stop, the server still sends everything it had
already handed to its network library, about 1.9 MB in the lab's case (worked out from four frames' sizes, not measured) and up to 10 MB in theory, and those bytes keep
competing with the lossless picture. Two things fix that part: those bytes are thrown away at the pause (a "reset" of the
download's streams, which the page first dismissed by mistake; *corrected again*: the browser can ask for it by cancelling
the streams, and today's server already obeys, so it is mostly a browser-side change, not a server one; *corrected a third
time*: it does change the protocol, because today a browser that cancels a stream the server is writing is taken to be
leaving, and the session ends; you chose to change that, so a cancel ends only that stream and leaving is the session's
close, §8), or it never piles that much up in the first place (a
smaller send buffer, a lab setting today). The other options are weaker or cost more: carrying the exact frame inside the
view's connection helps on clean links and changes the wire and the server; it was measured slower on lossy links, but
under the old congestion control, so that cost may not hold today. The browser's own priority knobs only order what the
browser sends, not what the server sends. Recommended next: bring the pause into the release so it pauses the background
download but never a jump, under both presets, and time it, alone, with the reset and with the smaller buffer, against
today's release before adopting any of them.

## 8 · Decisions

* **2026-12-12, the owner** (`claude/work-ledger:docs/queue/EXACT-BEHIND-FILL-FIX-2-REVIEW.md` §The owner's call): R takes
  the client's route, recorded as a wire change. A stream stop ends that stream only; a session ends by its close or the
  control stream's end, as QUIC scopes STOP_SENDING (S1 §3.5, §19.5). `docs/WIRE.md`'s "A stream stop is a goodbye
  whatever its code" and the WASM client's stop on an envelope it cannot read change with it. Built by STREAM-STOP-BUILD
  (`claude/work-ledger:docs/queue-2026-12-09.md`); nothing here is built or run.
