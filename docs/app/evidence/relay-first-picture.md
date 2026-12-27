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
| frame 0 on the wire | the relay reads the whole envelope before it forwards any of it (`media`, `read_envelope`): ~~one more frame's time, 1.21 MB at the fill's 10.4 MB/s (*derived*: 67.8 MB, 56 frames, 6.3 to 6.6 s)~~ **corrected 2026-12-26:** the second hop's delivery after the relay's last read, the loopback leg alone; the first hop's wire time (1.21 MB at 10.4 MB/s) is paid by (b) too, and decoding waits for the last byte in both | each read handed on as it lands (BYOB, `readMin`) | ~~about 0.12 s~~ the loopback leg's time (the run's 25 to 46 ms, *derived*) |
| to the page | 19 messages of 64 KiB on loopback; the page joins them (`ByteAccumulator`, one copy of 1.21 MB) | none | a few ms |
| decode and paint | the same decoder and paint | the same | 0 |

**Predicted** (*theory*, pushed before the run): (a) − (b) about **0.1 to 0.25 s**, most of it frame 0's store and
forward (that row is corrected above, 2026-12-26). The measured 0.8 to 1.0 s is three to eight times that, so the theory predicts that **the trace finds a step the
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

## Results (run 51977163871, `43775fe40`, 2026-12-26)

**Fixtures and limits.** One Android 36 x86_64 emulator on a standard Linux runner, WebView 133.0.6943.137, software paint
(SwiftShader); `dbts_a1`; 4 rounds of (a) and (b) in the kit's seeded order; **8 of 8 visits counted**, each proved its arm
by `visits.py`, all 56 frames exact. The seeded order put (b) first in 3 of 4 rounds; with 4 rounds a warm-up of the
page's start favouring the second visit cannot be ruled out. Times are the emulator's, quoted only as (a) − (b) between interleaved visits on that
machine; none is a phone's. Rows: [`relay-first-picture/run-51977163871/`](relay-first-picture/run-51977163871/)
(`first-picture.jsonl`, each visit's `visit.json` and `relay.log`).

**The gap is not reproduced** (*measured*, first picture (a) − (b), ms): −212, −4, +384, −421; under 0.3 s in 3 of 4
rounds, so by the rule fixed before the run that is the finding. (a)'s first picture 1456 to 1714 ms, (b)'s 1286 to 2135.

| segment, (a) − (b) ms, rounds 1 to 4 | | reading |
|---|---|---|
| to `dial` | −164, +150, +153, −449 | the page's own start, before any transport: the widest swing, both signs |
| to `sessionOpen` | −42, −51, −50, −75 | (a)'s loopback upgrade against (b)'s QUIC and CONNECT, as the theory says |
| to the last byte of frame 0 | +44, +145, +29, +97 | holds (a)'s relay dial and opening ask, which (b) pays before `sessionOpen` (below) |
| *`dial` to the last byte*, the two above summed | **+2, +94, −21, +22** (mean +24) | the transport's whole share: both signs |
| to decoded | −305, −117, 0, −38 | the decoder's, same code both arms |
| to painted | +257, −129, +242, +50 | software paint |

**The cut at `sessionOpen` is not at the same step in the two arms** (*derived*). (a)'s `sessionOpen` is the WebSocket's
`onopen` on loopback, before the relay dials (the relay logs the page's socket 2 to 6 ms before it); (b)'s comes after
QUIC and CONNECT. So the relay's dial and the opening ask fall in (a)'s segment to the last byte and in (b)'s to
`sessionOpen`: the −42 to −75 and the +29 to +145 are largely one cost moved between segments. Only the segment from
`dial` to the last byte compares like with like.

**Inside (a)'s segment to the last byte** (*measured*, the device's clock, from the page's socket at the relay): QUIC
connected **3 to 5 ms** later, the first stream 7 to 12 ms, frame 0 read whole 226 to 268 ms, flushed to the page 2 to
6 ms after that; the page's last byte **25 to 46 ms** after the relay's read (46, 39, 25, 43; *derived*, one clock). So the
relay's dial loses no packet: the 0.98 s between the relay's and the server's log in the dry run was the two clocks, not a probe timeout. The server sent each frame on its own stream (56 streams a visit).

**Verdict** (scope: this emulator, 4 rounds; corrected in place 2026-12-26, it first read "one segment of 29 to 145 ms
… which the store-and-forward of frame 0 (≈ 0.12 s) accounts for": that segment was the cut, and 0.12 s was the first
hop's wire time). From `dial` to frame 0's last byte the relay's path is **+2, +94, −21, +22 ms** against the web
view's own (*derived*), both signs, mean +24: no transport cost these 4 rounds can tell from the spread. What the relay's
whole-envelope read adds for certain is the tail after its last read, **25 to 46 ms** (*derived*), the loopback leg's
delivery of 1.21 MB in 19 messages. The dry run's 0.8 to 1.0 s is put down to this emulator's own spread (*theory*:
inferred from another run's visits; the widest gap here is 0.42 s). Within an arm across the 4 rounds (*derived*, ms):
to `dial` swings 621 in (b) and 143 in (a), decode 184 and 340, paint 178 and 288. The theory is **not refuted** (no
segment above 0.3 s).

**The reader's cost and its action.** Frame 0 waits at the relay for its whole envelope before the page sees a byte, so
every first picture over the relay pays the loopback leg after the relay's last read: 25 to 46 ms here. It does not grow
with a slower link to the server (*theory*: the first hop's time is paid by both arms; the tail is the loopback leg's,
which the server's link does not set), so the line first written here, "1.21 MB at 5 MB/s is 0.24 s", is withdrawn.
Its fix row is queued: the relay forwards each read as it lands, a stream holding the page's socket until its
envelope ends, which removes the whole-frame buffer and its copy.

## In plain words, for the owner

The dry run made our in-app network code look a second slower to the first picture. Traced step by step on the emulator,
four rounds, it is not: the emulator's own start-up, decoding and drawing wander by up to 0.6 s between visits, and that is what the
dry run caught. Measured from the moment the page starts its network code to the first picture's last byte, the in-app
path is no slower than the browser's own within what four rounds can tell. One small cost is certain: the in-app relay
waits for each whole picture (about 1.2 MB) before passing any of it to the page, which adds the hand-over inside the
phone, 25 to 46 ms here, and not more on a slow network. A fix that passes bytes on as they arrive is queued. A first
reading of this run said a tenth of a second and more on slow networks; that was a mistake in how the steps were cut,
corrected above.

## Rerun: the relay forwarding each read as it lands (protocol, 2026-12-26)

*Pushed before the rerun's first counted visit, by the session that changed the relay.*

**The change** (as run in reruns 1 and 2; narrowed to the opening envelope on 2026-12-27, §Limit and §Rerun 3).
`lab/loopback-relay/src/lib.rs` `forward_envelope`: a media stream takes the page's socket at its envelope's head and sends the head, then each read as it lands (up to 64 KiB a message), until the envelope's last byte;
a FoD message takes it for its one message. The whole-frame buffer, its copy and the writer task are gone. Checked by two
tests, each mutated: the page has frame 0's first message while the server still holds its rest (fails on the old
whole-envelope read), and a stream that lands whole while another is mid-envelope reaches the page after it (fails with
the socket taken per message).

**Decision.** Whether the relay's one cost on the first picture (§Results, corrected by its review: the page's delivery
after the relay's last read) is gone. Gone: the relay keeps this form and the cost page's relay share is the dial alone.
Not gone: the remaining tail is traced at the page's WebSocket client (`ws-session.js`), the next segment.

**Fixtures.** As §The trace: `dbts_a1`, one Android 36 x86_64 emulator on a standard Linux runner, software paint,
**4 rounds** of (a) and (b) in the kit's seeded order, every visit proved by `visits.py`; job
`relay-forward-as-read.yml` on `claude/relay-forward-as-read`, the same steps as `relay-first-picture.yml`.

**Predicted** (*theory*): (a)'s page has frame 0's last byte within a few ms of the relay's last read, so the tail
(the page's `last byte` less the relay's `from the server: frame 0` line, one clock) falls from 25 to 46 ms (*measured*,
run 51977163871: 46, 39, 25, 43) to **under 10 ms in every visit**, and the segment from `dial` to the last byte,
(a) − (b), from +2, +94, −21, +22 ms to a **mean under 30 ms**. **Refuted** if the tail is 25 ms or more in any counted
visit. The first picture's (a) − (b) is reported, not predicted: the page's start and software paint swing 0.3 to 0.6 s
(§Results).

**Limit, *theory*, corrected 2026-12-27 by the change's review (B1).** As first written this paragraph named only the
credit stall: "a stream waiting for the socket is not read, so its bytes hold connection credit; [...] the relay stalls
only if asks' frames worth the connection window (15 MiB, `client/native` `Windows`) land while one envelope is mid-way."
It missed the larger cost. With every stream taking the socket at its head, a frame that lands whole while another is
mid-envelope waits on the page for that one's last byte (*measured*, behaviour only, loopback: the review's probe). The
server ranks every ask above every fill (`server/src/transport/link.rs` `take_ask_priority`; `docs/WIRE.md` "asks ranked
first"), so a reader's jump during a fill would wait the rest of a fill frame: up to one frame's wire time, about 80 ms
for `dbts_a1` on rerun 2's runner (*derived*) and about 0.5 s at 20 Mbit/s (*theory*), on every jump, against 25 to 46 ms
saved once per opening. A FoD message would wait the same (m1). **The action** (§Rerun 3): only the session's opening
envelope forwards as it lands; every later one is read whole before it takes the socket, as before the change, so the
page gets frames in the order they end, the server's rank. What is left: an ask or a FoD message landing while the
opening frame is still mid-envelope waits for that frame's rest, once per session, at most one frame (*theory*).

## Rerun 1: each read its own message (run 51989314751, `fb13e22ac`, 2026-12-26)

**Fixtures and limits** as §The trace; **8 of 8 visits counted**, all 56 frames exact. Rows:
[`relay-first-picture/run-51989314751/`](relay-first-picture/run-51989314751/).

**Refuted** (*measured*). The tail, the page's last byte of frame 0 less the relay's last read, rose from 25 to 46 ms to
**782, 232, 214, 117 ms**; dial to the last byte, (a) − (b), +576, +341, +272, +315 ms; the first picture's (a) − (b)
+551, +587, +574, +308 ms, one sign in all four rounds; and (a)'s whole fill 7.7 to 8.6 s against (b)'s 5.9 to 6.5 s,
where before the change the two arms' fills were 6.4 to 6.6 and 5.8 to 6.7 s. The relay sent each read the moment it
landed (its last read and its last send the same millisecond in every visit); the page fell behind.

**Why** (*theory*, not traced): quinn hands a read about one packet's worth, so a 1.21 MB frame went as about a thousand
messages, and the page's web view handles each message as its own event before it joins them; the server's own
WebSocket splits at 64 KiB for this reason (`docs/WIRE.md` §The WebSocket mapping). **The action:** each message filled to
64 KiB or to the envelope's end before it goes, the head sent alone first; rerun 2 below, same protocol and prediction.

## Rerun 2: 64 KiB messages (run 51991858629, `2931c4b34`, 2026-12-26)

**Fixtures and limits** as §The trace, on another runner of the same kind (its fills 4.3 to 5.1 s, so no time here is
compared with an earlier run's, only (a) with (b) inside this one); **8 of 8 visits counted**, all 56 frames exact. Rows:
[`relay-first-picture/run-51991858629/`](relay-first-picture/run-51991858629/).

| per round, ms | 1 | 2 | 3 | 4 | before the change (run 51977163871) |
|---|---|---|---|---|---|
| the tail: (a)'s page last byte less the relay's last read, *measured* | 8 | 13 | 4 | 12 | 46, 39, 25, 43 |
| `dial` to the last byte, (a) − (b), *measured* | −36 | −139 | −108 | +177 | +2, +94, −21, +22 |
| the first picture, (a) − (b), *measured* | +517 | −603 | +144 | −98 | −212, −4, +384, −421 |
| the whole fill, (a) and (b), s, *measured* | 4.50, 4.43 | 4.33, 5.06 | 4.63, 4.51 | 4.56, 4.66 | |

**Verdict** (scope: this emulator, 4 rounds, `dbts_a1`). **Not refuted:** no visit's tail reached 25 ms, and `dial` to
the last byte, (a) − (b), has a mean of −27 ms, under the 30 predicted. The prediction's tighter half missed: the tail was
under 10 ms in 2 of the 4 visits, not all; 12 and 13 ms are left of the page's delivery of the last 64 KiB message. The
relay's share of frame 0 after its last read went from 25 to 46 ms to 4 to 13 ms; (a)'s fill ran level with (b)'s. The
first picture's (a) − (b) keeps both signs, the page's start and software paint as in §Results.

**The reader's cost and its action.** None left in this segment: the relay now hands frame 0 on 64 KiB at a time as it
lands, its whole-frame buffer and its copy removed; what is left between the relay's last read and the page's is one
message's delivery. Nothing is to be done on the relay for the first picture; its dial (3 to 5 ms to QUIC connected here)
is the rest of its share. Rerun 1's lesson stays in the code's one pointer: a message per read costs the page more than
it saves.

## Rerun 3: only the opening envelope as it lands (run 52038967489, `758d42010`, 2026-12-27)

**Why.** The change's review found an ask landing whole during a fill waiting for the fill's last byte (§Limit). The fix
keeps forwarding as it lands for the session's opening envelope only and reads every later one whole before it takes the
page's socket. Checked by a third test, an ask landing whole while a later fill is mid-envelope reaches the page first:
it fails with every stream forwarded as it lands (the form of reruns 1 and 2), and the old whole read for the opening
fails the two tests above. The check set before the run (the fix's brief, on `claude/work-ledger`): the tail stays under
25 ms in every visit.

**Fixtures and limits** as §The trace, another runner of the same kind, the job and its steps unchanged; **8 of 8 visits
counted**, all 56 frames exact in both arms, over QUIC in both. Rows:
[`relay-first-picture/run-52038967489/`](relay-first-picture/run-52038967489/) (one emulator service's address in
`3-relay/events.txt` removed).

| per round, ms | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| the tail: (a)'s page last byte less the relay's last read, *measured* | 8 | 12 | **36** | 10 |
| the relay's last read of frame 0 to its last send, *measured* (`relay.log`) | 0 | 0 | 0 | 0 |
| frame 1's whole read, after frame 0's last send, *measured* (`relay.log`) | 86 | 130 | 80 | 85 |
| `dial` to the last byte, (a) − (b), *measured* | +202 | −182 | +161 | +160 |
| the first picture, (a) − (b), *measured* | −117 | −320 | −76 | +143 |
| the whole fill, (a) and (b), s, *measured* | 4.22, 4.63 | 4.43, 5.03 | 4.10, 4.55 | 4.53, 4.52 |

**Verdict** (scope: this emulator, 4 rounds, `dbts_a1`). **The check is refuted in one visit:** round 3's tail was 36 ms.
**Behaviour as designed** (*measured*): frame 0 went to the page in the millisecond of its last read in every visit, and
every later frame after its whole read, in the order the frames ended. **Where the 36 ms lies** (*derived* from the two
logs, one clock): after the relay's last send of frame 0, with nothing else on the page's socket for the next 80 ms (frame
1 was not yet read whole), so it is the page's delivery of frame 0's last message, the segment this change does not touch;
the opening's code is the same as in rerun 2, which gave 4 to 13 ms. Across the 8 visits since 64 KiB messages the tail is
4 to 36 ms, against 25 to 46 ms with the whole read. `dial` to the last byte, (a) − (b), has both signs (mean +85 ms here,
−27 in rerun 2) and the first picture's (a) − (b) both signs, as in §Results: no time is compared across the two runners.
(a)'s fill ran level with (b)'s or faster in every round: reading later frames whole cost the fill nothing seen here.

**The reader's cost and its action.** On the relay, none: its share of frame 0 after its last read is 0 ms. What is left
is the web view's delivery of one 64 KiB message, once per opening, under 40 ms in every visit on this emulator; it is not
the relay's and is not traced here (this page's §Decision names `ws-session.js` as the next segment if it matters). The
jump during a fill no longer waits behind the fill.

## In plain words, for the owner (the relay's fix)

The in-app relay used to wait for a whole picture before passing any of it on. It now passes each 64 KiB piece on as it
arrives. A first try that passed on every small network read made things worse, half a second slower to the first
picture, because the page pays a cost per piece; with 64 KiB pieces, the extra wait after the relay has the last byte
fell from about 25 to 46 thousandths of a second to 4 to 13, and the in-app path loaded the series as fast as the web
view's own. This was measured on one emulator, which shows order and behaviour, not a phone's speed.
