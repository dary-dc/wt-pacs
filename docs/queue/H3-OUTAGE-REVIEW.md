state: done
started: 2026-12-11 17:27 UTC
heartbeat: 2026-12-11 17:32 UTC
by: 01BSzJmy
outputs: this file; docs/queue/H3-OUTAGE-REVIEW/sources.txt (the lines read beyond H3-OUTAGE's, verbatim, sha256 prefixes); H3-OUTAGE-FIX and H3-OUTAGE-FIX-REVIEW appended to docs/queue-2026-12-09.md; nothing on claude/h3-outage changed, nothing merged (the brief names no branch)

## Resume

2026-12-11 17:32 UTC: done. One blocker (B1), three minors, two nits; fix rows appended.
2026-12-11 17:27 UTC: claimed. Blind review of H3-OUTAGE (claude/h3-outage 2dec46556): every source quote against its source, the protocol's cells against HOST-OUTAGE's.

## What was checked, and how

Read: `claude/h3-outage` `2dec46556` against its base `c67f703cf` (`docs/transport/evidence/h3-fetch.md` §Outages and network
changes, 175 lines; `docs/lines/transport.md`, 7); `docs/queue/H3-OUTAGE/sources.txt`. Docs only, no code: the gate not run.

* **Every source re-fetched independently** (Chromium tag `159.0.8154.59`, `?format=TEXT`; quiche at the `ac027f3065b8…` its
  `DEPS` pins, re-read from `DEPS`; nginx `release-1.29.8` raw and cloned, `5eaf45f11e85`; nginx.org; WHATWG Fetch): all 12
  sha256 prefixes of `sources.txt` match; all 28 line-numbered excerpts equal the fetched lines (two differ only in a blank
  line); every one of the doc's 40 quoted strings and named identifiers is in its source, three of them joined across a
  comment's line wrap (n1). nginx.org's `keepalive_timeout 75s` and `quic_bpf off` and the Fetch standard's two TypeError
  sentences are verbatim.
* **Readings checked beyond the quotes**: `HandleIOError`'s QUIC case retries only with no response and an alternative service
  used (so `--origin-to-force-quic-on` leaves the error to the page: holds); `ComputeResponseStatus` returns
  `ERR_QUIC_PROTOCOL_ERROR` once `response_info_` exists (holds); `MigrateNetworkImmediately` and `MaybeStartProbing` both close
  an idle session with `ERR_NETWORK_CHANGED`, so the switch back to Wi-Fi kills an idle S as the switch away does (the
  prediction holds for both directions); nginx 1.29.8 never sets `disable_active_migration` (its only assignment copies a
  zero-initialised config field), so Chromium is not told to refuse migration; nginx's PTO is `avg_rtt + max(4 rttvar,
  granularity) + max_ack_delay`, shifted by `pto_count` from each frame's send time: the doc's 0.2, 0.6, 1.4, 3.0, 6.2 s
  schedule follows; `lab/host/h3.py` holds the config the doc names (`worker_processes auto`, `listen 4434 quic reuseport`,
  `ssl_early_data off`, the access log); `lab/host/egress-profile` cuts sport 443, 4433 and 4434, so S's 4434 is cut.
* **The protocol's cells against HOST-OUTAGE's and HOST-OUTAGE-LONG's** (their status files): W's numbers match (3 s: 2.5,
  2.0, 2.5 s; 5 s: 2.6-2.7; 60 s: 9.0-9.7, 3 of 3; 300 s: 14.0-34.0, 4 of 4, "asked again" at 53.0-53.2 s then 10 more a
  visit); `dbts_b1`, the one-way cut on the three ports, one cut a job (the 1 MiB limit), `lead_ms` 2 500 and `rest_s` 150 as
  HOST-OUTAGE-LONG owed; the phone's numbers match PHONE-ROUND-SITTING-CELLULAR (8 rounds, every switch `died`, 1 625-2 668 and
  251-647 ms; H1, H2 5 runs, O 6, I 9, H3 3, noticed 2 095-2 296 ms). W's re-dial schedule matches
  `client/transport/downloader.js` at `621caeaa5` (`stallMs: 3000, redialMs: 1000, tries: 5`, a doubling dial timeout).

## Findings

**B1 (blocker): when S's connection dies inside a cut is mis-derived, and the rule's prediction and check (iii) rest on it.**
The doc: the client "closes between about 15 s (the PING's five timeouts) and 30 s (idle) into the cut", "that flag's default
not read", and W's 6.55 s against it "why the two differ is not read". All three are readable at the pinned quiche, and the
reading moves the prediction (*source*, quoted in `H3-OUTAGE-REVIEW/sources.txt`):
* the flag is on: `quiche_reloadable_flag_quic_default_enable_5rto_blackhole_detection2, true, true`; Chromium sets no
  connection option that turns it off (`connection_options` empty by default), so `ShouldDetectBlackhole()` is true once the
  handshake is complete;
* the detector starts at the first retransmittable packet sent with none in progress, and fires after
  `GetNConsecutiveRetransmissionTimeoutDelay(kDefaultMaxTailLossProbes + 5)`: two tail-loss probes of
  `max(2 srtt, 1.5 srtt + 100 ms)` (one packet in flight) plus `(2^5 - 1) × max(srtt + 4 mean_dev, 200 ms)`, at least six PTOs;
  the close is `QUIC_TOO_MANY_RTOS`, "Network blackhole detected";
* the idle deadline is `max(time_of_last_received_packet_, time_of_first_packet_sent_after_receiving_) + 30 s`, where only
  retransmittable sends count: a 15 s PING with nothing ack-eliciting sent since the last receipt moves the idle close to about
  45 s, not 30.

*Derived* (srtt 115-212 ms, the runners' TCP connect in HOST-OUTAGE and -LONG; mean deviation not measured, 0-30 ms taken):
the blackhole delay is 6.7-11.1 s. So S's connection dies (a) about 7-11 s into the cut when the client had an ack-eliciting
frame unanswered at the cut (during a fill, a flow-control update or the HTTP/3 control stream, *theory*: not read which the
client sends when), or (b) about 22-27 s into it when only the keep-alive PING is (15-16 s, the alarm's 1 s granularity, plus
the delay); `QUIC_TOO_MANY_RTOS` either way; `QUIC_NETWORK_IDLE_TIMEOUT` at 30-46 s only if detection were off. The same
formula at loopback (srtt about 0): 2 × 100 ms + 31 × 200 ms = 6.4 s, against W's measured **6.55 s** (n = 7, data owed):
*derived*, the same detector explains W's number, which the doc left unexplained. The rule's table ("closed 15-31 s into the
cut") would score case (a) a miss, and check (iii)'s "`QUIC_NETWORK_IDLE_TIMEOUT` near 30 s" names a close that cannot happen
near 30 s at this quiche. No verdict changes (resume − R and completion decide them, and the 3 s cut is shorter than the
shortest delay), but the rule is pre-registered and must be right before any row. The plain-words "within 15 to 30 s" and the
line doc's "shorter than 15-30 s" repeat it. **Fix**: restate the close's theory as above with its sources; the table's S cell
at 60 and 300 s as cases (a) and (b), `QUIC_TOO_MANY_RTOS`; check (iii) reading which case the net log shows (the first
unanswered packet's frame, the close's code and time) and saying a close outside 6-28 s or with another code refutes the
theory; the 3 s cut's margin stated (the shortest delay, 6.7 s, against L = 3); W's 6.55 s explained (*derived*); the owner's
paragraph and `docs/lines/transport.md` corrected in place, the old text kept as a dated correction.

**m1 (minor): host time under-counted.** "About 3, 4 and 8 min a cut" assumes `rest_s` 150 ends the wait; HOST-OUTAGE-LONG
measured that "the rest plus `settle_s` always ran to 350 s after R (back-to-back visits never leave every session closed)".
With the same `outage.py`, a cut costs about L + 2.5 s + 350 s: 18 cuts about 2 h 20 min (*derived*), not 1 h 45 min; or say
which `settle_s` the rule sets. For S, `outage.py`'s "all sessions closed" reads W's path rows, which S has none of: name what
ends S's settle.

**m2 (minor): the instruments' branches are not named.** `outage.py`, `outage.sh` and `jump.mjs`'s `longestSilence` (cell O)
are on `claude/host-outage-long`, not on `claude/h3-outage` nor `claude/release-v0`; `connection-migration.md` (§3, §5, cited
three times as a bare name) is on `claude/migration-official`. A builder starting from the doc's branch finds none of them.
And `lead_ms` counts from the server's first path row of a new session (`outage.py` `first_since`), not "the visit's first
byte": say which, since S's marker GET is a different event.

**m3 (minor): "A page cannot open a new HTTP/3 connection" is too strong.** `QuicSessionKey` carries `privacy_mode_`, so a
request in another credentials mode is keyed to another session (*theory*: the mapping from a `fetch()`'s `credentials` to
`PrivacyMode` not read here). It changes nothing during a cut (a new handshake fails too) but may after R; label it *theory*
with that exception, or drop "cannot".

**n1 (nit)**: three quotes join a C++ comment across its line wrap ("…to migrate to a different port…", "If any response
headers…", "Disable alternative services…"); the words are verbatim. **n2 (nit)**: W's re-dials read "five dials 1 s apart"
in one place and "five dials with a doubling timeout" in another; both hold (`redialMs` 1 000, `dialMs` doubled): say both once.

## Result

1. **Sources**: all verbatim; 12 of 12 hashes, 28 of 28 excerpts and 40 of 40 quoted strings checked against independent
   fetches at the pinned revisions.
2. **Readings**: the fetch-failure path, the Android migration rule (both switch directions), nginx's PTO schedule, its
   migration parameter and S's configuration hold as written.
3. **B1**: S's death in a cut is driven by quiche's 5-RTO blackhole detector (on by default), not the 30 s idle timeout: about
   7-11 s or 22-27 s into the cut (*derived*), not 15-30 s; the same arithmetic gives W's measured 6.55 s at loopback. The
   rule's table and check (iii) must be restated before any row. No verdict of the doc changes.
4. **m1-m3, n1, n2**: host time about 2 h 20 min, not 1 h 45; the instruments' branches; the "cannot open a new connection"
   claim; two nits.
5. **Fixtures and limits**: a source review: nothing run, no host, no runner, no phone. Chromium 159 and quiche
   `ac027f3065b8` read; the runners ran Chromium 141 and the phone Chrome 158, whose quiche was not read; field trials not read;
   srtt 115-212 ms from TCP connect, mean deviation not measured, so the derived delays are a band, not a measurement.
6. **Next**: H3-OUTAGE-FIX (B1, m1-m3, n1, n2 on `claude/h3-outage`), then H3-OUTAGE-FIX-REVIEW.

**For the owner, in plain words**: the sources H3-OUTAGE quotes are all genuine and say what it says, and most of its reading
holds: a short drop of a few seconds should go unnoticed by an ordinary HTTP/3 download, and on a phone Chrome only carries a
connection to the new network while a download is under way. One piece of its reasoning is wrong, though. It said Chrome gives
up on a silent connection after 15 to 30 seconds because of a 30-second idle timer. In fact Chrome's QUIC code has a second
detector, switched on by default, that gives up after about seven unanswered retransmissions, roughly 7 to 11 seconds into a
drop on our host's path, or about 22 to 27 seconds if the browser had nothing outstanding when the line went quiet. The same
arithmetic gives exactly the 6.5 seconds we already measured for our own WebTransport session, which the write-up had left
unexplained. Nothing has run, so no result changes; the test's written expectations are corrected before anyone runs it.
