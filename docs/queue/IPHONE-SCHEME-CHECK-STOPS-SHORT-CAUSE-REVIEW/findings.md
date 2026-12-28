# IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE-REVIEW: findings

Blind (written by none of the work; the row's `by:` is x5iwTYyT). Read: draft PR 1084, `claude/iphone-scheme-check-stall`
at `94f45a5ed` against `claude/iphone-named-buffer-link` `3081a97d01`; `docs/app/evidence/scheme-check-stops-short.md`
and its rows `runs/52192452484-f63dc6a3f-ios27/`; the ledger page `docs/queue/IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE/page.md`;
the committed `relay.log` of run 52178820880; `lab/loopback-relay/src/main.rs`, `client/transport/downloader.js` `watch`.
Everything below is recomputed from the committed rows (*measured* means read from them; *derived* means computed).

## What holds

* **Protocol before the run.** `ac7176ed6` (00:06:19 UTC) is an ancestor of the run's commit `f63dc6a3f`; run 52192452484 was
  created 00:06:32 UTC at `f63dc6a3f`. The workflow triggers on its own branch only, `contents: read`, actions pinned.
* **Counts.** `rows.jsonl`: 56, **21**, **18** of 56, 0 inexact in each. Two short, so the job stopped as registered.
* **Asks on time.** 182 `up` lines, each 1.0 to 4.0 ms after its `page at`; 17 carrier starts, 1.0 to 8.0 ms. `main late`
  three times, once per launch (1.391, 0.407, 0.514 s). Outcome A refuted as written.
* **Path lost nothing.** Every path session's last sample: 0 lost packets, 0 congestion events; `netstat` 0 dropped for full
  socket buffers in all three `udp-*-after.txt`. Outcome D refuted.
* **The mechanism that turns slow bytes into a stop.** `read_envelope` reads a whole envelope with `read_exact` before the
  writer gets it (source). Per relay session (*measured*, relay.log): the eight sessions that delivered 0 frames were closed
  6.0 to 6.5 s after they opened; those that delivered 1 or 2 frames were closed 3.0 to 4.5 s after their last frame. The path
  sessions behind the 0-frame ones had sent 0.63 to 1.09 MB (a frame is 67.81 MB / 56 = 1.21 MB). The same 6 s / 3 s pattern is
  in run 52178820880's `relay.log` (sessions 20 to 23). The cause as stated (the whole-frame hold under the page's stall rule)
  holds, and RELAY-BYTES-AS-THEY-LAND is the right fix row for it.
* **No product code changed.** `client/`, `server/`, `lab/loopback-relay/` identical to the base; `Shell.swift` and
  `named-link.sh` gain the run's stamps only. Comment budget ok; line docs within 12 288 bytes (`app.md` 12 283).

## Blockers

**B1. The bytes sent for each byte kept are misassigned.** The page quotes 1.23× (52.4 MB for 42.6) in the second visit and
1.11× (52.8 for 47.5) in the third. Path session 8 (3.85 MB) began at 1798417451.813, after the third visit's launch
(1798417447.030) and its first carrier start (1798417451.394), but is counted in the second. Recomputed (*derived*, the last
sample's `sent_bytes` per path session, summed by the visit whose launch precedes it): second visit **48.53 MB for 42.60 MB
kept, 1.14×**; third **56.68 MB for 47.47 MB, 1.19×**; the full first visit 70.27 for 67.81, **1.04×** (QUIC's own overhead, the
baseline the short visits should be read against). The figures appear in the evidence page's Results and the row's Result.

**B2. "The runner saturates; no product fix" is not separated from the control.** The protocol reads the 56-of-56 visit as a
control. Its `ps` samples summed **208.9 to 262.5 %** (12 samples, 1798417311 to 1798417361) against 175.4 to 281.2 % in the
short visits (21 samples; the page's 164.4 is 0.6 s after the third visit's last carrier end): the same load. The page quotes
only the short visits' range. Yet the control's long session ran at 5 ms median RTT. And in the slow sessions the server sent
**0.12 to 0.17 MB/s against a cwnd/RTT of 1.9 to 3.5 MB/s** (*derived*, path sessions 3, 5, 11, 13, 15, median cwnd over median
RTT): the sender was neither window- nor loss-limited, so something held its writes or its peer's reads. "The peers answer late
because they are not scheduled" is a derivation, unlabelled, that the control does not support, and the server's `ask written`
that would have decided it was not logged (the protocol's own miss, named). The verdict's "the saturation is the runner's and
has no product fix" therefore rests on nothing measured; the queue's rule (a problem found gets its action, or the Result says
why none is due) is not met for the slow bytes. The whole-frame hold stands either way; this is about the second cause.

## Minors

* m1. "the page heard no byte for 3 s, closed the session": half the closes were the doubled wait (6 s; `watch` doubles
  `quietMs` per silent re-dial and resets it once a byte is heard), so a fresh session had 6 s to bring a whole frame. Name it.
* m2. The evidence page's backticked `docs/queue/IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE/page.md` is a fourth unresolved path for
  `scripts/check_links.py` (the base has three, so the step is red before and after); write it in the form the checker accepts.
* m3. "the congestion window stayed 0.06 to 2.7 MB": in the slow sessions it read 0.01 to 2.67 MB (path session 13's minimum).

## Fix rows

IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE-FIX and its review, appended to `docs/queue-measure-2026-12-22.md`. RELAY-BYTES-AS-THEY-LAND
is not held by them: its fix stands on the whole-frame hold, which holds.
