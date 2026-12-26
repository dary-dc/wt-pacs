# The page over the app's relay: where does its first picture's extra 0.8 to 1.0 s go?

*Theory and protocol pushed 2026-12-26 by one session, before the traced run. Labels as in `CLAUDE.md`: **source**,
**theory**, **derived**, **measured**. An emulator shows behaviour and order; no time from one is quoted as a phone's.*

## The question

[`page-whole-phone-cost.md`](page-whole-phone-cost.md) §Results (run 51972366658, two rounds, one emulator) measured the
first picture at 2422 and 2816 ms over the app's relay, arm (a), against 1651 and 1801 ms on the web view's own
WebTransport, arm (b). Where does (a)'s extra time go, and is it a cost a reader pays?

**What decides it.** A step of (a)'s path that carries most of the gap is the cause: if it is the relay's or the page's
WebSocket client's, its fix row follows; if it is the emulator's alone (its clock, its software paint), the Result says
why nothing is to be done.

## What the rows already say (*derived*, from the committed rows)

* **The first picture is timed from the page's connect, not from its load** (*source*: `client/viewer/viewer.js`
  `issuedAt = boot.connect = now()`, `client/view/controller.js` `firstShownMs = drawn - this.issuedAt`). Page load,
  metadata and the transport file are outside it; the transport module's import and everything after are inside.
  `page-whole-phone-cost.md` said "from its load"; corrected there in place.
* **The server's and the relay's clocks are not one.** The relay logged the page's socket at 3.33 and 3.37 s after the
  launch (the device's clock), the server the relay's QUIC session at 4.31 and 4.35 s (the laptop's): 0.98 s apart both
  rounds. (b)'s page reached the server at 4.27 and 4.64 s. Either the relay took a second to send a first packet the
  server read, or the device's clock runs about a second behind the laptop's; the rows cannot tell, and a second is also
  the relay's `QUIC_DEADLINE` and about quinn's first probe timeout (*theory*: 3 × its 333 ms initial RTT). The trace
  below stamps the relay's own dial on the device's clock, which the page shares.

## Theory, from the source: what (a) adds between the connect and frame 0 painted

| step | (a) over the relay | (b) the web view's own | (a) − (b), *theory* |
|---|---|---|---|
| the client's module | `ws-session.js`, not preloaded (`client/viewer/head.js` preloads `ts`'s alone): one fetch from the app's own page server on loopback | `session.js`, preloaded | under 50 ms |
| the dial | the page's WebSocket upgrade on loopback; `onopen` fires there, before the relay dials (`lab/loopback-relay/src/lib.rs` `relay`), then quinn's handshake to the server, one round trip (8 to 32 ms on this emulator, the server's `rtt_us`) | QUIC and HTTP/3's CONNECT, about two round trips | about 0 |
| the opening ask | `fill:0-55` on the upgrade's URL, sent by the relay as `stream_frames` on the control stream right behind the handshake (`over_quic`) | on the session's URL, served behind the accept | about half a round trip |
| frame 0 on the wire | the relay reads the whole envelope before it forwards any of it (`media`, `read_envelope`): one more frame's time, 1.21 MB at the fill's 10.4 MB/s (*derived*: 67.8 MB, 56 frames, 6.3 to 6.6 s) | each read handed on as it lands (BYOB, `readMin`) | about 0.12 s |
| to the page | 19 messages of 64 KiB on loopback; the page joins them (`ByteAccumulator`, one copy of 1.21 MB) | none | a few ms |
| decode and paint | the same decoder and paint | the same | 0 |

**Predicted** (*theory*, pushed before the run): (a) − (b) about **0.1 to 0.25 s**, most of it frame 0's store and
forward. The measured 0.8 to 1.0 s is three to eight times that, so the theory predicts that **the trace finds a step the
table does not hold**: a wait of about a second at the relay's dial (a lost first packet and quinn's probe timeout), or
on the page before its socket opens.

## The trace (protocol)

**Fixtures.** `dbts_a1` (56 frames, 67.8 MB), the kit's one APK and server (`lab/page-whole/cost/run.sh`), one Android 36
x86_64 emulator on a standard Linux runner, software paint (SwiftShader); job `relay-first-picture.yml` on
`claude/relay-first-picture`. Arms (a) and (b) only, **4 rounds**, interleaved in the kit's seeded order; every visit
proved its arm by the kit's own lines (`visits.py`), a void visit is reported and not counted.

**Stamps**, every one on the device's clock, ms from the page's connect: the page's `?timing=1` (lab only,
`lab/viewer/hooks.js` `firstPicture`) adds the page's and the downloader's boot (`dial`, `sessionOpen`, `decodersReady`)
and the first frame painted's `lastByte`, `decoded`, at the view, `painted`; the relay's log adds the page's socket,
`QUIC connected`, the first stream from the server, the frame read whole, the frame flushed to the page.
`lab/page-whole/cost/first_picture.py` prints each visit's steps and each round's (a) − (b).

**Rules, fixed before the run.** A segment is the page's chain from the connect cut at its stamps (to `dial`, to
`sessionOpen`, to the last byte, to decoded, to the view, to painted; they sum to the paint's time); in (a) the relay's
stamps split the segment to the last byte. The cause is the one segment whose (a) − (b) carries at least half of the
round's first-picture gap in at least 3 of the 4 rounds; within it, the relay's stamps name the wait. No segment does:
the gap is spread, and the Result names the two largest. The gap under 0.3 s in 3 of 4 rounds: the dry run's gap is not
reproduced, and that is the finding.

**Refutes the theory:** any segment's (a) − (b) above 0.3 s in 3 rounds.

## Results

*Not run yet.*
