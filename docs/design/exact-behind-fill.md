# The exact frame behind the fill: why it waits, and the options

Row EXACT-BEHIND-FILL (`claude/work-ledger:docs/queue-2026-12-09.md`), written 2026-12-12 from `claude/release-v0` at
`ec48c80dd`. **Options and theory only: nothing built, nothing run.** Labels: **measured** (a row timed it, named),
**read** (code read at `ec48c80dd` unless another commit is named), **derived** (computed here from measured or read
inputs), **theory** (argued, untested here), **source** (quoted verbatim, §6). Words are the [glossary](../glossary.md)'s.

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

* **The wait** (measured, LINK-CEILING, `claude/link-ceiling` `docs/transport/link-ceiling.md` §3 item 1, as corrected by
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
   2.10 s during against 1.10 s at rest at 18 Mbit/s, 20 ms queue, derived there).
3. **The idle start** (read, measured). The exact connection has sent nothing before the press, so it starts its window
   from the controller's initial value (S2): BBR's ~240 kB here (LINK-CEILING §2), Cubic's 12 000 B before 12-11. With BBR
   this cause is small for a 2.15 MB frame (about three round trips of growth, derived) and is the same at rest, so it is
   not part of the *behind the fill* excess.

What the server holds unsent counts too (read): quinn's default send window is `8 * STREAM_RWND` = 10 000 000 B a
connection (S4; `server/src/transport/tuning.rs` sets none by default), so bytes of a fill run already written can wait in
the view server's buffer and go out after the press, ahead of nothing but competing with the exact connection for the link.

## 3 · The options, surveyed first

Searched: the W3C WebTransport draft (S3), the WebTransport over HTTP/3 draft (S5), RFC 9000 and 9002 (S1, S2), RFC 6817
(LEDBAT, S7), RFC 8085 (S8), quinn 0.11.11 and quinn-proto 0.11.19 (S4, S6), and this repository's rows (EXACT-PATH-OPTIONS,
EXACT-LEVERS, READ-AHEAD-O1, LINK-CEILING, `docs/design/api-v0.md` §6). Each option: its mechanism, what it costs the
fill and the jump, the wire, the code, and the measurement that decides it.

