# The exact frame's path: a session of its own, or a rank in the view's

*Row EXACT-PATH-OPTIONS (`docs/queue-2026-11-30.md`), written 2026-12-03 from `main` at `cf8e0176a` and
`claude/lossless-stays`. Theory and a protocol; nothing built, nothing run. Labels: **(S)** an official source, quoted;
**(R)** this repository's measured record, named; **(D)** derived here, by `floors.py` (output `floors-output.txt`);
**(T)** theory, argued, not measured.*

## 1 · The answer

**B is dropped; A against C is the question, and theory favours C during a download and on a far link at rest.**

* **B buys nothing A lacks.** One worker holding two sessions is two QUIC connections still (pooling is off by default,
  below), so the wire is A's. The one place that must order the exact frame before the view's download already exists:
  the view worker holds both downloader clients (`client/view/view-worker.js:101-104, 129`), so the pause of Amendment 12
  needs no second worker's word in A either. B's only gain is one worker fewer; its price is making the 880-line
  `client/transport/downloader.js` hold per-session state in place of its ~45 module singletons (`:9-95`) (R, code read).
* **C's floor is lower because the exact frame rides the view's grown congestion window instead of starting from 12 000 B
  on an idle connection** (D, §3): during a download, ×0.15–0.49 of A's floor on every cell (7.3 → 1.8 s at 18 Mbit/s
  behind an 800 ms queue; 0.68 → 0.23 s at 103 Mbit/s behind 20 ms); at rest, ×0.49–0.91 at 46 ms or less and ×0.33 on a
  far one (0.78 → 0.26 s at 103 Mbit/s, 92 ms). Even unranked (round-robin with the view's stream) C stays under A during a
  download, because the slow start is the larger cost, not the queue (D; agrees in direction with QS0, below).
* **C is the expensive one, and its one built cousin ran far over its floor.** It needs the series named in the wire (no
  message carries one: `common/fod/src/lib.rs:11-30`), a server session holding several stores (one store a session
  today: `server/src/transport/server.rs:190-201, 304-305`), and an exact stream ranked above the view's (PR 473's ranked
  streams, *not adopted*; or a send window that follows cwnd, a trade-off). The ask-stream build of 2026-10-22 (QS) ran
  2.25 s on `dbts_b1` at 18 Mbit/s against this page's 1.02 s floor, **1.2 s unexplained** (R,
  `docs/client/evidence/ask-during-a-fill.md` §The ask stream, measured).

**Recommendation (provisional, theory only): keep A for the next release; run §5's protocol between A, at its best
levers, and C; build C only if it beats A at its floor-checked best by more than A's own cheap levers reach.** The levers
A can take first (§4: the pause, a 38 400 B start on the exact session, a warm decoder) close part of the gap: with the
wider start A's download-time floor falls 4–22 %, against C ranked's 51–85 % (D).

**What would refute it.** (1) A random-loss link: one connection means one window, and a loss on the view's bytes cuts
the window the exact frame rides; two connections cut only the fill's (T). At 1 % loss Cubic's window is ~3 Mbit/s
(R, `docs/native/quic-compared.md` §9.5), where C's advantage may vanish or reverse. (2) A C build that, held to its floor
stage by stage, still loses the download-time cells to A with the wider start. (3) Several series on one screen not
wanted: then C's scaling (below) is worth nothing.

## 2 · What is today, and what each option changes

