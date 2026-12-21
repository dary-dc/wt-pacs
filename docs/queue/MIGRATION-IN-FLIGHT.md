state: done
started: 2026-12-21 15:03 UTC
heartbeat: 2026-12-21 15:10 UTC
by: WpjFzU2C
outputs: claude/migration-mechanics ced06ed09, PR 579

## Plan

Decided by the brief: a new section of `docs/transport/evidence/migration-mechanics.md` on `claude/migration-mechanics`, theory only.
1. Pull `claude/migration-mechanics`; read the file and PR 579 so nothing is repeated (point to its §s instead).
2. Fetch RFC 9000 §9, §13.3 and RFC 9002 §5, §6, §9.4 (and §6.2 PTO) verbatim, dated.
3. Read quinn-proto at the version `Cargo.lock` pins: migration handling (`migrate`, path reset of congestion and RTT), loss detection and PTO, stream retransmit.
4. Derive (a) the time to declare old-path packets lost on the new path: formula in RTT, PTO; band from the 2026-12-10 phone rows (labelled derived).
5. (b) within-stream: in-order reassembly by offset, no duplicates (RFC 9000 §2.2, quinn's assembler); across streams: no order (quote).
6. (c) read `client/transport/downloader.js`, `consumer.js` and the server's sending code at a named commit for order assumptions.
7. (d) reconnect: lost data re-requested; what the client does.
Options simplest first: a section only, no new file. Rules out: any measured claim. Checked by: quotes with dates, code by tag and file.

## Resume

2026-12-21 15:09 UTC: 15:55 UTC: §5 written and pushed (claude/migration-mechanics ced06ed09). Next: gate --quick --no-browser, update PR 579's body, ledger.py done.
2026-12-21 15:05 UTC: 15:25 UTC: sources fetched (RFC 9000/9002 same hashes as the file; quinn-proto 0.11.18 crate a9746dbde176) and read: loss detection, migrate, retransmit. Next: read client downloader.js/consumer.js and the server's sending code, then write §5 of migration-mechanics.md on claude/migration-mechanics.
2026-12-21 15:03 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: `docs/transport/evidence/migration-mechanics.md` §5 on `claude/migration-mechanics` at `ced06ed09`, PR 579 (draft, body updated). Theory only, nothing run.
(a) quinn 0.11.18 keeps one loss context per packet-number space: the old path's lost tail is declared from the client's first ACK on the new path (packet threshold 3, time threshold 9/8 RTT of the new path) and its stream ranges sent again there, retransmits first; old-path losses do not cut the new path's window. First bytes back about `2R + d` after the client first sends from the new network, a whole 262 144 B frame about `6R + d`: 98–247 ms and 294–691 ms on the 2026-12-10 mobile RTTs (derived; RTT band borrowed from re-dials). A lost first flight waits for a 1 024 ms PTO (initial RTT 333 ms).
(b) Within a stream: no duplicate, no reorder (RFC 9000 §2.2; quinn's assembler). Across streams a later frame can finish first, in about the first new-path round trip.
(c) Default `shared`: one stream, nothing overtakes. The client keys frames by index, drops second copies, joins prefix and rest in either order; its only order assumption (next fill on the run's last index) can re-send bytes under `per-frame` only. A move delays, breaks nothing; one interaction: the 3 s stall re-dials a move slower than 3 s.
(d) Reconnect: nothing retransmitted; owed asks and the fill asked again whole; the epoch gate and `landed` stop double delivery.
Fixtures: quinn-proto 0.11.18 (0.11.19 on release-v0: those functions unchanged), RFC texts as hashed in the file, client and server at `ea5173268`, Chromium's receiver not read. The gate did not run here: the WASM build is missing in this container.
For the owner: bytes lost in a move are noticed at the reader's first reply over the new network and sent again within a tenth to a quarter of a second on the phone's round trips; a picture is never doubled or scrambled, and our single stream keeps them in order, so a move can only make a picture late.
