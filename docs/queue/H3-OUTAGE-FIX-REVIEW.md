state: done
started: 2026-12-11 17:41 UTC
heartbeat: 2026-12-11 17:41 UTC
by: PwjgsCxH
outputs: this file; nothing on claude/h3-outage changed, no PR, nothing merged (the brief names no branch)

## Resume

2026-12-11 17:41 UTC: done. B1, m1-m3, n1, n2 closed; no blocker; two nits for whoever next edits the section. Next: none for H3-OUTAGE; its runs (cell O with S, the phone's cells) wait on their builds and the host.
2026-12-11 17:44 UTC: the seven quiche files re-fetched at ac027f3065b8, all seven sha256 prefixes match the review's and the fix's.
2026-12-11 17:41 UTC: claimed.

## What was checked, and how

Read: `claude/h3-outage` `0c5c7a270` against its parent `2dec46556` (the reviewed text); `docs/queue/H3-OUTAGE-REVIEW.md` and
its `sources.txt`; `docs/queue/H3-OUTAGE-FIX.md`. This session wrote none of H3-OUTAGE, its review or its fix.

* **Sources re-fetched** (quiche.googlesource.com `ac027f3065b8`, `?format=TEXT`): `quiche_feature_flags_list.h` c359f8f5ce90,
  `quic_connection.cc` 9213166acd44, `quic_sent_packet_manager.cc` e4851541651b, `quic_idle_network_detector.h` 035ecced3c85,
  `.cc` daf771baf4d2, `quic_ping_manager.cc` b7c2dd82e9a0, `quic_constants.h` ca0b8f820241: 7 of 7 prefixes match. Every block
  of the review's sources.txt equals the fetched lines. The fix's further lines hold: `quic_connection.cc` 273-275
  `if (default_enable_5rto_blackhole_detection_) { num_rtos_for_blackhole_detection_ = 5;`; 7021-7038 `ShouldDetectBlackhole`;
  6735 `CloseConnection(QUIC_TOO_MANY_RTOS, "Network blackhole detected",`; `quic_constants.h` 177
  `kPingTimeoutSecs = 15`, 212 `kMinRetransmissionTimeMs = 200`; `quic_ping_manager.cc` 37 "Use 1s granularity for keep-alive
  time." The options that would turn detection off are `kCBHD` and `kNBHD` (528-536); Chromium 159.0.8154.59's `quic_context.h`
  declares `connection_options` and `client_connection_options` with no default tags (field trials not read).
* **Bands re-computed** (*derived*, the formula quoted): one packet in flight, srtt 115 ms, mean deviation 0: 2 x max(230, 272.5)
  + 31 x 200 = 6 745 ms; srtt 212, mean deviation 30: 2 x max(424, 418) + 31 x 332 = 11 140 ms: **6.7-11.1 s** as written. Case (b):
  15-16 s + 6.7-11.1 = **21.7-27.1 s**, "22-27" as written. Loopback: 2 x 100 + 31 x 200 = **6.4 s** as written. Idle with
  detection off: 30 s, or 45-46 s after a keep-alive PING: "30-46 s" holds. Check (iii)'s 6-28 s window contains both cases.
  The 3 s cut's margin (6.7 s against 3 s) holds.
* **m1**: `outage.py` at `2291ad64e` defaults `settle_s` 200 and waits to `back + rest_s` then up to `settle_s` more (lines 141-142);
  HOST-OUTAGE-LONG's status file: "the rest plus `settle_s` always ran to 350 s after R". L + 2.5 + 350 s: 355.5, 412.5, 652.5 s
  (about 6, 7, 11 min); 3 cuts an arm a length: 6 x 1 420.5 s = 8 523 s, about 2 h 22 min; with the old text's 15 min of deploys
  and checks, about 2 h 35 min. As written. S's settle and its void rule stated.
* **m2**: `lab/host/outage.py`, `outage.sh` exist on `claude/host-outage-long` (holding `2291ad64e`), not on `claude/h3-outage` or
  `claude/release-v0`; `jump.mjs` on both of those lacks `longestSilence` (2 hits at `2291ad64e`); `connection-migration.md` is on
  `claude/migration-official` (holding `265ba3a7b`); `first_since` is `outage.py` line 57. As written.
* **m3**: "cannot" kept and corrected after, labelled *theory* with the `privacy_mode_` exception. **n1**: the three joined quotes
  marked; `quic_context.h` 189-191 confirms the first is wrapped. **n2**: both re-dial readings said once.
* **Nothing else changed**: `git diff 2dec46556 0c5c7a270` touches only `h3-fetch.md` and `docs/lines/transport.md`; the only
  words removed are n1's and n2's punctuation and wording; every other change is a dated correction after the old text, and every
  remaining "15 to 30" / "15-31" / "near 30 s" (lines 392, 423, 464, 517, 529, 600) has its correction after it.

## Findings

No blocker; B1, m1-m3, n1, n2 closed.

**n1 (nit)**: the "(one packet in flight)" case is the one the band is drawn for; in case (a) during a fill, several of the
client's packets may be in flight, where the probe term is `max(2 srtt, 10 ms)` (`kMinTailLossProbeTimeoutMs = 10`). At the
host's srtt this gives 6.66-11.14 s, the same band; at loopback 6.2 s instead of 6.4 s, still near W's 6.55 s. Worth one clause
when the section is next edited; nothing moves.
**n2 (nit)**: "never under six PTOs" holds only while path-degrading detection runs (`ShouldDetectPathDegrading`, off once the
path is marked degrading); at these delays (6.7 s against six PTOs of about 0.85 s) it never binds.

## Result

1. **B1 closed**: the fix's restatement matches quiche `ac027f3065b8` line for line (7 files re-fetched, hashes match); the bands
   6.7-11.1 s, 22-27 s and 6.4 s recompute exactly; the table's S cells, check (iii) and the 3 s margin follow from them.
2. **m1-m3, n1, n2 closed** as the review asked; nothing else changed. Two nits, neither moving a number.
3. **H3-OUTAGE stays done**: no blocker after the second round.
4. **Fixtures and limits**: a source review; nothing run, no host, no runner, no phone, gate not run (docs only). Chromium 159
   and quiche `ac027f3065b8` read; the runners' Chromium 141 and the phone's Chrome 158 not; field trials not read; srtt from TCP
   connect and mean deviation not measured, so every delay is a band.

**For the owner, in plain words**: the correction to the HTTP/3 outage write-up is right. I fetched Chrome's QUIC code again
myself and redid the arithmetic: on our host's path a silent connection is given up about 7 to 11 seconds into a drop, or 22 to
27 seconds if the browser had nothing waiting for an answer, and the same sum gives the 6.4 seconds that matches the 6.5 seconds we
measured for our own session. The test's expected results, its host time (about 2 h 35 min) and where its tools live are now
correct, and the fix touched nothing else. Nothing has run yet; no conclusion changes.
