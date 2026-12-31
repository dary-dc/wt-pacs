# LIST-ON-A-LOSSY-UPLINK-FIX-REVIEW: findings

2026-12-31, blind (this session wrote none of the work), `docs/queue-measure-2026-12-22.md` §Reviews, against the row's brief and
`LIST-ON-A-LOSSY-UPLINK-REVIEW/findings.md`: the page's diff `484907bbbc..efd95fdcc3`, `held.py` and its outputs at `c7d1bd8a3f`.
Read: quiche at `55ace91a9` (`quic_received_packet_manager.cc`, `quic_constants.h`, `quiche_protocol_flags_list.h`; the same
bytes as `main` today); Chromium's `web_transport_send_stream_options.idl` at `d2c5c62b4e` (the same as `main`); quinn-proto
0.11.19 and wtransport 0.7.2 (crates' sources); spec `LIST-DESIGN/page.md` draft 6 §9; `ORDERED-LIST-TRIAL/page.md` §2.

**Verdict: holds.** B1 and m1–m4 are closed against their sources; `held.py` reruns to its outputs; nothing on the page changed
outside what the findings name. Three wording minors below, none moves a figure or the verdict; no fix row.

## Checked

* **`held.py` rerun** (this session, seed 20261231, over `lab/want-message/rows/fixed-tip-{gestures,opening,small}.jsonl` at
  `b2dc42c546`): `held.py 50000 gestures opening` and `held.py 2000 small` equal `held-gestures.txt` and `held-small.txt` line for line.
* **m1, read:** `kMinReceivedBeforeAckDecimation = 100` (`quic_constants.h` 311); `MaybeEnableAckDecimation` sets `ack_frequency_`
  to max(2, `quic_max_retransmittable_packets_before_ack`), default 10, whose text is quoted verbatim; `GetMaxAckDelay` returns
  `std::min(local_max_ack_delay_, rtt_stats.min_rtt() * ack_decimation_delay_)`, `quic_ack_decimation_delay` 0.25. quinn-proto
  0.11.19 `MtuDiscoveryConfig::default()` `upper_bound: 1452`. `held.py`'s `ACKED` = 2.5 × 10 × 1452 × 8 ÷ rate: 14.5 ms at
  20 Mbit/s, 2.8 ms at 103 Mbit/s; on every lab link the count of 10 comes before 0.25 × min_rtt (theory). The 20 / 200 ms bullet
  (12.5 / 14.5 ms; 1 − 0.99^3.0, 1 − 0.99^14.4) and the `bbr` bullet (4.2 %) recomputed.
* **B1, derived from the outputs:** every cell of the new per-gesture table (mean = held × hold; felt = mean ÷ 840 ms on r40 / r150,
  the hold on c725) recomputed from `held-gestures.txt` / `held-small.txt`, list, today and own, at 1 % and 3 %; the 200 ms-burst
  sentence (within 6 ms); the §9 sums (+5 / 13 / 86, bursts +3 / 7 / 30, c725 at 3 % +226 / +80 ms). The Answer says "the same
  wait … more often on flicks and bursts"; §5 quotes §9 verbatim and ends "as built, put to the owner to accept", else the stream
  per list: the form the brief allows. The trial's δ (larger of 100 ms and a tenth of T's median stop) is as §2 of its page says.
* **m2:** the TODO quoted verbatim; the dictionary is empty. wtransport's `accept_uni` spawns a task per incoming uni stream.
* **m3:** the dated correction line sits under the 9/8 sentence. **m4:** visits 3–6 per gesture cell (JUMPS c725 L 3, FLICK c725 L
  4) as the outputs' column says; the PTOs marked upper ends; 20 Mbit/s × 75 ms = 0.19 MB, 103 Mbit/s × 0.55 s = 7.1 MB.
* **Scope of the diff:** every changed line maps to B1, m1 (moved figures) or m2–m4; the top note is dated.

## Minors (wording; no fix row, `docs/queue-measure-2026-12-22.md` §Rules, *a line doc over its size*)

* **n1.** §2's "the shares the same, but for three cells" omits two moved shares of today's arm: SMALL T r40 3.4 → 4.2 % and r150
  4.0 → 5.1 % (the table carries them). The reason given for RUN and TURN-CLOCK r150, "srtt (about 237 ms) plus the ACK wait passes
  the lists' 215 ms spacing", uses the link's median; those visits' own srtt is 209 ms (209 + 3 < 215 < 209 + 14.5), which is the
  mechanism.
* **n2.** "A whole frame four to seven times as often on r40 and r150": BURST r40 is 3.7× at 1 % and 3.5× at 3 %. "On c725 two and
  a half to four times as many late gestures": 2.2 to 4.4×.
* **n3 (theory).** wtransport 0.7.2 reserves a slot in a 4-deep channel (`driver/mod.rs` 52, 418–427) for each incoming uni stream
  before its header is read, so "a lost header on one list's stream does not hold the next" holds while fewer than four headers are
  outstanding at once; the stream-per-list row could say so.

## For the owner, in plain words

The fix does what was asked. The page now says plainly that a lost list costs the same wait as a lost ask today but comes several
times as often at the end of a flick or a burst of steps, shows that gesture by gesture and link by link, and sets it against your
rule for adopting the list. By the average it is inside the rule at 1 in 100 lost; by how often a flick ends late, and on the fast
cellular link at 3 in 100, it is not. So the page leaves you the choice: accept that slower tail and keep the list as built, or have
each list sent on its own stream, which by the same model brings flicks back to today. I reran its model and got the same numbers;
the browser's acknowledgement rule it now uses is the one in the browser's source.