| | A, today | B | C |
| --- | --- | --- | --- |
| workers a page | 1 view + 2 downloaders + 3 view decoders + 1 HTJ2K decoder (R: `view.js:25, 76`; `downloader.js:26, 732`) | 1 view + 1 downloader + the same decoders | as B |
| QUIC connections | 2, one host (R: `session.ts:37`, only `serverCertificateHashes` passed) | 2 | 1 |
| the exact frame's window at a press | its own, from 12 000 B, never grown: the exact session has no fill (R, `proposals.md` §P4) | the same | the view's, grown by its download; quinn has no restart after idle (R, `transport-conclusions.md` §After a blink) |
| what stands in front during the view's download | half the bottleneck, fair share between two Cubic flows, until the view's ≤ 6 MiB written ahead drains (T) | the same | ranked: only the bytes in flight and the queue; unranked: half the connection |
| wire and server | none | none | the series in each message or per stream; one session, several stores; a ranked stream |
| several series on one screen (N) | 2N sessions, 2N downloaders (R: one series a page today, `head.js:6`) | 2N sessions, N downloaders | 1 session |
| `claude/lossless-stays` | its `#askExactAhead` asks the exact frames of slices already asked as the reader scrolls back, one at a time, on the exact session: more exact traffic during the view's download, each paying A's slow start once idle (R, branch diff; T) | the same | each rides the grown window; the ranking must order exact asks against view asks |