| | option | mechanism | the exact frame (theory) | the fill | a jump | the wire | code | settled points |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **P** | **pause the fill while an exact frame is owed** (Amendment 12; EXACT-LEVERS' `pause`) | the view's downloader asks no new run and ends the running one (`end_stream`); its frames on the wire are dropped and owed again; resumed when the exact frame is in | removes cause 2 and the fill's later bytes; the queue already standing (cause 1) still drains in front | waits for the exact frame; the dropped frames are fetched again (bytes spent twice: not measured) | as built, the paused downloader also holds a jump's ask: must be changed to pause the fill only (read, `claude/exact-levers` `downloader.js:442, 587`) | none: `end_stream` exists | client: `controller.js` `#fetchExact`, `consumer.js`, `downloader.js` (~20 lines on `claude/exact-levers`, read) | keeps all four; the owner's own word (Amendment 12) |
| **P′** | **pause only the keep part** (READ-AHEAD-O1's recommendation) | as P, under read-ahead only, the decode part left running | removes the keep part's share; window's fill still competes | the keep part waits; the decode part does not | untouched | none | client, as P, one condition more | keeps all four; window's press unchanged |
| **B** | **bound the fill's bytes in flight** | the view server's send window follows cwnd (`--send-window-follows-cwnd`, a lab lever today, read `server/src/transport/link.rs:78`), so little waits unsent; or a smaller run asked at a time | trims the unsent part (§2's last paragraph); the queue standing in the network is cwnd's, unchanged | a trade-off on the view's own asks (ASKAHEAD, as EXACT-PATH-OPTIONS §4 reads it) | may help: less unsent fill in front of the jump's ranked stream | none | server: a flag's default | keeps all four; small alone |
| **C** | **the exact frame on the view's session, ranked first** (`docs/design/api-v0.md` §6, D4) | one connection, one controller; the exact stream ranked above the fill's | removes causes 2 and 3; the standing queue stays in front | ranked below the exact frame: waits only for it | unchanged | the series named in the wire; a session holding several stores | server, wire and client: structural (read, EXACT-PATH-OPTIONS §2) | breaks *no structural change without a strong reason*; measured −39 to −50 % clean, **+28 to +61 % under 1 % random loss** (`api-v0.md` §6): A kept for V0 |
| **S** | **the fill as a scavenger** (LEDBAT, S7) | the view's connection runs a delay-based controller that yields when a competing flow builds a queue | would hand the exact connection the rate while it sends | slower whenever anything else shares the link, every page, not only at a press | slower beside other traffic | none on the wire; a new controller | server: a controller quinn does not have (read: quinn-proto 0.11.19 ships Cubic, NewReno and BBR) | changes the product's speed everywhere for one case: against `README.md` §Purpose |
| **H** | **the browser's hints**: `congestionControl: "low-latency"`, `sendOrder` | — | **none**: both act on what the browser *sends* (S3), and the frames are the server's | — | — | — | — | not an option (source) |
| **J** | **pooling the two sessions** (`allowPooling`) | both sessions on one connection, so one controller | would remove cause 2 if both sessions were one origin | — | — | — | — | **not possible**: the two servers are two origins, and `serverCertificateHashes` "cannot be used with allowPooling" (S3); and S5: no priority between sessions |

Considered and left: a client that stops reading the fill's streams to push back through flow control (S1 §4) only slows
the fill after the receive windows fill up, seconds at these sizes, and leaves the queue in front as it is (theory);
cancelling the fill's streams with STOP_SENDING (S1 §19.5) is what P's `end_stream` already achieves for unsent bytes.

## 4 · What each would change, in numbers (theory)

At 18 Mbit/s behind an 800 ms queue, the cell where the wait is largest (EXACT-PATH-OPTIONS §3, derived there, Cubic):
A during the download 7.32 s, at rest 1.10 s, C ranked 1.80 s. EXACT-LEVERS measured P at −2.3 s of a 4.4 s base there.
Under BBR the base is smaller (LINK-CEILING: 2.3-2.6 s) and the standing queue is BBR's, so **P's gain under BBR is not
known**; by §2 it is at most the 1.3-1.7 s excess, less whatever the queue standing at the press holds (theory, a bound,
not an estimate).

## 5 · The measurement that decides

**P first** (the owner's word, Amendment 12; the cheapest; no wire change), changed so a jump's ask is never paused, under
both presets; **B** as a second arm, alone and with P. C is not re-opened here: its lossy cost was measured and A stands for
V0. S and H are out by their sources.

* **Cells**: X during the fill (the window preset) and X during the keep part (read-ahead), as LINK-CEILING and READ-AHEAD-O1
  ran them: LOSS, DEEP18, LTE, CLEAN on the relay; the host path (one row at a time, HOST-LOCK).
* **Arms**: the release; P; B; P with B; interleaved in a Williams order, 10 rounds a cell, as EXACT-LEVERS.
* **Readings**: the press to *✓ Lossless*; the view's refill end after the press (the fill's cost); a J1 jump asked during
  the pause (the jump's cost: must tie); bytes the view server sent twice (P's data cost); the opening's first picture
  (must tie: the overlap kept).
* **Rule, before any row**: P is adopted if the press improves beyond its interval on at least two of LOSS, DEEP18, LTE
  under window, no cell's J1 or first picture is slower beyond its interval, and the view's refill cost is reported, not
  ruled on (the owner weighs it). B is adopted only if it adds to P on the same terms.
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
  begins every connection in slow start with the congestion window set to an initial value."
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
(it saved 2.3 s on the slowest link, on the old release) but never put in the product. The other options are weaker or
cost more: carrying the exact frame inside the view's connection helps on clean links but was measured slower on lossy
ones and changes the wire and the server; the browser's own priority knobs only order what the browser sends, not what the
server sends. Recommended next: bring the pause into the release so it pauses the background download but never a jump,
under both presets, and time it against today's release before adopting it.
