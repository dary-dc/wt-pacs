# LIST-ON-A-LOSSY-UPLINK-REVIEW: findings

2026-12-31, blind (this session wrote none of the work), `docs/queue-measure-2026-12-22.md` §Reviews, against the row's brief and
`docs/queue/LIST-ON-A-LOSSY-UPLINK/page.md` at `484907bbbc`. Read: RFC 9000, 9002, 9221 (rfc-editor.org text); the WebTransport
Candidate Recommendation Snapshot of 30 July 2026 (w3.org/TR); Chromium's `third_party/blink/renderer/modules/webtransport/*.idl`
at `d2c5c62b4e`; quiche `main` at `55ace91a9`; quinn-proto 0.11.19 and wtransport 0.7.2 (crates.io sources); `claude/ordered-list`
at `2b7c5af0da`; spec `LIST-DESIGN/page.md` draft 6. No run but the replay below.

**Verdict: does not hold as written. One blocker (B1) and four minors; one fix row and its review appended.**

## What holds (checked)

* **Every quote is verbatim** at its source: RFC 9000 §2.2 (ordered byte stream) and §2.1 (numerically increasing IDs); RFC 9002
  §6.1 (kPacketThreshold "is 3", kTimeThreshold "9/8") and §6.2.1 (the PTO formula); RFC 9221 §5.2 ("not retransmitted upon loss
  detection"); the specification's "a new stream ID that is valid and unique" and "WebTransport always uses the RESET_STREAM_AT
  frame …"; the ADR §3, `docs/WIRE.md` and the glossary at `2b7c5af0da`.
* **quiche:** `kDefaultPacketReorderingThreshold = 3`, `kDefaultLossDelayShift = 2` (5/4) as the default; the IETF shift of 1/8 is
  only set by the `ILD0`/`ILD2` connection options (`quic_sent_packet_manager.cc` 253–266). `kPtoRttvarMultiplier = 2`; the first
  PTO's `kFirstPtoSrttMultiplier` (1.5) applies on the IETF branch too (`GetRetransmissionTime`, 1279–1289).
* **quinn-proto 0.11.19:** `max_ack_delay = 25`; `can_send_with_other_frames` is `!self.ranges.is_empty()`;
  `reordering_threshold: 1` by default (`spaces.rs` 652).
* **wtransport 0.7.2 reads each incoming uni stream's header in its own task** (`driver/mod.rs` `accept_uni`, `tokio::spawn` per
  stream), so a lost header on one list's stream would not hold the next: the stream-per-list way's premise holds in the server's
  crate (not stated on the page; worth a clause, m2). Streams can reach the session out of ID order, which the "newest by ID" rule
  already handles.
* **`held.py` reproduced exactly:** rerun at 50 000 (gestures, opening) and 2 000 (SMALL) replays, seed 20261231, over
  `lab/want-message/rows/fixed-tip-*.jsonl` at `b2dc42c546`; the output equals `held-small.txt` and `held-gestures.txt` line for
  line (the latter has one trailing `done`). Every figure of §2's table matches its cell.
* **Arithmetic:** §1's PTOs 105 / 325 / 77 ms; §3's 7.9 % × 63 ÷ 840 ≈ 0.6 % and 12.1 % × 111 ÷ 840 ≈ 1.6 %, 5 and 13 ms a flick;
  the 20 and 200 ms figures (1 − 0.99^2.2, 1 − 0.99^13.5); §3's w < F rule (a write during the hold costs F with chance w ÷ F)
  holds with the spec's §4 loop, whose writes come about once per F in steady state (theory).
* **The ways** cover every one the brief names, with the wait left, the wire, the state and the WebSocket; the ADR's reason is read
  and its scope argued correctly.

## B1. The verdict says "the same wait as today" where the page's own figures show flicks held several times as often, and it is not weighed against spec §9