**Lines** (R, counted on `main`; the rest T): A, 0. B, −~30 lines of second-worker plumbing (`view.js` `connectExact`,
`view-worker.js`, `viewer.js:227-243`), plus the downloader's singletons made per session: ~100–200 lines touched, the
largest file of the client. C, B's change plus the wire (five messages and the envelope, `common/fod`, `wire.ts`),
a server session holding several stores (the `Planner` and `store_for` are one store each), and the ranked stream (PR 473
alone was +86 −229 across nine files, `677eb0db8`). C is the only one that changes the server and the wire, which the
2026-11-09 choice ruled out (R, `docs/lines/proposals.md` §Considered and set aside: "it would take the exact frame on the
fill's grown window, but it is a server and wire change the design rules out").

## 3 · The floors, by stage

**Where latency and throughput part.** The view's download is judged by its throughput, the press by one frame's time
to picture. They are the same thing only when the press's frame is limited by the link's rate alone: F ÷ R, 0.95 s at
18 Mbit/s for `dbts_b1`'s 2.15 MB (D). They part wherever round trips or the bytes in front dominate: slow start from
12 000 B is ~7 round trips to 2.15 MB (log₂(2.15 MB ÷ 12 000) ≈ 7.5), and a round trip under a loaded queue is 0.25–0.8 s
(R, `docs/transport/link-profiles.md` §1). So on a slow link the press is mostly throughput; on a fast or loaded one it
is mostly round trips, and that is where the options differ.

**The wire stage, s, from the press to the last byte** (D, `floors.py`; F = 2.15 MB; quinn's 12 000 B start; a download on
the other session keeps half the rate through the transfer; C at rest keeps the window its download grew):

| Mbit/s | idle RTT ms | queue ms | A/B at rest | C at rest | A/B during the download | A/B, 38 400 B start | C ranked | C unranked | F ÷ R |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 18 | 46 | 20 | 1.10 | 1.00 | 2.10 | 2.01 | 1.02 | 1.98 | 0.95 |
| 18 | 46 | 800 | 1.10 | 1.00 | 7.32 | 5.93 | 1.80 | 2.76 | 0.95 |
| 103 | 46 | 5 | 0.43 | 0.21 | 0.58 | 0.50 | 0.22 | 0.38 | 0.17 |
| 103 | 46 | 20 | 0.43 | 0.21 | 0.68 | 0.57 | 0.23 | 0.40 | 0.17 |
| 103 | 46 | 360 | 0.43 | 0.21 | 3.65 | 2.84 | 0.57 | 0.74 | 0.17 |
| 103 | 92 | 20 | 0.78 | 0.26 | 1.00 | 0.82 | 0.28 | 0.45 | 0.17 |
| 218 | 10 | 5 | 0.13 | 0.09 | 0.22 | 0.20 | 0.09 | 0.17 | 0.08 |
| 218 | 10 | 240 | 0.13 | 0.09 | 2.25 | 1.75 | 0.33 | 0.41 | 0.08 |
| 600 | 2 | 5 | 0.04 | 0.03 | 0.09 | 0.08 | 0.04 | 0.06 | 0.03 |

Checks against what was measured: the exact-unasked page derived 6.2–7.2 s for LTE during a fill, A's 7.32 here (R,
`docs/client/evidence/exact-unasked.md` §1); QS (a ranked ask stream on the fill's own session, 2026-10-22) measured
2.25 s and 0.42 s on `dbts_b1` at 18 and 103 Mbit/s behind 20 ms, against C ranked's 1.02 and 0.23: the build sat
1.2 and 0.19 s over its floor, unexplained (R). QS0, the same stream at the fill's rank, "still gains" (R) — a stream of
its own gains whatever its rank, as C unranked's column predicts.

**The other stages** (all options alike unless the decoder is shared): the ask's trip, one way, inside the RTT above;
the decode, HTJ2K on `dbts_b1`, 59.9 ms warm and 192.0 ms on its first run in a page on the cloud host (R,
EXACT-FRAME-STAGES, loopback, 10 loads), ~40 ms warm and ~130 ms cold on the phone (D, ×3.2 on its 40.4 ms); the
paint ~29 ms (R, cloud). A decoder worker shared with the view's AV1 frames adds the wait behind a frame it has begun,
up to one AV1 decode, ~48 ms on the phone (R, round 2), and saves one worker and OpenJPH's instance (T); today's
separate decoder waits behind nothing (R, `client/decode/decoder.js:21`: one codec a worker).

## 4 · The levers that hold for A, B and C alike

* **The view's download paused while the exact frame is owed** (Amendment 12). Not on `main` nor on
  `claude/lossless-stays` (R). The view worker can shrink the view's want (`store.want`) in every option. In A and B the
  bytes already written ahead (≤ 6 MiB) still drain beside the exact frame, so the pause helps the next frame, not much
  this one (T); in C ranked they wait behind it anyway.
* **The exact decoder warmed at the series' open.** The first decode is ×3.2 a warm one (R). Decoding a tiny embedded
  HTJ2K codestream costs no frame from the wire; whether it warms the same paths as a 2560×3328 frame (WASM tier-up,
  memory growth) is **unknown** and is a measurement of its own (T).
* **The exact session's start window** (A and B only; C has no idle start): 38 400 B is measured −26 to −38 % on a fresh
  ask of 50–250 KB (R, `link-conditions.md` §IWDEEP), opt-in, the owner's; derived −4 to −22 % on a 2.15 MB frame during a
  download (D, table).
* **A send window that follows cwnd** shortens the view's own asks (ASKAHEAD, a trade-off, R); it matters to C unranked
  (what is written ahead of the exact stream) and not to A.

## 5 · Sources (S)

* RFC 9002 §7.2, <https://www.rfc-editor.org/rfc/rfc9002.txt>, read 2026-12-03: "QUIC begins every connection in slow start
  with the congestion window set to an initial value." §7: "The congestion controller is per path".
* RFC 9000 §2.3: "QUIC does not provide a mechanism for exchanging prioritization information. Instead, it relies on
  receiving priority information from the application." "A QUIC implementation SHOULD provide ways in which an application
  can indicate the relative priority of streams."
* W3C WebTransport, Editor's Draft 2 December 2026, <https://w3c.github.io/webtransport/>: "allowPooling, of type boolean,
  defaulting to false"; the constructor: "Let newConnection be "no" if options's allowPooling is true; otherwise
  "yes-and-dedicated"." sendOrder: "Bytes currently queued on strictly ordered streams will be sent ahead of bytes
  currently queued on other strictly ordered streams created with lower send order numbers." "Note: This is sender-side
  data prioritization which does not guarantee reception order." — so the browser's sendOrder ranks only what the page
  sends (the asks), never the server's frames; C's rank is the server's.
* draft-ietf-webtrans-http3-17 §8, <https://datatracker.ietf.org/doc/html/draft-ietf-webtrans-http3>: "since all of the
  WebTransport sessions share both congestion control and flow control context, a single application aggressively using
  up those resources can cause other sessions to stall." §3.4: "WebTransport does not provide any priority signaling
  mechanism for streams and datagrams within a WebTransport session".
* RFC 2914 §3.2, <https://www.rfc-editor.org/rfc/rfc2914.txt>: "There is a well-known way to achieve more aggressive
  performance without even changing the transport protocol, by changing the level of granularity: open multiple
  connections to the same place". §4.3: a Congestion Manager "could allow individual connections slow-starting to take
  advantage of previous information about the congestion state of the end-to-end path." — the gap A pays, named in 2000.
* RFC 8085 §3.1, <https://www.rfc-editor.org/rfc/rfc8085.txt>: "an application SHOULD perform congestion control over all
  UDP traffic it sends to a destination, independently from how it generates this traffic."

Raw copies were read in the session's scratch space; the quotes were checked word for word against them.

## 6 · The protocol that decides A against C (pre-registered; a session that builds nothing runs it)

1. **Floors first.** Before any code, each arm's floor by stage — the ask's trip, what stands in front, the bytes, the
   decode, the paint — from the cell's rate, RTT and queue and the frame's size, by `floors.py` extended to the cell. The
   floors are committed before the first run.
2. **The arms.** A at its best: today with the pause, a 38 400 B start on the exact session and the warm decoder, each
   also alone so its own share is seen. C at its best: one session, the series named, the exact frame on a stream ranked
   above the view's, with the same three levers where they apply. B is not built (§1). Each arm built and tuned by a
   session arguing for it, with the same time (one working day) and the same tuning allowed; each read by a session that
   built neither.
3. **Cells.** The table's nine, plus 1 % iid loss at 18 and 103 Mbit/s (where §1's refutation (1) lives), through
   `lab/scripts/link_impair.py`, each at a rate the host is first shown to sustain; nothing claimed past it (the last
   host saturated between 103 and 200 Mbit/s). Chromium through the product's client; `dbts_b1` and the smallest exact
   series; the press at rest (10 s of quiet after the download) and at 50 % of the download; arms interleaved, ≥ 10
   Williams-ordered rounds; every exact frame checked against its digest.
