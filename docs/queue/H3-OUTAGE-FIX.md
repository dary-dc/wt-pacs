state: done
started: 2026-12-11 17:37 UTC
heartbeat: 2026-12-11 17:39 UTC
by: 8mY1x81g
outputs: claude/h3-outage 0c5c7a270 (docs/transport/evidence/h3-fetch.md §Outages and network changes, docs/lines/transport.md), on 2dec46556; no PR, nothing merged (the brief names none)

## Resume

2026-12-11 17:39 UTC: done. B1, m1-m3, n1, n2 fixed in one commit; nothing run. Next: H3-OUTAGE-FIX-REVIEW.
2026-12-11 17:37 UTC: claimed.

## Result

1. **B1**: S's close in a cut restated from quiche's 5-RTO blackhole detector, re-read at `ac027f3065b8` (`quic_connection.cc` 275,
   7021-7038; `quic_sent_packet_manager.cc` 1203-1207, 1653-1682; `quic_constants.h`: `kMinRetransmissionTimeMs = 200`,
   `kPingTimeoutSecs = 15`; sha256 prefixes 9213166acd44, e4851541651b, ca0b8f820241), quoted as the review's sources.txt does.
   **Derived**: 6.7-11.1 s at srtt 115-212 ms, mean deviation 0-30 ms (not measured); case (a) 7-11 s, case (b) 22-27 s,
   `QUIC_TOO_MANY_RTOS`; loopback 6.4 s against W's measured 6.55 s. The table's S cells at 60 and 300 s, check (iii) (refuted by
   a close outside 6-28 s or another code), the 3 s cut's margin (6.7 s against 3 s, less up to one round trip) restated.
2. **m1**: a cut costs L + 2.5 + 350 s (HOST-OUTAGE-LONG's measured rest and settle): 18 cuts about 2 h 20 min, about 2 h 35 min in
   all (**derived**); S's settle is the full 350 s, its next cut counted only on a new QUIC session in its net log.
3. **m2**: `outage.py`, `outage.sh`, `jump.mjs` `longestSilence` named on `claude/host-outage-long` `2291ad64e`;
   `connection-migration.md` on `claude/migration-official` `265ba3a7b`; `lead_ms` from W's first path row (`first_since`)
   or S's marker GET in the access log.
4. **m3**: "cannot" labelled *theory* with the `privacy_mode_` exception. **n1**: the three joined quotes marked. **n2**: both
   re-dial readings said once (`redialMs` 1 000, `dialMs` 5 000 doubled).
5. Every change is a dated correction after the old text (the owner's paragraph and `docs/lines/transport.md` included), except
   n1 and n2, which are wording.
6. **Fixtures and limits**: a docs fix, nothing run: no host, no runner, no phone; Chromium 159 and quiche `ac027f3065b8` read,
   the runners' Chromium 141 and the phone's Chrome 158 not; field trials not read; srtt from TCP connect, mean deviation not
   measured, so every delay is a band. Gate not run (docs only); `scripts/comment_budget.sh` green.

**For the owner, in plain words**: the write-up on what an ordinary HTTP/3 download does when the line drops said Chrome would
give up after 15 to 30 seconds. The reviewer showed, and I re-checked in Chrome's QUIC code, that a second detector, on by default,
gives up sooner: about 7 to 11 seconds into a drop on our host's path, or 22 to 27 seconds if the browser had nothing waiting for
an answer. The same sum gives the 6.5 seconds our own connection takes to give up, which had been unexplained. The test's written
expectations now say this, and its host time is about 2 h 35 min. Nothing was run; no conclusion changes.