The Answer says "That is the same wait today's asks pay"; §5 gives as reason (2) "5 to 13 ms a flick on average at 1 %"; the owner's
explanation says "Today's asks wait in exactly the same lane in the same way, so this is not new with the list." §2's table, which
reproduces, says otherwise for flicks and bursts of steps (**derived**, 1 %, independent loss, list against today's asks):

| gesture, link | the list: held, ms | today: held, ms | mean a gesture, list / today | felt (§3) |
| --- | --- | --- | --- | --- |
| FLICK r40 | 7.9 %, 63 | 1.0 %, 120 | 5.0 / 1.2 ms | a whole frame after 0.59 % / 0.14 % of flicks |
| FLICK r150 | 12.1 %, 111 | 1.0 %, 215 | 13.4 / 2.1 ms | 1.6 % / 0.25 % |
| FLICK c725 | 18.2 %, 547 | 4.1 %, 320 | **99 / 13 ms** | w ≥ F (§3): the hold itself, rounded up to a 0.16 s frame |
| BURST c725 | 9.8 %, 438 | 3.9 %, 323 | 43 / 13 ms | the same |

At 3 % the c725 flick is held 45.7 % of the time for 0.58 s (today 11.7 %, 0.33 s). The verdict's reason (2) leaves out c725,
the one link where §3 says the hold reaches the reader whole; reason (4)'s turning case ("small frames on a long round trip")
is already present in the fixture on c725. Spec §9 adopts the design only "if no gesture on any link is slower than today beyond
the spread between rounds". By the page's own model the flick on a lossy uplink is slower than today on every link, by 4 to 86 ms
a flick on average and in the tail by a whole frame four to six times as often (r40, r150); and the stream per list, at 1.0 % on every link
(§2's *own* column), brings it back to today's level. So the choice between "as built" and the stream per list turns on §9, which
the page does not cite. LIST-IN-THEORY-REVIEW's B1 is the same kind of gap.

*Fix:* §2 to §5 and the owner's explanation compare the list with today's asks per gesture and link, mean and tail, with
the c725 rows; the Answer's "the same wait" becomes "the same wait, more often on flicks and bursts"; the verdict is weighed
against §9 and ends "as built" with why the excess is inside §9 (or the owner is asked to accept it), or the stream per list
proposed. Theory and derived labelled; no new run is needed.

## Minors

* **m1. Chromium decimates its acknowledgements.** The page says the browser "acknowledges every second packet it receives
  (`kDefaultRetransmittablePacketsBeforeAck = 2`)". quiche at `55ace91a9`: after `kMinReceivedBeforeAckDecimation = 100` packets,
  `MaybeEnableAckDecimation` sets `ack_frequency_` to `quic_max_retransmittable_packets_before_ack`, whose default is 10 ("Once ack
  decimation starts, the receiver sends an immediate ack after this many retransmittable packets"), with a delay of
  `min(local_max_ack_delay, min_rtt × 0.25)`. At 20 Mbit/s that is one ACK-only packet about every 5 ms, so three after the lost
  list take about 16 ms, not 3 (**theory**). Rerun with `srtt + 16` (`held-ack-decimation.txt`, this folder; the two changed lines
  are in it): FLICK r40 7.9 → 8.3 %, 63 → 72 ms; r150 12.1 → 12.8 %, 111 → 115 ms; BURST r40 4.8 → 4.9 %. c725's faster link
  leaves about 3 ms. No verdict moves; §1's wording and `held.py`'s constant should follow.
* **m2. Chromium does not offer `waitUntilAvailable`.** §4 reads both the specification and `web_transport.idl` as offering it.
  Chromium's `web_transport_send_stream_options.idl` at `d2c5c62b4e`: "TODO(crbug.com/487117768): Add waitUntilAvailable once the
  network service supports queueing stream creation requests instead of rejecting immediately", and the dictionary is empty. So
  in Chromium `createUnidirectionalStream` rejects when no stream is available; the stream-per-list way's page side needs that
  path (and a slot for the list that waits while the previous open resolves) in its line estimate. Add the wtransport clause above.
* **m3. A retracted claim not corrected in place.** §1 finds `LIST-MESSAGES-UNDER-OVERLOAD/page.md` §3's "about 9/8 of a round
  trip" wrong and leaves it, because that row is done. `CLAUDE.md` §Docs: "A retracted claim is corrected in place". A dated line
  under that sentence pointing to this page closes it.
* **m4. Scope of the figures.** §2's "±0.1 points (two standard errors)" is the replay's error only: each gesture cell resamples
  4 to 6 visits (FLICK c725 L: 4), so the spread between visits is not in it; say so. §1's opening PTOs take rttvar as half the
  empty link's RTT, its value after the first sample; after the handshake's samples it is smaller, so 105 / 325 / 77 ms are upper
  ends (theory). §3's "0.3 MB at r40" does not follow from rate × w with the flick's 63 ms (0.16 MB at 20 Mbit/s); give the w used.

## Rows appended

`LIST-ON-A-LOSSY-UPLINK-FIX` (B1, m1–m4, in place with dated notes) and `LIST-ON-A-LOSSY-UPLINK-FIX-REVIEW`, in
`docs/queue-list-2026-12-30.md`. No row waits on LIST-ON-A-LOSSY-UPLINK, so no needs change.

## For the owner, in plain words

The page's facts hold: every quotation, every constant and every number it computed came out the same when checked again. Its
conclusion goes too far in one place. It tells you a lost list makes you wait just as a lost ask does today, and the wait is
indeed the same length; but a flick sends many more messages than today in its last round trip, so on a lossy uplink a
flick ends late several times as often as today, and on the fastest test link, where a frame is short, that lateness reaches the
screen whole: about a fifth of flicks half a second late at 1 % loss, against a twenty-fifth today. Your own rule for adopting
the list says no gesture may be slower than today. The page must weigh that rule: either show the difference is too small to
matter, ask you to accept it, or propose giving each list its own lane, which by the same numbers brings flicks back to today.