4. **Measured by stage**, from the stamps the client already takes (EXACT-FRAME-STAGES' `?stages=1`): press, ask sent,
   first byte, last byte, decode start and end, paint. Also the view's download time and the page's workers' memory.
5. **The rule.** A stage more than 1.5× its floor plus the A/A spread is that build's fault: the run is reported and does
   not count until it is explained (QS's 1.2 s is the example). C is the candidate if its press is ≥ 20 % below A-at-its-best
   in every download-time cell and no worse at rest, with the view's download within its spread; a loss cell where C is
   worse makes it a trade-off for the owner. Anything else ends **not decided**, and a result nobody can explain rules
   nothing out (PR 473's slower download after a jump is the case: not adopted, not refuted).

Fixtures and limits of this page: one exact series sized (`dbts_b1`, 2.15 MB frames, 50 frames, one dataset); the
floors are arithmetic on a fair-share and slow-start model, no measurement; quinn's 12 000 B start and its lack of an
idle restart read from this repository's record, not re-read; Chromium's own 32-packet window governs only what the
browser sends (`kInitialCongestionWindow = 32`, QUICHE `quic_constants.h`, read 2026-12-03); no phone, no loss
model beyond the cells named, no ultrasound clip.

## 7 · In plain words, for the owner

Today the Lossless button has its own line to the server. That line is idle until you press, so the server starts it
slowly — it sends a little, waits for the phone to confirm, then doubles, about seven times before a 2 MB frame is through.
The view's line, by contrast, has been running and is already at full speed. Using the view's line for the exact frame,
and putting that frame at the head of its queue, skips those seven waits. On a fast, short link that saves a tenth of a
second; on a phone link with a long round trip, or while the view is still downloading behind a deep router buffer, it
could save from half a second to five seconds (derived, not measured).

The middle option — one worker holding both lines — saves a worker but changes nothing on the wire, so it is not worth
its rewrite. The one-line option is a real change to the server and the wire, and the last time something like it was
built it ran a second over what the arithmetic allows, for a reason nobody found. So the recommendation is to keep
today's shape for the next release, try the cheap improvements on it first (pause the view while the exact frame comes,
a wider start on the exact line, warm the decoder), and let a fair, stage-by-stage race decide whether the one-line
design is worth building. No owner decision is needed now; the owner's choice comes after that race.
